import Mathlib

/-!
# Basic graph invariants

Self-contained copies of the definitions used by
`google-deepmind/formal-conjectures` (`FormalConjecturesForMathlib/Combinatorics/SimpleGraph`),
so that our statements are literally the same as theirs.
-/

namespace ConjectureHunt

open SimpleGraph Finset

variable {α : Type*} [Fintype α] [DecidableEq α]

/-- `M` is a matching of `G`: every element is an edge of `G` and distinct elements
share no vertex. -/
def IsEdgeMatching (G : SimpleGraph α) (M : Finset (Sym2 α)) : Prop :=
  (∀ e ∈ M, e ∈ G.edgeSet) ∧
    ∀ e₁ ∈ M, ∀ e₂ ∈ M, e₁ = e₂ ∨ ∀ v : α, ¬ (v ∈ e₁ ∧ v ∈ e₂)

/-- A matching is maximal if no edge of `G` can be added to it. -/
def IsMaximalEdgeMatching (G : SimpleGraph α) (M : Finset (Sym2 α)) : Prop :=
  IsEdgeMatching G M ∧ ∀ e ∈ G.edgeSet, e ∉ M → ¬ IsEdgeMatching G (insert e M)

/-- The saturation number `μ*(G)`: the minimum size of a maximal matching. -/
noncomputable def saturationNumber (G : SimpleGraph α) : ℕ :=
  sInf {n | ∃ M : Finset (Sym2 α), IsMaximalEdgeMatching G M ∧ M.card = n}

/-- The harmonic index `H(G) = ∑_{uv ∈ E(G)} 2 / (deg u + deg v)`. -/
def harmonicIndex (G : SimpleGraph α) [DecidableRel G.Adj] : ℚ :=
  ∑ e ∈ G.edgeFinset,
    e.lift ⟨fun u v => (2 : ℚ) / ((G.degree u : ℚ) + (G.degree v : ℚ)),
      fun u v => by simp only [add_comm]⟩

/-- Summing a function of edges over darts counts every edge twice. -/
theorem sum_darts_eq_two_mul_sum_edges (G : SimpleGraph α) [DecidableRel G.Adj]
    (g : Sym2 α → ℚ) :
    ∑ d : G.Dart, g d.edge = 2 * ∑ e ∈ G.edgeFinset, g e := by
  rw [← Finset.sum_fiberwise_of_maps_to (g := fun d : G.Dart => d.edge)
    (t := G.edgeFinset) (fun d _ => by simp)]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun e he => ?_
  rw [Finset.sum_congr rfl (g := fun _ => g e) (fun d hd => by
    rw [(Finset.mem_filter.1 hd).2])]
  rw [Finset.sum_const, G.dart_edge_fiber_card e (by simpa using he)]
  simp

/-- Summing over darts = summing over (vertex, neighbour) pairs. -/
theorem sum_darts_eq_sum_neighbors (G : SimpleGraph α) [DecidableRel G.Adj]
    (f : α → α → ℚ) :
    ∑ d : G.Dart, f d.fst d.snd = ∑ v, ∑ w ∈ G.neighborFinset v, f v w := by
  rw [← Finset.sum_fiberwise_of_maps_to (g := fun d : G.Dart => d.fst)
    (t := Finset.univ) (fun _ _ => Finset.mem_univ _)]
  refine Finset.sum_congr rfl fun v _ => ?_
  refine (Finset.sum_bij (fun w hw => (⟨(v, w), (G.mem_neighborFinset v w).1 hw⟩ : G.Dart))
    ?_ ?_ ?_ ?_).symm
  · intro w hw
    simp
  · intro a ha b hb h
    have := congrArg (fun d : G.Dart => d.snd) h
    simpa using this
  · intro d hd
    have hv : d.fst = v := (Finset.mem_filter.1 hd).2
    refine ⟨d.snd, ?_, ?_⟩
    · rw [G.mem_neighborFinset, ← hv]
      exact d.adj
    · ext <;> simp [hv]
  · intro w hw
    rfl

end ConjectureHunt
