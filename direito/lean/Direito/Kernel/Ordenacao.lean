import Direito.Kernel.Basico

/-! `msort` é `List.mergeSort`: as mesmas divisões (`List.mergeSort_append`) e o mesmo `merge`. -/

namespace Direito.Kernel

theorem mergeF_eq {α} (le : α → α → Bool) :
    ∀ (f : Nat) (xs ys : List α), xs.length + ys.length ≤ f → mergeF le f xs ys = xs.merge ys le
  | 0, xs, ys, h => by
    have hx : xs = [] := List.eq_nil_of_length_eq_zero (by omega)
    have hy : ys = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst hx hy; simp [mergeF]
  | _ + 1, [], ys, _ => by simp [mergeF]
  | _ + 1, x :: xs, [], _ => by simp [mergeF]
  | f + 1, x :: xs, y :: ys, h => by
    simp only [List.length_cons] at h
    rw [mergeF, List.cons_merge_cons]
    split
    · rw [mergeF_eq le f xs (y :: ys) (by simp; omega)]
    · rw [mergeF_eq le f (x :: xs) ys (by simp; omega)]

theorem msortF_eq {α} (le : α → α → Bool) :
    ∀ (f : Nat) (l : List α), l.length ≤ f → msortF le f l = l.mergeSort le
  | 0, l, h => by
    have : l = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst this; simp [msortF]
  | _ + 1, [], _ => by simp [msortF]
  | _ + 1, [a], _ => by simp [msortF]
  | f + 1, a :: b :: r, h => by
    simp only [List.length_cons] at h
    rw [msortF]
    have hk1 : (r.length + 3) / 2 ≤ r.length + 2 := by omega
    have e : a :: b :: r = (a :: b :: r).take ((r.length + 3) / 2) ++ (a :: b :: r).drop ((r.length + 3) / 2) :=
      (List.take_append_drop _ _).symm
    have l1 : ((a :: b :: r).take ((r.length + 3) / 2)).length = (r.length + 3) / 2 := by
      simp; omega
    have l2 : ((a :: b :: r).drop ((r.length + 3) / 2)).length = r.length + 2 - (r.length + 3) / 2 := by
      simp
    conv => rhs; rw [e]
    rw [List.mergeSort_append _ _ (by rw [l1, l2]; omega) (by rw [l1, l2]; omega)]
    rw [msortF_eq le f _ (by rw [l1]; omega), msortF_eq le f _ (by rw [l2]; omega)]
    apply mergeF_eq
    simp only [List.length_mergeSort, l1, l2]
    omega

theorem msort_eq {α} (le : α → α → Bool) (l : List α) : msort le l = l.mergeSort le :=
  msortF_eq le _ l (Nat.le_refl _)

end Direito.Kernel
