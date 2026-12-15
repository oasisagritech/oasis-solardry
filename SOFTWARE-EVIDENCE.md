# SolarDry · software checks

15 December 2026 · Stage: Concept (TRL 2). These are software checks on synthetic data, not a hardware or field result.

**Tested function** — Drying logic and CSV export. All inputs are synthetic.

## Result

12 automated tests passed. A flat weight at 35 °C stayed unflagged. The model flagged the final nine-reading hot plateau. The existing model also ran 50 repeats per setting with seed 20261215.

## Repeat the run

Run from this project directory using Python 3.13 and pytest. Use NumPy for sensor models and signal simulations, Pillow for AquaGreen, Node.js for browser parity and Drumline, and a C++17 compiler for firmware replay. The combined package includes the tested versions.

```
python -m pytest -q
python sim/replay_export.py synthetic-export.csv
python sim/dryer_mc.py --runs 50 --seed 20261215 --output model.json
```

## Evidence still needed

Compare against independent moisture measurements before interpreting a plateau.

Base revision before this release: [8655ecd4c4](https://github.com/oasisagritech/oasis-solardry/commit/8655ecd4c47cce756fb5d01fbd3c97292cd716a1). See [test log](software-evidence/run.txt).
