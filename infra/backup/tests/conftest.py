import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest


INFRA_BACKUP_DIR = Path(__file__).resolve().parents[1]
POSTGRES_IMAGE = "pgvector/pgvector:pg17"
BACKUP_IMAGE = "climbapp-backup:test"
POSTGRES_PASSWORD = "climbapp_test"
POSTGRES_USER = "postgres"
HOST_USER = f"{os.getuid()}:{os.getgid()}"
POSTGRES_DATABASE = "climbapp"


def docker_is_available():
    if shutil.which("docker") is None:
        return False
    return subprocess.run(["docker", "info"], capture_output=True).returncode == 0


def docker(*arguments, check=True):
    return subprocess.run(["docker", *arguments], capture_output=True, text=True, check=check)


def psql(container, database, statement):
    result = docker(
        "exec",
        "-i",
        container,
        "psql",
        "--username",
        POSTGRES_USER,
        "--dbname",
        database,
        "--set",
        "ON_ERROR_STOP=1",
        "--tuples-only",
        "--no-align",
        "--command",
        statement,
    )
    return result.stdout.strip()


def backup_container_arguments(
    network,
    postgres_container,
    backup_dir,
    environment=None,
    script="backup.sh",
    arguments=(),
    volumes=(),
):
    variables = {
        "PGHOST": postgres_container,
        "PGPORT": "5432",
        "PGDATABASE": POSTGRES_DATABASE,
        "PGUSER": POSTGRES_USER,
        "PGPASSWORD": POSTGRES_PASSWORD,
        "BACKUP_DIR": "/backups",
    }
    variables.update(environment or {})
    command = [
        "--network",
        network,
        "--user",
        HOST_USER,
        "-v",
        f"{backup_dir}:/backups",
    ]
    for volume in volumes:
        command += ["-v", volume]
    for key, value in variables.items():
        command += ["-e", f"{key}={value}"]
    command += ["--entrypoint", f"/opt/climbapp-backup/{script}", BACKUP_IMAGE, *arguments]
    return command


def run_backup_container(*arguments):
    return docker("run", "--rm", *arguments, check=False)


def artifacts_in(backup_dir):
    return sorted(
        path.name
        for path in Path(backup_dir).iterdir()
        if path.is_file() and ".dump.gz" in path.name and not path.name.endswith(".sha256")
    )


@pytest.fixture(scope="session")
def docker_available():
    if not docker_is_available():
        pytest.skip("Docker no está disponible en este entorno")


@pytest.fixture(scope="session")
def backup_image(docker_available):
    result = docker("build", "--tag", BACKUP_IMAGE, str(INFRA_BACKUP_DIR), check=False)
    if result.returncode != 0:
        pytest.fail(f"No se pudo construir la imagen de backup:\n{result.stdout}\n{result.stderr}")
    return BACKUP_IMAGE


@pytest.fixture(scope="session", autouse=True)
def built_backup_image(backup_image):
    return backup_image


@pytest.fixture(scope="session")
def network(docker_available):
    name = "climbapp-backup-test"
    docker("network", "rm", "-f", name, check=False)
    docker("network", "create", name)
    yield name
    docker("network", "rm", "-f", name, check=False)


@pytest.fixture(scope="session")
def postgres_container(network):
    name = "climbapp-backup-postgres"
    docker("rm", "-f", name, check=False)
    docker(
        "run",
        "--detach",
        "--name",
        name,
        "--network",
        network,
        "--env",
        f"POSTGRES_PASSWORD={POSTGRES_PASSWORD}",
        "--env",
        f"POSTGRES_DB={POSTGRES_DATABASE}",
        POSTGRES_IMAGE,
    )
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        probe = docker(
            "exec",
            name,
            "psql",
            "--username",
            POSTGRES_USER,
            "--dbname",
            POSTGRES_DATABASE,
            "--command",
            "SELECT 1",
            check=False,
        )
        if probe.returncode == 0:
            break
        time.sleep(1)
    else:
        docker("rm", "-f", name, check=False)
        pytest.fail("El contenedor de PostgreSQL no respondió dentro del plazo esperado")
    yield name
    docker("rm", "-f", name, check=False)


@pytest.fixture
def seeded_database(postgres_container):
    psql(
        postgres_container,
        POSTGRES_DATABASE,
        "DROP TABLE IF EXISTS demo; CREATE TABLE demo (id integer PRIMARY KEY, label text NOT NULL); "
        "INSERT INTO demo (id, label) VALUES (1, 'primero'), (2, 'segundo'), (3, 'tercero');",
    )
    yield postgres_container
