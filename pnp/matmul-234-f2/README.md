# Matrix-multiplication tensor rank over F₂: ⟨2,3,4⟩ → ⟨2,4,4⟩

Status date: 2026-11-28. Folder: `pnp/matmul-234-f2/` (branch `matmul-234-f2`, not pushed).

## TL;DR

| item | status |
|---|---|
| Original target: R_F₂(⟨2,3,4⟩) ∈ {19, 20} | **Already settled in 2026: = 20** (three independent preprints, see §1). So we switched targets, as the task instructed. |
| New target: R_F₂(⟨2,4,4⟩) ∈ {25, 26} | **Still open.** Not solved here. |
| New rigorous results (hand proofs, §3) | Lemma 1 (no tight row restriction), Lemma 2 (every row restriction has excess ≥ 2). Corollary: any decomposition of ⟨2,4,4⟩ of length ≤ 25 has **≥ 4 rank-2 first factors** and **≥ 4 rank-2 third factors**, and every row direction occurs at most 7 times. The same lemmas give a two-line replacement for the last step of D'Ambrosio's ⟨2,3,4⟩ proof (§3.4). |
| Reduction (§3.5) | If R_F₂(T\|_{ker U₀}) ≥ 25 for **one** rank-2 form U₀, then R_F₂(⟨2,4,4⟩) = 26. We do not know whether this premise is true. |
| Sanity checks | The lemma bounds were checked on 49 explicit optimal or near-optimal schemes of ⟨2,2,3⟩, ⟨2,2,4⟩, ⟨2,3,3⟩, ⟨2,3,4⟩ and ⟨2,4,4⟩: 0 violations, and the bounds are attained (`lb/validate.py`). |
| Upper-bound search | Flip graph for ⟨2,4,4⟩ (4 × 2.5 h): best found 26, no 25 (§4). |
| SAT calibration | Even with the lemmas and cube splitting, ⟨2,2,3⟩ at r = 10 needs minutes to ≥ 45 min per cube. Direct SAT for ⟨2,4,4⟩ at r = 25 is hopeless (§5). |

## 1. Literature check: ⟨2,3,4⟩ is settled

- **J. Yang**, arXiv:2609.14393 (v3, 2026-10-12), *New lower bounds on tensor rank of (n,2,m) matrix multiplication with GPT-6*.
  - Over arbitrary fields: R(⟨3,2,m⟩) ≥ ⌈(24m+2)/5⌉.
  - The paper states explicitly that "R(⟨3,2,4⟩) = 20".
  - Theorem 2 gives R(⟨n,2,m⟩) ≥ (n+2)m + n − 3, hence **R(⟨4,2,4⟩) ≥ 25** over every field, including F₂: a decomposition over F₂ is also one over the algebraic closure.
- **Tsyganov, Parkina, Samsonov, Rakhuba**, arXiv:2609.22054: R(⟨3,2,m⟩) > 24m/5 over any field, verified in Lean 4. At m = 4 this gives ≥ 20.
- **I. D'Ambrosio**, Zenodo 10.5281/zenodo.21895176 (2026-08-11), *The Exact F₂-Rank of 2×3 by 3×4 Matrix Multiplication*. Uses Wang's capacities, a SAT/DRAT/LRAT profile classification and row-restriction lemmas.
- **Wang**, arXiv:2603.07280 v11, Table 3: ⟨2,3,4⟩ has LB 19, UB 20. The table predates the papers above.

**Next open small format: ⟨2,4,4⟩ over F₂.**
- Lower bound 25 (Yang). Over F₂, Wang's own framework only reaches 22; see the GitHub PR Justus42/matmul-rank-n2m#35.
- Upper bound 26 (Hopcroft–Kerr ⌈(3·16+4)/2⌉ = 26; our flip graph also finds 26).
- No source claiming 26 (or a rank-25 scheme) was found as of 2026-11-28.

## 2. Conventions

- T = Σ_{i≤2, j≤m, k≤p} a_ij ⊗ b_jk ⊗ c_ik. As a trilinear form, T(X,Y,Z) = Σ X_ij Y_jk Z_ik = ⟨XY, Z⟩.
- A decomposition of length r is T = Σ_s U_s ⊗ V_s ⊗ W_s, where U_s ∈ F₂^{2×m}, V_s ∈ F₂^{m×p} and W_s ∈ F₂^{2×p}.
- If r = R(T), all factors are nonzero.
- For x ∈ F₂²∖0 write u^x_s := xᵀU_s ∈ F₂^m and w^x_s := xᵀW_s ∈ F₂^p.
- x^⊥ is the unique nonzero vector with x·x^⊥ = 0 (01↔10, 11↔11).
- A rank-1 U = a⊗b is killed by exactly one x, namely x = a^⊥. A rank-2 U is killed by no x.
- **Substitution principle.** For a subspace 𝒳 of first arguments, #{s : U_s|_𝒳 ≠ 0} ≥ R(T|_𝒳). The same holds for third arguments.
- **Row restriction x.** Take X = x yᵀ. Then T(x yᵀ, Y, Z) = yᵀ Y (Zᵀx), which is ⟨1,m,p⟩ of rank mp; its Y-flattening is injective.
  - The active terms are I_x = {s : u^x_s ≠ 0}, with |I_x| = mp + e_x. We call e_x the excess.
  - Third-argument row restriction x′: Z = x′ζᵀ gives ((x′)ᵀX) Y ζ, also of rank mp. Its active terms are {s : w^{x′}_s ≠ 0}.
  - The map (X,Y,Z) ↦ (Z,Yᵀ,X) turns ⟨2,m,p⟩ into ⟨2,p,m⟩ and swaps the roles of U and W, so every lemma holds for W as well.

## 3. Rigorous results

### Lemma 1 (no tight row restriction)

**Statement.** If r < 2mp, then |I_x| ≥ mp + 1 for every x. The same holds for W.

**Proof.**
1. Suppose |I_x| = mp. The Y-flattening of the restricted tensor T_x has rank mp, and its image is R_x := F₂^m ⊗ H_x, where H_x := {x⊗c}.
2. That image is contained in span{u^x_s ⊗ W_s : s ∈ I_x}, which has at most mp elements. Hence every u^x_s ⊗ W_s lies in F₂^m ⊗ H_x.
3. Since u^x_s ≠ 0, this forces W_s = x ⊗ c_s, and so w^{x^⊥}_s = (x^⊥·x) c_s = 0.
4. Therefore all mp active terms vanish under the third-argument restriction x^⊥. That restriction also has rank mp, but at most r − mp < mp terms survive it. Contradiction. ∎

### Lemma 2 (excess ≥ 2)

**Statement.** If r < 2mp − min(m,p) + 1, then |I_x| ≥ mp + 2 for every x. The same holds for W.

**Proof.**
1. Suppose |I_x| = mp + 1.
2. The V_s (s ∈ I_x) span F₂^{m×p}, because the Y-flattening is injective. So L : F₂^{I_x} → F₂^{m×p}, e_s ↦ V_s, has a one-dimensional kernel ⟨λ⟩.
3. Projecting T_x onto the quotient by R_x gives Σ_s V_s ⊗ π(u^x_s ⊗ W_s) = 0.
4. The quotient map is π(u ⊗ W) = u ⊗ (x^⊥)ᵀW, because ker(W ↦ (x^⊥)ᵀW) = H_x.
5. From steps 2–4: u^x_s ⊗ w^{x^⊥}_s = λ_s z for a single fixed z.
6. Let N = {s ∈ I_x : w^{x^⊥}_s ≠ 0}. For s ∈ N the left side is nonzero, so λ_s = 1. Over F₂, equal nonzero pure tensors have equal factors, so every s ∈ N has u^x_s = β and w^{x^⊥}_s = γ for fixed β and γ.
7. Write z_W := #{s : w^{x^⊥}_s = 0}.
   - (i) |N| ≥ mp + 1 − z_W.
   - (ii) Restrict X to {x yᵀ : y ⊥ β}. This is ⟨1, m−1, p⟩, of rank (m−1)p. The killed terms are exactly those with u^x ∈ {0, β}, so #{s : u^x_s = β} ≤ r − (m−1)p − (r − mp − 1) = p + 1.
   - (iii) Restrict Z to {x^⊥ζᵀ : ζ ⊥ γ}. This is ⟨1, m, p−1⟩. It gives #{s : w^{x^⊥}_s = γ} ≤ r − m(p−1) − z_W.
8. By Lemma 1 for W, z_W ≤ r − mp − 1.
   - Combining (i), (ii) and this bound gives r ≥ 2mp − p + 1.
   - Combining (i) and (iii) gives r ≥ 2mp − m + 1.
9. Both inequalities must hold, which contradicts the hypothesis. ∎

### 3.3 Corollary for ⟨2,4,4⟩ (m = p = 4, mp = 16)

**Statement.** Let r ≤ 28 and let T = Σ_{s≤r} U_s⊗V_s⊗W_s have all factors nonzero. Then:
- #{s : u^x_s = 0} ≤ r − 18 and #{s : w^x_s = 0} ≤ r − 18 for each x.
- Let k (resp. k′) be the number of rank-2 U_s (resp. W_s). Since Σ_x #{u^x_s = 0} = r − k, we get **k ≥ 54 − 2r**, and the same for k′.
- For r = 25: every row direction occurs at most 7 times, k ≥ 4 and k′ ≥ 4.

### 3.4 Remark on ⟨2,3,4⟩ (independent cross-check)

- For m = 3, p = 4 and r = 19, Lemma 1 gives #{u^x = 0} ≤ 6 and Lemma 2 gives ≤ 5.
- D'Ambrosio's certified classification (Prop. 4, from Wang's capacities) leaves the profiles (7,7,5), (7,6,6), and (6,6,6) with one rank-2 factor.
- **Every one of these has a direction of multiplicity ≥ 6, so Lemma 2 excludes all of them at once.** Equivalently, Lemma 2 forces k ≥ 36 + 6 − 38 = 4, while Prop. 4 says k ≤ 1.
- This replaces their §5 by a different argument and is an independent cross-check of the final step. (The classification step still relies on Wang's capacities and their certificate.)

### 3.5 Reduction (sufficient condition; premise unknown)

**Statement.** Let U₀ be any rank-2 2×4 form and T₀ := T|_{ker U₀}, a 7×16×8 tensor. If R_F₂(T₀) ≥ 25, then R_F₂(⟨2,4,4⟩) = 26.

**Proof.**
1. A minimal decomposition of length ≤ 25 has a rank-2 U_s by §3.3.
2. The symmetry X ↦ PXQ acts on forms by U ↦ PᵀUQᵀ, which is transitive on rank-2 forms. So R(T|_{ker U_s}) = R(T₀).
3. Restricting the decomposition to ker U_s kills term s, so R(T|_{ker U_s}) ≤ 24, contradicting the premise. ∎

**What we know about the premise.**
- R(T₀) ≤ 25, because rank-26 schemes contain rank-2 first factors.
- Whether R(T₀) ≥ 25 holds is open. Our generic flip graph (`lb/flipgen.cpp`) did not find 24 for T₀ in 3 × 150 s.
- That flip graph also failed to reach the known value 24 for a rank-1 hyperplane, so this is **not evidence** either way.

### 3.6 Independent computer-checked proof of R_F₂(⟨2,3,4⟩) ≥ 20 (and of the smaller cases)

We built a SAT pipeline (`lb/enc2.py`, flags `--lemma 2 --cap`) whose UNSAT certificates were all **checked with drat-trim**. It reproves the whole chain using only:
- flattening ranks R(⟨1,a,b⟩) = ab and R(⟨2,1,b⟩) = 2b;
- Lemmas 1–2;
- the bounds proved by earlier steps of the chain itself.

| format, r | cubes | all UNSAT | DRAT verified | max solve time | lower bounds used in capacities |
|---|---|---|---|---|---|
| ⟨2,2,2⟩, 6 | 1 | yes | 1/1 | 0 s | flattening only |
| ⟨2,2,3⟩, 10 | 10 | yes | 10/10 | 1 s | + ⟨2,2,2⟩ ≥ 7 |
| ⟨2,2,4⟩, 13 | 20 | yes | 20/20 | 1 s | + ⟨2,2,3⟩ ≥ 11 |
| ⟨2,3,3⟩, 14 | 20 | yes | 20/20 | 0 s | + ⟨2,2,3⟩ ≥ 11 |
| **⟨2,3,4⟩, 19** | 56 | yes | 56/56 | 1 s | + ⟨2,2,4⟩ ≥ 14, ⟨2,3,3⟩ ≥ 15 |

So R_F₂(⟨2,3,4⟩) ≥ 20. With the Hopcroft–Kerr 20-term scheme (and our flip-graph schemes, verified by expansion), it equals 20. This is an independent route to the 2026 result.

**What the CNF asserts for a cube (n₁,n₂,n₃,k).** There exist r terms with nonzero factors such that:
- the Brent equations hold (Tseitin AND, chunked XOR);
- the first n₁ terms have U = e₁⊗b, the next n₂ have U = e₂⊗b, the next n₃ have U = (1,1)⊗b, and the last k have rank U = 2;
- terms are strictly lex-increasing inside each group;
- `--lemma 2`: #{s : xᵀU_s = 0} ≤ r − mp − 2 and #{s : xᵀW_s = 0} ≤ r − mp − 2 for each x;
- `--cap` (all instances of the substitution principle):
  - #{s : xᵀU_s ∈ P} ≤ r − (m − dim P)p;
  - #{s : xᵀW_s ∈ Q} ≤ r − m(p − dim Q);
  - **two-sided capacities**: #{s : rowsp U_s ⊆ P or rowsp W_s ⊆ Q} ≤ r − R(⟨2, m − dim P, p − dim Q⟩). These restrict both the first and third arguments, to F₂²⊗P^⊥ and F₂²⊗Q^⊥.

**Exhaustiveness.**
- If R(T) ≤ r, there is a decomposition of length exactly r with nonzero factors and pairwise distinct terms. Take a minimal one and split terms u⊗v⊗w = u⊗v⊗w₁ + u⊗v⊗w₂ with fresh w₁ until the length is r.
- Lemmas 1–2 and the capacities hold for every decomposition with nonzero factors; minimality is not used.
- Every rank-1 U has one of the three directions. GL₂(F₂) ≅ S₃ permutes the directions, and all constraint families are GL₂-invariant, so we may assume n₁ ≥ n₂ ≥ n₃. Lemma 2 gives n_a ≤ r − mp − 2.
- `lb/cubes.py` lists all such tuples.

**Encoder checks.**
- `lb/unit_test.py` plugs known valid schemes into the full CNF as unit clauses: ⟨2,3,4⟩ r = 20, ⟨2,3,3⟩ r = 15, ⟨2,2,3⟩ r = 11. All are SAT.
- At r = 11 for ⟨2,2,3⟩ the solver finds models, and `lb/decode.py` decodes them into decompositions verified by expansion.

**Ablation (⟨2,3,4⟩, r = 19, relaxation without the Brent equations, `--nobrent`).**
- All cubes UNSAT with the two-sided capacities, with or without Lemma 2.
- All cubes SAT with one-sided (Wang-style) capacities only, with or without Lemma 2.
- So the decisive new ingredient is the **two-sided capacity**. It is a pure counting argument and needs no search over the V factors.
- Without capacities, plain SAT on ⟨2,2,3⟩ r = 10 had not finished after 36 min. With Lemma 2 cubes only, the hardest cube took 1007 s; with capacities, every cube takes ≤ 1 s.

**⟨2,4,4⟩, r = 25, same relaxation.**
- 41 of the first 41 cubes finished are **SAT**, i.e. counting alone does not suffice.
- Adding the joint row–row capacities (`--rowrow`, about 2.2·10⁷ clauses) still leaves cube (7,7,6,5) SAT.
- So ⟨2,4,4⟩ needs the full Brent equations, which are hard (§5).

Proof files are not committed: CNF total ≈ 1.0 GB, DRAT ≈ 54 MB. They regenerate deterministically. Per-cube SHA-256 prefixes and sizes are in `lb/runs/p2*/proofcheck.txt`.

## 4. Upper-bound search (heuristic, no claim)

- `flipgraph.cpp` is a flip-graph random walk with reductions and plus-transitions. Every reported scheme is verified by full expansion.
- ⟨2,4,4⟩, target 25: 4 seeds × 9000 s gave best rank 26. See `runs/244_seed*.out` and the log below.
- Kauers–Moosbauer-type searches in the literature also stop at 26 over F₂. A rank-25 scheme is not expected.

## 5. SAT pipeline and calibration

- `lb/enc2.py` encodes the Brent equations (Tseitin AND and chunked XOR) together with:
  - a U-profile cube (n₁, n₂, n₃, k): terms grouped by the type of their first factor;
  - lexicographic order within groups (sound, since a minimal decomposition has distinct terms);
  - `--lemma 2`: the Lemma 2 cardinality bounds;
  - `--cap`: substitution capacities from known ranks of ⟨1,a,b⟩ and ⟨2,a,b⟩.
- Cube lists come from `lb/cubes.py`, with n_a ≤ r − mp − 2 by Lemma 2 and n₁ ≥ n₂ ≥ n₃ by GL₂ symmetry. Solver: kissat (git HEAD, built in `ext/`).
- Calibration on ⟨2,2,3⟩, r = 10 (the known answer is UNSAT; HK 1971):
  - Without cubes or lemmas: still running after 33 min, then stopped.
  - With Lemma 2 cubes: 8 of 10 cubes UNSAT in 2–589 s; the 2 hardest cubes appear in the results log below.
- ⟨2,4,4⟩ at r = 25 has about 5× more variables and 2048 cubic XOR equations. Extrapolating, direct SAT is many orders of magnitude out of reach.
- A Tomar-style pipeline (orbit enumeration plus custom completion search, about 5·10⁵ vCPU·h for ⟨3,3,3⟩) would be needed, unless new mathematics (e.g. a proof that k ≤ 3) closes the gap.

## 6. Reproduce

```
cd pnp/matmul-234-f2
python3 -m venv .venv && .venv/bin/pip install python-sat pypdf
(cd ext && git clone https://github.com/arminbiere/kissat && cd kissat && ./configure && make)
clang++ -O3 -o flipgraph flipgraph.cpp
./flipgraph 2 4 4 26 120 7 3000000            # finds a verified rank-26 scheme
cd lb && ../.venv/bin/python validate.py ../runs/val/*.txt ../runs/244_r26_*.txt   # lemma checks
./runcubes.sh 2 3 10 2 t223_l2 "--lemma 2" 8 600                                  # SAT calibration
```

`ext/`, `.venv/`, `lb/cnf/` and `*.drat` are git-ignored; no proof files are committed.

## 7. What is proved vs. heuristic

- **Proved (by hand, above):** Lemmas 1–2, Corollary 3.3, Remark 3.4 (conditional only on D'Ambrosio's Prop. 4), and Reduction 3.5 as an implication.
- **Cited, not re-verified here:** R(⟨2,3,4⟩) = 20 (Yang; Tsyganov et al.; D'Ambrosio) and R(⟨2,4,4⟩) ≥ 25 (Yang).
- **Heuristic only:** flip-graph failure to find 25; the flipgen probe of T₀; the SAT timing extrapolation.
- **Not achieved:** a proof that R_F₂(⟨2,4,4⟩) = 26, or a rank-25 scheme.

## Run log
(appended below)
