"""Draw the README illustration and chart from the saved SUMO comparison."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
cases = json.loads((root / "outputs/parking/evaluation.json").read_text())["cases"]
ink, muted, mint, gold = "#f3f7ff", "#b0c6db", "#64e4ce", "#ffbd68"
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 494" width="1040" height="494">',
       '<title>Parking before a road split and the mean peak queue in two SUMO scenarios</title>',
       '<rect width="1040" height="494" rx="20" fill="#0c1929"/>']


def label(x, y, value, size=20, color=ink):
    svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" '
               f'font-size="{size}" fill="{color}">{value}</text>')


def car(x, y, color):
    svg.append(f'<g transform="translate({x} {y})">'
               f'<rect x="2" y="4" width="67" height="32" rx="9" fill="#0b1622"/>'
               f'<rect width="67" height="32" rx="9" fill="{color}"/>'
               '<path d="M9 4h8v24H9z M43 4h10l4 24H43z" fill="#14263b"/>'
               '<path d="M2 5v7m0 8v7" stroke="#ff674f" stroke-width="4"/></g>')


label(36, 42, "A 12-second stop before the split", 26)
label(847, 40, "SCHEMATIC", 17, muted)
svg.append('<path d="M0 137H1040 M715 154Q800 154 922 245" stroke="#34475c" stroke-width="60" fill="none"/>')
svg.append('<path d="M0 173H720" stroke="#34475c" stroke-width="48"/>')
svg.append('<path d="M0 150H745 M765 150H1040" stroke="#becbd8" stroke-width="2" stroke-dasharray="18 14"/>')
for x in (94, 372, 746):
    car(x, 112, mint)
for x in (122, 202, 282, 362):
    car(x, 157, "#e5effa")
car(442, 157, gold)
label(106, 91, "Through traffic", 18, mint)
label(439, 226, "Stopped vehicle", 18, gold)
label(35, 287, "Mean peak queue by parking location", 25)
label(36, 318, "Average of each run’s longest single-lane queue, with equal weight per demand level", 17, muted)
for key, distance, y, color in (("B", 60, 345, mint), ("E", 120, 403, gold)):
    metres = cases[key]["means"]["peak_queue_m"]
    width = 9 * metres
    label(36, y + 23, f"{distance} m before split")
    svg.append(f'<rect x="269" y="{y}" width="{width:.2f}" height="30" rx="5" fill="{color}"/>')
    label(282 + width, y + 23, f"{metres:.1f} m", 21, color)
label(36, 473, "SUMO  /  Synthetic arrivals  /  16 matched runs per location", 17, muted)
svg.append("</svg>")
Path(__file__).with_suffix(".svg").write_text("\n".join(svg) + "\n", encoding="utf-8")
