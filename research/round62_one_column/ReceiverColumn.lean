import Mathlib

namespace NarayananR62OneReceiver

/-- Exact ordinary-root receiver baseline from the audited C4+C14 column. -/
def baseLoad : ℚ := 270754727 / 700348320

/-- Actual complete withdrawal from each of the two directed old rows. -/
def rowWithdrawal : ℚ :=
  13069258205502412 / 4930712716763394855

/-- Each old row restores its complete withdrawal uniformly over 106 exits. -/
def oneRowRestore : ℚ :=
  6534629102751206 / 261327773988459927315

/-- Both directed old rows restore into this same physical receiver column. -/
def combinedRestore : ℚ :=
  13069258205502412 / 261327773988459927315

def finalLoad : ℚ := baseLoad + combinedRestore
def remainingCapacity : ℚ := 1 - finalLoad

theorem fourteen_blocks_two_orientations :
    Fintype.card (Fin 14 × Bool) = 28 := by
  norm_num

theorem row_restore_is_uniform :
    rowWithdrawal / 106 = oneRowRestore := by
  norm_num [rowWithdrawal, oneRowRestore]

theorem both_old_rows_restore :
    2 * oneRowRestore = combinedRestore := by
  norm_num [oneRowRestore, combinedRestore]

theorem receiver_base_load :
    baseLoad = (1 : ℚ) / 6 + 154030007 / 700348320 := by
  norm_num [baseLoad]

theorem exact_final_receiver_load :
    finalLoad =
      28176398175903610638131 / 72873116403639111159840 := by
  norm_num [finalLoad, baseLoad, combinedRestore]

theorem exact_remaining_capacity :
    remainingCapacity =
      44696718227735500521709 / 72873116403639111159840 := by
  norm_num [remainingCapacity, finalLoad, baseLoad, combinedRestore]

theorem receiver_column_strictly_below_capacity :
    finalLoad < 1 := by
  norm_num [finalLoad, baseLoad, combinedRestore]

theorem receiver_remaining_capacity_positive :
    0 < remainingCapacity := by
  norm_num [remainingCapacity, finalLoad, baseLoad, combinedRestore]

end NarayananR62OneReceiver
