<div align="center">

# DavAI

**Conversational medicine information assistant with grounded answers, drug-interaction checking and emergency triage.**

Typo-tolerant understanding · Curated knowledge base · Context-aware follow-ups · Safety-first design

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5-092E20?style=flat-square&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Django REST Framework](https://img.shields.io/badge/Django%20REST-API-A30000?style=flat-square)](https://www.django-rest-framework.org/)
[![NLP](https://img.shields.io/badge/NLP-rule--based%20%2B%20fuzzy-6E7781?style=flat-square)](#natural-language-understanding)
[![Tests](https://img.shields.io/badge/tests-11%20passing-2EA44F?style=flat-square)](#testing)
[![License](https://img.shields.io/badge/license-MIT-0A66C2?style=flat-square)](LICENSE)

[Overview](#overview) · [Capabilities](#capabilities) · [Architecture](#architecture) · [NLU](#natural-language-understanding) · [Quick start](#quick-start) · [API](#api-reference) · [Testing](#testing)

<img src="docs/screenshot.jpg" alt="DavAI answering a drug-interaction question and raising an emergency alert" width="800">

</div>

---

## Overview

People regularly ask search engines whether two medicines can be combined or how much of a painkiller is safe, and
receive inconsistent or unsourced answers. DavAI answers these questions in plain language from a **curated, auditable
knowledge base**, and is engineered around one principle: **a health assistant must never invent an answer**.

Every response is generated from structured data. When information is missing, DavAI says so explicitly instead of
implying safety, and any message that suggests an emergency is answered with emergency guidance before anything else.

> [!IMPORTANT]
> DavAI provides general information drawn from standard patient leaflets. It is a portfolio project, not a medical
> device, and does not replace advice from a pharmacist or doctor.

## Capabilities

| User asks | DavAI responds with |
|---|---|
| "What is the dose of ibuprofen?" | Usual adult dose and maximum daily dose |
| "Can I take Advil with aspirin?" | Interaction severity (avoid, caution, compatible) and the reason |
| "And the side effects?" | A follow-up on the medicine discussed in the previous turn |
| "What can I take for hay fever?" | Matching over-the-counter options, never prescription-only medicines |
| "My brother took too many pills" | An immediate emergency alert with emergency numbers |

**Design guarantees**

- **Grounded answers.** Responses come exclusively from the knowledge base (12 common medicines and 12 documented interactions).
- **No false reassurance.** A combination that is not recorded is reported as *unknown*, never as safe.
- **Prescription awareness.** Prescription-only medicines are labelled and are never suggested for a symptom.
- **Editable knowledge.** Medicines and interactions are managed in the Django admin and shipped as a data migration from [`chatbot/data/medicines.json`](chatbot/data/medicines.json).

## Architecture

```mermaid
flowchart TB
    U[User message] --> N[Normalisation<br/>lowercase, accent stripping]
    N --> E{Emergency pattern?}
    E -- yes --> A1[Emergency alert<br/>returned first]
    E -- no --> M[Entity recognition<br/>names, brands, fuzzy matching]
    M --> I[Intent classification<br/>interaction, dose, side effects,<br/>warnings, uses, overview]
    I --> C{Medicine found?}
    C -- no --> F[Conversation context<br/>or symptom search]
    C -- yes --> K[(Knowledge base<br/>Medicine, Interaction)]
    F --> K
    K --> R[Grounded response<br/>and suggested follow-ups]
```

| Layer | Implementation |
|---|---|
| Interface | Server-rendered chat page with a lightweight JavaScript client |
| API | Django REST Framework endpoints for chat and medicine search |
| Dialogue engine | [`chatbot/engine.py`](chatbot/engine.py): normalisation, entity recognition, intent detection, context handling |
| Knowledge base | Django models `Medicine` and `Interaction`, seeded by a data migration |
| Administration | Django admin for pharmacists or maintainers to edit content without code changes |

## Natural language understanding

DavAI uses a transparent, deterministic NLU pipeline rather than a generative model, so every answer can be traced
back to a database record.

| Stage | Technique |
|---|---|
| Normalisation | Lowercasing and Unicode accent stripping |
| Emergency detection | Curated patterns for overdose, poisoning, anaphylaxis, breathing difficulty, chest pain, seizures and self-harm |
| Entity recognition | Exact matching on generic and brand names (Tylenol, Nurofen, Zyrtec...), then fuzzy matching with a 0.8 similarity cut-off to absorb typos such as "ibuprofene" or "paracetamole" |
| Intent classification | Ordered pattern rules for interaction, dose, side effects, warnings and uses, with an overview as fallback |
| Dialogue state | The last medicine discussed is carried as context, enabling follow-up questions |
| Symptom search | When no medicine is named, indications are searched for over-the-counter matches |

## Quick start

```bash
git clone https://github.com/christian1-malonga/DavAI.git
cd DavAI
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate           # creates the database and loads the knowledge base
python manage.py runserver         # http://127.0.0.1:8000
```

To edit medicines and interactions, create an administrator with `python manage.py createsuperuser` and open `/admin/`.

## API reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/chat/` | Send a message and optional context; returns the reply, detected intent, medicine, suggestions and alert flag |
| `GET` | `/api/medicines/?q=` | Search medicines by name, brand or indication |
| `GET` | `/api/medicines/<slug>/` | Full medicine record |

**Example**

```http
POST /api/chat/
Content-Type: application/json

{ "message": "Can I take Advil with aspirin?", "context": null }
```

```json
{
  "reply": "Ibuprofen + Aspirin: Use with caution. Taking ibuprofen regularly can reduce the heart-protective effect of low-dose aspirin, and the two together raise the risk of stomach bleeding. ...",
  "intent": "interaction",
  "medicine": "ibuprofen",
  "suggestions": ["Warnings of Ibuprofen", "Warnings of Aspirin"],
  "alert": false
}
```

## Testing

```bash
python manage.py test
```

| Area | Verified behaviour |
|---|---|
| Knowledge base | The data migration loads every medicine and interaction |
| Entity recognition | Brand names and misspellings resolve to the right medicine |
| Dose questions | Dose and daily maximum are returned |
| Interactions | Results are identical in either order; unknown pairs are never called safe |
| Dialogue | Follow-up questions reuse the previous medicine |
| Safety | Emergency messages take precedence over every other intent |
| Symptom search | Over-the-counter options are proposed for a symptom |
| API and UI | Chat endpoint, medicine search and detail, page rendering |

## Project structure

```
DavAI/
├── chatbot/
│   ├── engine.py          Dialogue engine and NLU
│   ├── models.py          Medicine and Interaction models
│   ├── views.py           Chat page and REST endpoints
│   ├── serializers.py     API serialisation
│   ├── admin.py           Knowledge-base administration
│   ├── data/              Curated medicine dataset (JSON)
│   ├── migrations/        Schema and data migrations
│   └── tests.py           Test suite
├── davai/                 Project settings and routing
├── templates/ and static/ Chat interface
└── docs/                  Screenshots
```

## Roadmap

- [ ] Extend the knowledge base from an open drug database (for example openFDA labels) with source citations per answer
- [ ] Multilingual support, starting with French
- [ ] Optional retrieval-augmented LLM phrasing, constrained to retrieved records
- [ ] Pharmacist review workflow with content versioning

## License

Released under the [MIT License](LICENSE).

## Author

**Christian Malonga** — AI Engineer · [GitHub](https://github.com/christian1-malonga)
