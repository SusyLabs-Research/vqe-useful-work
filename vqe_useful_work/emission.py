"""Golden-ratio emission schedule, from the constants published in PAPER.md Section 5.

reward(height) = INITIAL_REWARD / phi^era, era = height // HALVING_INTERVAL, computed as a
fixed-point loop over phi capped at MAX_ERA, with a tail floor of 0.1 QBC. Integer arithmetic in
base units (QBC_UNIT = 1e8). Python integers do not overflow, so no overflow-splitting is needed.
"""

QBC_UNIT = 100_000_000
INITIAL_REWARD = 1_527_000_000  # 15.27 QBC
HALVING_INTERVAL = 15_474_020  # blocks
PHI_SCALED = 1_618_033_988_749_895_000
PHI_DENOM = 10 ** 18
MAX_SUPPLY = 3_300_000_000 * QBC_UNIT
GENESIS_PREMINE = 33_000_000 * QBC_UNIT
TAIL_EMISSION_REWARD = 10_000_000  # 0.1 QBC
MAX_ERA = 100
TARGET_BLOCK_TIME_MS = 3_300
FEE_BURN_PERCENTAGE = 50

SECONDS_PER_YEAR = 365.25 * 24 * 3600


def phi_reward(era):
    """INITIAL_REWARD / phi^era in fixed point, before the tail floor."""
    era = min(era, MAX_ERA)
    r = INITIAL_REWARD * PHI_DENOM
    for _ in range(era):
        r = r * PHI_DENOM // PHI_SCALED
    return r // PHI_DENOM


def reward(height):
    """Block reward in base units, with the tail floor applied."""
    return max(phi_reward(height // HALVING_INTERVAL), TAIL_EMISSION_REWARD)


def first_tail_era():
    """First era in which the golden-ratio reward falls below the tail floor."""
    e = 0
    while phi_reward(e) >= TAIL_EMISSION_REWARD:
        e += 1
    return e


def era_years():
    return HALVING_INTERVAL * TARGET_BLOCK_TIME_MS / 1000 / SECONDS_PER_YEAR


def fee_split(fee):
    """(burned, to_miner) under the 50% burn policy."""
    burned = fee * FEE_BURN_PERCENTAGE // 100
    return burned, fee - burned
