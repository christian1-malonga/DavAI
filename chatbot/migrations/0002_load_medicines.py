import json
from pathlib import Path

from django.db import migrations

DATA = Path(__file__).resolve().parent.parent / "data" / "medicines.json"


def load(apps, schema_editor):
    Medicine = apps.get_model("chatbot", "Medicine")
    Interaction = apps.get_model("chatbot", "Interaction")
    data = json.loads(DATA.read_text(encoding="utf-8"))
    for item in data["medicines"]:
        Medicine.objects.update_or_create(slug=item["slug"], defaults=item)
    for first, second, level, note in data["interactions"]:
        Interaction.objects.update_or_create(
            first=Medicine.objects.get(slug=first), second=Medicine.objects.get(slug=second),
            defaults={"level": level, "note": note},
        )


class Migration(migrations.Migration):
    dependencies = [("chatbot", "0001_initial")]
    operations = [migrations.RunPython(load, migrations.RunPython.noop)]
