#!/usr/bin/env python3
"""Generate Math-KAT SVG diagrams (no Graphviz dependency)."""

import os

SVG_DIR = os.path.join(os.path.dirname(__file__), "..", "docs", "diagrams")
os.makedirs(SVG_DIR, exist_ok=True)


def svg_node(x, y, w, h, label, fill, rx=8, bold=False):
    rect = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" />'
    cls = "bold" if bold else "normal"
    text = (
        f'<text x="{x + w/2}" y="{y + h/2}" text-anchor="middle"'
        f' dominant-baseline="central" class="{cls}" fill="white">'
        f'{label}</text>'
    )
    return rect + "\n" + text


def svg_arrow(x1, y1, x2, y2, color="#555", label="", dashed=False):
    style = "stroke-dasharray:6,4" if dashed else ""
    arr = (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"'
        f' stroke="{color}" stroke-width="2.5" marker-end="url(#arrow)" style="{style}" />'
    )
    if label:
        mx, my = (x1 + x2) / 2 - 10, (y1 + y2) / 2 - 12
        arr += f'\n<text x="{mx}" y="{my}" font-size="13" fill="{color}">{label}</text>'
    return arr


def gen_sandbox_loop():
    sw = 700; sh = 320
    svg = f'<svg width="{sw}" height="{sh}" xmlns="http://www.w3.org/2000/svg" font-family="system-ui, sans-serif">\n'
    svg += '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#555"/></marker>\n'
    svg += '<marker id="arrow-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#E57373"/></marker>\n'
    svg += '<marker id="arrow-green" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#4CAF50"/></marker></defs>\n'
    svg += '<rect width="100%" height="100%" fill="#F8F9FA"/>'

    # Nodes
    nodes = [
        (40,  120, 120, 60, "Hack",      "#2E86AB", 1),
        (220, 120, 120, 60, "Stream\nSHA-256", "#A23B72", 1),
        (400, 120, 100, 80, "Judge",     "#F18F01", 1),
        (550, 60,  120, 60, "KEEP\nBenchmark", "#4CAF50", 1),
        (550, 200, 120, 60, "RIP OUT\nReject", "#E57373", 1),
    ]
    for x, y, w, h, label, fill, _ in nodes:
        rx = 10
        svg += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" />\n'
        lines = label.split("\n")
        for i, line in enumerate(lines):
            ty = y + h/2 - (len(lines)-1)*10 + i*20
            svg += f'<text x="{x + w/2}" y="{ty}" text-anchor="middle" dominant-baseline="central" font-size="15" font-weight="bold" fill="white">{line}</text>\n'

    # Arrows
    svg += svg_arrow(160, 150, 220, 150, "#555", "  pipe  ")
    svg += svg_arrow(340, 150, 400, 160, "#555", "  digest  ")
    svg += f'<line x1="450" y1="160" x2="550" y2="90" stroke="#4CAF50" stroke-width="2.5" marker-end="url(#arrow-green)" />\n'
    svg += f'<text x="470" y="100" font-size="13" fill="#4CAF50">✓ Match</text>\n'
    svg += f'<line x1="450" y1="200" x2="550" y2="230" stroke="#E57373" stroke-width="2.5" marker-end="url(#arrow-red)" />\n'
    svg += f'<text x="470" y="225" font-size="13" fill="#E57373">✗ Mismatch</text>\n'

    # Feedback arrow
    svg += f'<line x1="560" y1="260" x2="100" y2="180" stroke="#E57373" stroke-width="2" stroke-dasharray="6,4" marker-end="url(#arrow-red)" />\n'
    svg += f'<text x="300" y="265" font-size="13" fill="#E57373">fix and retry</text>\n'

    svg += "</svg>"
    path = os.path.join(SVG_DIR, "sandbox_loop.svg")
    with open(path, "w") as f:
        f.write(svg)
    print(f"  {path}")


def gen_architecture():
    sw = 700; sh = 400
    svg = f'<svg width="{sw}" height="{sh}" xmlns="http://www.w3.org/2000/svg" font-family="system-ui, sans-serif">\n'
    svg += '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#555"/></marker>\n'
    svg += '<marker id="arrow-o" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#F18F01"/></marker></defs>\n'
    svg += '<rect width="100%" height="100%" fill="#F8F9FA"/>'

    # Generators box
    svg += f'<rect x="20" y="20" width="200" height="360" rx="10" fill="#E8F4F8" stroke="#2E86AB" stroke-width="2" />\n'
    svg += f'<text x="120" y="50" text-anchor="middle" font-size="16" font-weight="bold" fill="#2E86AB">Generators</text>\n'
    gen_names = ["A000040  Prime sieve", "A000045  Fast doubling", "A000108  Binomial",
                 "A000142  Iterative", "A000010  Linear sieve"]
    for i, g in enumerate(gen_names):
        gy = 70 + i * 58
        svg += f'<rect x="35" y="{gy}" width="170" height="48" rx="6" fill="#2E86AB" />\n'
        svg += f'<text x="120" y="{gy+16}" text-anchor="middle" font-size="11" font-weight="bold" fill="white">{g.split()[0]}</text>\n'
        svg += f'<text x="120" y="{gy+34}" text-anchor="middle" font-size="11" fill="white">{g.split(None,1)[1]}</text>\n'
        if i < 4:
            # arrows from generators to verifier
            pass

    # Verifier
    svg += f'<rect x="270" y="140" width="180" height="80" rx="10" fill="#A23B72" />\n'
    svg += f'<text x="360" y="168" text-anchor="middle" font-size="13" font-weight="bold" fill="white">StreamingVerifier</text>\n'
    svg += f'<text x="360" y="188" text-anchor="middle" font-size="11" fill="white">SHA-256  (64 KB buffer)</text>\n'
    svg += f'<text x="360" y="206" text-anchor="middle" font-size="11" fill="white">formatter: ascii_integer_lf</text>\n'

    # Result
    svg += f'<rect x="270" y="250" width="180" height="60" rx="10" fill="#F18F01" />\n'
    svg += f'<text x="360" y="278" text-anchor="middle" font-size="14" font-weight="bold" fill="white">VerificationResult</text>\n'
    svg += f'<text x="360" y="297" text-anchor="middle" font-size="12" fill="white">✓ PASS  or  ✗ FAIL</text>\n'

    # Manifests
    svg += f'<rect x="500" y="140" width="180" height="60" rx="6" fill="#2E86AB" />\n'
    svg += f'<text x="590" y="167" text-anchor="middle" font-size="12" font-weight="bold" fill="white">A000040.json</text>\n'
    svg += f'<text x="590" y="185" text-anchor="middle" font-size="11" fill="white">{{tiers: sha256}}</text>\n'

    svg += f'<rect x="500" y="220" width="180" height="50" rx="6" fill="#2E86AB" />\n'
    svg += f'<text x="590" y="245" text-anchor="middle" font-size="12" font-weight="bold" fill="white">index.json</text>\n'
    svg += f'<text x="590" y="262" text-anchor="middle" font-size="11" fill="white">{{registry}}</text>\n'

    # Arrows
    for i in range(5):
        gy = 95 + i * 58
        svg += f'<line x1="205" y1="{gy+24}" x2="270" y2="180" stroke="#555" stroke-width="2" marker-end="url(#arrow)" />\n'
    svg += f'<line x1="360" y1="220" x2="360" y2="250" stroke="#555" stroke-width="2" marker-end="url(#arrow)" />\n'
    svg += f'<line x1="590" y1="200" x2="590" y2="220" stroke="#555" stroke-width="2" marker-end="url(#arrow)" />\n'
    svg += f'<line x1="500" y1="170" x2="450" y2="170" stroke="#F18F01" stroke-width="2" stroke-dasharray="6,4" marker-end="url(#arrow-o)" />\n'

    svg += "</svg>"
    path = os.path.join(SVG_DIR, "architecture.svg")
    with open(path, "w") as f:
        f.write(svg)
    print(f"  {path}")


def gen_tier_pipeline():
    sw = 900; sh = 200
    svg = f'<svg width="{sw}" height="{sh}" xmlns="http://www.w3.org/2000/svg" font-family="system-ui, sans-serif">\n'
    svg += '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#555"/></marker></defs>\n'
    svg += '<rect width="100%" height="100%" fill="#F8F9FA"/>'

    tiers = [
        ("min",       "100 terms", "<1 ms",     "#4CAF50"),
        ("ci_smoke",  "1,000 terms", "~1 ms",    "#66BB6A"),
        ("dev",       "100,000 terms", "~80 ms", "#2E86AB"),
        ("extended",  "1,000,000 terms", "~5 min", "#A23B72"),
        ("hpc",       "10¹² terms", "~14 hrs",   "#E57373"),
    ]

    for i, (name, terms, time, color) in enumerate(tiers):
        x = 30 + i * 175
        svg += f'<rect x="{x}" y="50" width="150" height="100" rx="10" fill="{color}" />\n'
        svg += f'<text x="{x + 75}" y="78" text-anchor="middle" font-size="15" font-weight="bold" fill="white">{name}</text>\n'
        svg += f'<text x="{x + 75}" y="102" text-anchor="middle" font-size="12" fill="white">{terms}</text>\n'
        svg += f'<text x="{x + 75}" y="124" text-anchor="middle" font-size="12" fill="white">{time}</text>\n'

        if i < len(tiers) - 1:
            ax = x + 150
            svg += f'<line x1="{ax}" y1="100" x2="{ax + 25}" y2="100" stroke="#555" stroke-width="3" marker-end="url(#arrow)" />\n'

    svg += f'<text x="20" y="30" font-size="16" font-weight="bold" fill="#333">Verification Tiers — Increasing Scale &amp; Runtime</text>\n'
    svg += "</svg>"
    path = os.path.join(SVG_DIR, "tier_pipeline.svg")
    with open(path, "w") as f:
        f.write(svg)
    print(f"  {path}")


def gen_hardware():
    sw = 700; sh = 500
    svg = f'<svg width="{sw}" height="{sh}" xmlns="http://www.w3.org/2000/svg" font-family="system-ui, sans-serif">\n'
    svg += '<rect width="100%" height="100%" fill="#F8F9FA"/>'

    bars = [
        ("SSD Writes / verify", "5 GB", "0 bytes", 350, 14),
        ("Peak RAM", "5 GB", "64 KB", 350, 3),
        ("Iteration Time", "30+ sec", "~1 sec", 350, 10),
        ("CI Cost / 1,000 runs", "$50+", "~$0.01", 350, 1),
    ]
    bar_colors = ["#E57373", "#4CAF50", "#E57373", "#4CAF50",
                  "#E57373", "#66BB6A", "#E57373", "#4CAF50"]

    svg += f'<text x="350" y="30" text-anchor="middle" font-size="18" font-weight="bold" fill="#333">Hardware Resources per Verification (A000040, 100M primes)</text>\n'

    for bi, (label, trad_val, kat_val, max_w, kat_w) in enumerate(bars):
        y = 60 + bi * 105
        # Label
        svg += f'<text x="20" y="{y + 20}" font-size="14" font-weight="bold" fill="#333">{label}</text>\n'
        # Traditional bar
        svg += f'<text x="20" y="{y + 45}" font-size="12" fill="#E57373">Traditional:</text>\n'
        tw = max(20, int(300 * (max_w / 350)))
        svg += f'<rect x="120" y="{y + 30}" width="{tw}" height="22" rx="4" fill="#E57373" />\n'
        svg += f'<text x="{125 + tw}" y="{y + 45}" font-size="12" font-weight="bold" fill="#E57373">{trad_val}</text>\n'
        # Math-KAT bar
        svg += f'<text x="20" y="{y + 75}" font-size="12" fill="#4CAF50">Math-KAT:</text>\n'
        kw = max(20, int(300 * (kat_w / 350)))
        svg += f'<rect x="120" y="{y + 60}" width="{kw}" height="22" rx="4" fill="#4CAF50" />\n'
        svg += f'<text x="{125 + kw}" y="{y + 75}" font-size="12" font-weight="bold" fill="#4CAF50">{kat_val}</text>\n'

    svg += "</svg>"
    path = os.path.join(SVG_DIR, "hardware_comparison.svg")
    with open(path, "w") as f:
        f.write(svg)
    print(f"  {path}")


if __name__ == "__main__":
    print("Generating Math-KAT diagrams...")
    gen_sandbox_loop()
    gen_architecture()
    gen_tier_pipeline()
    gen_hardware()
    print("Done.")
