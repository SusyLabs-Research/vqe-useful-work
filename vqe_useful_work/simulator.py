"""Minimal statevector simulator and TwoLocal(RY, CZ, linear) ansatz.

Written from the description in PAPER.md Section 2.1 and Section 3 only. It is an independent
re-implementation for reproducing the paper's simulability figures, not the chain verifier.

Convention: qubit q is bit q of the basis-state index (little-endian).
"""

import numpy as np

PAULI = {
    "I": np.array([[1, 0], [0, 1]], dtype=complex),
    "X": np.array([[0, 1], [1, 0]], dtype=complex),
    "Y": np.array([[0, -1j], [1j, 0]], dtype=complex),
    "Z": np.array([[1, 0], [0, -1]], dtype=complex),
}


def zero_state(n):
    psi = np.zeros(2 ** n, dtype=np.complex128)
    psi[0] = 1.0
    return psi


def ry(psi, n, q, theta):
    """Apply RY(theta) to qubit q in place."""
    c, s = np.cos(theta / 2), np.sin(theta / 2)
    v = psi.reshape([2] * n)
    axis = n - 1 - q  # reshape is big-endian over axes
    a0 = np.take(v, 0, axis=axis).copy()
    a1 = np.take(v, 1, axis=axis).copy()
    idx0 = [slice(None)] * n
    idx1 = [slice(None)] * n
    idx0[axis] = 0
    idx1[axis] = 1
    v[tuple(idx0)] = c * a0 - s * a1
    v[tuple(idx1)] = s * a0 + c * a1
    return psi


def cz(psi, n, q1, q2):
    """Apply CZ between qubits q1 and q2 in place."""
    idx = np.arange(2 ** n)
    mask = ((idx >> q1) & 1) & ((idx >> q2) & 1)
    psi[mask == 1] *= -1
    return psi


def n_params(n, reps):
    """TwoLocal parameter count: (reps + 1) rotation layers of n RY gates."""
    return (reps + 1) * n


def ansatz_state(n, reps, params):
    """TwoLocal(n, RY, CZ, linear, reps): RY layer, then linear CZ chain, repeated; final RY layer."""
    if len(params) != n_params(n, reps):
        raise ValueError("wrong parameter count")
    psi = zero_state(n)
    k = 0
    for rep in range(reps + 1):
        for q in range(n):
            ry(psi, n, q, params[k])
            k += 1
        if rep < reps:
            for q in range(n - 1):
                cz(psi, n, q, q + 1)
    return psi


def pauli_expectation(psi, n, pauli):
    """<psi|P|psi> by basis enumeration. pauli[q] is the Pauli acting on qubit q."""
    out = psi.copy()
    idx = np.arange(2 ** n)
    for q, p in enumerate(pauli):
        bit = (idx >> q) & 1
        if p == "I":
            continue
        if p == "Z":
            out = out * np.where(bit == 1, -1, 1)
        elif p == "X":
            out = out[idx ^ (1 << q)]
        elif p == "Y":
            # Y|0> = i|1>, Y|1> = -i|0>: new[j] = phase(j) * old[j ^ (1<<q)]
            out = out[idx ^ (1 << q)] * np.where(bit == 1, 1j, -1j)
        else:
            raise ValueError(p)
    return float(np.real(np.vdot(psi, out)))


def energy(psi, n, hamiltonian):
    """E = sum_i coeff_i <psi|P_i|psi> (PAPER.md Section 2.1)."""
    return sum(c * pauli_expectation(psi, n, p) for c, p in hamiltonian)


def dense_matrix(n, hamiltonian):
    """Dense 2^n x 2^n matrix of the Pauli sum (for exact ground-state checks)."""
    dim = 2 ** n
    h = np.zeros((dim, dim), dtype=complex)
    for c, p in hamiltonian:
        m = np.array([[1]], dtype=complex)
        for q in reversed(range(n)):  # kron is big-endian, qubit 0 is least significant
            m = np.kron(m, PAULI[p[q]])
        h += c * m
    return h
