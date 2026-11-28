# conjecture-hunt

Hunting computer-checkable counterexamples to open graph-theory conjectures, then proving the
result in **Lean 4 + Mathlib** with kernel-checked proofs (no `sorry`, no `native_decide`).

## Headline

**TxGraffiti Conjecture 4 is false, and the gap is unbounded.**

> Conjecture (TxGraffiti, 2023; listed as open in Davila–Brimkov–Pepper,
> [arXiv:2507.17780](https://arxiv.org/abs/2507.17780)):
> every nontrivial connected graph satisfies `μ*(G) ≤ H(G)`,
> where `μ*` is the minimum size of a maximal matching and `H(G) = Σ_{uv∈E} 2/(deg u + deg v)`
> is the harmonic index.

The friendship graph `F_k` (k triangles sharing a hub) has

```
μ*(F_k) = k,     H(F_k) = k/2 + 2k/(k+1),     μ*(F_k) − H(F_k) = k/2 − 2k/(k+1) → ∞
```

so `F_4` (9 vertices, `μ* = 4 > 18/5 = H`) is a counterexample, as is every `F_k`, `k ≥ 4`.
Our exhaustive search over all connected graphs on ≤ 9 vertices
finds none on ≤ 8 vertices and exactly 8 on 9 vertices (F₄ among them) (see `search/out/n9.txt`).

Lean ([`ConjectureHunt/Friendship.lean`](ConjectureHunt/Friendship.lean)):

```lean
theorem saturationNumber_friendship (k : ℕ) : saturationNumber (friendship k) = k
theorem harmonicIndex_friendship (k : ℕ) :
    harmonicIndex (friendship k) = k / 2 + 2 * k / (k + 1)
theorem saturation_sub_harmonic_unbounded (C : ℚ) :
    ∃ k, C < (saturationNumber (friendship k) : ℚ) - harmonicIndex (friendship k)
theorem tx_graffiti_conjecture_4_false :
    ¬ ∀ (V : Type) [Fintype V] [DecidableEq V] [Nontrivial V] (G : SimpleGraph V)
      [DecidableRel G.Adj] (_hConn : G.Connected),
      (saturationNumber G : ℚ) ≤ harmonicIndex G
```

```
'tx_graffiti_conjecture_4_false' depends on axioms: [propext, Classical.choice, Quot.sound]
```

The definitions in [`Defs.lean`](ConjectureHunt/Defs.lean) are copied verbatim from
[google-deepmind/formal-conjectures](https://github.com/google-deepmind/formal-conjectures),
so the final theorem is literally the negation of their `tx_graffiti_conjecture_4` statement.

### Honest priority note

We found this independently by brute force, but **it is not new**: the conjecture was already
refuted in 2026 by T. Bıyıkoğlu (MATCH Commun. Math. Comput. Chem. 96(3), 1097–1099) and by
C. Gupta ([arXiv:2606.15761](https://arxiv.org/abs/2606.15761)), who also gives `F_4` and the
windmill family; formal-conjectures contains a proof for `F_4` via `native_decide`.
What this repo adds is a **kernel-checked proof for the whole infinite family** `F_k`
(general `k`, exact values of `μ*` and `H`, unbounded gap), with no reliance on the compiler.

## Everything we tried

| Problem | Status before | What we did | Result |
|---|---|---|---|
| TxGraffiti Conj. 1: `α ≥ (a+R)/Δ` | proved 2026 ([arXiv:2606.29553](https://arxiv.org/abs/2606.29553)) | all connected graphs n ≤ 10 (11.7M at n=10) | holds (only "failure" is K₂, excluded by Δ ≥ 2 in the corrected statement) |
| TxGraffiti Conj. 2: `Z ≤ α+1`, Δ ≤ 3 | refuted 2026 ([arXiv:2607.23664](https://arxiv.org/abs/2607.23664), 24 vertices) | all connected graphs n ≤ 10 (11.7M at n=10), all connected subcubic n ≤ 14 | no counterexample at these sizes (consistent) |
| **TxGraffiti Conj. 3: `i ≤ μ*`, r-regular** | **open** | all connected cubic n ≤ 20 (all 510,489 at n=20), 4-regular n ≤ 14, 5-regular n ≤ 12, 6-regular n ≤ 11; a short annealing + exact CP-SAT run on random 3/4/5-regular graphs (n = 24–30) | **no counterexample**; equality `i = μ*` occurs (e.g. K₃,₃), never `i > μ*` |
| **TxGraffiti Conj. 4: `μ* ≤ H`** | refuted 2026 | exhaustive n ≤ 9 | rediscovered `F_4`; **Lean proof for all `F_k`** |
| WOWII (Graffiti.pc) #40, 61, 72, 84, 96, 133*, 189, 199 | open in formal-conjectures | all 272,000+ connected graphs on n ≤ 9 (n = 10 aborted: ~100× more work) | no counterexample |

(*#133 was not run: its invariant `l(G)` was not pinned down.)

Negative results are still useful: they rule out small counterexamples for the open ones.

## Side survey: other finite-computation problems (`ai-math-survey/`)

This is separate from the graph-conjecture hunt. Details are in [`ai-math-survey/README.md`](ai-math-survey/README.md).
**No open problem is solved here.**

| Problem | What we did | Result |
|---|---|---|
| Erdős #993 (trees have unimodal independence polynomials), open | exact centroid-decomposition DP + C++ checker, independent brute-force enumerator for n = 26, 27 | **all trees on ≤ 32 vertices are unimodal**; non-log-concave trees counted per n (incl. 7 polys at n = 29) |
| Spin-½ chain integrability (Reshetikhin condition) | sympy Gröbner screen + numerical 3-local-charge test | reproduces known classifications; found and fixed a blind spot of the Gröbner screen (field commuting with H) |
| Schur numbers S(4) = 44, WS(4) ≥ 66 | SAT (CaDiCaL) + independent checker | known values reproduced; n = 45 UNSAT without a DRAT certificate |

## Layout

```
ConjectureHunt/Defs.lean        definitions (μ*, H, matchings) + dart-sum lemmas
ConjectureHunt/Friendship.lean  the F_k family and the refutation of Conjecture 4
search/inv.py                   bitmask graph invariants (α, i, μ*, Z, a, R, H)
search/check.py                 TxGraffiti Conjectures 1–4 over graph6 input
search/wow.py                   WOWII conjectures (induced forests/trees, path cover, Ham. path, …)
search/c3_anneal.py             annealing search for Conjecture 3 with exact CP-SAT evaluation
search/out/                     raw search logs
ai-math-survey/                 side survey: Erdős #993 trees, spin-chain integrability, Schur SAT
```

## Reproduce

```bash
# Lean (Lean 4.36.0 + Mathlib)
lake exe cache get && lake build

# search (needs nauty's geng)
uv venv .venv && uv pip install --python .venv/bin/python networkx ortools
cd search && geng -cq 9 | ../.venv/bin/python check.py 4     # finds the 8 counterexamples incl. F_4
```

---
Inspired by a post announcing a computer-found counterexample with a Lean-checked proof.
