# Variational Quantum Eigensolver Puzzles as Verifiable Useful-Work: Classical Simulability, Difficulty Dynamics, and a Golden-Ratio Emission Schedule

Ash Brown, SusyLabs Research

Note, 21 Dec 2026: operational details of the live network are omitted from this version for security. The paper is open for peer review; not yet peer reviewed. "Sovereign Layer-1" means the QBC network runs as its own chain; it is governed and permissioned today (approved validators).

Revision note, 10 November 2026: wording changed from "classically simulated" to "computed on classical hardware" throughout; the technical content is unchanged.

Revision note, December 2026: updated for the version-6, 7 and 8 forks, live values read on 9 December 2026 (spec 188). All reviews of this mechanism to date are internal; no independent audit exists.

## Status of claims

This paper describes a system as implemented in its source tree and as observed on the QBC network. We label every substantive claim with one of four words.

- **Live**: running on the QBC network now, confirmed by an on-chain read on the stated date.

- **Built**: in the source tree, not observed live.

- **Designed**: specified, not built.

- **Planned**: intended, not specified.

Code reads are labelled built; items confirmed by an on-chain read are labelled live. Citations into unpublished source are marked "internal source". The behaviour described for the live chain is confirmed by the on-chain reads stated.

We are deliberately candid about three facts that a promotional treatment would obscure. First, the VQE puzzle is **computed on classical hardware** on 8 qubits, which is classically tractable. Second, block **authorship is single-leader per slot (approved validators operated by SusyLabs author blocks today; broader authoring arrives with spec 190), not decided by the puzzle**. Third, finality is stock **GRANDPA**. The VQE puzzle is therefore a verifiable useful-work component of consensus, not the security of the chain.

## Abstract

We describe a deployed useful-work component for a [sovereign Layer-1 blockchain](https://qbc.network/) in which block admission is gated by a variational quantum eigensolver (VQE) puzzle. A miner runs a classical statevector simulation of a parameterised quantum circuit, optimises the circuit parameters to minimise the expectation value of a seeded Hamiltonian, and submits the parameters as an unsigned extrinsic. The chain runtime recomputes the energy from the parameters in WebAssembly and admits the block only if the recomputed energy is low enough relative to a rigorous lower bound on that Hamiltonian's ground state (an energy gate set by a retargeted fraction alpha, live value 0.5775 on 9 December 2026) and the block's seal, which binds that recomputed energy, meets the current seal target. We are explicit about the boundaries of the claim. The puzzle is an 8-qubit simulation over 256 complex amplitudes, which is classically tractable and runs on ordinary CPUs with no quantum processor. Block authorship is single-leader per slot (approved validators operated by SusyLabs author blocks today; broader authoring arrives with spec 190), not decided by the puzzle, and finality is provided by GRANDPA. The VQE puzzle is therefore a verifiable admission gate and a source of useful-work artifacts, not the mechanism that decides who authors a block or the mechanism that finalises the chain. We report the puzzle construction (Hamiltonian generation, a TwoLocal RY/CZ ansatz, a COBYLA optimiser, and in-WASM re-verification of the energy against the energy gate), a classical simulability analysis, the exact role of the puzzle in a consensus that is fundamentally VQE-gated single-leader authoring plus a VQE admission gate plus GRANDPA finality, an inverted difficulty retarget with hardcoded historical resets and a documented death-spiral caveat, a golden-ratio emission schedule analysed as monetary policy separate from security, and an attack surface that includes a native-versus-WASM floating-point divergence which forced a large verification tolerance. The candid framing is the point: we make no claim of quantum advantage, of proof-of-work leader election, or of verified neural computation, because the code does not support those claims.

## 1. Introduction

A ["useful-work" consensus](https://learn.qbc.network/proof-of-useful-work) aims to replace the wasted hashing of proof-of-work with computation whose output has value outside the chain. The system described here attempts this with a [variational quantum eigensolver puzzle](https://learn.qbc.network/vqe-mining-explained): instead of grinding a hash preimage, a miner finds low-energy parameters for a parameterised quantum circuit against a target Hamiltonian, and the chain admits a block only when it can re-derive an energy that passes the energy gate (Section 2.4).

The purpose of this paper is to describe what that mechanism actually is, at the level of the source, and to separate the three properties that a consensus design must keep distinct: who is allowed to author a block, what work must accompany a block for it to be admitted, and how the chain reaches finality. Conflating these is a common error in useful-work narratives. In this system they are answered by three different mechanisms. Authorship is single-leader per slot: approved validators operated by SusyLabs author blocks today; broader authoring arrives with spec 190 (**live**). Admission requires a VQE mining proof whose energy the runtime re-derives and checks against the energy gate (**live**, internal source). Finality is GRANDPA (**Built**, internal source).

There is no nonce-grinding leader election that decides who authors. The slot leader does. We therefore frame the VQE puzzle throughout as a verifiable useful-work component that gates admission and produces artifacts, alongside single-leader authorship and GRANDPA finality, and not as the security of the chain.

We also state plainly a fact that governs the whole paper. The puzzle is computed on classical hardware. The "quantum" in the name refers to the mathematical object being simulated, a parameterised quantum circuit, and not to any quantum hardware. Section 3 explains why an 8-qubit VQE is classically tractable. The credibility of the rest of the paper depends on this honesty, so we lead with it.

## 2. The puzzle as built

### 2.1 What the miner computes

The miner minimises the energy of a Hamiltonian over the parameters of a fixed circuit ansatz.

**Ansatz (Built).** The circuit is a TwoLocal(n, RY, CZ, linear, reps) layout: layers of RY single-qubit rotations interleaved with a linear chain of CZ entangling gates (internal source). Version 1 and version 2 use 4 qubits, reps = 2, and 12 parameters. Versions 3 and later use 8 qubits, reps = 3, and 32 parameters (internal source).

**Optimiser (Built).** Parameters are optimised by COBYLA, a derivative-free method, via the cobyla crate (internal source). Iteration caps are MAX_ITER = 200 for version 2 and MAX_ITER_V3 = 500. Initial parameters are drawn uniformly in [0, 2π).

**Energy (Built).** The objective is E = Σ_i coeff_i · ⟨ψ(θ)|P_i|ψ(θ)⟩ where each P_i is a Pauli string (internal source). The state ψ(θ) is produced by a full classical statevector simulation over 2^n complex amplitudes (num_complex::Complex64), applying ry and cz gates and computing Pauli expectations by basis enumeration (internal source). At n = 8 that is 256 amplitudes. The linear algebra is hand-rolled, with trigonometry through libm and no external linear algebra crate. The Pauli strings are literal ASCII bytes b'I', b'X', b'Y', b'Z' (internal source).

### 2.2 The Hamiltonian

The target Hamiltonian is generated deterministically from a seed through ChaCha8Rng::from_seed(seed.0) (**Built**, internal source). It is a weighted sum of Pauli strings whose composition depends on the puzzle version:

- **Version 1**: 5 random Pauli terms with coefficients in [-1, 1) (internal source, N_TERMS = 5).

- **Version 2**: 9 terms, described in comments as a "SUGRA bimetric" target: 3 fixed terms (ZZII, XXXX, YZYZ) with golden-ratio coefficients φ^0, φ^-1, φ^-2 (internal source), 2 angle- modulated terms using cos θ and sin θ (internal source), 2 diagonal-Z terms (internal source), and 2 random terms (internal source).

- **Version 3**: 15 terms over 8 qubits: 4 terms with coefficients φ^0 through φ^-3 (internal source), 3 angle-modulated terms (internal source), 3 diagonal-Z terms (internal source), 2 all-X / all-Y terms with coefficient 0.08 (internal source), and 3 random terms (internal source).

All-identity terms are zeroed so they do not merely shift the spectrum (**Built**, internal source).

The physics labels in the source, such as "supercharge sector," "Keter/Tiferet weight," and "IIT integrated information," are comments (**Built**, internal source and surrounding). The executed object is a deterministic seeded random Pauli sum with a small number of hardcoded strings and golden-ratio-scaled coefficients modulated by a rotating angle. We describe it as such and do not attribute physical meaning the code does not enforce.

### 2.3 Seed derivation

The seed that fixes the Hamiltonian is derived per version (**Built**):

- Versions 1 to 3: seed = SHA256(hex(parent_hash) || ":" || decimal(height)) (internal source).

- Version 4: height only, SHA256("qbc-v4-seed:" || height) (internal source).

- Version 5: SHA256("qbc-v5-seed:" || height || ":" || hex(parent_hash)), where the parent is LastMiningParentHash from the UTXO pallet, set once per height, and not the frame-system parent (internal source; the rationale for an earlier Custom(22) bug is documented at internal source).

- Versions 4 and later (forks 4 to 8) additionally derive a per-nonce full seed SHA256(base_seed || nonce_le || miner_address) (internal source).

### 2.4 The energy threshold check

Fork heights, in mining-height units: version 3 at 226,680, version 4 at 232,500, version 5 at 268,000, version 6 at 938,000, version 7 at 1,537,800 and version 8 at 1,800,000 (internal source). On 9 December 2026 the mining height was 2,099,121, so all of these forks are past (**live**).

Two families of admission test exist:

- **Versions 2 and 3, energy below difficulty.** The miner accepts a solution when energy < difficulty_f64 (internal source). The runtime recomputes the energy and requires computed_energy < difficulty_threshold, where difficulty_threshold = CurrentDifficulty · 1_000_000, i.e. the stored difficulty is scaled by 10^6 and reaches the 10^12 energy scale (internal source). Because the threshold is an upper bound on energy, a larger difficulty is a more generous bound: higher difficulty makes mining easier, not harder (internal source). We return to this inversion in Section 4.

- **Versions 4 and later, energy-bound seal plus energy gate.** For each nonce the miner derives a Hamiltonian, runs the VQE and forms a seal that binds the energy. Since the version-6 fork (mining height 938,000) the seal binds the runtime-recomputed energy rounded to a fixed grid, not a miner-claimed value (internal source). Since the version-7 fork (mining height 1,537,800) the runtime also requires the recomputed energy to sit below a fraction alpha of a rigorous lower bound on the instance's ground-state energy (internal source). Since the version-8 fork (1,800,000) alpha is retargeted from the number of nonces accepted proofs needed (internal source). The seal target is still checked; on 9 December 2026 it stood at its maximum, so the energy gate, not the seal target, set the per-block work (**live**, on-chain DifficultyTargetV4 at its maximum, EnergyGateAlphaBps = 5775).

### 2.5 Runtime re-verification

The runtime is declared "the sole authority on energy computation." The miner submits parameters only, and the runtime recomputes the energy in-WASM through the same vqe_verifier crate (**Built**, internal source). The tolerances are:

- Standalone verifier: TOLERANCE_SCALED = 1e10, i.e. 1e-2 unscaled (internal source).

- Runtime version 1 and 3 path: computed_energy < difficulty_threshold, a strict comparison on the threshold side, with a small positive tolerance applied only to the claimed-energy pre-check (internal source).

- Versions 4 and later, claimed-energy tolerance: V5_ENERGY_TOLERANCE = 1.0 unscaled, 1e12 scaled (internal source, applied at internal source). This tolerance was originally tightened to 0.01 at the version 5 fork, but was reverted because the native x86_64 libm and the wasm32 libm diverged by more than 0.01 and froze the chain (internal source).

We analyse this in Section 6: WASM-versus-native floating-point non-determinism forced a 1.0-energy slack on the claimed energy at version 5; from version 6 the seal binds the energy the runtime itself recomputes, so that slack no longer affects what is sealed.

### 2.6 Miner identity and signatures

Mining proofs are signed (**Built**):

- Version 1: Ed25519, with miner address SHA256(pubkey). This path is retired from version 5.

- Versions 3 and 4: a [post-quantum lattice signature](https://learn.qbc.network/dilithium-blockchain-signatures), with address SHA256(pk).

## 3. Classical simulability

We state the central honest caveat directly: the VQE puzzle is computed on classical hardware, and an 8-qubit VQE is classically tractable.

**Why 8 qubits is tractable (Built).** A pure-state simulation of an n-qubit circuit stores the full amplitude vector of length 2^n. At n = 8 this is 256 complex numbers. Applying a single- or two-qubit gate is a linear pass over that vector, and a Pauli expectation is a basis enumeration over the same 256 entries (internal source). This fits in a few kilobytes and runs in microseconds on an ordinary CPU. There is no exponential wall at this size; the exponential in 2^n is only 256. The implementation is a hand-rolled statevector routine with no specialised hardware dependency.

**What hardware runs it (Built).** The miner and the runtime both run the same vqe_verifier crate, which compiles to native x86_64 for the node and to wasm32 for in-runtime verification (internal source; the native/WASM divergence at internal source confirms both targets are exercised). No quantum processing unit is involved anywhere in the path. There is no QPU, no quantum hardware abstraction, and no call out to a quantum device. The "quantum" object is simulated on classical hardware end to end.

**On the quantum-advantage narrative (Planned / comment-only).** A source comment asserts that increasing N_QUBITS to 30+ makes computation on classical hardware intractable (internal source), and the whitepaper states the design "enables 30+ qubits" and is "ASIC-resistant" (internal source). The deployed code hardcodes n = 8 and 32 parameters. The 30-plus-qubit regime, where classical statevector simulation would indeed become expensive, is not the deployed puzzle size. We therefore treat quantum advantage as Planned and comment-only, not as a property of the running system. At the deployed size, the puzzle's value is as a deterministic, re-verifiable, useful-work artifact, not as a computation that resists computation on classical hardware.

## 4. Role in consensus

### 4.1 Authorship, admission, finality

A block requires a VQE mining proof, produced by the mining engine and submitted as an unsigned extrinsic, and a slot leader to author it; the runtime re-verifies the VQE proof (**Built**). Approved validators operated by SusyLabs author blocks today; broader authoring arrives with spec 190.

The consequence is that the puzzle gates admission, not authorship. There is no leader race; the slot leader decides who may author, and the VQE proof is the payload that makes the block admissible. This is VQE-gated single-leader authoring. Finality is GRANDPA, run as the finality gadget (**Built**). Aligning the authoring path to a weight-ordered fork-choice rule is **designed**, not built.

### 4.2 Single-leader authoring

VQE-gated single-leader authoring, live: approved validators operated by SusyLabs author blocks today; broader authoring arrives with spec 190. The post-quantum ticket lottery that will select leaders more broadly is **built**; turning it on is **planned** with spec 190.

### 4.3 Where the puzzle actually gates

The puzzle gates block admission and nothing more. It does not elect the author, it does not finalise the chain, and it does not carry a slashing condition. There is no VQE-proof or proof-of-thought slashing condition anywhere; the only autonomous verified slashing is GRANDPA equivocation, a deferred and governance-cancellable 10% slash GrandpaEquivocationSlashBps = 1000 (**Built**, internal source).

### 4.4 The inverted difficulty retarget

The legacy scalar retarget for versions 1 to 3 is adjust_difficulty (**Built**, internal source):

- Window DIFFICULTY_WINDOW = 144 blocks (internal source); target block time TARGET_BLOCK_TIME_MS = 3_300 (internal source).

- ratio_100 = actual_time_ms · 100 / expected_time_ms (internal source), and new_difficulty = old · clamped / 100.

- **Direction (inverted versus Bitcoin):** slow blocks raise difficulty, which makes mining easier; fast blocks lower difficulty, which makes mining harder (internal source). This is inverted because a higher difficulty is a more generous upper bound on energy (Section 2.4).

- Adjustment is clamped to plus or minus 10%: MIN_ADJUSTMENT_FACTOR = 90, MAX_ADJUSTMENT_FACTOR = 110 (internal source).

- A meaningful-max guard holds at 100 when the ratio exceeds 100 and difficulty already exceeds DIFFICULTY_MEANINGFUL_MAX = 10.0 (1e7), to prevent runaway when mining is compute-bound (internal source).

- Floor and ceiling: the source carries a duplicate and conflicting floor constant. One module defines DIFFICULTY_FLOOR = 500_000 (0.5) while another defines DIFFICULTY_FLOOR = 2_000_000 (2.0). The adjust path imports the primitives value (internal source). Version 3 and later use DIFFICULTY_FLOOR_V3 = 4.0 and DIFFICULTY_CEILING_V3 = 100.0 (internal source). The legacy ceiling is 1000.0 (1e9) (internal source). This scalar retarget no longer governs live admission: the version 4 and later path uses the seal target and the energy gate (Section 2.4).

**Historical resets and the death-spiral caveat (Built).** There are one-time hardcoded difficulty resets at heights 167, 724, 2750, and 215469, and at each fork height (internal source). These "MUST match the Python node" to avoid a fork (internal source): the chain is bug-for-bug compatible with a prior Python implementation, including a documented ratio-inversion death-spiral bug fixed at height 724 (internal source). We flag this as a fragility: the retarget carries scar tissue from a prior chain, and its correctness is defined partly by compatibility with that chain rather than by a clean specification.

The version-4 hash-target retarget adjust_difficulty_v4 (**Built**, internal source) uses the same 144-block window and plus/minus 10% clamp, but operates on a 256-bit target through a hand-rolled big-endian multiply and divide (internal source). Slow blocks raise the target, which is easier. The floor is a target of at least 1 (internal source).

## 5. Emission schedule

We analyse emission as monetary policy, kept separate from the security analysis, because emission does not secure the chain; it sets supply. All constants below are **Built** (internal source).

**Golden-ratio halving.** The block reward is reward = INITIAL_REWARD / φ^era, with era = height / HALVING_INTERVAL (internal source). The division is a fixed-point loop over φ, capped at MAX_ERA = 100 to avoid overflow (internal source).

**Constants.**

- INITIAL_REWARD = 15.27 QBC (internal source).

- HALVING_INTERVAL = 15_474_020 blocks, described as about 1.618 years (internal source), which holds only at the 3.3 s design target; eras count mined blocks, so calendar length depends on the measured mined-block cadence.

- φ = PHI_SCALED = 1_618_033_988_749_895_000 over PHI_DENOM = 1e18 (internal source).

- MAX_SUPPLY = 3.3e9 QBC (internal source).

- GENESIS_PREMINE = 33_000_000 QBC, about 1% of the cap (internal source).

- QBC_UNIT = 1e8 (internal source).

**Tail floor.** Once the golden-ratio halving drops the reward below TAIL_EMISSION_REWARD = 0.1 QBC (1e7 units), emission holds at that floor (internal source).

**Fee policy.** 50% of transaction fees are burned and 50% go to the miner (FEE_BURN_PERCENTAGE = 50, internal source). The coinbase is the reward plus the miner's fee share (internal source). Burning half the fees is deflationary pressure against the emission curve.

**Bookkeeping notes.** A one-shot on_runtime_upgrade migration adds 80_000 × 15.27 QBC to TotalEmitted (internal source), a manual supply-bookkeeping patch. Rewards are paid as coinbase UTXOs through pallet_qbc_utxo::create_coinbase (internal source), not as an account-balance credit. Height is tracked in the UTXO pallet's CurrentHeight, which is fork-lifetime and diverges from the frame-system height (internal source).

The design is a smooth φ-based decay rather than the discrete halvings of Bitcoin, with a hard supply cap, a small premine, a perpetual tail, and a partial fee burn. We describe it as a monetary policy and make no claim that it contributes to security; the security discussion is Sections 4 and 6. Ignoring burns, emission converges to about 652 million QBC before the tail (premine included): the golden-ratio series sums to 15.27 × 15,474,020 × φ², about 618.6 million QBC, and the reward falls below the 0.1 QBC tail at era 11 (computed). The tail then adds 0.1 QBC per block, so cumulative supply stays far below the 3.3 billion cap for any horizon of practical interest, and MAX_ERA = 100 never binds in practice (computed). On 9 December 2026 TotalEmitted read 65,053,592.94 QBC at mining height 2,099,121 (**live**), consistent with the premine plus 15.27 QBC per mined block.

## 6. Attacks

**Grinding.** Before mining height 1,537,800 the versions 4 to 6 path had no energy-quality condition, so per-block work was set by the seal target rather than by the VQE. That gap was closed by the version-7 energy gate, now live (Section 2.4). The remaining question for review is how expensive it is to reach the alpha fraction of the bound classically at 8 qubits, which Section 3 argues is cheap in absolute terms; the gate therefore prices VQE work per nonce but does not make it hard.

**Hamiltonian-selection / seed control.** The Hamiltonian is fixed by a seed derived from the parent hash and height (Section 2.3). An author who can influence the parent hash could in principle bias the seed toward an easier instance. The versions 1 to 3 seed binds hex(parent_hash) and height, and the version 5 seed binds LastMiningParentHash set once per height rather than the frame-system parent (internal source), which is documented as the fix for a prior Custom(22) bug (internal source). The runtime verifies that the Hamiltonian seed matches the derived value (**Built**, internal source), so a mismatched seed is rejected. A full grinding analysis of how much an author can bias the instance by their limited control of the parent hash is deferred to a forthcoming revision.

**Native/WASM floating-point divergence (historical, closed at version 6).** At the version-5 fork the native and wasm32 libm energies diverged by more than 0.01 and stalled mining, so the claimed-energy tolerance was set back to 1.0 (internal source). From version 6 the seal binds the energy the runtime itself recomputes, rounded to a fixed grid, so the claimed value no longer carries weight and the runtime is the sole energy authority in practice (internal source). A source comment still quotes the old 0.01 value (internal source); the constant is 1.0.

**On proof-of-thought (out of scope for the puzzle, in scope for candor).** The system also carries a pot_hash "proof-of-thought" field. It is not verified for content: the only on-chain check is pot_hash != H256::zero() (**Built**, internal source). The node fetches it over HTTP from a local service, with a deterministic fallback the code itself calls "decorative" (internal source). No attention, gradient, or inference is verified on-chain. We mention it only to be complete about what the block body carries; it is not part of the VQE useful-work component and provides no cryptographic work.

## 7. Limitations

We restate the boundaries of the claim so they are not lost in the detail.

- The puzzle is computed on classical hardware on 8 qubits (256 amplitudes) and is classically tractable (Section 3). There is no quantum hardware and no demonstrated quantum advantage; the 30-plus-qubit regime is Planned and comment-only.

- The puzzle gates admission, not authorship. Authorship is single-leader per slot (approved validators operated by SusyLabs author blocks today; broader authoring arrives with spec 190), not decided by the puzzle, and finality is GRANDPA. The VQE is a useful-work component of consensus, not the security of the chain.

- The difficulty semantics are inverted relative to Bitcoin, the retarget is bug-for-bug compatible with a prior Python chain including a documented death-spiral, and it carries conflicting floor constants and hardcoded historical resets (Section 4.4).

- Native-versus-WASM divergence forced a 1.0 claimed-energy tolerance at version 5; version 6 removed its effect by sealing the runtime-recomputed energy (Section 6).

- The SUSY, SUGRA, IIT, and Sephirot physics labels are comments; the executed object is a seeded random Pauli sum with a few fixed strings and golden-ratio coefficients (Section 2.2).

- The seed-grinding advantage is not yet analysed (Section 6).

- All reviews of this mechanism to date are internal; no independent audit exists.

We put this framing forward for peer review precisely because it is candid. The verifiable useful-work component is real: a miner does a deterministic optimisation whose result the runtime independently recomputes and gates on. What it is not is quantum, a leader election, or the chain's security, and we have tried to say so plainly at every step.

## References

1. Peruzzo, McClean, Shadbolt, et al. A variational eigenvalue solver on a photonic quantum processor. Nature Communications, 2014.

2. Powell. A direct search optimization method that models the objective and constraint functions by linear interpolation (COBYLA). 1994.

3. Nakamoto. Bitcoin: A Peer-to-Peer Electronic Cash System. 2008.

4. Stewart. Aura: Authority Round consensus. Parity/Substrate documentation.

5. Stewart, Kokoris-Kogias, et al. GRANDPA: A Byzantine Finality Gadget. 2020.

6. Boneh, Eskandarian, Hanzlik, Greco. Single Secret Leader Election. 2020.

7. NIST. FIPS 204: Module-Lattice-Based Digital Signature Standard (ML-DSA / CRYSTALS-Dilithium). 2024.

8. QuantumAI Blockchain. Whitepaper and substrate-node source tree (internal source).

## Related work from the lab

- [Post-Quantum Confidential Transactions with In-Runtime STARK Verification](https://susylabs.com/papers/pq-confidential-stark), the lab's confidential-payment construction on the same chain

- [Toward Statistical Zero-Knowledge for Masked-Trace STARKs](https://susylabs.com/papers/masked-trace-stark-zk-roadmap), the proof roadmap for that construction

- [VQE-secured single leader live](https://qbc.network/blog/vqe-secured-single-leader-live), the engineering account of single-leader authoring

- [VQE mining explained](https://learn.qbc.network/vqe-mining-explained), a plain-language guide to the puzzle described here

- [Proof of useful work](https://learn.qbc.network/proof-of-useful-work), the consensus family this paper analyses candidly

Cite this work

@misc{susylabs2026vqe,
  title        = {Variational Quantum Eigensolver Puzzles as Verifiable Useful-Work: Classical Simulability, Difficulty Dynamics, and a Golden-Ratio Emission Schedule},
  author       = {Ash Brown},
  year         = {2026},
  howpublished = {\url{https://susylabs.com/papers/vqe-useful-work-consensus}},
  note         = {Preprint, for peer review}
}
