import subprocess
import time
from pathlib import Path

from conftest import (
    BACKUP_IMAGE,
    HOST_USER,
    POSTGRES_DATABASE,
    POSTGRES_USER,
    artifacts_in,
    backup_container_arguments,
    docker,
    psql,
    run_backup_container,
)


def is_gzip(path):
    return Path(path).read_bytes()[:2] == b"\x1f\x8b"


def checksum_is_valid(backup_dir, artifact_name):
    result = docker(
        "run",
        "--rm",
        "--volume",
        f"{backup_dir}:/backups",
        "--workdir",
        "/backups",
        "--entrypoint",
        "sha256sum",
        BACKUP_IMAGE,
        "--check",
        f"/backups/{artifact_name}.sha256",
        check=False,
    )
    return result.returncode == 0


def create_empty_database(postgres_container, database):
    psql(postgres_container, "postgres", f"DROP DATABASE IF EXISTS {database};")
    psql(postgres_container, "postgres", f"CREATE DATABASE {database};")


def test_backup_genera_un_archivo_comprimido_con_checksum(seeded_database, network, tmp_path):
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()

    result = run_backup_container(
        *backup_container_arguments(network, seeded_database, backup_dir)
    )

    assert result.returncode == 0, result.stderr
    artifacts = artifacts_in(backup_dir)
    assert len(artifacts) == 1
    artifact = backup_dir / artifacts[0]
    assert artifact.name.startswith("climbapp-")
    assert artifact.name.endswith(".dump.gz")
    assert is_gzip(artifact)
    assert (backup_dir / f"{artifact.name}.sha256").exists()
    assert checksum_is_valid(backup_dir, artifact.name)


def test_restauracion_recupera_los_datos_en_una_base_vacia(seeded_database, network, tmp_path):
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()

    backup = run_backup_container(
        *backup_container_arguments(network, seeded_database, backup_dir)
    )
    assert backup.returncode == 0, backup.stderr
    artifact = artifacts_in(backup_dir)[0]

    create_empty_database(seeded_database, "climbapp_restored")

    restore = run_backup_container(
        *backup_container_arguments(
            network,
            seeded_database,
            backup_dir,
            script="restore.sh",
            arguments=[f"/backups/{artifact}", "--database", "climbapp_restored"],
        )
    )

    assert restore.returncode == 0, restore.stderr
    rows = psql(seeded_database, "climbapp_restored", "SELECT count(*) FROM demo;")
    labels = psql(
        seeded_database,
        "climbapp_restored",
        "SELECT string_agg(label, ',' ORDER BY id) FROM demo;",
    )
    assert rows == "3"
    assert labels == "primero,segundo,tercero"


def test_restauracion_se_rechaza_en_una_base_con_datos(seeded_database, network, tmp_path):
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()

    backup = run_backup_container(
        *backup_container_arguments(network, seeded_database, backup_dir)
    )
    assert backup.returncode == 0, backup.stderr
    artifact = artifacts_in(backup_dir)[0]

    restore = run_backup_container(
        *backup_container_arguments(
            network,
            seeded_database,
            backup_dir,
            script="restore.sh",
            arguments=[f"/backups/{artifact}", "--database", POSTGRES_DATABASE],
        )
    )

    assert restore.returncode != 0
    assert "target_database_not_empty" in restore.stderr
    assert psql(seeded_database, POSTGRES_DATABASE, "SELECT count(*) FROM demo;") == "3"


def test_backup_cifrado_con_age_se_restaura(seeded_database, network, tmp_path):
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()
    keys_dir = tmp_path / "keys"
    keys_dir.mkdir()

    generated = docker(
        "run",
        "--rm",
        "--user",
        HOST_USER,
        "--volume",
        f"{keys_dir}:/keys",
        "--entrypoint",
        "age-keygen",
        BACKUP_IMAGE,
        "--output",
        "/keys/identity.txt",
    )
    assert generated.returncode == 0, generated.stderr
    public_key = next(
        line.removeprefix("# public key: ")
        for line in (keys_dir / "identity.txt").read_text().splitlines()
        if line.startswith("# public key: ")
    )
    assert public_key.startswith("age1")

    backup = run_backup_container(
        *backup_container_arguments(
            network,
            seeded_database,
            backup_dir,
            environment={
                "BACKUP_ENCRYPTION": "age",
                "BACKUP_AGE_RECIPIENT": public_key,
            },
        )
    )
    assert backup.returncode == 0, backup.stderr
    artifacts = artifacts_in(backup_dir)
    assert len(artifacts) == 1
    artifact = backup_dir / artifacts[0]
    assert artifact.name.endswith(".dump.gz.age")
    assert not is_gzip(artifact)

    create_empty_database(seeded_database, "climbapp_cifrado")

    restore = run_backup_container(
        *backup_container_arguments(
            network,
            seeded_database,
            backup_dir,
            environment={"BACKUP_AGE_IDENTITY_FILE": "/keys/identity.txt"},
            script="restore.sh",
            arguments=[f"/backups/{artifacts[0]}", "--database", "climbapp_cifrado"],
            volumes=[f"{keys_dir}:/keys:ro"],
        )
    )

    assert restore.returncode == 0, restore.stderr
    assert psql(seeded_database, "climbapp_cifrado", "SELECT count(*) FROM demo;") == "3"


def test_planificador_genera_backups_y_aplica_la_retencion(seeded_database, network, tmp_path):
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()
    seeded = []
    for stamp in ("20200101T000000Z", "20200102T000000Z", "20200103T000000Z"):
        artifact = backup_dir / f"climbapp-{stamp}-{POSTGRES_DATABASE}.dump.gz"
        artifact.write_bytes(b"\x1f\x8b" + b"contenido de prueba")
        (backup_dir / f"{artifact.name}.sha256").write_text("0" * 64 + f"  {artifact.name}\n")
        seeded.append(artifact.name)

    name = "climbapp-backup-scheduler"
    docker("rm", "-f", name, check=False)
    scheduler = docker(
        "run",
        "--detach",
        "--name",
        name,
        *backup_container_arguments(
            network,
            seeded_database,
            backup_dir,
            environment={
                "BACKUP_INTERVAL": "2s",
                "BACKUP_RETENTION_COUNT": "2",
                "BACKUP_RETENTION_DAYS": "0",
            },
            script="scheduler.sh",
        ),
    )
    assert scheduler.returncode == 0, scheduler.stderr

    try:
        deadline = time.monotonic() + 60
        generated = []
        while time.monotonic() < deadline:
            generated = [
                artifact
                for artifact in artifacts_in(backup_dir)
                if artifact not in seeded
            ]
            if generated:
                break
            time.sleep(1)
    finally:
        docker("stop", name, check=False)

    assert len(generated) == 1
    remaining = artifacts_in(backup_dir)
    assert len(remaining) == 2
    assert generated[0] in remaining
    assert seeded[-1] in remaining
    assert seeded[0] not in remaining
    assert seeded[1] not in remaining
    assert is_gzip(backup_dir / generated[0])
    assert checksum_is_valid(backup_dir, generated[0])
    for artifact in remaining:
        assert (backup_dir / f"{artifact}.sha256").exists()


def test_el_script_de_restauracion_rechaza_un_archivo_corrupto(seeded_database, network, tmp_path):
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()

    backup = run_backup_container(
        *backup_container_arguments(network, seeded_database, backup_dir)
    )
    assert backup.returncode == 0, backup.stderr
    artifact = artifacts_in(backup_dir)[0]
    (backup_dir / artifact).write_bytes(b"contenido corrupto")

    create_empty_database(seeded_database, "climbapp_corrupto")

    restore = run_backup_container(
        *backup_container_arguments(
            network,
            seeded_database,
            backup_dir,
            script="restore.sh",
            arguments=[f"/backups/{artifact}", "--database", "climbapp_corrupto"],
        )
    )

    assert restore.returncode != 0
    assert "checksum_mismatch" in restore.stderr


def test_la_compresion_reduce_el_tamano_del_dump(seeded_database, network, tmp_path):
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()

    backup = run_backup_container(
        *backup_container_arguments(network, seeded_database, backup_dir)
    )
    assert backup.returncode == 0, backup.stderr
    artifact = backup_dir / artifacts_in(backup_dir)[0]

    plain = subprocess.run(
        [
            "docker",
            "exec",
            seeded_database,
            "pg_dump",
            "--username",
            POSTGRES_USER,
            "--format=plain",
            "--dbname",
            POSTGRES_DATABASE,
        ],
        capture_output=True,
        check=True,
    )
    assert artifact.stat().st_size < len(plain.stdout)
