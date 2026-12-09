# Figure generators

These three standalone scripts reproduce the seven new or revised figures in this update. Install Python packages `reportlab`, `Pillow`, and `pypdf`, and place Poppler `pdftoppm` on PATH. Each script writes PDF and PNG assets beside itself.

- `new_overview/generator.py`: paper overview and injection entry points.
- `defense_combined/generator.py`: three defense mechanism/result composites.
- `summary/generator.py`: overall ASR comparison and ablation summary.

After editing a figure, copy its PDF/PNG into `../overleaf_jingyuanVersion/figs/` and rebuild the paper.
