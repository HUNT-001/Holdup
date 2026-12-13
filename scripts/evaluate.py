"""Run Holdup on the sample company with a real free-tier model and score it.

Usage: GROQ_API_KEY=... python scripts/evaluate.py [provider] [model]
The sample has six planted contradictions; the script reports how many were caught.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from holdup.core import check_claims, extract_claims
from holdup.documents import read_document
from holdup.llm import LLM

FILES = ("pitch_deck.md", "interview_owner.md", "pilot_metrics.csv")
# (deck text that identifies the claim, expected verdict)
PLANTED = [("30%", "contradicted"), ("$199", "contradicted"), ("10 minutes", "contradicted"),
           ("40 bakeries", "contradicted"), ("50%", "contradicted"), ("no other tool", "contradicted")]


def main() -> int:
    provider = sys.argv[1] if len(sys.argv) > 1 else None
    llm = LLM(provider, model=sys.argv[2] if len(sys.argv) > 2 else None)
    sources = {name: read_document(name, (ROOT / "sample" / name).read_bytes()) for name in FILES}
    started = time.monotonic()
    claims = extract_claims(llm, sources[FILES[0]])
    findings = check_claims(llm, claims, sources)
    caught = 0
    for word, expected in PLANTED:
        quotes = {c["id"]: f'{c["claim"]} {c["quote"]}'.lower() for c in claims}
        match = next((f for f in findings if word.lower() in quotes[f["id"]]), None)
        got = match["verdict"] if match else "not extracted"
        caught += got == expected
        print(f"{'OK  ' if got == expected else 'MISS'} {word!r}: {got}")
    for f in findings:
        print(f"  {f['id']} {f['verdict']:<12} {f['claim']}  [{f['source'] or '-'}] {f['note']}")
    u = llm.usage
    print(f"\nCaught {caught}/{len(PLANTED)}; {len(claims)} claims; {u.calls} calls; "
          f"tokens {u.prompt_tokens}+{u.completion_tokens}; {time.monotonic() - started:.1f} s")
    return 0 if caught == len(PLANTED) else 1


if __name__ == "__main__":
    sys.exit(main())
