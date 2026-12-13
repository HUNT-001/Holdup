# Holdup: submission statements

## AI Disclosure Statement

| Model / tool | Provider | Role in Holdup | Plan | Calls and tokens per run |
|---|---|---|---|---|
| `openai/gpt-oss-120b` (default) | Groq API | Extracts claims; checks them against the evidence | Free tier | 2 calls, plus 1 per challenge. Measured on the sample company: 1,111 tokens in, 1,248 out, 3.3 s of model time. Larger inputs are capped at 16,000 characters, about 4,400 tokens in per call. |
| `gemini-3.8-flash` (optional) | Google Gemini API | Same role, alternative provider | Free tier | Same as above |
| Any open-weight model (optional) | Ollama, local | Same role, runs offline | Open weights | Same calls; no tokens billed |
| Streamlit | Streamlit Community Cloud | Hosting and UI | Free | Not applicable |

No paid credits, paid plans or premium subscriptions are used at runtime. The app logs model calls and tokens in every report.

**AI-assisted building:** I used Claude (Anthropic) to help write the code, tests and documentation. It is not part of the agent at runtime.

## Time-Saved Report

**Task:** before sending a deck to investors, check every claim against your own interviews and data.

- **Before:** re-read the deck, list the claims, search each interview and spreadsheet for supporting or contradicting lines, then write up the fixes. Estimate for a 12-slide deck with 3 to 5 evidence files: 90 to 120 minutes.
- **After:** upload, review the extracted claims, then accept or challenge each finding. Estimate: 10 to 15 minutes, of which about 1 minute is model time.
- **Saving:** about 80 to 105 minutes per deck, or roughly 85%.

The manual figures are estimates. One measured run on the sample company took 1.9 minutes from upload to export (3.3 s of it model time), but the founder reviewed only quickly; a careful review of a real deck will take longer. Each report records both times, so the figure can be measured on any run.

## Human Judgment

| The agent does | The founder decides | Why |
|---|---|---|
| Extracts checkable claims from the deck | Which claims to check, and their wording | The founder knows which claims matter to their raise |
| Gives a verdict with a verbatim quote and its source | Whether each finding is right | The model can misread a quote or lack context |
| Re-checks a finding when challenged | Whether to accept, reject or challenge | Founders hold knowledge not in the documents |
| Drafts fixes and interview questions | What goes in the final report | Only accepted findings are exported |

Holdup never edits the deck or contacts anyone. Nothing leaves the app until the founder downloads the report.

## Responsible AI

- **Data used:** only the files the founder uploads, plus a fictional sample company. Nothing is stored after the session ends.
- **Privacy:** uploaded text is sent to the chosen model provider and is subject to its free-tier terms, which may allow it to be used for training. The app warns about this. Use Ollama to keep data on your own machine.
- **Grounding:** code checks every quoted piece of evidence against the source files. Invented quotes, a claim quoting itself, or a claim backed only by the deck are downgraded to "unsupported", with a visible note.
- **Prompt injection:** uploaded text is wrapped as data and cannot close its wrapper tag.
- **Known limitations:** a real quote can still be misread or taken out of context. Scanned documents are not read. Input is capped at 16,000 characters. An interviewer restating a claim can look like independent evidence.
- **Bias and failure cases:** results reflect only the evidence supplied. A founder who uploads just friendly interviews will see more "supported" verdicts, and quantitative claims are checked more reliably than qualitative ones. Verdicts can vary between runs and models.
