import Mathlib

/-- This file proves arithmetic contracts only. It does not formalize the graph
inverse map, selector completeness, or physical target reconstruction. Those
remain analytical/computational obligations in the R62 certificates. -/

namespace NarayananR62OneReceiver

/-- Arithmetic constant: the fixed receiver's pre-restoration C4+C14 load. -/
def baseLoad : ℚ := 270754727 / 700348320

/-- Arithmetic constant: the exact sum of the 18 recorded directed row contributions. -/
def combinedRestore : ℚ :=
  31545500083852666498689307769478809410102855441 /
  122100779418518558210810883413064813622458807796620

/-- Arithmetic constant: exact final load from the sealed finite receiver ledger. -/
def finalLoad : ℚ :=
  377885747319967835969525410167689235289099359011009 /
  976806235348148465686487067304518508979670462372960

def remainingCapacity : ℚ :=
  598920488028180629716961657136829273690571103361951 /
  976806235348148465686487067304518508979670462372960

theorem formal_long_inverse_slots :
    Fintype.card (Fin 14 × Bool) = 28 := by
  simp

theorem exact_final_load_decomposition :
    baseLoad + combinedRestore = finalLoad := by
  norm_num [baseLoad, combinedRestore, finalLoad]

theorem exact_remaining_capacity :
    1 - finalLoad = remainingCapacity := by
  norm_num [finalLoad, remainingCapacity]

theorem receiver_column_strictly_below_capacity :
    finalLoad < 1 := by
  norm_num [finalLoad]

theorem receiver_remaining_capacity_positive :
    0 < remainingCapacity := by
  norm_num [remainingCapacity]

theorem uniform_row_restoration (ell : ℚ) (n : ℕ) (hn : n ≠ 0) :
    (n : ℚ) * (ell / (n : ℚ)) = ell := by
  have hnq : (n : ℚ) ≠ 0 := by
    exact_mod_cast hn
  field_simp

theorem two_directed_rows_share_column (ell₁ ell₂ : ℚ) (n : ℕ) :
    ell₁ / (n : ℚ) + ell₂ / (n : ℚ) =
      (ell₁ + ell₂) / (n : ℚ) := by
  ring

/-- Eight short inverse slots each have weight at most 13/188. -/
theorem short_slot_weight_capacity :
    8 * (13 / 188 : ℚ) = 26 / 47 := by
  norm_num

/-- At most two directed slots occur over each legal long block. -/
theorem long_qualified_slot_slack_nonnegative (b q : ℕ) (hq : q ≤ 2 * b) :
    0 ≤ (2 * (b : ℚ) - (q : ℚ)) * (3 / 188 : ℚ) := by
  have hq' : (q : ℚ) ≤ 2 * (b : ℚ) := by
    exact_mod_cast hq
  have h : 0 ≤ 2 * (b : ℚ) - (q : ℚ) := sub_nonneg.mpr hq'
  positivity

/-- The number of missing legal long blocks contributes nonnegative slack. -/
theorem long_missing_block_slack_nonnegative (b : ℕ) (hb : b ≤ 14) :
    0 ≤ 2 * (14 - (b : ℚ)) * (3 / 188 : ℚ) := by
  have hb' : (b : ℚ) ≤ 14 := by
    exact_mod_cast hb
  have h : 0 ≤ 14 - (b : ℚ) := sub_nonneg.mpr hb'
  positivity

/-- If every qualified long slot has W >= 1, its unused W-weight is nonnegative. -/
theorem long_slot_weight_slack_nonnegative (w W : ℚ)
    (hw : 0 ≤ w) (hW : 1 ≤ W) :
    0 ≤ w * (1 - 1 / W) := by
  have hWpos : 0 < W := lt_of_lt_of_le zero_lt_one hW
  have hratio : 0 ≤ (W - 1) / W :=
    div_nonneg (sub_nonneg.mpr hW) (le_of_lt hWpos)
  have heq : 1 - 1 / W = (W - 1) / W := by
    field_simp
  rw [heq]
  exact mul_nonneg hw hratio

/-- An empty selected-pool family withdraws no row mass. -/
theorem empty_pool_row_withdrawal_zero (f : ℚ) :
    f * (0 : ℚ) = 0 := by
  ring

/-- The short-slot budget leaves nonnegative residual slack. -/
theorem short_component_slack_nonnegative (Cp : ℚ)
    (hCp : Cp ≤ 26 / 47) :
    0 ≤ 26 / 47 - Cp := by
  linarith

/-- Conditional arithmetic implication only. The graph proof must establish the
slack hypotheses from the actual physical-column ledger. -/
theorem receiver_base_load_le_one (H S0 SK SW : ℚ)
    (hdecomp : S0 + SK + SW = 1 - H)
    (hS0 : 0 ≤ S0) (hSK : 0 ≤ SK) (hSW : 0 ≤ SW) :
    H ≤ 1 := by
  linarith

#print axioms formal_long_inverse_slots
#print axioms exact_final_load_decomposition
#print axioms exact_remaining_capacity
#print axioms receiver_column_strictly_below_capacity
#print axioms receiver_remaining_capacity_positive
#print axioms uniform_row_restoration
#print axioms two_directed_rows_share_column
#print axioms short_slot_weight_capacity
#print axioms long_qualified_slot_slack_nonnegative
#print axioms long_missing_block_slack_nonnegative
#print axioms long_slot_weight_slack_nonnegative
#print axioms empty_pool_row_withdrawal_zero
#print axioms short_component_slack_nonnegative
#print axioms receiver_base_load_le_one

end NarayananR62OneReceiver
