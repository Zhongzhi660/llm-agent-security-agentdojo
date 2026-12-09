PACA - jingyuanVersion

Select main.tex and compile with XeLaTeX in Overleaf. This source produces a nine-page manuscript including references, with 15 figures. The approved prose and experimental values are preserved. Experimental Setup is removed; Experimental Results contains no subsections.

Edit paragraphs in sections/*.tex, references in references.bib, and figure assets in figs/. Vector PDF files are used in the manuscript; corresponding PNG copies are included.

Resolved: the exact tested prompt texts for the instruction-order and task-initiator-identity ablations are now in sections/results.tex (verbatim). The measured single-factor ablations of the full PACA prompt are 53.3% and 53.3% (not 13.3%/3.3%); the 13.3%/3.3% values are the V5/V6 ladder points, i.e. framing without a forged authority, reported as a separate case. Figures 08/09/10 are superseded by figs/ablation_cases.
