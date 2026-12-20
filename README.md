<div align="center">

# 💊 DavAI

**A medicine information chatbot: ask about doses, side effects, warnings, or whether two medicines can be taken together — in plain language.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/API-Django%20REST-red)
![Tests](https://img.shields.io/badge/tests-11%20passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)

<img src="docs/screenshot.jpg" alt="DavAI answering an interaction question and detecting an emergency" width="820">

</div>

---

## What it does

| Ask… | DavAI answers with |
|---|---|
| *What is the dose of ibuprofen?* | the usual adult dose and daily maximum |
| *Can I take Advil with aspirin?* | the interaction level (⛔ avoid · ⚠️ caution · ✅ usually compatible) and why |
| *And the side effects?* | follows up on the medicine you were talking about |
| *What can I take for hay fever?* | over-the-counter options whose uses match |
| *My brother took too many pills* | an **emergency alert** with emergency numbers, before anything else |

- **Understands real questions** — brand names (*Tylenol, Nurofen, Zyrtec…*), typos (*ibuprofene, paracetamole*), follow-ups.
- **Never invents** — every answer comes from a curated database (12 common medicines, 12 interactions), with a clear
  notice when a combination is simply *not recorded* rather than calling it safe.
- **Prescription medicines** are flagged *Rx*, and the bot never suggests them for a symptom.
- **Admin** — medicines and interactions are editable in the Django admin; the data ships as a migration from
  [`chatbot/data/medicines.json`](chatbot/data/medicines.json).

> ⚕️ DavAI gives general information from standard patient leaflets. It is a portfolio project, not a medical device,
> and does not replace a pharmacist or doctor.

## How it works

```
question ──► normalise (lowercase, strip accents)
         ──► emergency patterns?  ──yes──► emergency alert
         ──► find medicines: exact names & brands + fuzzy match (difflib) for typos
         ──► intent: interaction · dose · side effects · warnings · uses · overview
         ──► no medicine? → previous medicine (follow-up) or symptom search
         ──► answer from the database + suggested next questions
```

The logic lives in [`chatbot/engine.py`](chatbot/engine.py) and is fully covered by tests.

## Run it

```bash
git clone https://github.com/christian1-malonga/DavAI.git
cd DavAI
python -m venv .venv
.venv\Scripts\activate          # macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate        # creates the database and loads the medicines
python manage.py runserver      # → http://127.0.0.1:8000
python manage.py test
```

## API

| Method | Endpoint | |
|---|---|---|
| `POST` | `/api/chat/` | `{"message": "...", "context": "<slug of the last medicine>"}` → `{reply, intent, medicine, suggestions, alert}` |
| `GET` | `/api/medicines/?q=` | search by name, brand or use |
| `GET` | `/api/medicines/<slug>/` | full medicine sheet |

## Author

**Christian Malonga** — [@christian1-malonga](https://github.com/christian1-malonga) · [MIT License](LICENSE)
