# Changelog

Paper versions are dated revisions on susylabs.com; repository releases are tagged to match
(`paper-YYYY-MM-DD`).

## 22 December 2026 (first public release of this repository)

- Fresh repository: content only, no prior history.
- `PAPER.md` now identical to the live Markdown twin of the paper page (operational details of the
  live network omitted for security, per the paper's note of 21 December 2026).
- README rewritten: quick start, repository map, reproduce-the-paper table, BibTeX.
- `CITATION.cff`: single licence string (code MIT; paper text CC BY 4.0, see `LICENSE`).
- Adds continuous integration (unit tests and evidence scripts on Python 3.10 and 3.12).
- Re-ran on 22 December 2026: 16 of 16 tests pass; emission and retarget outputs identical to the
  recorded ones; simulability timings vary with machine load and remain indicative only.

## 21 December 2026 (repository release prep)

- `PAPER.md`: adds the dated note of 21 December 2026 from susylabs.com (approved validators operated by SusyLabs author blocks today; broader authoring arrives with spec 190; "sovereign Layer-1" means the QBC network runs as its own chain,
  governed and permissioned today). Text otherwise unchanged.
- Adds `SECURITY.md`, this changelog, a status line and a citation section; `CITATION.cff` updated.
- Re-ran the reproduction on 21 December 2026: 16 of 16 tests pass; emission and retarget outputs
  are identical to the recorded ones; simulability timings differ (machine under load) and remain
  indicative only.

## 10 December 2026

- Aligned to the paper revised in December 2026 (version 6 to 8 forks, live values read
  9 December 2026). Evidence re-run and recorded in `evidence/`.

## 3 July 2026

- Paper first published at https://susylabs.com/papers/vqe-useful-work-consensus.
