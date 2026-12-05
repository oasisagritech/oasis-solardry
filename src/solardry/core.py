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
    """True when the last `window` weights vary by no more than tol_g (curve has flattened)."""
    if len(masses_g) < window:
        return False
    recent = masses_g[-window:]
    return max(recent) - min(recent) <= tol_g


def too_hot(chamber_c, limit=MAX_CHAMBER_C):
    return chamber_c > limit


def close_vents_hint(sun_is_low, outside_rh, rh_limit=0.70):
    """Prompt to close the intake at night so the batch does not take up dew."""
    return bool(sun_is_low and outside_rh >= rh_limit)
