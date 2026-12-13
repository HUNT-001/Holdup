"""Draw a rotating 3D graph (evidence -> claims -> verdicts) from a Holdup report.

Usage: python scripts/claim_graph.py docs/sample_report.md docs/claim_graph.gif [--png-dir DIR]
Needs: pip install matplotlib pillow
"""

from __future__ import annotations

import math
import re
import sys
from pathlib import Path

COLORS = {"contradicted": "#f87171", "unsupported": "#fbbf24", "supported": "#4ade80"}
NO_EVIDENCE = "no outside evidence"
HEADING = re.compile(r"^### (C\d+) (CONTRADICTED|UNSUPPORTED|SUPPORTED): (.+)$")
EVIDENCE = re.compile(r"^- Evidence \((.+?)\):")


def parse_report(text: str) -> list[dict]:
    """Findings from a Holdup report: id, verdict, claim, evidence source, whether the founder rejected it."""

    findings, section, current = [], "", None
    for line in text.splitlines():
        if line.startswith("## "):
            section, current = line[3:].lower(), None
        elif match := HEADING.match(line):
            current = {"id": match[1], "verdict": match[2].lower(), "claim": match[3].strip(),
                       "source": NO_EVIDENCE, "rejected": section.startswith("rejected")}
            findings.append(current)
        elif current and (match := EVIDENCE.match(line)) and current["verdict"] != "unsupported":
            current["source"] = match[1]
    return findings


def layout(findings: list[dict]) -> dict:
    """3D positions: evidence on the floor, claims in the middle, verdicts on top, ordered to avoid crossings."""

    order = sorted(findings, key=lambda f: (f["source"] == NO_EVIDENCE, f["source"], f["verdict"], f["id"]))
    claims, spacing = {}, 1.15
    for i, f in enumerate(order):
        claims[f["id"]] = ((i - (len(order) - 1) / 2) * spacing, 0.8 * (-1) ** i, 2.0)

    def centre(group, z):
        xs = [claims[f["id"]][0] for f in group]
        return (sum(xs) / len(xs), 0.0, z)

    evidence = {s: centre([f for f in findings if f["source"] == s], 0.0) for s in {f["source"] for f in findings}}
    verdicts = {v: centre([f for f in findings if f["verdict"] == v], 4.0) for v in {f["verdict"] for f in findings}}
    return {"claims": claims, "evidence": evidence, "verdicts": verdicts}


def render_frame(findings, pos, azim, dpi=100, fs=1.0):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(19.2, 10.8), dpi=dpi, facecolor="#0b1220")
    ax = fig.add_axes([0.26, 0.0, 0.78, 1.05], projection="3d", facecolor="#0b1220")
    ax.set_axis_off()
    ax.view_init(elev=24, azim=azim)
    xmax = max(abs(p[0]) for p in pos["claims"].values()) + 1.2
    ax.set_xlim(-xmax, xmax), ax.set_ylim(-2.2, 2.2), ax.set_zlim(0, 4.4)
    ax.set_box_aspect((2 * xmax, 4.4, 4.6), zoom=1.28)
    for z, alpha in ((0.0, 0.3), (2.0, 0.15), (4.0, 0.15)):  # layer grids
        for x in range(math.ceil(-xmax), int(xmax) + 1):
            ax.plot([x, x], [-2.2, 2.2], [z, z], color="#334155", lw=0.6, alpha=alpha + 0.2)
        for y in (-2.2, -1.1, 0, 1.1, 2.2):
            ax.plot([-xmax, xmax], [y, y], [z, z], color="#334155", lw=0.6, alpha=alpha + 0.2)
    for z, name in ((0.0, "EVIDENCE"), (2.0, "CLAIMS"), (4.0, "VERDICTS")):
        ax.text(-xmax, -2.4, z, name, color="#94a3b8", fontsize=13 * fs, ha="right")
    for f in findings:
        c = pos["claims"][f["id"]]
        color = COLORS[f["verdict"]]
        ax.plot(*zip(pos["evidence"][f["source"]], c), color=color, lw=2.2, alpha=0.9,
                ls="--" if f["source"] == NO_EVIDENCE else "-")
        ax.plot(*zip(c, pos["verdicts"][f["verdict"]]), color=color, lw=1.2, alpha=0.5)
    for source, p in pos["evidence"].items():
        hollow = source == NO_EVIDENCE
        ax.scatter(*p, s=700, marker="s", c="none" if hollow else "#38bdf8", edgecolors="#94a3b8" if hollow else "none",
                   linewidths=2, depthshade=False)
        ax.text(p[0], p[1], p[2] - 0.5, source, color="#cbd5e1", fontsize=12 * fs, ha="center")
    for f in findings:
        p = pos["claims"][f["id"]]
        ax.scatter(*p, s=800, c=COLORS[f["verdict"]], edgecolors="white" if f["rejected"] else "none",
                   linewidths=3, depthshade=False)
        ax.text(p[0], p[1], p[2] + 0.4, f["id"], color="white", fontsize=12 * fs, fontweight="bold", ha="center")
    for verdict, p in pos["verdicts"].items():
        ax.scatter(*p, s=1500, marker="D", c=COLORS[verdict], depthshade=False)
        ax.text(p[0], p[1], p[2] + 0.5, verdict.upper(), color=COLORS[verdict], fontsize=12 * fs, fontweight="bold",
                ha="center")
    fig.text(0.03, 0.93, "Claim–evidence graph", color="white", fontsize=22 * fs, fontweight="bold")
    fig.text(0.03, 0.885, "from a real Holdup run (fictional company)", color="#94a3b8", fontsize=11 * fs)
    y = 0.82
    for f in sorted(findings, key=lambda f: f["id"]):
        claim = f["claim"].rstrip(".")
        claim = claim if len(claim) <= 34 else claim[:33].rsplit(" ", 1)[0] + "…"
        fig.text(0.03, y, f["id"], color=COLORS[f["verdict"]], fontsize=13 * fs, fontweight="bold")
        fig.text(0.062, y, claim.replace("$", r"\$") + ("  (rejected)" if f["rejected"] else ""),
                 color="#e2e8f0", fontsize=12 * fs)
        y -= 0.052
    fig.text(0.03, y - 0.02, "Solid line: quote found in that file\nDashed: no outside evidence\n"
             "White ring: founder rejected the finding", color="#94a3b8", fontsize=11 * fs, va="top", linespacing=1.6)
    return fig


def _save_frame(job):
    findings, pos, index, count, path = job
    import matplotlib.pyplot as plt

    fig = render_frame(findings, pos, -35 + 55 * math.sin(2 * math.pi * index / count))
    fig.savefig(path, dpi=100, facecolor=fig.get_facecolor(), pil_kwargs={"quality": 92})
    plt.close(fig)


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    png_dir = Path(argv[argv.index("--png-dir") + 1]) if "--png-dir" in argv else None
    if png_dir:
        args.remove(str(png_dir))
    report, out = Path(args[0]), Path(args[1])
    findings = parse_report(report.read_text(encoding="utf-8"))
    if not findings:
        print("No findings found in the report.")
        return 1
    pos = layout(findings)
    if png_dir:  # full-HD frames for video, rendered on two cores
        from multiprocessing import Pool

        png_dir.mkdir(parents=True, exist_ok=True)
        jobs = [(findings, pos, i, 150, png_dir / f"f{i:04d}.jpg") for i in range(150)]
        with Pool(2) as pool:
            pool.map(_save_frame, jobs)
        return 0
    from io import BytesIO

    import matplotlib.pyplot as plt
    from PIL import Image

    frames = []
    for i in range(40):
        fig = render_frame(findings, pos, -35 + 55 * math.sin(2 * math.pi * i / 40), dpi=50, fs=1.3)
        buffer = BytesIO()
        fig.savefig(buffer, format="png", dpi=50, facecolor=fig.get_facecolor())
        frames.append(Image.open(buffer).convert("RGB").quantize(40, dither=Image.Dither.NONE))
        plt.close(fig)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=120, loop=0, optimize=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
