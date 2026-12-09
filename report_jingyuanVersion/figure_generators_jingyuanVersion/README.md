# Figure generators

Five standalone scripts reproduce nine active figures in this release, plus the retained ablation summary and an optional main-result combined preview. Install Python packages `reportlab`, `Pillow`, `pypdf`, and `matplotlib`, and place Poppler `pdftoppm` on PATH. Each script writes its outputs beside itself and does not modify manuscript files.

| Script | Outputs | Figure-package destination |
| --- | --- | --- |
| `new_overview/generator.py` | `paper_overview`, `injection_entry_points` | `01_paper_overview`, `02_injection_entry_points` |
| `main_results_compact/generator.py` | `banking144_asr_compact`, `workspace30_asr_compact` | `06_banking144_asr`, `07_workspace30_asr` |
| `ablation_cases/generator.py` | `ablation_cases` | `08_ablation_cases` |
| `defense_combined/generator.py` | `tool_filter_combined`, `spotlighting_combined`, `repeat_user_prompt_combined` | `12_tool_filter_combined`, `13_spotlighting_combined`, `14_repeat_user_prompt_combined` |
| `summary/generator.py` | `asr_summary`, `ablation_summary` | `15_asr_summary` (active); `10_ablation_summary` (superseded) |

The compact-result generator also writes `main_results_combined` as an optional two-panel preview. The paper uses its two separate compact panels, without added top titles, to preserve separate captions and figure numbering. The original wide main-result assets are retained with `_original` suffixes.

The current `ablation_cases` figure replaces the three earlier ablation assets. Do not substitute the retained summary for the current ablation figure. The package manifest distinguishes active and superseded assets and records the current paper figure order.

The other existing paper figures are supplied as vector PDF and PNG assets. When updating the manuscript, copy approved outputs to `overleaf_jingyuanVersion/figs/` under the corresponding source names, then rebuild the paper and refresh both release ZIPs.
