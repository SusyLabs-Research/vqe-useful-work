"""Section 4.4 and 2.4 figures: inverted retarget direction, clamp, guard, and v4 pass rate.

Run: python3 evidence/retarget_demo.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from vqe_useful_work import retarget as rt  # noqa: E402

expected = rt.DIFFICULTY_WINDOW * rt.TARGET_BLOCK_TIME_MS
print(f"window {rt.DIFFICULTY_WINDOW} blocks, expected window time {expected} ms")
print("old_difficulty  actual/expected  new_difficulty  note")
for old in (5.0, 20.0):
    for f in (0.25, 0.5, 0.95, 1.0, 1.05, 2.0, 4.0):
        o = int(old * rt.DIFFICULTY_SCALE)
        n = rt.adjust_difficulty(o, int(expected * f))
        note = "slow -> easier" if n > o else ("fast -> harder" if n < o else "unchanged")
        print(f"{old:<15} {f:<16} {n/rt.DIFFICULTY_SCALE:<15} {note}")
p = rt.pass_probability()
print(f"v4 initial target top byte 0x{rt.INITIAL_TARGET_V4 >> 248:02x}: pass probability {p} "
      f"= {float(p):.5f}, expected nonces per block {1/float(p):.1f}")
