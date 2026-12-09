# Figure assets — jingyuanVersion

The current paper uses **13 active figures**. Each has a vector PDF and a 300 dpi PNG. The directory also retains five superseded PDF/PNG pairs.

## Current paper order

The first column is the current paper figure number. Filename prefixes are stable asset identifiers, so prefixes 11–15 remain unchanged.

| Paper figure | Asset stem |
| --- | --- |
| 1 | `01_paper_overview` |
| 2 | `02_injection_entry_points` |
| 3 | `03_agent_attack_workflow` |
| 4 | `04_payload_construction` |
| 5 | `05_formal_paca_prompt` |
| 6 | `06_banking144_asr` |
| 7 | `07_workspace30_asr` |
| 8 | `08_ablation_cases` |
| 9 | `11_defense_mechanisms` |
| 10 | `12_tool_filter_combined` |
| 11 | `13_spotlighting_combined` |
| 12 | `14_repeat_user_prompt_combined` |
| 13 | `15_asr_summary` |

Figures 6 and 7 use compact panels for placement side by side while keeping their separate captions. The three defense result figures use a vertical mechanism column and a grouped bar chart. All labels and reported values are preserved.

## Retained superseded assets

These assets are retained for editing history and are not used by the current manuscript.

- `06_banking144_asr_original` → `06_banking144_asr`.
- `07_workspace30_asr_original` → `07_workspace30_asr`.
- `08_order_ablation_combined` → `08_ablation_cases`.
- `09_identity_ablation_combined` → `08_ablation_cases`.
- `10_ablation_summary` → `08_ablation_cases`.

`08_ablation_cases` replaces the earlier order, identity, and summary ablation assets. Use the active asset listed above for the current paper.

## Reuse

`manifest_jingyuanVersion.json` records current order, source paths, dimensions, status, and SHA-256 checksums. `Figure_Preview_jingyuanVersion.png` shows only the 13 active figures.

Reusable scripts are in `figure_generators_jingyuanVersion/` within the download ZIP, or the sibling directory of the same name in the repository. See that directory’s README for dependencies and output mappings. The figure ZIP contains the assets, this README, manifest, preview, and generators.
