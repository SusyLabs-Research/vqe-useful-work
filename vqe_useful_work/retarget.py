"""Inverted difficulty retarget (versions 1 to 3) and the version-4 seal-hash target.

Modelled from the rules stated in PAPER.md Sections 2.4, 4.4 and 6 only. It reproduces the
direction, clamp and guard behaviour the paper describes. It is not bit-exact with the chain:
the historical one-time resets (heights 167, 724, 2750, 215469 and the fork heights) and the
version-3 floor and ceiling are not given in the paper and are not modelled.
"""

DIFFICULTY_SCALE = 1_000_000  # stored difficulty is scaled by 1e6 (Section 2.4)
DIFFICULTY_WINDOW = 144
TARGET_BLOCK_TIME_MS = 3_300
MIN_ADJUSTMENT_FACTOR = 90
MAX_ADJUSTMENT_FACTOR = 110
DIFFICULTY_MEANINGFUL_MAX = 10 * DIFFICULTY_SCALE  # 10.0
LEGACY_FLOOR = 2_000_000  # primitives value the adjust path imports (2.0)
LEGACY_CEILING = 1_000 * DIFFICULTY_SCALE  # 1000.0

# Version 4: initial 256-bit target with top byte 0x07 (Section 2.4).
INITIAL_TARGET_V4 = int("07" + "ff" * 31, 16)


def admits_v2_v3(energy, difficulty_scaled):
    """Energy-below-difficulty test: a larger difficulty is a more generous upper bound."""
    return energy < difficulty_scaled / DIFFICULTY_SCALE


def adjust_difficulty(old, actual_time_ms, floor=LEGACY_FLOOR, ceiling=LEGACY_CEILING):
    expected = DIFFICULTY_WINDOW * TARGET_BLOCK_TIME_MS
    ratio_100 = actual_time_ms * 100 // expected
    clamped = max(MIN_ADJUSTMENT_FACTOR, min(MAX_ADJUSTMENT_FACTOR, ratio_100))
    if ratio_100 > 100 and old > DIFFICULTY_MEANINGFUL_MAX:
        clamped = 100  # meaningful-max guard
    new = old * clamped // 100
    return max(floor, min(ceiling, new))


def seal_passes(seal_hash_int, target=INITIAL_TARGET_V4):
    """Big-endian comparison seal_hash <= target."""
    return seal_hash_int <= target


def pass_probability(target=INITIAL_TARGET_V4):
    """Exact probability that a uniform 256-bit hash is <= target."""
    from fractions import Fraction
    return Fraction(target + 1, 2 ** 256)
