import Mathlib.Tactic.Ring

theorem experiment_1 : ∀ x : Int, ((((((2 * x) + 3) * x) + 4) * x) + 5) = ((((2 * (x ^ 3)) + (3 * (x ^ 2))) + (4 * x)) + 5) := by
  intro x
  ring

theorem experiment_2 : ¬ (∀ x : Int, ((((((2 * x) + 3) * x) + 4) * x) + 5) = (((((2 * (x ^ 3)) + (3 * (x ^ 2))) + (4 * x)) + 5) + x)) := by
  intro h
  have bad := h 1
  revert bad
  decide

theorem experiment_3 : ∀ x : Int, ((x + 3) * (x - 3)) = ((x ^ 2) - 9) := by
  intro x
  ring

theorem experiment_4 : ¬ (∀ x : Int, ((x + 3) * (x - 3)) = (((x ^ 2) - 9) + (x * (x - 1)))) := by
  intro h
  have bad := h 2
  revert bad
  decide

theorem experiment_5 : ∀ x : Int, ((2 * ((2 * ((2 * x) + 1)) + 1)) + 1) = ((8 * x) + 7) := by
  intro x
  ring

theorem experiment_6 : ¬ (∀ x : Int, ((2 * ((2 * ((2 * x) + 1)) + 1)) + 1) = (((8 * x) + 7) + ((x * (x - 1)) * (x - 2)))) := by
  intro h
  have bad := h 3
  revert bad
  decide

theorem experiment_7 : ∀ x : Int, ((x + 1) * (((x ^ 2) - x) + 1)) = ((x ^ 3) + 1) := by
  intro x
  ring

theorem experiment_8 : ¬ (∀ x : Int, ((x + 1) * (((x ^ 2) - x) + 1)) = (((x ^ 3) + 1) + x)) := by
  intro h
  have bad := h 1
  revert bad
  decide

theorem experiment_9 : ∀ x : Int, ((3 * ((2 * x) - 1)) + 4) = ((6 * x) + 1) := by
  intro x
  ring

theorem experiment_10 : ¬ (∀ x : Int, ((3 * ((2 * x) - 1)) + 4) = (((6 * x) + 1) + (x * (x - 1)))) := by
  intro h
  have bad := h 2
  revert bad
  decide

theorem experiment_11 : ∀ x : Int, (((x + 2) ^ 2) + ((x - 2) ^ 2)) = ((2 * (x ^ 2)) + 8) := by
  intro x
  ring

theorem experiment_12 : ¬ (∀ x : Int, (((x + 2) ^ 2) + ((x - 2) ^ 2)) = (((2 * (x ^ 2)) + 8) + ((x * (x - 1)) * (x - 2)))) := by
  intro h
  have bad := h 3
  revert bad
  decide

theorem experiment_13 : ∀ x : Int, (((x + 1) ^ 3) - (x ^ 3)) = (((3 * (x ^ 2)) + (3 * x)) + 1) := by
  intro x
  ring

theorem experiment_14 : ¬ (∀ x : Int, (((x + 1) ^ 3) - (x ^ 3)) = ((((3 * (x ^ 2)) + (3 * x)) + 1) + x)) := by
  intro h
  have bad := h 1
  revert bad
  decide

theorem experiment_15 : ∀ x : Int, (((5 * x) + 2) ^ 2) = ((5 * ((5 * (x ^ 2)) + (4 * x))) + 4) := by
  intro x
  ring

theorem experiment_16 : ¬ (∀ x : Int, (((5 * x) + 2) ^ 2) = (((5 * ((5 * (x ^ 2)) + (4 * x))) + 4) + (x * (x - 1)))) := by
  intro h
  have bad := h 2
  revert bad
  decide

theorem experiment_17 : ∀ x : Int, ((x - 1) * (((1 + x) + (x ^ 2)) + (x ^ 3))) = ((x ^ 4) - 1) := by
  intro x
  ring

theorem experiment_18 : ¬ (∀ x : Int, ((x - 1) * (((1 + x) + (x ^ 2)) + (x ^ 3))) = (((x ^ 4) - 1) + ((x * (x - 1)) * (x - 2)))) := by
  intro h
  have bad := h 3
  revert bad
  decide

theorem experiment_19 : ∀ x : Int, (((x + 1) * x) + (x * (x - 1))) = (2 * (x ^ 2)) := by
  intro x
  ring

theorem experiment_20 : ¬ (∀ x : Int, (((x + 1) * x) + (x * (x - 1))) = ((2 * (x ^ 2)) + x)) := by
  intro h
  have bad := h 1
  revert bad
  decide
