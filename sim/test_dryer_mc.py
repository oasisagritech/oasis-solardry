"""Checks on the SolarDry simulation."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dryer_mc  # noqa: E402
from solardry import core  # noqa: E402

S = dryer_mc.SETTINGS
RUNS = 60


def run(name):
    return dryer_mc.evaluate(S[name], RUNS, 5)


def test_is_dry_hits_the_target_with_an_exact_dry_mass():
    r = run("ideal scale, exact dry mass")["is_dry"]
    assert r["share_within_1_point_of_target"] > 0.9 and r["never_said_dry"] < 0.2


def test_weight_flat_fires_on_the_first_evening_while_the_batch_is_wet():
    r = run("ideal scale, exact dry mass")["weight_flat"]
    assert r["share_first_flat_above_20pct"] == 1.0
    assert r["median_true_mc_when_first_flat"] > 0.5


def test_one_point_of_starting_moisture_error_wrecks_the_dry_call():
    r = run("dry mass from one oven test (+-1 point of moisture)")["is_dry"]
    assert r["never_said_dry"] > 0.2 and r["share_still_above_13pct"] > 0.4


def test_the_kits_hot_flat_rule_calls_dry_without_a_dry_mass_and_never_too_early():
    r = run("HX711 noise 0.2 g")["weight_flat_while_chamber_hot"]
    assert 0.07 < r["median_true_mc_when_first_flat"] < 0.11
    assert r["share_first_flat_above_13pct"] == 0


def test_uses_the_kits_own_values():
    assert (core.TARGET_MC_WB, core.MAX_CHAMBER_C) == (0.11, 55.0)
