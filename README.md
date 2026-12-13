# Holdup

Checks a pitch deck's claims against the founder's own interviews and data, before investors do.

## Run

```bash
pip install -r requirements.txt
export GROQ_API_KEY=...   # free-tier key; or GEMINI_API_KEY with the Gemini provider
streamlit run holdup/app.py
```

On Streamlit Community Cloud, add `GROQ_API_KEY` under the app's secrets. A key set on a public deployment is shared by every visitor and uses your free-tier quota.

## What a run looks like

![Claim-evidence graph: evidence files at the bottom, claims in the middle, verdicts on top](docs/claim_graph.gif)

Real output on the fictional sample company ([full report](docs/sample_report.md)): five claims contradicted by the
founder's own files, three with no outside evidence, and two the founder rejected at the second checkpoint.
Redraw it from any report with `python scripts/claim_graph.py report.md out.gif` (needs `matplotlib` and `pillow`).

## Architecture

![Architecture](docs/architecture.png)

## Limits

- A verified quote exists in the source; it may still be misread by the model. Check it.
- An interviewer restating a claim can look like independent evidence.
- A deck claim backed only by the deck itself is marked unsupported.
- Scanned documents are not read. Total text is capped at 16,000 characters.
- Uploads go to the model provider you choose.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
GROQ_API_KEY=... python scripts/evaluate.py   # real run on the sample: 6 planted contradictions
```

Submission statements (AI disclosure, time saved, human judgment, responsible AI): [docs/SUBMISSION.md](docs/SUBMISSION.md).
