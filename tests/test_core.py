import pytest
from solardry.core import (moisture_wet_basis, dry_mass_from_initial, is_dry,
                           weight_flat, too_hot, close_vents_hint)


def test_moisture():
    assert moisture_wet_basis(100, 50) == 0.5


def test_dry_mass_and_is_dry():
    dm = dry_mass_from_initial(1000, 0.9)  # 100 g dry
    assert dm == pytest.approx(100)
    assert is_dry(115, dm) is False and is_dry(110, dm) is True


def test_flat_curve():
    assert weight_flat([100, 90, 80, 70, 60, 60, 60.2, 60.1, 60.2, 60.0]) is True
    assert weight_flat([100, 95, 90, 85, 80, 75]) is False
    assert weight_flat([1, 1]) is False


def test_hot_and_vents():
    assert too_hot(58) and not too_hot(50)
    assert close_vents_hint(True, 0.8) and not close_vents_hint(False, 0.9)


def test_bad_mass():
    with pytest.raises(ValueError):
        moisture_wet_basis(40, 50)


def test_flat_curve_counts_as_dry_only_while_the_chamber_is_hot():
    from solardry.core import dry_by_flat_curve
    flat = [60.0, 60.1, 60.0, 60.2, 60.1, 60.0, 60.1, 60.0, 60.1]
    assert dry_by_flat_curve(flat, [45.0] * 9) is True
    assert dry_by_flat_curve(flat, [45.0] * 8 + [30.0]) is False      # evening: drying has stopped
    assert dry_by_flat_curve(flat[:5], [45.0] * 5) is False           # not enough readings
    with pytest.raises(ValueError):
        dry_by_flat_curve(flat, [45.0])
