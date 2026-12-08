"""Drying calculations. Limits are owner design values for tomatoes and herbs, not validated limits."""

MAX_CHAMBER_C = 55.0      # owner design value (spec says 55-60)
TARGET_MC_WB = 0.11       # owner design value (spec says 10-12 percent), wet basis


def moisture_wet_basis(mass_g, dry_mass_g):
    """Moisture content on a wet basis: water mass divided by total mass."""
    if dry_mass_g <= 0 or mass_g < dry_mass_g:
        raise ValueError("mass must be at least the dry mass, and dry mass positive")
    return (mass_g - dry_mass_g) / mass_g


def dry_mass_from_initial(initial_mass_g, initial_mc_wb):
    """Dry mass if the starting moisture is known (for example from an oven test)."""
    if not 0 <= initial_mc_wb < 1 or initial_mass_g <= 0:
        raise ValueError("bad starting values")
    return initial_mass_g * (1 - initial_mc_wb)


def is_dry(mass_g, dry_mass_g, target_mc_wb=TARGET_MC_WB):
    return moisture_wet_basis(mass_g, dry_mass_g) <= target_mc_wb


def weight_flat(masses_g, window=6, tol_g=0.5):
    """True when the last `window` weights vary by no more than tol_g (curve has flattened).
    On its own this also fires every evening; use dry_by_flat_curve to call a batch dry."""
    if len(masses_g) < window:
        return False
    recent = masses_g[-window:]
    return max(recent) - min(recent) <= tol_g


HOT_CHAMBER_C = 40.0      # starting value from the virtual build; set it from a real run


def dry_by_flat_curve(masses_g, chamber_c, window=9, tol_g=0.5, min_chamber_c=HOT_CHAMBER_C):
    """True when the weight curve is flat while the chamber is hot.

    A flat curve alone is not a dry batch: drying stops every evening, so the weight stops
    falling with the slices still wet. The curve only means "dry" if it stays flat while the
    chamber is at least min_chamber_c for the whole window (lists aligned, newest last)."""
    if len(chamber_c) != len(masses_g):
        raise ValueError("need one chamber temperature per weight")
    if len(masses_g) < window:
        return False
    return weight_flat(masses_g, window, tol_g) and min(chamber_c[-window:]) >= min_chamber_c


def too_hot(chamber_c, limit=MAX_CHAMBER_C):
    return chamber_c > limit


def close_vents_hint(sun_is_low, outside_rh, rh_limit=0.70):
    """Prompt to close the intake at night so the batch does not take up dew."""
    return bool(sun_is_low and outside_rh >= rh_limit)
