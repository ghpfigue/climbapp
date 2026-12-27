from django.db import migrations


def seed_catalog(apps, schema_editor):
    from apps.resources.catalog import load_catalog

    load_catalog()


class Migration(migrations.Migration):
    dependencies = [
        ("resources", "0002_equipment_types"),
    ]

    operations = [
        migrations.RunPython(seed_catalog, migrations.RunPython.noop),
    ]
