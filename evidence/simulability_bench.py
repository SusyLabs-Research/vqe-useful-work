"""Section 3 figures: statevector size and cost of one energy evaluation versus qubit count.

Prints amplitudes, bytes, median energy-evaluation time and exact-diagonalisation time (n <= 10).
Single process, small memory (largest vector at n = 16 is 1 MiB). Timings depend on the machine.
Run: python3 evidence/simulability_bench.py
"""

import os
import platform
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from vqe_useful_work.hamiltonian import random_pauli_sum  # noqa: E402
from vqe_useful_work.simulator import ansatz_state, dense_matrix, energy, n_params  # noqa: E402

print(f"python {platform.python_version()} numpy {np.__version__} {platform.machine()}")
print("n  amplitudes  bytes      energy_eval_median_us  exact_ground_s")
for n in (4, 6, 8, 10, 12, 14, 16):
    reps = 3
    h = random_pauli_sum(n, 15, seed=n)
    theta = np.random.default_rng(n).uniform(0, 2 * np.pi, n_params(n, reps))
    ts = []
    for _ in range(21):
        t0 = time.perf_counter()
        psi = ansatz_state(n, reps, theta)
        energy(psi, n, h)
        ts.append(time.perf_counter() - t0)
    exact = "-"
    if n <= 10:
        t0 = time.perf_counter()
        np.linalg.eigvalsh(dense_matrix(n, h))
        exact = f"{time.perf_counter() - t0:.4f}"
    print(f"{n:<2} {2**n:<11} {psi.nbytes:<10} {np.median(ts)*1e6:<22.1f} {exact}")
