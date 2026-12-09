# PACA — jingyuanVersion

This directory contains Jingyuan's current manuscript, editable Overleaf source, and figure assets.

## Start here

- [Final submission files — December 9, 2026](final_submission_20261209/): report PDF, submission code ZIP, and both Markdown versions.
- [Read the paper](PACA_Paper_jingyuanVersion.pdf): 10 pages total: manuscript content through page 9 and references continuing on page 10.
- [Read the English manuscript](PACA_English_jingyuanVersion.md): section headings and the 29 approved paragraphs, including author contributions.
- [Read paragraphs only](PACA_English_Paragraphs_jingyuanVersion.md): the same 29 paragraphs, without section headings.
- [Edit the LaTeX source](overleaf_jingyuanVersion/main.tex): section text is in `overleaf_jingyuanVersion/sections/`.
- [Download the Overleaf project](PACA_Overleaf_jingyuanVersion.zip): upload the ZIP, select `main.tex`, and use XeLaTeX.
- [Browse the figures](figures_jingyuanVersion/) or [download the figure package](PACA_Figures_jingyuanVersion.zip): 13 active vector PDF/PNG pairs, five retained superseded pairs, preview, metadata, and reusable generators.
- [Edit the figure generators](figure_generators_jingyuanVersion/).

## Revision contents

The approved manuscript prose and reported experimental values are preserved. The paper includes Experimental Setup, two tables, 29 paragraphs including author contributions, and three existing prompt quotations. Experimental Results has no subsection headings. The two Markdown versions provide the same body paragraphs with and without section headings.

The current paper uses 13 figures. Banking and Workspace main-result panels are compact enough to place side by side with separate captions. One current ablation-cases figure replaces three earlier ablation assets. The three defense result figures place their mechanism diagrams beside the result bars. Original wide main-result figures and superseded ablation assets remain in the figure package, with their status recorded in the manifest.

## Continue editing

The editable LaTeX source is the source of truth for layout. After changing LaTeX or approved figures, recompile the PDF and refresh the Overleaf and figure ZIPs before sharing the next version. The figure-package README and manifest distinguish current manuscript assets from retained earlier assets.

Figure sources and values are recorded in `overleaf_jingyuanVersion/figure_sources.json`; reusable package order, dimensions, checksums, and asset status are recorded in `figures_jingyuanVersion/manifest_jingyuanVersion.json`.
