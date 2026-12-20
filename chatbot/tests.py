from django.test import TestCase

from . import engine
from .models import Interaction, Medicine


class EngineTests(TestCase):
    """The data migration loads the medicines, so the real dataset is tested."""

    def test_dataset_loaded(self):
        self.assertEqual(Medicine.objects.count(), 12)
        self.assertEqual(Interaction.objects.count(), 12)

    def test_brand_names_and_typos(self):
        self.assertEqual(engine.find_medicines("is tylenol ok"), [Medicine.objects.get(slug="paracetamol")])
        self.assertEqual(engine.find_medicines("ibuprofene dose")[0].slug, "ibuprofen")

    def test_dose_question(self):
        result = engine.answer("How much ibuprofen can I take per day?")
        self.assertEqual((result.intent, result.medicine.slug), ("dose", "ibuprofen"))
        self.assertIn("1,200 mg", result.reply)

    def test_interaction_in_either_order(self):
        for question in ("Can I take Advil with aspirin?", "aspirin and ibuprofen together"):
            result = engine.answer(question)
            self.assertEqual(result.intent, "interaction")
            self.assertIn("Use with caution", result.reply)

    def test_unknown_pair_is_not_called_safe(self):
        result = engine.answer("salbutamol with omeprazole")
        self.assertIn("does **not** prove", result.reply)

    def test_follow_up_uses_context(self):
        result = engine.answer("and the side effects?", context_slug="cetirizine")
        self.assertEqual((result.intent, result.medicine.slug), ("side_effects", "cetirizine"))

    def test_emergency_comes_first(self):
        result = engine.answer("my son took too many paracetamol tablets")
        self.assertTrue(result.alert)
        self.assertIsNone(result.medicine)

    def test_symptom_search(self):
        result = engine.answer("What can I take for hay fever?")
        self.assertEqual(result.intent, "symptom")
        self.assertIn("Cetirizine", result.reply)
        self.assertNotIn("Salbutamol", result.reply)  # prescription medicines are not suggested


class ApiTests(TestCase):
    def test_chat_endpoint(self):
        response = self.client.post("/api/chat/", {"message": "What is loperamide used for?"}, content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["medicine"], "loperamide")
        self.assertEqual(self.client.post("/api/chat/", {"message": ""}, content_type="application/json").status_code, 400)

    def test_medicine_search_and_detail(self):
        self.assertEqual([m["slug"] for m in self.client.get("/api/medicines/?q=nurofen").json()], ["ibuprofen"])
        self.assertTrue(self.client.get("/api/medicines/amoxicillin/").json()["prescription"])

    def test_page_renders(self):
        self.assertContains(self.client.get("/"), "Ask about a medicine")
