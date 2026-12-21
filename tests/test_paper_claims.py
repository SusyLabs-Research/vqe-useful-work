"""Tests keyed to claims in PAPER.md. Run: python3 -m unittest discover -s tests -v"""

import hashlib
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from vqe_useful_work import emission as em  # noqa: E402
from vqe_useful_work import retarget as rt  # noqa: E402
from vqe_useful_work.hamiltonian import TERMS, random_pauli_sum  # noqa: E402
from vqe_useful_work.simulator import (  # noqa: E402
    ansatz_state, dense_matrix, energy, n_params)


class AnsatzAndSimulator(unittest.TestCase):
    """C1, C2: Section 2.1 and Section 3."""

    def test_c1_parameter_counts(self):
        self.assertEqual(n_params(4, 2), 12)  # versions 1 and 2
        self.assertEqual(n_params(8, 3), 32)  # versions 3, 4, 5

    def test_c2_eight_qubits_is_256_amplitudes_a_few_kilobytes(self):
        psi = ansatz_state(8, 3, np.zeros(32))
        self.assertEqual(psi.size, 256)
        self.assertEqual(psi.nbytes, 4096)  # complex128
        self.assertAlmostEqual(np.linalg.norm(psi), 1.0, places=12)

    def test_c2_statevector_energy_matches_dense_and_respects_variational_bound(self):
        rng = np.random.default_rng(7)
        for version, (n, terms) in TERMS.items():
            reps = 2 if n == 4 else 3
            h = random_pauli_sum(n, terms, seed=version)
            hm = dense_matrix(n, h)
            ground = float(np.linalg.eigvalsh(hm)[0])
            bound = sum(abs(c) for c, _ in h)
            for _ in range(20):
                theta = rng.uniform(0, 2 * np.pi, n_params(n, reps))
                psi = ansatz_state(n, reps, theta)
                e = energy(psi, n, h)
                self.assertAlmostEqual(e, float(np.real(np.vdot(psi, hm @ psi))), places=10)
                self.assertGreaterEqual(e, ground - 1e-9)
                self.assertLessEqual(abs(e), bound + 1e-9)

    def test_c2_identity_terms_excluded(self):
        for _, p in random_pauli_sum(8, 200, seed=1):
            self.assertNotEqual(set(p), {"I"})


class AdmissionAndRetarget(unittest.TestCase):
    """C3, C4, C5: Sections 2.4 and 4.4."""

    def test_c3_higher_difficulty_is_more_generous(self):
        e = 3.0
        self.assertFalse(rt.admits_v2_v3(e, 2 * rt.DIFFICULTY_SCALE))
        self.assertTrue(rt.admits_v2_v3(e, 4 * rt.DIFFICULTY_SCALE))

    def test_c4_slow_blocks_raise_difficulty_fast_blocks_lower_it(self):
        old = 5 * rt.DIFFICULTY_SCALE
        expected = rt.DIFFICULTY_WINDOW * rt.TARGET_BLOCK_TIME_MS
        self.assertGreater(rt.adjust_difficulty(old, expected * 2), old)
        self.assertLess(rt.adjust_difficulty(old, expected // 2), old)
        self.assertEqual(rt.adjust_difficulty(old, expected), old)

    def test_c4_clamp_plus_minus_ten_percent(self):
        old = 5 * rt.DIFFICULTY_SCALE
        expected = rt.DIFFICULTY_WINDOW * rt.TARGET_BLOCK_TIME_MS
        self.assertEqual(rt.adjust_difficulty(old, expected * 100), old * 110 // 100)
        self.assertEqual(rt.adjust_difficulty(old, 1), old * 90 // 100)

    def test_c4_meaningful_max_guard(self):
        old = 20 * rt.DIFFICULTY_SCALE  # above 10.0
        expected = rt.DIFFICULTY_WINDOW * rt.TARGET_BLOCK_TIME_MS
        self.assertEqual(rt.adjust_difficulty(old, expected * 3), old)
        self.assertLess(rt.adjust_difficulty(old, expected // 3), old)

    def test_c5_v4_initial_target_passes_one_in_32(self):
        from fractions import Fraction
        self.assertEqual(rt.INITIAL_TARGET_V4 >> 248, 0x07)
        self.assertEqual(rt.pass_probability(), Fraction(1, 32))

    def test_c5_v4_empirical_pass_rate(self):
        n, hits = 200_000, 0
        for i in range(n):
            h = int.from_bytes(hashlib.sha256(i.to_bytes(8, "little")).digest(), "big")
            hits += rt.seal_passes(h)
        rate = hits / n
        self.assertLess(abs(rate - 1 / 32), 5 * (1 / 32 * 31 / 32 / n) ** 0.5)


class Emission(unittest.TestCase):
    """C6, C7, C8: Section 5."""

    def test_c6_initial_reward_and_golden_ratio_decay(self):
        self.assertEqual(em.reward(0), 1_527_000_000)
        self.assertEqual(em.reward(em.HALVING_INTERVAL - 1), 1_527_000_000)
        for era in range(1, 10):
            exact = 15.27 / ((1 + 5 ** 0.5) / 2) ** era * em.QBC_UNIT
            self.assertLessEqual(abs(em.phi_reward(era) - exact), 2)
            self.assertLess(em.phi_reward(era), em.phi_reward(era - 1))

    def test_c6_halving_interval_is_about_1_618_years(self):
        self.assertAlmostEqual(em.era_years(), 1.618, places=3)

    def test_c6_premine_is_about_one_percent_of_cap(self):
        self.assertEqual(em.GENESIS_PREMINE * 100, em.MAX_SUPPLY)

    def test_c7_tail_floor_holds(self):
        e = em.first_tail_era()
        self.assertEqual(e, 11)
        self.assertEqual(em.reward(e * em.HALVING_INTERVAL), em.TAIL_EMISSION_REWARD)
        self.assertEqual(em.reward(150 * em.HALVING_INTERVAL), em.TAIL_EMISSION_REWARD)
        self.assertGreater(em.reward((e - 1) * em.HALVING_INTERVAL), em.TAIL_EMISSION_REWARD)

    def test_c8_half_of_fees_burned(self):
        self.assertEqual(em.fee_split(1_000), (500, 500))
        self.assertEqual(sum(em.fee_split(1_001)), 1_001)

    def test_c10_golden_series_sum_and_supply(self):
        phi = (1 + 5 ** 0.5) / 2
        series = 15.27 * em.HALVING_INTERVAL * phi ** 2
        self.assertAlmostEqual(series / 1e6, 618.6, delta=0.05)
        exact = sum(em.phi_reward(e) for e in range(em.first_tail_era())) * em.HALVING_INTERVAL
        self.assertLess(exact / em.QBC_UNIT, series)
        total = (em.GENESIS_PREMINE / em.QBC_UNIT + series) / 1e6
        self.assertAlmostEqual(total, 652, delta=0.5)
        self.assertLess(total * 1e6, em.MAX_SUPPLY / em.QBC_UNIT)


if __name__ == "__main__":
    unittest.main()
