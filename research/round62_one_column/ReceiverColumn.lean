import Mathlib

namespace NarayananR62OneReceiver

/-- A directed C14 has fourteen actual adjacent two-vertex blocks. -/
def longBlocks : Finset (Fin 14) := Finset.univ

/-- Each actual block has two source-cycle orientations; reversal remains distinct. -/
theorem formal_long_inverse_slots :
    Fintype.card (Fin 14 × Bool) = 28 := by
  simp

/-- Uniformly restoring one complete row withdrawal over n actual exits
preserves exactly that row total. This is arithmetic only; the Python
certificate reconstructs the graph-theoretic exit set. -/
theorem uniform_row_restoration (ell : ℚ) (n : ℕ) (hn : n ≠ 0) :
    (n : ℚ) * (ell / (n : ℚ)) = ell := by
  have hnq : (n : ℚ) ≠ 0 := by
    exact_mod_cast hn
  field_simp

/-- Combining two directed old rows in one physical receiver adds their
individual uniform contributions, without identifying reversal. -/
theorem two_directed_rows_share_column (ell₁ ell₂ : ℚ) (n : ℕ) :
    ell₁ / (n : ℚ) + ell₂ / (n : ℚ) =
      (ell₁ + ell₂) / (n : ℚ) := by
  ring

end NarayananR62OneReceiver
