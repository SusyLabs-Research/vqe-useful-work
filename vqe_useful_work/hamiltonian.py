"""Generic seeded random Pauli-sum Hamiltonians for simulability measurements.

IMPORTANT: this is NOT the chain's Hamiltonian generator. PAPER.md Section 2.2 describes the chain
generator only in outline (term counts, a few fixed strings, golden-ratio coefficient scales); the
exact term construction is not disclosed in the paper and is not reproduced here (see
README, "Open questions"). The simulability figures in Section 3 depend only on the qubit count and the
number of Pauli terms, so a generic seeded Pauli sum with the paper's term counts is sufficient.
"""

import numpy as np

# Term counts per puzzle version as stated in PAPER.md Section 2.2.
TERMS = {1: (4, 5), 2: (4, 9), 3: (8, 15)}  # version: (qubits, terms)


def random_pauli_sum(n, n_terms, seed):
    """n_terms random Pauli strings on n qubits, coefficients uniform in [-1, 1).

    All-identity strings are re-drawn, mirroring the paper's statement that identity terms do not
    merely shift the spectrum (PAPER.md Section 2.2)."""
    rng = np.random.default_rng(seed)
    out = []
    while len(out) < n_terms:
        p = "".join(rng.choice(list("IXYZ"), size=n))
        if set(p) == {"I"}:
            continue
        out.append((float(rng.uniform(-1.0, 1.0)), p))
    return out
