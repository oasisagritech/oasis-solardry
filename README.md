# SolarDry

**Concept (TRL 2)** · Drying logic and CSV export: software checked on synthetic data only ([checks and limits](SOFTWARE-EVIDENCE.md)). No physical build, real data or field trial yet.

SolarDry is a sensor and fan-control kit for an indirect forced-air solar cabinet or tunnel dryer, for sun-dried tomatoes, dates and herbs such as mint, basil, hibiscus and marjoram. Two humidity-temperature sensors watch the chamber and the exhaust. One sample tray sits on a small load cell so the water lost can be tracked in grams without opening the door. It shows when the weight curve stays flat while the chamber is hot (the batch is dry; a curve that flattens in the evening only means drying has stopped), warns when the chamber is too hot, and suggests when to close the vents at night so the batch does not take dew back up. An optional sensor measures sun strength or collector air temperature.

**Stage: concept. No physical build, no real data, no field trial yet.** All numbers in the tests are made up to check the arithmetic. Part prices are given where a source was found; the fan, solar panel, battery and charge controller, mesh trays, optional sun or air temperature sensor and optional cabinet still need a quote. The OpenSCAD file has been rendered but not sliced or printed.

## Contents
- `src/solardry/core.py` - the calculation
- `src/solardry/export.py` - writes the shared Oasis export format (checked by [oasis-discovery](https://github.com/oasisagritech/oasis-discovery))
- `bom/parts_list.csv` - parts, with prices where a source was found
- `hardware/openscad/load_cell_tray_mount.scad` - editable mount, CAD rendered only
- `hardware/wiring.md` - how the parts connect
- `docs/FIELD_PROTOCOL.md` - how to run a first honest test
- `tests/` - `pytest -q`
- `sim/` - virtual build: simulated drying runs through the dry-point logic, with findings (`sim/README.md`)

## Known limits
- Numbers marked 'owner design value' come from the owner's spec and have not been validated in any field or bench test.
- The overheating limit (55 to 60 degC) and the 10 to 12 percent target moisture are owner design values for tomatoes and herbs; dates and other products need their own values, and export buyers set their own moisture specifications.
- Moisture needs the dry mass of the sample, which you must find once per product by oven-drying a sample or by drying a tray to constant weight; without it the code can only show weight loss.
- A sample tray may not represent the other trays.
- The code reports and advises; it does not switch a fan or damper by itself in this version.
- Nothing has been built or measured yet.

Author: Hicham Haddad (ORCID 0009-0006-3958-1190), Oasis Agritech. Works offline; no cloud service.

## Cite
Haddad H. (2026). SolarDry v0.2.0 [Software]. Oasis Agritech. https://doi.org/10.5281/zenodo.24876761

## Use of AI

Much of this repository (code, designs and documentation) was produced with generative AI tools, including Anthropic's Claude, OpenAI Codex and Google Gemini, under the direction of the author. Check anything here before you rely on it. See [AI-USE.md](.github/AI-USE.md) and [how generative AI was used](https://oasisagritech.org/pricing/#ai).

[`okh.toml`](okh.toml) lists where the parts list, build instructions and design files are, in the machine-readable Open Know-How format, so that open hardware search engines and reviewers (for example under DIN SPEC 3105) can find them.

## License

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (the CAD in [hardware/](hardware/) and the parts list in [bom/](bom/)): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE.txt](LICENSE-HARDWARE.txt).
- Documentation (this README and the other written guides, protocols and data sheets): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

The [`LICENSES/`](LICENSES/) folder and [`REUSE.toml`](REUSE.toml) record which licence covers each file, in the machine-readable [REUSE](https://reuse.software/) format. Security problems: see [SECURITY.md](.github/SECURITY.md). Contributions: see [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/openscad/`](hardware/openscad/). [Turn them in 3D](https://oasisagritech.org/designs/solardry/). CAD only: not yet sliced, printed or fit-checked.
