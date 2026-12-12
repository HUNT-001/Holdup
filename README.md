# Holdup

Checks a pitch deck's claims against the founder's own interviews and data, before investors do.

## Run

```bash
pip install -r requirements.txt
export GROQ_API_KEY=...   # free-tier key; or GEMINI_API_KEY with the Gemini provider
streamlit run holdup/app.py
```

A key set on a public deployment is shared by every visitor and uses your free-tier quota.

## Architecture

```mermaid
flowchart LR
  U[Deck and evidence] --> R[Text readers]
  R --> E[Model: extract claims]
  E --> H1{Founder edits claims}
  H1 --> C[Model: check against sources]
  C --> V[Code: verify every quote]
  V --> H2{Founder accepts, rejects or challenges}
  H2 -->|challenge| C
  H2 -->|accept| O[Report: fixes and interview questions]
```

## Limits

- A verified quote exists in the source; it may still be misread by the model. Check it.
- An interviewer restating a claim can look like independent evidence.
- Scanned documents are not read. Total text is capped at 16,000 characters.
- Uploads go to the model provider you choose.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```
