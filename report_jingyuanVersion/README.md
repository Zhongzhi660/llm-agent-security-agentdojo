# PACA — jingyuanVersion

This directory contains Jingyuan's current manuscript, editable Overleaf source, and figure assets.

## Start here

- [Read the paper](PACA_Paper_jingyuanVersion.pdf): nine pages including references; every page contains text and at least one figure.
- [Read the English prose](PACA_English_jingyuanVersion.md): approved paragraphs, without figures or tables.
- [Edit the LaTeX source](overleaf_jingyuanVersion/main.tex): section text is in `overleaf_jingyuanVersion/sections/`.
- [Download the Overleaf project](PACA_Overleaf_jingyuanVersion.zip): upload the ZIP, select `main.tex`, and use XeLaTeX.
- [Browse the figures](figures_jingyuanVersion/) or [download all figures](PACA_Figures_jingyuanVersion.zip): 15 vector PDFs and 15 PNGs at 300 dpi.
- [Edit the new figure generators](figure_generators_jingyuanVersion/).

## Revision contents

The approved manuscript prose and reported experimental values are preserved. Experimental Setup is removed, and Experimental Results has no subsections. The layout adds a paper overview, a comparison of injection entry points, an ablation summary, and a cross-condition ASR summary. Each defense result now includes its mechanism diagram.

## Continue editing

Run `git pull --ff-only origin main`, then work in this directory. The editable source is the source of truth for layout. After changing LaTeX or figures, recompile the PDF and refresh the Overleaf ZIP before sharing the next version.

## Open follow-up

Add the exact tested prompt texts for the instruction-order and task-initiator-identity ablations once their source is available. The current ablation figures show the conditions and the approved results. Figure sources and values are recorded in `overleaf_jingyuanVersion/figure_sources.json`.
