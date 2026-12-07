import Mathlib

namespace NarayananR62OneReceiver

/-- The fixed receiver's pre-restoration C4+C14 load from the exact ledger. -/
def baseLoad : ℚ := 270754727 / 700348320

/-- Sum of all 18 actual directed source-row restorations into this receiver. -/
def combinedRestore : ℚ :=
  31545500083852666498689307769478809410102855441 /
  122100779418518558210810883413064813622458807796620

/-- Exact final load, including all c4/c5/c6 actual source classes. -/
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

#print axioms formal_long_inverse_slots
#print axioms exact_final_load_decomposition
#print axioms exact_remaining_capacity
#print axioms receiver_column_strictly_below_capacity
#print axioms receiver_remaining_capacity_positive
#print axioms uniform_row_restoration
#print axioms two_directed_rows_share_column

end NarayananR62OneReceiver
