"""Virtual build of SolarDry: simulated multi-day solar drying runs of tomato slices on the load-cell
tray, read by a modelled load cell and run through the kit's own dry-point logic
(src/solardry/core.py).

    python sim/dryer_mc.py               # 300 simulated runs per setting, a few seconds
    python sim/dryer_mc.py --runs 1000

For each run it records the batch's true moisture when the kit first says "dry" (is_dry with an
estimated dry mass) and when the weight curve first looks flat (weight_flat). Drying behaviour and
sensor errors are assumptions (see sim/README.md); nothing here is measured.
"""
import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from solardry import core  # noqa: E402

STEP_H = 10 / 60                       # field protocol: every 10 minutes
DAYS = 6
N = int(DAYS * 24 / STEP_H)
LOAD_HOUR = 8
FLAT_WINDOW = 9                                   # the kit default for dry_by_flat_curve (90 minutes at 10-minute reads)


@dataclass(frozen=True)
class Setup:
    noise_g: float = 0.0               # HX711 reading noise (SD) after averaging, with the fan running
    drift_g_per_c: float = 0.0         # load-cell zero drift with chamber temperature
    initial_mc_sd: float = 0.0         # error of the starting moisture from the oven test (wet basis)
    oven_subsamples: int = 1           # oven tests averaged to get the starting moisture
    vents_closed_at_night: bool = False


SETTINGS = {
    "ideal scale, exact dry mass": Setup(),
    "HX711 noise 0.2 g": Setup(noise_g=0.2),
    "zero drift 0.05 g/degC": Setup(noise_g=0.2, drift_g_per_c=0.05),
    "dry mass from one oven test (+-1 point of moisture)": Setup(noise_g=0.2, initial_mc_sd=0.01),
    "dry mass from three oven tests averaged": Setup(noise_g=0.2, initial_mc_sd=0.01, oven_subsamples=3),
    "vents closed at night, ideal scale": Setup(vents_closed_at_night=True),
}


def run(rng, s: Setup):
    """One drying run. Returns time (h), true mass, measured mass, chamber temp, true dry mass,
    starting mass and starting moisture."""
    t = np.arange(N) * STEP_H
    hour = (t + LOAD_HOUR) % 24                      # trays loaded in the morning
    sun = np.clip(np.sin((hour - 6) / 12 * np.pi), 0, None)
    cloud = rng.uniform(0.6, 1.0, DAYS + 1)[((t + LOAD_HOUR) // 24).astype(int)]
    chamber = rng.uniform(22, 30) + sun * cloud * rng.uniform(18, 28)
    outside_rh = np.clip(0.75 - 0.4 * sun + rng.normal(0, 0.05, N), 0.1, 1.0)
    m0 = rng.uniform(400, 600)                       # sliced tomato on the sample tray, g
    mc0 = rng.uniform(0.92, 0.95)                    # wet basis
    dm = m0 * (1 - mc0)
    k0 = rng.uniform(0.25, 0.50)                     # per hour at full drying power; slice thickness etc.
    we = 0.06 / 0.94 * dm                            # equilibrium water at about 6% wet basis
    water = np.empty(N)
    w = m0 - dm
    for i in range(N):
        drive = max(0.0, (chamber[i] - 30) / 20)     # drying only when the chamber is well above ambient
        w -= k0 * drive * (w - we) * STEP_H
        if sun[i] == 0 and outside_rh[i] >= 0.7 and not s.vents_closed_at_night:
            w += 0.15 * STEP_H                       # dew taken back up at night with the vents open
        water[i] = w
    mass = dm + water
    measured = mass + s.drift_g_per_c * (chamber - 25) + rng.normal(0, s.noise_g, N)
    return t, mass, measured, chamber, dm, m0, mc0


def first(cond):
    idx = np.flatnonzero(cond)
    return int(idx[0]) if len(idx) else None


def evaluate(s: Setup, runs: int, seed: int) -> dict:
    run_rng, rng = np.random.default_rng(seed), np.random.default_rng(seed + 1)
    dry_mc, flat_mc, flat_night, never_dry, never_flat = [], [], 0, 0, 0
    hot_flat_mc, never_hot_flat = [], 0
    for _ in range(runs):
        t, mass, meas, chamber, dm, m0, mc0 = run(run_rng, s)
        mc_est = mc0 + rng.normal(0, s.initial_mc_sd / np.sqrt(s.oven_subsamples)) if s.initial_mc_sd else mc0
        dm_est = core.dry_mass_from_initial(m0, mc_est)
        true_mc = (mass - dm) / mass
        i_dry = first([core.is_dry(m, dm_est) if m >= dm_est else True for m in meas])
        if i_dry is None:
            never_dry += 1
        else:
            dry_mc.append(true_mc[i_dry])
        start = int(2 / STEP_H)                      # ignore the first two hours
        i_flat = next((i for i in range(start, N) if core.weight_flat(list(meas[:i + 1]))), None)
        if i_flat is None:
            never_flat += 1
        else:
            flat_mc.append(true_mc[i_flat])
            flat_night += not (6 <= (t[i_flat] + LOAD_HOUR) % 24 < 18)
        # The kit's dry_by_flat_curve: flat only counts while the chamber is drying hard.
        i_hot = next((i for i in range(start, N)
                      if core.dry_by_flat_curve(list(meas[:i + 1]), list(chamber[:i + 1]), window=FLAT_WINDOW)), None)
        if i_hot is None:
            never_hot_flat += 1
        else:
            hot_flat_mc.append(true_mc[i_hot])
    dry_mc, flat_mc, hot_flat_mc = np.array(dry_mc), np.array(flat_mc), np.array(hot_flat_mc)
    target = core.TARGET_MC_WB
    return {
        "is_dry": {
            "never_said_dry": never_dry / runs,
            "median_true_mc_when_said_dry": float(np.median(dry_mc)) if len(dry_mc) else None,
            "share_still_above_13pct": float(np.mean(dry_mc > 0.13)) if len(dry_mc) else None,
            "share_within_1_point_of_target": float(np.mean(np.abs(dry_mc - target) <= 0.01)) if len(dry_mc) else None,
        },
        "weight_flat": {
            "never_flat": never_flat / runs,
            "median_true_mc_when_first_flat": float(np.median(flat_mc)) if len(flat_mc) else None,
            "share_first_flat_above_20pct": float(np.mean(flat_mc > 0.20)) if len(flat_mc) else None,
            "share_first_flat_at_night": flat_night / max(1, len(flat_mc)),
        },
        "weight_flat_while_chamber_hot": {
            "never_flat": never_hot_flat / runs,
            "median_true_mc_when_first_flat": float(np.median(hot_flat_mc)) if len(hot_flat_mc) else None,
            "share_first_flat_above_13pct": float(np.mean(hot_flat_mc > 0.13)) if len(hot_flat_mc) else None,
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", type=int, default=300)
    parser.add_argument("--seed", type=int, default=20261208)
    parser.add_argument("--output", type=Path, default=HERE / "results" / "dryer_mc.json")
    args = parser.parse_args(argv)
    report = {"note": "Predicted from assumed drying behaviour and sensor errors; not measured.",
              "runs": args.runs, "seed": args.seed, "target_mc_wb": core.TARGET_MC_WB, "settings": {}}
    for name, s in SETTINGS.items():
        r = evaluate(s, args.runs, args.seed)
        report["settings"][name] = {"setup": asdict(s), **r}
        d, f = r["is_dry"], r["weight_flat"]
        print(f"\n{name}")
        print(f"  is_dry:      never {d['never_said_dry']:4.0%}   median true MC {d['median_true_mc_when_said_dry'] or 0:5.1%}"
              f"   still >13% {d['share_still_above_13pct'] or 0:4.0%}   within 1 pt {d['share_within_1_point_of_target'] or 0:4.0%}")
        print(f"  weight_flat: never {f['never_flat']:4.0%}   median true MC {f['median_true_mc_when_first_flat'] or 0:5.1%}"
              f"   first flat >20% {f['share_first_flat_above_20pct'] or 0:4.0%}   at night {f['share_first_flat_at_night']:4.0%}")
        h = r["weight_flat_while_chamber_hot"]
        print(f"  flat, hot:   never {h['never_flat']:4.0%}   median true MC {h['median_true_mc_when_first_flat'] or 0:5.1%}"
              f"   first flat >13% {h['share_first_flat_above_13pct'] or 0:4.0%}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nwrote {args.output}")
    return report


if __name__ == "__main__":
    main()
