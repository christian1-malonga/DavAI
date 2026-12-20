"""DavAI's rule-based understanding: find the medicines in a question, detect what is asked, answer from the database.

No external AI service: every answer comes from the curated data in `data/medicines.json`, so it is predictable
and cannot invent a dose.
"""

from __future__ import annotations

import difflib
import re
import unicodedata
from dataclasses import dataclass, field

from .models import Interaction, Medicine

DISCLAIMER = "General information only — check the leaflet and ask a pharmacist or doctor about your own situation."

EMERGENCY = re.compile(
    r"overdos|took too (many|much)|taken too (many|much)|swallowed (a lot|too)|poison|"
    r"can'?t breathe|cannot breathe|trouble breathing|swollen (face|lips|tongue|throat)|anaphyla|"
    r"chest pain|unconscious|seizure|suicid|kill myself|end my life"
)
INTENTS = [
    ("interaction", re.compile(r"\b(with|together|combine|combin|mix|interact|same time|alongside)\b")),
    ("dose", re.compile(r"\b(dose|dosage|how much|how many|how often|mg|maximum|max|per day|a day|daily)\b")),
    ("side_effects", re.compile(r"side.?effect|adverse|reaction|make me|cause")),
    ("warnings", re.compile(r"warning|pregnan|breastfeed|alcohol|drink|safe|avoid|danger|kid|child|liver|kidney|drive|driving")),
    ("uses", re.compile(r"what is|what's|used for|use of|for what|treat|good for|what does")),
]
STOPWORDS = {
    "what", "can", "take", "for", "the", "and", "with", "how", "much", "many", "is", "are", "of", "a", "an", "to", "i",
    "my", "me", "do", "does", "should", "have", "it", "in", "on", "about", "medicine", "medication", "pill", "pills",
    "tablet", "tablets", "drug", "something", "anything", "good", "bad", "best", "help", "use", "used",
}


@dataclass
class Answer:
    reply: str
    intent: str
    medicine: Medicine | None = None
    suggestions: list[str] = field(default_factory=list)
    alert: bool = False


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", text.lower()).strip()


def _names() -> dict[str, Medicine]:
    table = {}
    for medicine in Medicine.objects.all():
        for name in [medicine.name, *medicine.alias_list]:
            table[normalize(name)] = medicine
    return table


def find_medicines(text: str) -> list[Medicine]:
    """Medicines named in the text, in order of appearance — tolerant of small typos ("ibuprofene", "paracetamole")."""
    names = _names()
    found: list[tuple[int, Medicine]] = []
    for name, medicine in names.items():
        match = re.search(rf"\b{re.escape(name)}\b", text)
        if match:
            found.append((match.start(), medicine))
    for match in re.finditer(r"[a-z]{5,}", text):
        close = difflib.get_close_matches(match.group(), names.keys(), n=1, cutoff=0.8)
        if close:
            found.append((match.start(), names[close[0]]))
    ordered: list[Medicine] = []
    for _, medicine in sorted(found, key=lambda pair: pair[0]):
        if medicine not in ordered:
            ordered.append(medicine)
    return ordered


def detect_intent(text: str, medicines: list[Medicine]) -> str:
    if len(medicines) >= 2:
        return "interaction"
    for intent, pattern in INTENTS:
        if intent != "interaction" and pattern.search(text):
            return intent
    return "overview"


def answer(message: str, context_slug: str | None = None) -> Answer:
    text = normalize(message)
    if not text:
        return Answer("Ask me about a medicine — for example *What is the dose of ibuprofen?*", "empty")
    if EMERGENCY.search(text):
        return Answer(
            "⚠️ **This may be an emergency.** Call your local emergency number now (112 in Europe and Türkiye, 911 in North America, 999 in the UK) "
            "or your poison control centre. If someone took too much of a medicine, go even if they feel fine — some overdoses (like paracetamol) "
            "cause damage hours later. Keep the medicine box with you.",
            "emergency", alert=True,
        )

    medicines = find_medicines(text)
    if not medicines and context_slug:
        context = Medicine.objects.filter(slug=context_slug).first()
        if context and any(p.search(text) for _, p in INTENTS):
            medicines = [context]
    intent = detect_intent(text, medicines)

    if not medicines:
        return _symptom_search(text)
    if intent == "interaction":
        if len(medicines) < 2:
            return Answer(f"Which medicine do you want to combine with **{medicines[0].name}**?", "interaction", medicines[0],
                          [f"{medicines[0].name} with {m.name}" for m in Medicine.objects.exclude(pk=medicines[0].pk)[:3]])
        return _interaction(medicines[0], medicines[1])

    medicine = medicines[0]
    sections = {
        "dose": ("Usual adult dose", medicine.adult_dose),
        "side_effects": ("Possible side effects", medicine.side_effects),
        "warnings": ("Warnings", medicine.warnings),
        "uses": ("Used for", medicine.uses),
    }
    prescription = " · prescription only" if medicine.prescription else ""
    if intent in sections:
        title, body = sections[intent]
        reply = f"**{medicine.name}** — {title.lower()}:\n{body}"
    else:
        reply = (f"**{medicine.name}** ({medicine.drug_class}{prescription})\n"
                 f"**Used for:** {medicine.uses}\n**Usual adult dose:** {medicine.adult_dose}")
    others = [label for key, (label, _) in sections.items() if key != intent]
    return Answer(f"{reply}\n\n_{DISCLAIMER}_", intent, medicine, [f"{label} of {medicine.name}" for label in others[:3]])


def _interaction(a: Medicine, b: Medicine) -> Answer:
    found = Interaction.between(a, b)
    if found:
        icon = {"avoid": "⛔", "caution": "⚠️", "ok": "✅"}[found.level]
        reply = f"{icon} **{a.name} + {b.name}: {found.get_level_display()}.**\n{found.note}"
    else:
        reply = (f"I have no interaction recorded between **{a.name}** and **{b.name}**. That does **not** prove the combination is safe — "
                 "a pharmacist can check it against everything you take.")
    return Answer(f"{reply}\n\n_{DISCLAIMER}_", "interaction", a, [f"Warnings of {a.name}", f"Warnings of {b.name}"])


def _symptom_search(text: str) -> Answer:
    words = [w for w in re.findall(r"[a-z]{4,}", text) if w not in STOPWORDS]
    stems = {w.rstrip("s") for w in words}
    matches = [m for m in Medicine.objects.filter(prescription=False)
               if any(stem in normalize(m.uses) for stem in stems)]
    if matches:
        listing = "\n".join(f"• **{m.name}** — {m.uses}" for m in matches)
        return Answer(f"Over-the-counter medicines often used for this:\n{listing}\n\n_{DISCLAIMER} "
                      "See a doctor if symptoms are severe, unusual or last more than a few days._", "symptom",
                      suggestions=[f"Dose of {m.name}" for m in matches[:3]])
    return Answer(
        "I didn't recognise a medicine in your question. Try a name like *paracetamol*, *ibuprofen* or *cetirizine*, "
        "or ask *what can I take for hay fever?*",
        "unknown", suggestions=["What is paracetamol?", "Ibuprofen with aspirin?", "What can I take for heartburn?"],
    )
