# ai-math-survey

A side survey (2026-11-28) of "AI-automatable" math/physics problems: problems where a finite
computation can settle or test something. Results are **verified computations or
reproductions of known results. No open problem was solved here.**

`report.html` is a self-contained summary (made by `make_report.py` from the JSON files below).

## 1. Erdős #993: unimodality of independence polynomials of trees (`erdos993/`)

Conjecture (Alavi–Malde–Schwenk–Erdős, 1987): the independence sequence of every tree is unimodal.
Still open in general.

**What we verified (exact integer computation, exhaustive):** every tree on **N ≤ 32** vertices
has a unimodal independence polynomial.

- Method: root each tree at a centroid; with `j` = size of the largest branch, the tree is a root +
  one rooted tree on `j` vertices + a rooted forest whose components have size ≤ `j`.
  `precompute.py` builds deduplicated sets of polynomial pairs for these pieces
  (`data_N.bin`, not committed: large and regenerable); `check993.cpp` multiplies all
  combinations in exact 64-bit arithmetic (128-bit for the log-concavity test) and checks
  unimodality and log-concavity. Combinations are checked per distinct polynomial pair,
  so the number of "checks" is at least the number of trees.
- Checks at N = 32: 1.32 × 10¹¹ (≈ 30 min on 12 threads). See `results/runlog.txt`, `results/check_N.json`.
- Independent cross-check: `brute993.cpp` enumerates every free tree (WROM algorithm) and computes
  each polynomial separately. For n = 26 (279,793,450 trees) and n = 27 (751,065,460 trees) the
  tree counts match OEIS A000055, and no non-unimodal tree was found. `bruteforce_check.py` cross-checks the DP
  against networkx for n ≤ 14.
- Side result, log-concavity (a stronger property that is known to fail for trees): number of distinct
  **non-log-concave** polynomials by N: 26: 2, 27: 0, 28: 19, 29: 7, 30: 121, 31: 159, 32: 920.
  The 2 at n = 26 match Kadrawi et al. Non-log-concave trees also exist at n = 29
  (7 distinct polynomials, listed in `results/check_29.json`); the AI search of Ramos–Sun did not report them.

Honest scope: earlier literature verifies unimodality up to about 29 vertices. Our run extends the
exhaustive check to 32. That is more evidence, not a proof.

Reproduce:
```bash
cd erdos993
python3 precompute.py 28 2> results/pre_28.log        # writes data_28.bin
g++ -O3 -std=c++17 -pthread check993.cpp -o check993
./check993 data_28.bin 12 > results/check_28.json     # 12 = threads
g++ -O3 -std=c++17 brute993.cpp -o brute993 && ./brute993 20   # independent cross-check
```

## 2. Spin-chain integrability screen (`spinchain/`)

`reshetikhin.py`: symbolic (sympy) Reshetikhin-condition test for nearest-neighbour spin-½
Hamiltonians with parameters. A Gröbner basis of the conditions gives the candidate integrable
locus. **Blind spot found:** when the field term commutes with the bulk Hamiltonian (e.g.
XXZ + `hz`, which is integrable), the test wrongly reports "not integrable".
`local_charges.py` fixes this with a numerical check for a genuine 3-local conserved charge
(nullity / rank of the commutator map on L = 6, 7 sites); its verdicts agree with the
known classifications on all test cases.
**Only known results were reproduced.** The "exploratory" families turned out to be rotated or
known integrable models.

```bash
cd spinchain
python3 reshetikhin.py      # needs sympy; writes reshetikhin_results.json
python3 local_charges.py    # needs numpy; writes local_charge_results.json
```

## 3. Schur numbers via SAT (`sat_constructions/`)

`schur_sat.py` (python-sat, CaDiCaL): builds a sum-free 4-colouring of {1..44}, which confirms
S(4) ≥ 44, and a weakly sum-free 4-colouring of {1..66}, which confirms WS(4) ≥ 66.
Both partitions are in `schur_results.json`. A plain-Python checker, separate from the solver, re-verifies each one (`verify()` in the script). n = 45 is
reported UNSAT in ~15 s. That matches the known value S(4) = 44, but **no proof certificate
(DRAT) was produced**, so treat the UNSAT result as unverified. All of these values are known results.

```bash
cd sat_constructions && python3 schur_sat.py   # needs python-sat; writes schur_results.json
```

## Environment

Python 3 with `sympy numpy python-sat networkx`; a C++17 compiler with `__int128` support (gcc/clang).
