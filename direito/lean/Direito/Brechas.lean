import Direito.Teoremas

/-!
# Duas brechas da verificação de numeração

`falhasIrmaos_eq_nil` mostra o que `falhasIrmaos` aceita, e daí saem dois casos que ela deixa
passar sem falha:

* um grupo só de parágrafos únicos, mesmo com dois ou mais (`falhasIrmaos_so_unicos`);
* um grupo que começa em `1-A` sem ter o `1` (a regra de início olha só a base, e `1-A` tem base 1;
  `falhasIrmaos_comeca_1A`).

Esta verificação à parte, `brechasIrmaos`, aponta exatamente esses dois casos
(`brechasIrmaos_eq_nil`, `unicoRepetido_iff`, `semUm_iff`). Ela não entra em `falhasNumeracao`,
para não mudar `resultados/corpus.tsv` nem `resultados/todas.tsv`; roda com `lake exe todas brechas`.

O `1-A` sem `1` pode ser legítimo (um artigo acrescido antes do primeiro, como o art. 1º-A de
várias leis, cujo `1` existe; aqui o `1` falta no grupo). Por isso é uma brecha a conferir, não uma
falha da técnica legislativa por si.
-/

namespace Direito

inductive Brecha
  /-- Dois ou mais parágrafos únicos entre irmãos. -/
  | unicoRepetido
  /-- O grupo tem rótulo de base 1 só com letra acrescida (`1-A`) e nenhum `1`. -/
  | semUm
  deriving DecidableEq, Repr

def Brecha.nome : Brecha → String
  | .unicoRepetido => "unico-repetido" | .semUm => "sem-1"

/-- Numerados de base 1 (`1`, `1-A`, `I`, `a`, …). -/
def baseUm (l : List (Rotulo × Dispositivo)) : List (Rotulo × Dispositivo) :=
  l.filter fun x => !x.1.unico && x.1.base == 1

def temUm (l : List (Rotulo × Dispositivo)) : Bool :=
  l.any fun x => !x.1.unico && x.1.base == 1 && x.1.sufixos.isEmpty

/-- As brechas de um grupo de irmãos, cada uma com o dispositivo onde aparece (o segundo parágrafo
único; o primeiro rótulo de base 1 sem o `1`). -/
def brechasIrmaos (l : List (Rotulo × Dispositivo)) : List (Brecha × Dispositivo) :=
  (match l.filter (·.1.unico) with
    | _ :: (_, d) :: _ => [(.unicoRepetido, d)]
    | _ => []) ++
  (match baseUm l with
    | (_, d) :: _ => if temUm l then [] else [(.semUm, d)]
    | [] => [])

def brechasNumeracao (n : Norma) : List (Brecha × Dispositivo) :=
  (grupos n).flatMap brechasIrmaos

/-! ## O que a verificação antiga deixa passar -/

/-- Um grupo só de parágrafos únicos, quantos forem, não tem falha em `falhasIrmaos`. -/
theorem falhasIrmaos_so_unicos {n : Norma} {l : List (Rotulo × Dispositivo)}
    (h : ∀ x ∈ l, x.1.unico = true) : falhasIrmaos n l = [] :=
  falhasIrmaos_eq_nil.mpr (.inl h)

/-- Um grupo que começa em `1-A` (base 1, com letra) não tem falha de início em `falhasIrmaos`:
o grupo `[1-A]` sozinho passa. -/
theorem falhasIrmaos_comeca_1A {n : Norma} (nv : String) (d : Dispositivo) :
    falhasIrmaos n [(⟨nv, 1, [1], false⟩, d)] = [] :=
  falhasIrmaos_eq_nil.mpr (.inr ⟨by simp, by simp, trivial⟩)

/-! ## A nova verificação aponta exatamente esses casos -/

theorem unicoRepetido_iff {l : List (Rotulo × Dispositivo)} :
    (∃ d, (Brecha.unicoRepetido, d) ∈ brechasIrmaos l) ↔ 2 ≤ (l.filter (·.1.unico)).length := by
  unfold brechasIrmaos
  generalize l.filter (·.1.unico) = u
  constructor
  · rintro ⟨d, hd⟩
    simp only [List.mem_append] at hd
    rcases hd with hd | hd
    · split at hd
      · simp
      · simp at hd
    · split at hd
      · split at hd <;> simp at hd
      · simp at hd
  · intro h
    match u, h with
    | _ :: (_, d) :: _, _ => exact ⟨d, by simp⟩

theorem semUm_iff {l : List (Rotulo × Dispositivo)} :
    (∃ d, (Brecha.semUm, d) ∈ brechasIrmaos l) ↔
      (∃ x ∈ l, x.1.unico = false ∧ x.1.base = 1) ∧
      ¬ ∃ x ∈ l, x.1.unico = false ∧ x.1.base = 1 ∧ x.1.sufixos = [] := by
  have hb : (∃ x ∈ l, x.1.unico = false ∧ x.1.base = 1) ↔ baseUm l ≠ [] := by
    simp [baseUm, List.filter_eq_nil_iff]
  have ht : (∃ x ∈ l, x.1.unico = false ∧ x.1.base = 1 ∧ x.1.sufixos = []) ↔ temUm l = true := by
    simp [temUm, List.any_eq_true, and_assoc]
  rw [hb, ht]
  unfold brechasIrmaos
  constructor
  · rintro ⟨d, hd⟩
    simp only [List.mem_append] at hd
    rcases hd with hd | hd
    · split at hd
      · simp at hd
      · simp at hd
    · split at hd
      · rename_i heq
        split at hd
        · simp at hd
        · rename_i htm; simp [heq, htm]
      · simp at hd
  · rintro ⟨h1, h2⟩
    obtain ⟨⟨r, d⟩, xs, hx⟩ := List.exists_cons_of_ne_nil h1
    exact ⟨d, by simp [hx, h2]⟩

/-- **Exatamente as duas brechas.** Um grupo não tem brecha se e só se tem no máximo um parágrafo
único e, havendo numerado de base 1, há o `1` sem letra. -/
theorem brechasIrmaos_eq_nil {l : List (Rotulo × Dispositivo)} :
    brechasIrmaos l = [] ↔
      (l.filter (·.1.unico)).length ≤ 1 ∧
      ((∃ x ∈ l, x.1.unico = false ∧ x.1.base = 1) →
        ∃ x ∈ l, x.1.unico = false ∧ x.1.base = 1 ∧ x.1.sufixos = []) := by
  have hall : brechasIrmaos l = [] ↔ ∀ b d, (b, d) ∉ brechasIrmaos l := by
    constructor
    · intro h b d; simp [h]
    · intro h
      cases hl : brechasIrmaos l with
      | nil => rfl
      | cons x xs => exact absurd (hl ▸ List.mem_cons_self) (h x.1 x.2)
  rw [hall]
  constructor
  · intro h
    refine ⟨?_, ?_⟩
    · have := mt unicoRepetido_iff.mpr (fun ⟨d, hd⟩ => h _ d hd)
      omega
    · intro h1
      exact Classical.byContradiction fun h2 =>
        let ⟨d, hd⟩ := semUm_iff.mpr ⟨h1, h2⟩
        h _ d hd
  · rintro ⟨h1, h2⟩ b d hd
    cases b with
    | unicoRepetido =>
      have := unicoRepetido_iff.mp ⟨d, hd⟩
      omega
    | semUm =>
      obtain ⟨h3, h4⟩ := semUm_iff.mp ⟨d, hd⟩
      exact h4 (h2 h3)

/-- As duas testemunhas: a nova verificação aponta os dois grupos que `falhasIrmaos` aceita. -/
theorem brechas_das_testemunhas (nv : String) (d d' : Dispositivo) :
    brechasIrmaos [(⟨"par", 0, [], true⟩, d), (⟨"par", 0, [], true⟩, d')] = [(.unicoRepetido, d')] ∧
    brechasIrmaos [(⟨nv, 1, [1], false⟩, d)] = [(.semUm, d)] := by
  simp [brechasIrmaos, baseUm, temUm]

end Direito
