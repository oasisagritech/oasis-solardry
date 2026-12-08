# SolarDry virtual build

SolarDry has no device code yet, so the virtual build tests the part that exists: the dry-point
logic in `src/solardry/core.py`. Simulated 400–600 g trays of tomato slices (92–95% water) are
loaded at 08:00 and dried over up to six days. They dry only while the sun heats the chamber well
above ambient, and take a little dew back up on humid nights with the vents open. A modelled load
cell reads the tray every 10 minutes. The readings go through the kit's own `is_dry` and
`weight_flat`, and the batch's true moisture is recorded at the moment each one first says the
batch is done.

Nothing here is measured. It shows where the design is weak before parts are bought.

    python -m pytest -q          # includes sim/test_dryer_mc.py
    python sim/dryer_mc.py       # a few seconds

## What it found (2026-12-08)

300 simulated runs per setting; target 11% moisture (wet basis), the kit's own value.

| Setting | `is_dry`: true moisture when it says dry (median) | Called dry above 13% | Never called dry in 6 days |
| --- | --- | --- | --- |
| Ideal scale, exact dry mass | 10.9% | 0% | 7% |
| HX711 noise 0.2 g | 11.2% | 0% | 5% |
| Load-cell zero drift 0.05 g/°C | 9.5% | 0% | 6% |
| Dry mass from one oven test (±1 point of starting moisture) | **15.7%** | **66%** | **39%** |
| Dry mass from three oven tests averaged | 12.9% | 50% | 32% |

| Rule | True moisture when first "flat" (median) | First "flat" above 20% moisture |
| --- | --- | --- |
| `weight_flat` as it is | **71%** | **100%** |
| Flat for 1 hour while the chamber is at 40 °C or more | 11.4% | 27% above 13% |
| **`dry_by_flat_curve` (added to the kit): flat for 90 minutes while the chamber is at 40 °C or more** | **8.3%** | **0% above 13%**; 19% of runs never called dry in 6 days |

1. **`weight_flat` cannot say a batch is dry on its own.** Drying stops every evening, so the
   weight stops falling and the curve looks flat on the first evening of every run, with the slices
   still about 70% water. **Fixed:** `core.py` now has `dry_by_flat_curve`, which counts a flat
   curve as dry only while the chamber stays at 40 °C or more for the whole window. With a 1-hour
   window it still called 27% of batches dry above 13% (a mould risk), so the window is 90 minutes
   (nine 10-minute reads): no batch was called dry above 13%, at a median 8.3% moisture, without
   needing a dry mass. It errs towards over-drying, and 19% of runs (cloudy spells) were never
   called dry in six days, so check those by hand. The 40 °C value (`HOT_CHAMBER_C`) is a starting
   point; set it from a real run.
2. **The starting-moisture route to the dry mass is too sensitive for wet produce.** At 93% water
   the dry matter is 7% of the tray, so one point of error in the starting moisture changes the dry
   mass by about 14%. With a single oven test off by up to a point, two thirds of the runs that were
   called dry were still above 13% (a mould risk), and 39% never reached the target. Averaging three
   oven tests helped only a little. Better: dry the sample tray's own contents in the oven at the
   end of the first runs of each product, and record the dry fraction for that product and cut.
3. **The load cell is good enough** at 0.2 g of noise. Zero drift with chamber heat makes the
   tray read heavy at midday, so `is_dry` errs towards over-drying (9.5%): read the dry point in
   the cool of the morning, or correct the reading for chamber temperature after a bench check.
4. Closing the vents at night made little difference in this model, which assumes only a little
   dew is taken up (0.15 g an hour). A real run should check how much weight the tray gains on a
   humid night.

## Assumptions

| Item | Value | Basis |
| --- | --- | --- |
| Product | 400–600 g sliced tomato, 92–95% water (wet basis); dries towards about 6% | assumed |
| Drying | rate proportional to water above equilibrium and to chamber temperature above 30 °C; 0.25–0.5 per hour at full sun | assumed; tuned so most runs finish in 3–5 days |
| Chamber | 22–30 °C at night, 18–28 °C warmer at midday, cloudy days weaker | assumed |
| Night dew | +0.15 g/h when outside humidity is 70% or more and the vents are open | assumed |
| Load cell | 0.2 g noise (SD); zero drift 0.05 g per °C | assumed for a 1 kg bar cell with an HX711 |
| Oven test | starting moisture known to ±1 point (SD) per test | assumed |
