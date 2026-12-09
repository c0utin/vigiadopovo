/-!
# Alcance num grafo finito

Um grafo com nós `0, …, n-1`, os sucessores de cada nó e um conjunto de nós "maus". Calcula, para
cada nó, se ele chega a um nó mau por um caminho, o comprimento do menor caminho e um caminho com
esse comprimento.

O cálculo é por camadas: a camada `k` marca os nós que chegam a um nó mau em até `k` passos
(`tabela`). Cada camada sai da anterior numa passada pelas arestas (`passo`). `camadas` para
quando uma camada repete a anterior (daí em diante nada muda) ou depois de `n` passos.

Provado pelo kernel:
* `tabela_iff`: a camada `k` marca `v` se e só se há caminho de `v` a um nó mau com até `k` arestas;
* `cadeia_correta` (correção): a cadeia devolvida para `v` é um caminho de verdade, de `v` a um
  nó mau, e nenhum caminho de `v` a um nó mau é mais curto;
* `cadeia_completa` (completude): todo nó com caminho de até `n` arestas a um nó mau tem cadeia.
-/

namespace Direito

structure Grafo where
  n : Nat
  succ : Nat → List Nat
  mau : Nat → Bool

namespace Grafo

variable (G : Grafo)

/-- `Caminho v k`: há um caminho de `k` arestas de `v` a um nó mau. -/
inductive Caminho : Nat → Nat → Prop
  | fim {v} : v < G.n → G.mau v = true → Caminho v 0
  | passo {v w k} : v < G.n → w ∈ G.succ v → Caminho w k → Caminho v (k + 1)

/-- O mesmo, como lista de nós: cada um é sucessor do anterior e o último é mau. -/
def CaminhoL : List Nat → Prop
  | [] => False
  | [v] => v < G.n ∧ G.mau v = true
  | v :: w :: r => v < G.n ∧ w ∈ G.succ v ∧ CaminhoL (w :: r)

def passo (a : Array Bool) : Array Bool :=
  Array.ofFn (n := G.n) fun i => a.getD i false || (G.succ i).any (a.getD · false)

def tabela : Nat → Array Bool
  | 0 => Array.ofFn (n := G.n) fun i => G.mau i
  | k + 1 => G.passo (tabela k)

/-- Itera `passo` até uma camada repetir a anterior ou acabar o combustível. Devolve o índice
da última camada e as camadas, da última para a primeira. -/
def iterar : Nat → Nat → Array Bool → List (Array Bool) → Nat × List (Array Bool)
  | 0, m, a, acc => (m, a :: acc)
  | f + 1, m, a, acc =>
    let b := G.passo a
    if b = a then (m, a :: acc) else iterar f (m + 1) b (a :: acc)

/-- As camadas `0, …, m`, com combustível `n`. -/
def camadas : Array (Array Bool) :=
  (G.iterar G.n 0 (G.tabela 0) []).2.reverse.toArray

def nivelEm (L : Array (Array Bool)) (j w : Nat) : Bool := (L.getD j #[]).getD w false

/-- O comprimento do menor caminho de `v` a um nó mau, se houver um de até `m` arestas. -/
def distancia (L : Array (Array Bool)) (v : Nat) : Option Nat :=
  (List.range L.size).find? (fun j => nivelEm L j v)

/-- Um caminho de `v` a um nó mau, seguindo, a cada passo, o primeiro sucessor que está na
camada abaixo. -/
def extrair (t : Nat → Nat → Bool) : Nat → Nat → List Nat
  | 0, v => [v]
  | k + 1, v =>
    if G.mau v then [v]
    else match (G.succ v).find? (t k) with
      | some w => v :: extrair t k w
      | none => [v]

def cadeia (L : Array (Array Bool)) (v : Nat) : Option (List Nat) :=
  (distancia L v).map fun k => G.extrair (nivelEm L) k v

/-! ## Camadas -/

theorem getD_ofFn {n : Nat} {f : Fin n → Bool} {v : Nat} :
    (Array.ofFn f).getD v false = if h : v < n then f ⟨v, h⟩ else false := by
  by_cases h : v < n <;> simp [Array.getD, h]

variable {G}

theorem Caminho.lt {v k : Nat} : G.Caminho v k → v < G.n
  | .fim h _ => h
  | .passo h _ _ => h

/-- A camada `k` marca exatamente os nós com caminho de até `k` arestas a um nó mau. -/
theorem tabela_iff : ∀ (k v : Nat), (G.tabela k).getD v false = true ↔ ∃ j ≤ k, G.Caminho v j
  | 0, v => by
    simp only [tabela, getD_ofFn, Nat.le_zero, exists_eq_left]
    constructor
    · intro h
      split at h
      · exact .fim (by assumption) h
      · cases h
    · intro h
      cases h with
      | fim hv hm => simp [hv, hm]
  | k + 1, v => by
    simp only [tabela, passo, getD_ofFn]
    constructor
    · intro h
      split at h
      · rename_i hv
        simp only [Bool.or_eq_true, List.any_eq_true] at h
        rcases h with h | ⟨w, hw, h⟩
        · obtain ⟨j, hj, hc⟩ := (tabela_iff k v).mp h
          exact ⟨j, by omega, hc⟩
        · obtain ⟨j, hj, hc⟩ := (tabela_iff k w).mp h
          exact ⟨j + 1, by omega, .passo hv hw hc⟩
      · cases h
    · rintro ⟨j, hj, hc⟩
      rw [dite_eq_left_of_eq_true (eq_true hc.lt)]
      simp only [Bool.or_eq_true, List.any_eq_true]
      by_cases hjk : j ≤ k
      · exact .inl ((tabela_iff k v).mpr ⟨j, hjk, hc⟩)
      · obtain rfl : j = k + 1 := by omega
        cases hc with
        | passo _ hw hc => exact .inr ⟨_, hw, (tabela_iff k _).mpr ⟨k, Nat.le_refl _, hc⟩⟩

theorem tabela_mono {k k' v : Nat} (hk : k ≤ k') (h : (G.tabela k).getD v false = true) :
    (G.tabela k').getD v false = true := by
  obtain ⟨j, hj, hc⟩ := (tabela_iff k v).mp h
  exact (tabela_iff k' v).mpr ⟨j, by omega, hc⟩

/-- Uma camada que repete a anterior repete-se para sempre. -/
theorem tabela_estavel {m : Nat} (h : G.passo (G.tabela m) = G.tabela m) :
    ∀ k, G.tabela (m + k) = G.tabela m
  | 0 => rfl
  | k + 1 => by
    show G.passo (G.tabela (m + k)) = _
    rw [tabela_estavel h k, h]

theorem iterar_spec : ∀ (f m : Nat) (acc : List (Array Bool)),
    acc = (List.range m).reverse.map G.tabela →
    (G.iterar f m (G.tabela m) acc).2 =
        (List.range ((G.iterar f m (G.tabela m) acc).1 + 1)).reverse.map G.tabela ∧
      m ≤ (G.iterar f m (G.tabela m) acc).1 ∧ (G.iterar f m (G.tabela m) acc).1 ≤ m + f ∧
      ((G.iterar f m (G.tabela m) acc).1 = m + f ∨
        G.passo (G.tabela (G.iterar f m (G.tabela m) acc).1) =
          G.tabela (G.iterar f m (G.tabela m) acc).1)
  | 0, m, acc, h => by
    simp only [iterar, Nat.add_zero, true_or, and_true, Nat.le_refl, h]
    simp [List.range_succ]
  | f + 1, m, acc, h => by
    simp only [iterar]
    split
    · rename_i hb
      simp only [Nat.le_refl, true_and, hb, or_true, and_true, h]
      refine ⟨by simp [List.range_succ], by omega⟩
    · have := iterar_spec f (m + 1) (G.tabela m :: acc) (by simp [List.range_succ, h])
      simp only [tabela] at this ⊢
      obtain ⟨h1, h2, h3, h4⟩ := this
      refine ⟨h1, by omega, by omega, ?_⟩
      rcases h4 with h4 | h4
      · exact .inl (by omega)
      · exact .inr h4

/-- A última camada calculada marca todo nó com caminho de até `n` arestas a um nó mau. -/
theorem iterar_completo {v j : Nat} (hc : G.Caminho v j) (hj : j ≤ G.n) :
    (G.tabela (G.iterar G.n 0 (G.tabela 0) []).1).getD v false = true := by
  obtain ⟨-, -, h3, h4⟩ := iterar_spec (G := G) G.n 0 [] rfl
  generalize (G.iterar G.n 0 (G.tabela 0) []).1 = m at h3 h4 ⊢
  have hj' : (G.tabela j).getD v false = true := (tabela_iff j v).mpr ⟨j, Nat.le_refl _, hc⟩
  rcases h4 with h4 | h4
  · exact tabela_mono (by omega) hj'
  · by_cases hjm : j ≤ m
    · exact tabela_mono hjm hj'
    · have := tabela_estavel h4 (j - m)
      rw [Nat.add_sub_cancel' (by omega)] at this
      rw [← this]; exact hj'

theorem camadas_size : G.camadas.size = (G.iterar G.n 0 (G.tabela 0) []).1 + 1 := by
  obtain ⟨h1, -⟩ := iterar_spec (G := G) G.n 0 [] rfl
  simp [camadas, h1]

/-- As camadas calculadas são as da especificação. -/
theorem nivelEm_camadas {j : Nat} (hj : j < G.camadas.size) (w : Nat) :
    nivelEm G.camadas j w = (G.tabela j).getD w false := by
  obtain ⟨h1, -⟩ := iterar_spec (G := G) G.n 0 [] rfl
  have hs := camadas_size (G := G)
  rw [hs] at hj
  simp only [nivelEm, camadas, h1]
  simp [Array.getD, List.map_reverse, hj]

/-! ## Caminhos -/

theorem caminhoL_caminho : ∀ {l : List Nat} {v : Nat}, G.CaminhoL l → l.head? = some v →
    G.Caminho v (l.length - 1)
  | [], _, h, _ => h.elim
  | [x], v, ⟨h1, h2⟩, hv => by cases hv; exact .fim h1 h2
  | x :: w :: r, v, ⟨h1, h2, h3⟩, hv => by
    cases hv
    have := caminhoL_caminho (v := w) h3 rfl
    simpa using Caminho.passo h1 h2 this

/-- Correção da extração: de um nó na camada `k`, `extrair` devolve um caminho de até `k`
arestas a um nó mau. -/
theorem extrair_correto {t : Nat → Nat → Bool} :
    ∀ (k v : Nat), (∀ j < k, ∀ w, t j w = (G.tabela j).getD w false) →
    (G.tabela k).getD v false = true →
    G.CaminhoL (G.extrair t k v) ∧ (G.extrair t k v).head? = some v ∧
      (G.extrair t k v).length ≤ k + 1
  | 0, v, _, h => by
    obtain ⟨j, hj, hc⟩ := (tabela_iff 0 v).mp h
    obtain rfl : j = 0 := by omega
    cases hc with
    | fim h1 h2 => exact ⟨⟨h1, h2⟩, rfl, by simp [extrair]⟩
  | k + 1, v, ht, h => by
    obtain ⟨j, hj, hc⟩ := (tabela_iff (k + 1) v).mp h
    simp only [extrair]
    split
    · rename_i hm
      exact ⟨⟨hc.lt, hm⟩, rfl, by simp⟩
    · rename_i hm
      cases hc with
      | fim _ h2 => exact absurd h2 hm
      | @passo _ w j hv hw hc =>
        have hwk : t k w = true := by
          rw [ht k (by omega)]; exact (tabela_iff k w).mpr ⟨j, by omega, hc⟩
        have hs : ((G.succ v).find? (t k)).isSome := List.find?_isSome.mpr ⟨w, hw, hwk⟩
        obtain ⟨w', hw'⟩ := Option.isSome_iff_exists.mp hs
        simp only [hw']
        have hw'k : t k w' = true := List.find?_some hw'
        rw [ht k (by omega)] at hw'k
        obtain ⟨ih1, ih2, ih3⟩ := extrair_correto k w' (fun j hj => ht j (by omega)) hw'k
        refine ⟨?_, rfl, by simp; omega⟩
        obtain ⟨x, xs, hx⟩ : ∃ x xs, G.extrair t k w' = x :: xs :=
          List.exists_cons_of_ne_nil (by intro h; rw [h] at ih2; cases ih2)
        rw [hx] at ih1 ih2 ⊢
        cases ih2
        exact ⟨hv, List.mem_of_find?_eq_some hw', ih1⟩

theorem distancia_spec {L : Array (Array Bool)} {v k : Nat} (h : distancia L v = some k) :
    k < L.size ∧ nivelEm L k v = true ∧ ∀ j < k, nivelEm L j v = false := by
  unfold distancia at h
  rw [List.find?_eq_some_iff_append] at h
  obtain ⟨h1, as, bs, h2, h3⟩ := h
  have hk : k ∈ List.range L.size := by rw [h2]; simp
  refine ⟨List.mem_range.mp hk, h1, fun j hj => ?_⟩
  have hr := List.pairwise_lt_range (n := L.size)
  rw [h2] at hr
  by_cases hja : j ∈ as
  · simpa using h3 j hja
  · have hjr : j ∈ List.range L.size := List.mem_range.mpr (by have := List.mem_range.mp hk; omega)
    rw [h2] at hjr
    simp only [List.mem_append, List.mem_cons, hja, false_or] at hjr
    rcases hjr with rfl | hjb
    · omega
    · have := (List.pairwise_append.mp hr).2.1
      have := List.rel_of_pairwise_cons this hjb
      omega

/-- **Correção.** A cadeia devolvida para `v` é um caminho de verdade de `v` a um nó mau, e é das
mais curtas: todo caminho de `v` a um nó mau tem pelo menos as suas arestas. -/
theorem cadeia_correta {v : Nat} {l : List Nat} (h : G.cadeia G.camadas v = some l) :
    G.CaminhoL l ∧ l.head? = some v ∧ G.Caminho v (l.length - 1) ∧
      ∀ j, G.Caminho v j → l.length ≤ j + 1 := by
  simp only [cadeia, Option.map_eq_some_iff] at h
  obtain ⟨k, hk, rfl⟩ := h
  obtain ⟨hks, hkv, hmin⟩ := distancia_spec hk
  have ht : ∀ j < k, ∀ w, nivelEm G.camadas j w = (G.tabela j).getD w false :=
    fun j hj w => nivelEm_camadas (by omega) w
  rw [nivelEm_camadas hks] at hkv
  obtain ⟨h1, h2, h3⟩ := extrair_correto k v ht hkv
  refine ⟨h1, h2, caminhoL_caminho h1 h2, fun j hj => ?_⟩
  by_cases hjk : j < k
  · have := hmin j hjk
    rw [nivelEm_camadas (by omega), ← Bool.not_eq_true] at this
    exact absurd ((tabela_iff j v).mpr ⟨j, Nat.le_refl _, hj⟩) this
  · omega

/-- **Completude.** Todo nó com caminho de até `n` arestas a um nó mau tem cadeia. -/
theorem cadeia_completa {v j : Nat} (hc : G.Caminho v j) (hj : j ≤ G.n) :
    (G.cadeia G.camadas v).isSome := by
  have hlast := iterar_completo hc hj
  simp only [cadeia, Option.isSome_map, distancia]
  rw [List.find?_isSome]
  refine ⟨(G.iterar G.n 0 (G.tabela 0) []).1, List.mem_range.mpr (by rw [camadas_size]; omega), ?_⟩
  rw [nivelEm_camadas (by rw [camadas_size]; omega)]
  exact hlast

end Grafo

end Direito
