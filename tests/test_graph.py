from pathlib import Path

from scripts.claim_graph import NO_EVIDENCE, layout, parse_report

REPORT = (Path(__file__).resolve().parents[1] / "docs" / "sample_report.md").read_text(encoding="utf-8")


def test_parse_real_report():
    findings = {f["id"]: f for f in parse_report(REPORT)}
    assert len(findings) == 8
    assert findings["C3"]["source"] == "interview_owner.md" and findings["C3"]["verdict"] == "contradicted"
    assert findings["C2"]["source"] == NO_EVIDENCE  # unsupported claims have no outside evidence
    assert {i for i, f in findings.items() if f["rejected"]} == {"C1", "C8"}


def test_layout_places_every_node():
    findings = parse_report(REPORT)
    pos = layout(findings)
    assert set(pos["claims"]) == {f["id"] for f in findings}
    assert {p[2] for p in pos["claims"].values()} == {2.0}
    assert set(pos["verdicts"]) == {"contradicted", "unsupported"}


def test_empty_report_has_no_findings():
    assert parse_report("# Holdup report\n") == []
