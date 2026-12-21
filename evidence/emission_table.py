"""Section 5 figures: per-era block reward under the golden-ratio schedule and the tail floor.

Prints, for eras 0 to 12, the start height, approximate start year offset and reward in QBC.
Run: python3 evidence/emission_table.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from vqe_useful_work import emission as em  # noqa: E402

print(f"era length: {em.HALVING_INTERVAL} blocks x {em.TARGET_BLOCK_TIME_MS} ms = {em.era_years():.4f} years")
print(f"premine / cap = {em.GENESIS_PREMINE / em.MAX_SUPPLY:.4f}")
print(f"first era on the tail floor: {em.first_tail_era()}")
print("era  start_height   years  reward_QBC")
for era in range(13):
    h = era * em.HALVING_INTERVAL
    print(f"{era:<4} {h:<14} {era*em.era_years():<6.2f} {em.reward(h)/em.QBC_UNIT:.8f}")
