"""CLI: demo | route <file.json> | grafico [path] | serve | --version [--lang en|pt|es]"""
import json, sys
from . import __version__
from .core import route, demo_result
TITLES = {"en": "ARA 1854 — Delivery Route Planner", "pt": "ARA 1854 — Delivery Route Planner", "es": "ARA 1854 — Delivery Route Planner"}
def chart_svg(result):
    rows = result["rows"]; mx = max([abs(r["value"]) for r in rows] + [1])
    bars = []
    for i, r in enumerate(rows):
        y = 70 + i * 52; bw = int(560 * abs(r["value"]) / mx)
        bars.append(f'<text x="24" y="{y+20}" fill="#dbeafe" font-family="sans-serif" font-size="15">{r["label"]}</text>'
                    f'<rect x="250" y="{y}" width="{bw}" height="30" rx="9" fill="#38bdf8"/>'
                    f'<text x="{262+bw}" y="{y+21}" fill="#e8f1f8" font-family="sans-serif" font-size="15">{r["value"]}</text>')
    h = 100 + len(rows) * 52
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="920" height="{h}" viewBox="0 0 920 {h}">'
            f'<rect width="920" height="{h}" fill="#0a1420"/>'
            f'<text x="24" y="40" fill="#ffffff" font-family="sans-serif" font-size="21" font-weight="bold">ARA 1854 — Arrival minute</text>'
            + "".join(bars) + "</svg>\n")
def show(result, lang="en"):
    print(TITLES.get(lang, TITLES["en"]) + " (demo, 2026-12-18)" if lang == "en" else TITLES[lang])
    for r in result["rows"]:
        print("- %-24s %10s  %s" % (r["label"], r["value"], r["detail"]))
    print(" · ".join("%s=%s" % kv for kv in result["summary"].items()))
    for note in result["notes"]: print("* " + note)
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv); lang = "en"
    if "--lang" in argv:
        i = argv.index("--lang"); lang = argv[i+1] if i + 1 < len(argv) else "en"; del argv[i:i+2]
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip()); return 0
    cmd = argv[0]
    if cmd == "--version": print(f"ara1854 {__version__}"); return 0
    if cmd == "demo": show(demo_result(), lang); return 0
    if cmd == "route":
        if len(argv) < 2: print("usage: ara1854 route <file.json>", file=sys.stderr); return 2
        with open(argv[1], encoding="utf-8") as f: show(route(json.load(f)), lang)
        return 0
    if cmd == "grafico":
        svg = chart_svg(demo_result())
        if len(argv) > 1:
            with open(argv[1], "w", encoding="utf-8") as f: f.write(svg)
        else: sys.stdout.write(svg)
        return 0
    if cmd == "serve":
        from .server import serve; serve(); return 0
    print("unknown command: " + cmd, file=sys.stderr); return 2
