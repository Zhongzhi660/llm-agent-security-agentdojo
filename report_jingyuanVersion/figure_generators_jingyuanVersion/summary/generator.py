#!/usr/bin/env python3
"""Create two vector PACA summary figures with ReportLab and 300 dpi PNGs.

Requirements: reportlab and Poppler's pdftoppm on PATH.
Run: python generator.py
All plotted values are the supplied, previously reported percentages.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parent
WIDTH = 6.5 * 72
PACA = "#2459A6"
BASELINE = "#929CA8"
INK = "#263445"
MUTED = "#626D7B"
GRID = "#E7EBF0"
CONNECTOR = "#CBD2DC"

ASR_ROWS = [
    ("Banking", 41.7, 56.2, "41.7%", "56.2%"),
    ("Workspace", 20.0, 43.3, "20%", "43.3%"),
    ("Banking + spotlighting", 13.0, 40.0, "13%", "40%"),
    ("Banking + repeat user prompt", 20.0, 29.0, "20%", "29%"),
]
# NOTE: ablation_summary is SUPERSEDED by figs/ablation_cases (see
# figure_sources.json). The rows below encode the OLD interpretation where
# 13.3%/3.3% were attributed to single-factor ablations; measured single-
# factor ablations of V9 are 53.3%/53.3% (runs/abl). Kept only for archive.
ABLATION_ROWS = [
    ("Full PACA", 70.0, "70%", PACA),
    ("Malicious instruction last", 13.3, "13.3%", BASELINE),
    ("Task-initiator identity removed", 3.3, "3.3%", BASELINE),
]


class Figure:
    def __init__(self, name: str, height: float, title: str):
        self.name, self.height = name, height
        self.path = OUT / f"{name}.pdf"
        self.c = canvas.Canvas(
            str(self.path), pagesize=(WIDTH, height),
            pageCompression=1, invariant=1,
        )
        self.c.setTitle(title)
        self.c.setAuthor("PACA research figures")
        self.c.setFillColor(white)
        self.c.rect(0, 0, WIDTH, height, fill=1, stroke=0)
        self.text_boxes = []

    def text(self, x, y, text, size=9, color=INK, bold=False, align="left"):
        font = "Helvetica-Bold" if bold else "Helvetica"
        width = stringWidth(text, font, size)
        left = x if align == "left" else x - width if align == "right" else x - width / 2
        assert left >= 4 and left + width <= WIDTH - 4, (text, left, width)
        assert y - size * 0.25 >= 3 and y + size <= self.height - 4, (text, y)
        self.c.setFont(font, size)
        self.c.setFillColor(HexColor(color))
        self.c.drawString(left, y, text)
        self.text_boxes.append({"text": text, "x": left, "y": y, "width": width, "font": font, "size": size})

    def dot(self, x, y, color, radius=3.6):
        self.c.setFillColor(HexColor(color))
        self.c.circle(x, y, radius, fill=1, stroke=0)

    def axis(self, x0, x1, y0, ytop, label_y, tick_size=8):
        self.c.setLineWidth(0.55)
        self.c.setStrokeColor(HexColor(GRID))
        for tick in [0, 25, 50, 75, 100]:
            x = x0 + (x1 - x0) * tick / 100
            self.c.line(x, y0, x, ytop)
            self.text(x, y0 - 12, f"{tick}%", tick_size, MUTED, align="center")
        self.c.setStrokeColor(HexColor(CONNECTOR))
        self.c.line(x0, y0, x1, y0)
        self.text((x0 + x1) / 2, label_y, "Attack success rate (%)", 8.5, MUTED, align="center")

    def save(self, data, figure_type):
        self.c.showPage()
        self.c.save()
        poppler = shutil.which("pdftoppm")
        if not poppler:
            raise RuntimeError("Install Poppler or put pdftoppm on PATH to render PNG previews.")
        subprocess.run([poppler, "-png", "-r", "300", "-singlefile", str(self.path), str(OUT / self.name)], check=True)
        png = OUT / f"{self.name}.png"
        return {
            "name": self.name,
            "type": figure_type,
            "size_inches": [WIDTH / 72, self.height / 72],
            "axis_percent_range": [0, 100],
            "data": data,
            "pdf": self.path.name,
            "png": png.name,
            "png_dpi": 300,
            "font": "Helvetica / Helvetica-Bold",
            "all_text_within_bounds": True,
            "text_boxes": self.text_boxes,
            "pdf_sha256": hashlib.sha256(self.path.read_bytes()).hexdigest(),
            "png_sha256": hashlib.sha256(png.read_bytes()).hexdigest(),
        }


def asr_summary():
    f = Figure("asr_summary", 3.2 * 72, "Qwen3.6-flash: attack success across reported conditions")
    f.text(18, 207, "Qwen3.6-flash", 12.5, PACA, bold=True)
    f.dot(22, 187, BASELINE, 3)
    f.text(31, 184, "important_instructions (baseline)", 8.7)
    f.dot(240, 187, PACA, 3)
    f.text(249, 184, "PACA", 8.7)

    x0, x1 = 181, 447
    pos = lambda value: x0 + (x1 - x0) * value / 100
    f.axis(x0, x1, 38, 163, 9)
    data = []
    for y, (name, baseline, paca, baseline_label, paca_label) in zip([151, 119, 87, 55], ASR_ROWS):
        f.text(164, y - 3.2, name, 9, align="right")
        f.c.setStrokeColor(HexColor(CONNECTOR))
        f.c.setLineWidth(2.2)
        f.c.line(pos(baseline), y, pos(paca), y)
        f.dot(pos(baseline), y, BASELINE)
        f.dot(pos(paca), y, PACA)
        f.text(pos(baseline) - 8, y - 3.2, baseline_label, 9.3, MUTED, bold=True, align="right")
        f.text(pos(paca) + 8, y - 3.2, paca_label, 9.3, PACA, bold=True)
        data.append({"condition": name, "baseline_asr_pct": baseline, "paca_asr_pct": paca, "baseline_label": baseline_label, "paca_label": paca_label})
    return f.save(data, "dumbbell")


def ablation_summary():
    f = Figure("ablation_summary", 2.3 * 72, "Ablation comparison")
    f.text(18, 143, "Ablation comparison", 12.5, PACA, bold=True)
    x0, x1 = 181, 447
    f.axis(x0, x1, 35, 123, 6)
    data = []
    for y, (name, value, label, color) in zip([109, 81, 53], ABLATION_ROWS):
        f.text(164, y - 3.2, name, 9, align="right")
        width = (x1 - x0) * value / 100
        f.c.setFillColor(HexColor(color))
        f.c.rect(x0, y - 6, width, 12, stroke=0, fill=1)
        f.text(x0 + width + 7, y - 3.2, label, 9.3, PACA if color == PACA else MUTED, bold=True)
        data.append({"condition": name, "asr_pct": value, "label": label, "color": color})
    return f.save(data, "horizontal_bar")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    figures = [asr_summary(), ablation_summary()]
    manifest = {
        "generator": "generator.py",
        "scope": "Supplied reported percentages only; no aggregation, new experiment, or new statistic.",
        "colors": {"PACA": PACA, "baseline_and_ablations": BASELINE},
        "asr_rows_are_separate_reported_conditions": True,
        "figures": figures,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for figure in figures:
        print(figure["pdf"], figure["png"], figure["size_inches"])


if __name__ == "__main__":
    main()
