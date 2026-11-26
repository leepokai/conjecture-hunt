import ConjectureHunt.Defs

/-!
# TxGraffiti Conjecture 4 is false: the friendship graphs `F_k`, `k ≥ 4`

TxGraffiti Conjecture 4 (Davila–Brimkov–Pepper, arXiv:2507.17780) asserts
`μ*(G) ≤ H(G)` for every nontrivial connected graph, where `μ*` is the minimum size of a
maximal matching and `H` the harmonic index.

We show that the friendship (windmill) graph `F_k` — `k` triangles sharing one hub — has
`k ≤ μ*(F_k)` and `H(F_k) = k/2 + 2k/(k+1)`, so `μ*(F_k) - H(F_k) ≥ k/2 - 2k/(k+1) → ∞`.
Everything is checked by the Lean kernel; no `native_decide`, no `sorry`.
-/

namespace ConjectureHunt

open SimpleGraph Finset

/-- Vertices of `F_k`: `none` is the hub, `some (i, b)` is rim vertex `b` of triangle `i`. -/
abbrev FV (k : ℕ) := Option (Fin k × Bool)

/-- Adjacency of the friendship graph. -/
def fadj {k : ℕ} : FV k → FV k → Bool
  | none, none => false
  | none, some _ => true
  | some _, none => true
  | some (i, a), some (j, b) => decide (i = j) && (a != b)

/-- The friendship graph `F_k`. -/
def friendship (k : ℕ) : SimpleGraph (FV k) where
  Adj x y := fadj x y = true
  symm := ⟨by
    intro x y h
    rcases x with _ | ⟨i, a⟩ <;> rcases y with _ | ⟨j, b⟩ <;>
      simp only [fadj, Bool.and_eq_true, decide_eq_true_eq, bne_iff_ne, ne_eq] at h ⊢
    all_goals first | exact ⟨h.1.symm, fun e => h.2 e.symm⟩ | simp_all⟩
  loopless := ⟨by
    intro x h
    rcases x with _ | ⟨i, a⟩ <;> simp_all [fadj]⟩

instance (k : ℕ) : DecidableRel (friendship k).Adj := fun x y =>
  inferInstanceAs (Decidable (fadj x y = true))

@[simp] lemma friendship_adj {k : ℕ} (x y : FV k) : (friendship k).Adj x y ↔ fadj x y = true :=
  Iff.rfl

/-! ### Lower bound on the saturation number -/

theorem card_le_of_isMaximal {k : ℕ} (M : Finset (Sym2 (FV k)))
    (hM : IsMaximalEdgeMatching (friendship k) M) : k ≤ M.card := by
  have key : ∀ i : Fin k, ∃ e ∈ M, ∃ b : Bool, (some (i, b) : FV k) ∈ e := by
    intro i
    by_cases hr : s(some (i, false), some (i, true)) ∈ M
    · exact ⟨_, hr, false, Sym2.mem_mk_left _ _⟩
    · have hrE : s((some (i, false) : FV k), some (i, true)) ∈ (friendship k).edgeSet := by
        simp [fadj]
      have hnot := hM.2 _ hrE hr
      by_contra hcon
      push Not at hcon
      apply hnot
      refine ⟨?_, ?_⟩
      · intro e he
        rcases Finset.mem_insert.1 he with rfl | he
        · exact hrE
        · exact hM.1.1 e he
      · intro e₁ h₁ e₂ h₂
        rcases Finset.mem_insert.1 h₁ with rfl | h₁ <;>
          rcases Finset.mem_insert.1 h₂ with rfl | h₂
        · exact Or.inl rfl
        · refine Or.inr fun v ⟨hv1, hv2⟩ => ?_
          rcases Sym2.mem_iff.1 hv1 with rfl | rfl
          · exact hcon _ h₂ false hv2
          · exact hcon _ h₂ true hv2
        · refine Or.inr fun v ⟨hv1, hv2⟩ => ?_
          rcases Sym2.mem_iff.1 hv2 with rfl | rfl
          · exact hcon _ h₁ false hv1
          · exact hcon _ h₁ true hv1
        · exact hM.1.2 e₁ h₁ e₂ h₂
  choose f hfM b hb using key
  have hinj : Function.Injective f := by
    intro i j hij
    have h1 := hb i
    have h2 := hb j
    rw [hij] at h1
    have hE := hM.1.1 _ (hfM j)
    by_cases heq : (some (i, b i) : FV k) = some (j, b j)
    · simp only [Option.some.injEq, Prod.mk.injEq] at heq
      exact heq.1
    · have hfj : f j = s(some (i, b i), some (j, b j)) := (Sym2.mem_and_mem_iff heq).1 ⟨h1, h2⟩
      rw [hfj, SimpleGraph.mem_edgeSet, friendship_adj] at hE
      simp only [fadj, Bool.and_eq_true, decide_eq_true_eq] at hE
      exact hE.1
  calc k = (Finset.univ : Finset (Fin k)).card := by simp
    _ ≤ M.card := Finset.card_le_card_of_injOn f (fun i _ => hfM i) hinj.injOn

/-- The `k` rim edges form a maximal matching. -/
def rimMatching (k : ℕ) : Finset (Sym2 (FV k)) :=
  Finset.univ.image fun i : Fin k => s(some (i, false), some (i, true))

theorem rimMatching_card (k : ℕ) : (rimMatching k).card = k := by
  rw [rimMatching, Finset.card_image_of_injective]
  · simp
  · intro i j h
    simp only [Sym2.eq_iff, Option.some.injEq, Prod.mk.injEq] at h
    rcases h with h | h <;> simp_all

theorem rimMatching_isMaximal (k : ℕ) : IsMaximalEdgeMatching (friendship k) (rimMatching k) := by
  have hmatch : IsEdgeMatching (friendship k) (rimMatching k) := by
    refine ⟨?_, ?_⟩
    · intro e he
      obtain ⟨i, -, rfl⟩ := Finset.mem_image.1 he
      simp [fadj]
    · intro e₁ h₁ e₂ h₂
      obtain ⟨i, -, rfl⟩ := Finset.mem_image.1 h₁
      obtain ⟨j, -, rfl⟩ := Finset.mem_image.1 h₂
      by_cases hij : i = j
      · exact Or.inl (by rw [hij])
      · refine Or.inr fun v ⟨hv1, hv2⟩ => ?_
        simp only [Sym2.mem_iff] at hv1 hv2
        rcases hv1 with rfl | rfl <;> rcases hv2 with h | h <;> simp_all
  refine ⟨hmatch, ?_⟩
  intro e he hnot hins
  induction e using Sym2.ind with
  | h x y =>
    rw [SimpleGraph.mem_edgeSet, friendship_adj] at he
    -- the rim vertex of `e` lies on some rim edge `r ≠ e`
    have : ∃ i : Fin k, ∃ c : Bool, (some (i, c) = x ∨ some (i, c) = y) ∧
        s(some (i, false), some (i, true)) ≠ s(x, y) := by
      rcases x with _ | ⟨i, a⟩ <;> rcases y with _ | ⟨j, c⟩
      · simp [fadj] at he
      · refine ⟨j, c, Or.inr rfl, ?_⟩
        simp
      · refine ⟨i, a, Or.inl rfl, ?_⟩
        simp
      · exfalso
        simp only [fadj, Bool.and_eq_true, decide_eq_true_eq, bne_iff_ne, ne_eq] at he
        obtain ⟨rfl, hac⟩ := he
        apply hnot
        refine Finset.mem_image.2 ⟨i, Finset.mem_univ _, ?_⟩
        cases a <;> cases c <;> simp_all [Sym2.eq_swap]
    obtain ⟨i, c, hxy, hne⟩ := this
    have hr : s((some (i, false) : FV k), some (i, true)) ∈ insert s(x, y) (rimMatching k) :=
      Finset.mem_insert_of_mem (Finset.mem_image.2 ⟨i, Finset.mem_univ _, rfl⟩)
    rcases hins.2 _ hr _ (Finset.mem_insert_self _ _) with h | h
    · exact hne h
    · apply h (some (i, c))
      refine ⟨?_, ?_⟩
      · cases c <;> simp
      · rcases hxy with h' | h' <;> rw [← h'] <;> simp

theorem saturationNumber_friendship (k : ℕ) : saturationNumber (friendship k) = k := by
  apply le_antisymm
  · exact Nat.sInf_le ⟨rimMatching k, rimMatching_isMaximal k, rimMatching_card k⟩
  · exact le_csInf ⟨k, rimMatching k, rimMatching_isMaximal k, rimMatching_card k⟩
      (fun n ⟨M, hM, hc⟩ => hc ▸ card_le_of_isMaximal M hM)

/-! ### The harmonic index -/

lemma degree_hub (k : ℕ) : (friendship k).degree none = 2 * k := by
  rw [← SimpleGraph.card_neighborFinset_eq_degree, SimpleGraph.neighborFinset_eq_filter,
    Finset.card_filter, Fintype.sum_option]
  simp [fadj, mul_comm]

lemma degree_rim {k : ℕ} (i : Fin k) (a : Bool) : (friendship k).degree (some (i, a)) = 2 := by
  rw [← SimpleGraph.card_neighborFinset_eq_degree, SimpleGraph.neighborFinset_eq_filter,
    Finset.card_filter, Fintype.sum_option]
  simp only [friendship_adj, fadj, Fintype.sum_prod_type, Fintype.sum_bool]
  cases a <;> simp [Finset.sum_ite_eq]

theorem harmonicIndex_friendship (k : ℕ) :
    harmonicIndex (friendship k) = k / 2 + 2 * k / (k + 1) := by
  let G := friendship k
  let F : FV k → FV k → ℚ := fun u v => 2 / ((G.degree u : ℚ) + G.degree v)
  have h2 := sum_darts_eq_two_mul_sum_edges G
    (fun e => e.lift ⟨F, fun u v => by simp only [F, add_comm]⟩)
  have hd := sum_darts_eq_sum_neighbors G F
  have hlift : ∀ d : G.Dart,
      (d.edge.lift ⟨F, fun u v => by simp only [F, add_comm]⟩) = F d.fst d.snd := by
    intro d
    rfl
  simp only [hlift] at h2
  rw [hd] at h2
  have hH : harmonicIndex G = (∑ v, ∑ w ∈ G.neighborFinset v, F v w) / 2 := by
    rw [h2, harmonicIndex]
    ring
  rw [hH]
  simp only [G, F, SimpleGraph.neighborFinset_eq_filter, Finset.sum_filter, Fintype.sum_option,
    Fintype.sum_prod_type, Fintype.sum_bool, degree_hub, degree_rim, friendship_adj, fadj]
  simp [Finset.sum_ite_eq]
  have hk : (k : ℚ) + 1 ≠ 0 := by positivity
  field_simp
  ring

/-! ### The refutation -/

theorem friendship_connected (k : ℕ) : (friendship k).Connected := by
  rw [SimpleGraph.connected_iff_exists_forall_reachable]
  refine ⟨none, fun w => ?_⟩
  rcases w with _ | p
  · exact SimpleGraph.Reachable.refl _
  · exact SimpleGraph.Adj.reachable (by simp [fadj])

/-- For every `k`, `μ*(F_k) - H(F_k) = k/2 - 2k/(k+1)`, which is positive for `k ≥ 4`
and tends to infinity. -/
theorem saturation_sub_harmonic_friendship (k : ℕ) :
    (saturationNumber (friendship k) : ℚ) - harmonicIndex (friendship k)
      = k / 2 - 2 * k / (k + 1) := by
  rw [saturationNumber_friendship, harmonicIndex_friendship]
  ring

theorem friendship_counterexample {k : ℕ} (hk : 4 ≤ k) :
    harmonicIndex (friendship k) < saturationNumber (friendship k) := by
  rw [saturationNumber_friendship, harmonicIndex_friendship]
  have hk' : (4 : ℚ) ≤ k := by exact_mod_cast hk
  rw [div_add_div _ _ (by norm_num) (by positivity), div_lt_iff₀ (by positivity)]
  nlinarith

/-- The gap is unbounded: for every `C` there is a connected graph with `μ* - H > C`. -/
theorem saturation_sub_harmonic_unbounded (C : ℚ) :
    ∃ k : ℕ, C < (saturationNumber (friendship k) : ℚ) - harmonicIndex (friendship k) := by
  obtain ⟨n, hn⟩ := exists_nat_gt (2 * C + 4)
  refine ⟨n, ?_⟩
  rw [saturation_sub_harmonic_friendship]
  have hpos : (0 : ℚ) < n + 1 := by positivity
  have : 2 * (n : ℚ) / (n + 1) < 2 := by
    rw [div_lt_iff₀ hpos]; linarith
  linarith

/-- **TxGraffiti Conjecture 4 is false.** (Same statement as
`Arxiv.«2507.17780».tx_graffiti_conjecture_4` in google-deepmind/formal-conjectures.) -/
theorem tx_graffiti_conjecture_4_false :
    ¬ ∀ (V : Type) [Fintype V] [DecidableEq V] [Nontrivial V] (G : SimpleGraph V)
      [DecidableRel G.Adj] (_hConn : G.Connected),
      (saturationNumber G : ℚ) ≤ harmonicIndex G := by
  intro h
  have := h (FV 4) (friendship 4) (friendship_connected 4)
  exact absurd this (not_le.2 (friendship_counterexample le_rfl))

end ConjectureHunt

#print axioms ConjectureHunt.tx_graffiti_conjecture_4_false
#print axioms ConjectureHunt.saturation_sub_harmonic_unbounded
