# vqe-useful-work

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25502678.svg)](https://doi.org/10.5281/zenodo.25502678)

Reproduction code for the SusyLabs Research paper on variational quantum eigensolver (VQE) puzzles as verifiable useful-work: puzzle size, difficulty retarget and golden-ratio emission, recomputed from the paper's published constants.

[![Licence: MIT (code)](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Licence: CC BY 4.0 (paper)](https://img.shields.io/badge/paper-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Status: preprint](https://img.shields.io/badge/status-preprint%2C%20open%20for%20peer%20review-orange.svg)](https://susylabs.com/papers/vqe-useful-work-consensus)

**Paper:** [Variational Quantum Eigensolver Puzzles as Verifiable Useful-Work: Classical Simulability, Difficulty Dynamics, and a Golden-Ratio Emission Schedule](https://susylabs.com/papers/vqe-useful-work-consensus) (Ash Brown, SusyLabs Research; preprint, first published 3 July 2026, revised December 2026; not yet peer reviewed). The current text is in [`PAPER.md`](PAPER.md), identical to the page's Markdown twin.

## What this is

The QBC network gates block admission with a VQE puzzle: a miner computes, on ordinary classical hardware, the low-energy parameters of an 8-qubit circuit, and the chain runtime recomputes the energy before admitting the block. The paper describes that mechanism candidly: it is classically tractable, it does not decide who authors blocks, and it does not finalise the chain.

This repository is a small, independent Python re-implementation written from the paper, so that a reader can recompute its numerical statements without trusting us. It contains **no chain, node, runtime or pallet code, no keys and no infrastructure**.

## Quick start

Requires Python 3.10 or later and NumPy. Nothing else.

```
git clone https://github.com/SusyLabs-Research/vqe-useful-work
cd vqe-useful-work
python3 -m pip install numpy
python3 -m unittest discover -s tests -v
```

Expected output, last lines (measured 22 Dec 2026, x86_64, Python 3.12.3, NumPy 2.5.0, about 3 s wall clock):

```
Ran 16 tests in 3.130s

OK
```

## Repository map

| Path | What it is |
|---|---|
| `PAPER.md` | The paper, identical to <https://susylabs.com/papers/vqe-useful-work-consensus.md> (read 22 Dec 2026). |
| `vqe_useful_work/simulator.py` | Statevector simulator (RY, CZ, Pauli expectations) and the TwoLocal(RY, CZ, linear) ansatz (Section 2.1). |
| `vqe_useful_work/hamiltonian.py` | Generic seeded random Pauli sums with the paper's term counts. **Not** the chain's generator (see Limits). |
| `vqe_useful_work/retarget.py` | Energy-below-difficulty admission, the legacy inverted retarget (window, clamp, guard) and the historical version-4 seal target (Sections 2.4, 4.4). |
| `vqe_useful_work/emission.py` | Golden-ratio reward, tail floor and fee split (Section 5). |
| `tests/test_paper_claims.py` | 16 unit tests, each keyed to a claim below. |
| `evidence/*.py`, `evidence/*.txt` | Scripts that print the tables quoted below, and their recorded output. |

## Reproduce the paper

| # | Paper claim (section) | Reproduce with | Status |
|---|---|---|---|
| C1 | TwoLocal ansatz: 12 parameters at 4 qubits, reps 2; 32 at 8 qubits, reps 3 (2.1) | `test_c1_parameter_counts` | evidenced |
| C2 | 8-qubit statevector = 256 complex amplitudes (4,096 bytes); energy by basis enumeration; classically tractable (2.1, 3) | `test_c2_*`; `python3 evidence/simulability_bench.py` | evidenced |
| C3 | Versions 2 and 3 admit on `energy < difficulty`, so higher difficulty is more generous (2.4) | `test_c3_higher_difficulty_is_more_generous` | evidenced |
| C4 | Retarget over 144 blocks at 3.3 s: slow blocks raise difficulty, fast blocks lower it, clamped to plus or minus 10%, with the meaningful-max guard (4.4) | `test_c4_*`; `python3 evidence/retarget_demo.py` | evidenced (rule level, not bit-exact) |
| C5 | Historical version-4 initial seal target (top byte `0x07`) passes exactly 1 in 32 nonces (first version of the paper) | `test_c5_*` (exact 1/32; 200,000 SHA-256 draws within 5 sigma) | evidenced (historical only) |
| C6 | Reward = 15.27 QBC / phi^era, era = height / 15,474,020; premine 33,000,000 QBC = 1% of the 3.3e9 cap (5) | `test_c6_*`; `python3 evidence/emission_table.py` | evidenced |
| C7 | 0.1 QBC tail floor, first reached in era 11 (5) | `test_c7_tail_floor_holds` | evidenced |
| C8 | 50% of fees burned, 50% to the miner (5) | `test_c8_half_of_fees_burned` | evidenced |
| C10 | Golden-ratio series about 618.6 million QBC (about 652 million with premine), far below the cap (5) | `test_c10_golden_series_sum_and_supply` | evidenced |
| C9 | Authorship, finality, in-WASM re-verification, version 6 to 8 seal and energy gate, tolerance history, live values read 9 Dec 2026 (2.3 to 2.6, 4, 5, 6) | cited to internal source in `PAPER.md` | cited only (not checkable here) |

Recorded results (`evidence/*.txt`; re-run 22 Dec 2026, identical apart from timings):

| Quantity | Value |
|---|---|
| Unit tests | 16 run, 16 passed |
| 8-qubit state | 256 amplitudes, 4,096 bytes |
| Emission, eras 0 to 10 | 15.27, 9.437, 5.833, 3.605 ... 0.124 QBC; 0.1 QBC from era 11 |
| Historical version-4 pass probability | exactly 1/32 |
| Golden-ratio series | about 618.6 million QBC; about 651.6 million with premine |

Timings in `evidence/simulability_bench.out.txt` are indicative only: they vary with machine load (the 22 Dec re-run was about 3x slower on a shared, loaded machine).

## Limits

- The Hamiltonian is a generic seeded Pauli sum with the paper's term counts, not the chain's generator. The simulability argument depends only on qubit and term counts, so the figures carry over; exact chain energies do not.
- The paper's "runs in microseconds" refers to the compiled verifier; this repository measures only pure Python and NumPy.
- The retarget model covers the legacy scalar retarget only (versions 1 to 3, no longer governing live admission) and omits historical one-time resets. COBYLA is not reproduced; exact diagonalisation is used instead, a stronger statement of tractability.
- The version 6 to 8 seal binding and energy gate are not re-implemented; they are cited only.
- Not claimed: bit-exactness with the deployed runtime; anything about live chain state; quantum advantage; that the puzzle secures the chain.

## Citation

```bibtex
@misc{susylabs2026vqe,
  title        = {Variational Quantum Eigensolver Puzzles as Verifiable Useful-Work: Classical Simulability, Difficulty Dynamics, and a Golden-Ratio Emission Schedule},
  author       = {Ash Brown},
  year         = {2026},
  howpublished = {\url{https://susylabs.com/papers/vqe-useful-work-consensus}},
  note         = {Preprint, for peer review}
}
```

Machine-readable metadata: [`CITATION.cff`](CITATION.cff). Changes: [`CHANGELOG.md`](CHANGELOG.md).

## Licence

Code: MIT ([`LICENSE`](LICENSE)). Paper text (`PAPER.md`): CC BY 4.0. Copyright SusyLabs Pty Ltd.

## Security and contact

Reviews, questions and findings: research@susylabs.com. Anything that could put a deployed system or its users at risk: email research@susylabs.com rather than opening a public issue ([`SECURITY.md`](SECURITY.md)).

## Related SusyLabs research

| Repository | Paper |
|---|---|
| [pq-confidential-stark](https://github.com/SusyLabs-Research/pq-confidential-stark) | Post-Quantum Confidential Transactions with In-Runtime STARK Verification on a Sovereign Layer-1 |
| [masked-trace-stark-zk](https://github.com/SusyLabs-Research/masked-trace-stark-zk) | Toward Statistical Zero-Knowledge for Masked-Trace STARKs: A Proof Roadmap and the Plonky3 Construction |

All papers: [susylabs.com/research](https://susylabs.com/research).
