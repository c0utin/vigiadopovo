import Direito.Verificacao
import Direito.Norma

/-!
# Teoremas

## Sobre o verificador (provados pelo kernel, para toda norma)

Dizem que as verificações significam o que o relatório diz: uma remissão sem falha cita um
dispositivo que existe e está vigente; o tipo e a causa de uma falha de remissão vêm do dispositivo
citado (se ele não existe, a causa é a que `causa` acha no endereço citado: o § 1º que substituiu o
parágrafo único, ou o ancestral mais próximo que existe); um grupo de irmãos não tem falha de
numeração se e só se é um parágrafo único sozinho, ou não tem parágrafo único, começa no `1` sem
letra e cada rótulo segue o anterior (sem letra acrescida: se e só se os números são 1, 2, …, n,
sem exceção); e mais
decisões do STF só acrescentam falhas a cada remissão, e só o conjunto delas importa para que ela
passe ou falhe e para o tipo da falha.

## Sobre o corpus

Estão em `Direito/Kernel/Teoremas.lean`, provados pelo kernel sobre os dados gerados
(`falhas_do_corpus`, `dados_lidos`, `rotulos_lidos`, `tamanho` e os exemplos).
-/

namespace Direito

/-! ### O verificador -/

/-- Uma remissão passa se e só se a norma citada é achada e o dispositivo citado existe e está
vigente. Vale para qualquer forma de achar a norma: a lista do núcleo ou o índice de todas as leis. -/
theorem verificarRemissaoEm_eq_none {b : String → Option Norma} {n : Norma} {r : Remissao} :
    verificarRemissaoEm b n r = none ↔
      ∃ alvo d, b r.norma = some alvo ∧ alvo.buscar r.alvo = some d ∧
        d.situacao = .vigente := by
  unfold verificarRemissaoEm
  split
  · rename_i h
    simp only [reduceCtorEq, false_iff, not_exists, not_and]
    intro alvo d h'
    rw [h] at h'
    cases h'
  · rename_i alvo h
    split
    · simp_all
    · rename_i d hd
      cases hs : d.situacao <;> simp_all [situacaoParaTipo]

/-- O caso do núcleo: a norma citada é achada na lista do corpus. -/
theorem verificarRemissao_eq_none {c : List Norma} {n : Norma} {r : Remissao} :
    verificarRemissao c n r = none ↔
      ∃ alvo d, c.find? (·.id == r.norma) = some alvo ∧ alvo.buscar r.alvo = some d ∧
        d.situacao = .vigente :=
  verificarRemissaoEm_eq_none

/-! ### Atribuição: o tipo e a causa da falha -/

/-- O tipo da falha vem da situação do dispositivo citado: revogado dá `revogado`, vetado dá
`vetado`, inconstitucional dá `inconstitucional`, vigente não dá falha. -/
theorem tipo_da_falha {b : String → Option Norma} {n alvo : Norma} {r : Remissao} {d : Dispositivo}
    (hb : b r.norma = some alvo) (hd : alvo.buscar r.alvo = some d) :
    (verificarRemissaoEm b n r).map (·.tipo) = situacaoParaTipo d.situacao := by
  simp only [verificarRemissaoEm, hb, hd, Option.map_map]
  cases situacaoParaTipo d.situacao <;> rfl

/-- A coluna "causa" não é inventada: numa falha de remissão a dispositivo revogado, vetado ou
inconstitucional, ela é a origem anotada do próprio dispositivo citado; numa falha de dispositivo
inexistente, é `causa alvo r.alvo` (a origem do § 1º que substituiu o parágrafo único citado, ou a
do ancestral mais próximo que existe: uma pista, não a prova de qual norma tirou o alvo); numa
norma fora do corpus, é vazia; e a falha está sempre no dispositivo que faz a remissão. -/
theorem causa_da_falha {b : String → Option Norma} {n : Norma} {r : Remissao} {f : Falha}
    (h : verificarRemissaoEm b n r = some f) :
    f.norma = n.id ∧ f.onde = r.dispositivo ∧
    ((f.tipo = .normaForaDoCorpus ∧ b r.norma = none ∧ f.causa = "") ∨
     (f.tipo = .inexistente ∧ ∃ alvo, b r.norma = some alvo ∧ alvo.buscar r.alvo = none ∧
        f.causa = causa alvo r.alvo) ∨
     (∃ alvo d, b r.norma = some alvo ∧ alvo.buscar r.alvo = some d ∧
        situacaoParaTipo d.situacao = some f.tipo ∧ f.causa = d.origem)) := by
  unfold verificarRemissaoEm at h
  split at h
  · rename_i hb
    cases h
    exact ⟨rfl, rfl, .inl ⟨rfl, hb, rfl⟩⟩
  · rename_i alvo hb
    split at h
    · rename_i hd
      cases h
      exact ⟨rfl, rfl, .inr (.inl ⟨rfl, alvo, hb, hd, rfl⟩)⟩
    · rename_i d hd
      obtain ⟨t, ht, rfl⟩ := Option.map_eq_some_iff.mp h
      exact ⟨rfl, rfl, .inr (.inr ⟨alvo, d, hb, hd, ht, rfl⟩)⟩

/-- Revogado, vetado ou inconstitucional: a causa é a origem do dispositivo citado. -/
theorem causa_situacao {b : String → Option Norma} {n : Norma} {r : Remissao} {f : Falha}
    (h : verificarRemissaoEm b n r = some f)
    (ht : f.tipo = .revogado ∨ f.tipo = .vetado ∨ f.tipo = .inconstitucional) :
    ∃ alvo d, b r.norma = some alvo ∧ alvo.buscar r.alvo = some d ∧
      situacaoParaTipo d.situacao = some f.tipo ∧ f.causa = d.origem := by
  obtain ⟨-, -, (⟨h1, -⟩ | ⟨h1, -⟩ | h1)⟩ := causa_da_falha h
  · rcases ht with h2 | h2 | h2 <;> rw [h1] at h2 <;> cases h2
  · rcases ht with h2 | h2 | h2 <;> rw [h1] at h2 <;> cases h2
  · exact h1

/-- Inexistente: a causa é a que `causa` calcula para o endereço citado na norma citada. -/
theorem causa_inexistente {b : String → Option Norma} {n : Norma} {r : Remissao} {f : Falha}
    (h : verificarRemissaoEm b n r = some f) (ht : f.tipo = .inexistente) :
    ∃ alvo, b r.norma = some alvo ∧ alvo.buscar r.alvo = none ∧ f.causa = causa alvo r.alvo := by
  obtain ⟨-, -, (⟨h1, -⟩ | ⟨-, h1⟩ | ⟨alvo, d, -, -, h1, -⟩)⟩ := causa_da_falha h
  · rw [h1] at ht; cases ht
  · exact h1
  · rw [ht] at h1; cases hs : d.situacao <;> simp [hs, situacaoParaTipo] at h1

/-! ### Ordem dos rótulos -/

theorem menor_irrefl : ∀ l : List Nat, menor l l = false
  | [] => rfl
  | x :: xs => by simp [menor, menor_irrefl xs]

/-- Nenhum rótulo segue a si mesmo: repetir um número é sempre falha. -/
theorem segue_irrefl (a : Rotulo) : segue a a = false := by
  have h1 : (a.sufixos == a.sufixos ++ [1]) = false := by
    simp only [beq_eq_false_iff_ne, ne_eq]
    intro h
    have := congrArg List.length h
    simp at this
  have h2 : ∀ x, letraSegue x x = false := by
    intro x; simp [letraSegue]
  have h3 : ∀ x, passo a.nivel x x = false := by
    intro x; unfold passo; split <;> simp [h2]
  simp only [segue, h1, h3, Bool.and_false, Bool.or_false, beq_self_eq_true, Bool.true_and,
    Bool.false_or]
  simp [h2]

/-- O número seguinte sem sufixo segue. -/
theorem segue_proximo (a b : Rotulo) (hb : b.sufixos = []) (h : b.base = a.base + 1) :
    segue a b = true := by
  have : passo a.nivel a.base b.base = true := by
    simp [passo, letraSegue, h]
  simp [segue, hb, this]

/-- Um acréscimo com letra (`54` → `54-A`, `359-M` → `359-M-A`) segue. -/
theorem segue_acrescimo (a b : Rotulo) (hb : b.base = a.base) (h : b.sufixos = a.sufixos ++ [1]) :
    segue a b = true := by
  simp [segue, hb, h]

/-- Cada elemento da lista está na relação `R` com o seguinte. -/
def Vizinhos {α : Type _} (R : α → α → Prop) : List α → Prop
  | a :: b :: r => R a b ∧ Vizinhos R (b :: r)
  | _ => True

/-- Sem falha de lacuna ou repetição, cada rótulo segue o anterior. -/
theorem lacunas_nil {n : Norma} :
    ∀ {l : List (Rotulo × Dispositivo)}, lacunas n l = [] → Vizinhos (fun a b => segue a.1 b.1 = true) l
  | [] , _ => trivial
  | [_], _ => trivial
  | (a, da) :: (b, db) :: r, h => by
    unfold lacunas at h
    split at h
    · simp at h
    · rename_i hne
      split at h
      · rename_i hs
        exact ⟨hs, lacunas_nil h⟩
      · simp at h

/-- Sem falha de ordem, nenhum rótulo é menor que o anterior. -/
theorem foraDeOrdem_nil {n : Norma} :
    ∀ {l : List (Rotulo × Dispositivo)}, foraDeOrdem n l = [] →
      Vizinhos (fun a b => menor b.1.chave a.1.chave = false) l
  | [] , _ => trivial
  | [_], _ => trivial
  | (a, da) :: (b, db) :: r, h => by
    unfold foraDeOrdem at h
    split at h
    · simp at h
    · rename_i hm
      exact ⟨by simpa using hm, foraDeOrdem_nil h⟩

/-! ### Completude da numeração -/

/-- `menor` é a ordem lexicográfica das chaves: transitiva, total e assimétrica. -/
theorem menor_trans : ∀ {a b c : List Nat}, menor a b = true → menor b c = true → menor a c = true
  | [], _ :: _, _ :: _, _, _ => rfl
  | x :: xs, y :: ys, z :: zs, h1, h2 => by
    simp only [menor, Bool.or_eq_true, decide_eq_true_eq, Bool.and_eq_true, beq_iff_eq] at *
    rcases h1 with h1 | ⟨rfl, h1⟩ <;> rcases h2 with h2 | ⟨rfl, h2⟩
    · exact .inl (by omega)
    · exact .inl h1
    · exact .inl h2
    · exact .inr ⟨rfl, menor_trans h1 h2⟩
  | [], [], _, h, _ => by simp [menor] at h
  | _ :: _, [], _, h, _ => by simp [menor] at h
  | _, _ :: _, [], _, h => by simp [menor] at h

theorem menor_total : ∀ a b : List Nat, menor a b = true ∨ menor b a = true ∨ a = b
  | [], [] => .inr (.inr rfl)
  | [], _ :: _ => .inl rfl
  | _ :: _, [] => .inr (.inl rfl)
  | x :: xs, y :: ys => by
    simp only [menor, Bool.or_eq_true, decide_eq_true_eq, Bool.and_eq_true, beq_iff_eq,
      List.cons.injEq]
    rcases Nat.lt_trichotomy x y with h | rfl | h
    · exact .inl (.inl h)
    · rcases menor_total xs ys with h | h | rfl
      · exact .inl (.inr ⟨rfl, h⟩)
      · exact .inr (.inl (.inr ⟨rfl, h⟩))
      · exact .inr (.inr ⟨rfl, rfl⟩)
    · exact .inr (.inl (.inl h))

theorem menor_asymm {a b : List Nat} (h : menor a b = true) : menor b a = false := by
  cases h' : menor b a
  · rfl
  · have := menor_trans h h'
    rw [menor_irrefl] at this
    cases this

/-- "Não menor que" é transitiva: um rótulo que não é menor que o anterior, sucessivamente. -/
theorem naoMenor_trans {a b c : List Nat} (h1 : menor b a = false) (h2 : menor c b = false) :
    menor c a = false := by
  cases h : menor c a
  · rfl
  · rcases menor_total a b with h3 | h3 | rfl
    · have := menor_trans h h3
      rw [h2] at this; cases this
    · rw [h1] at h3; cases h3
    · rw [h2] at h; cases h

/-- Numa relação transitiva, vizinhos em relação dão todos os pares em relação. -/
theorem pairwise_de_vizinhos {α : Type _} {R : α → α → Prop} (t : ∀ a b c, R a b → R b c → R a c) :
    ∀ {l : List α}, Vizinhos R l → l.Pairwise R
  | [], _ => .nil
  | [_], _ => List.pairwise_singleton _ _
  | a :: b :: r, ⟨h, hr⟩ => by
    have ih := pairwise_de_vizinhos t hr
    refine List.Pairwise.cons ?_ ih
    intro c hc
    rcases List.mem_cons.mp hc with rfl | hc
    · exact h
    · exact t _ _ _ h (List.rel_of_pairwise_cons ih hc)

theorem vizinhos_imp {α : Type _} {R S : α → α → Prop} (H : ∀ a b, R a b → S a b) :
    ∀ {l : List α}, Vizinhos R l → Vizinhos S l
  | [], _ => trivial
  | [_], _ => trivial
  | _ :: _ :: _, ⟨h, hr⟩ => ⟨H _ _ h, vizinhos_imp H hr⟩

theorem menor_append : ∀ (s : List Nat) {t : List Nat}, t ≠ [] → menor s (s ++ t) = true
  | [], _ :: _, _ => rfl
  | x :: s, t, h => by simp [menor, menor_append s h]

theorem menor_de_prefixo : ∀ (i : Nat) (s t : List Nat), i < s.length → i < t.length →
    s.take i = t.take i → s.getD i 0 < t.getD i 0 → menor s t = true
  | 0, x :: _, y :: _, _, _, _, h => by simp_all [menor]
  | i + 1, x :: s, y :: t, h1, h2, h3, h4 => by
    simp only [List.take_succ_cons, List.cons.injEq] at h3
    obtain ⟨rfl, h3⟩ := h3
    simp only [List.length_cons, Nat.add_lt_add_iff_right, List.getD_cons_succ] at h1 h2 h4
    simp [menor, menor_de_prefixo i s t h1 h2 h3 h4]

theorem letraSegue_lt {x y : Nat} (h : letraSegue x y = true) : x < y := by
  simp only [letraSegue, Bool.or_eq_true, beq_iff_eq, Bool.and_eq_true] at h
  omega

theorem passo_lt {n : String} {x y : Nat} (h : passo n x y = true) : x < y := by
  unfold passo at h
  split at h
  · exact letraSegue_lt h
  · simp at h; omega

/-- Um rótulo que segue outro é maior que ele: seguir já põe em ordem. -/
theorem menor_de_segue {a b : Rotulo} (h : segue a b = true) : menor a.chave b.chave = true := by
  simp only [segue, Bool.or_eq_true, Bool.and_eq_true, beq_iff_eq, List.any_eq_true,
    List.mem_range, List.isEmpty_iff] at h
  rcases h with ⟨hb, h | ⟨i, hi, ⟨⟨hl, ht⟩, hs⟩⟩⟩ | ⟨he, hp⟩
  · simp [Rotulo.chave, hb, h, menor, menor_append]
  · simp only [Rotulo.chave, hb, menor, Nat.lt_irrefl, decide_false, beq_self_eq_true,
      Bool.true_and, Bool.false_or]
    exact menor_de_prefixo i _ _ hi (by omega) ht.symm (letraSegue_lt hs)
  · simp [Rotulo.chave, he, menor, passo_lt hp]

/-- A volta de `lacunas_nil`: se cada rótulo segue o anterior, não há lacuna nem repetição. -/
theorem lacunas_de_vizinhos {n : Norma} :
    ∀ {l : List (Rotulo × Dispositivo)}, Vizinhos (fun a b => segue a.1 b.1 = true) l → lacunas n l = []
  | [], _ => rfl
  | [_], _ => rfl
  | (a, da) :: (b, db) :: r, ⟨h, hr⟩ => by
    have hne : (a.chave == b.chave) = false := by
      have := menor_de_segue h
      cases he : a.chave == b.chave
      · rfl
      · rw [beq_iff_eq.mp he, menor_irrefl] at this; cases this
    simp only at h
    simp [lacunas, hne, h, lacunas_de_vizinhos hr]

/-- Se cada rótulo segue o anterior, nada está fora de ordem. -/
theorem foraDeOrdem_de_vizinhos {n : Norma} :
    ∀ {l : List (Rotulo × Dispositivo)}, Vizinhos (fun a b => segue a.1 b.1 = true) l →
      foraDeOrdem n l = []
  | [], _ => rfl
  | [_], _ => rfl
  | (a, da) :: (b, db) :: r, ⟨h, hr⟩ => by
    simp only at h
    simp [foraDeOrdem, menor_asymm (menor_de_segue h), foraDeOrdem_de_vizinhos hr]

/-- Sem falha de ordem, ordenar não muda nada: a lista já está em ordem crescente. -/
theorem mergeSort_de_foraDeOrdem {n : Norma} {l : List (Rotulo × Dispositivo)}
    (h : foraDeOrdem n l = []) :
    l.mergeSort (fun x y => !(menor y.1.chave x.1.chave)) = l := by
  apply List.mergeSort_of_pairwise
  apply pairwise_de_vizinhos (fun _ _ _ h1 h2 => by
    simp only [Bool.not_eq_eq_eq_not, Bool.not_true] at h1 h2 ⊢; exact naoMenor_trans h1 h2)
  exact vizinhos_imp (fun a b h => by simp [h]) (foraDeOrdem_nil h)

/-- **Completude da numeração.** Um grupo de irmãos não tem nenhuma falha (lacuna, repetição,
fora de ordem, parágrafo único repetido ou com outros, começo errado) se e só se é um parágrafo
único sozinho, ou não tem parágrafo único, começa no `1` sem letra (`I`, `a`, `1`; não `1-A`) e
cada rótulo segue o anterior no sentido de `segue_iff`. -/
theorem falhasIrmaos_eq_nil {n : Norma} {l : List (Rotulo × Dispositivo)} :
    falhasIrmaos n l = [] ↔
      (∃ x, l = [x] ∧ x.1.unico = true) ∨
      ((∀ x ∈ l, x.1.unico = false) ∧ (∀ a ∈ l.head?, a.1.base = 1 ∧ a.1.sufixos = []) ∧
        Vizinhos (fun a b => segue a.1 b.1 = true) l) := by
  unfold falhasIrmaos falhasOrdenados
  simp only [List.append_eq_nil_iff, List.map_eq_nil_iff, List.drop_eq_nil_iff]
  by_cases hu : ∀ x ∈ l, x.1.unico = true
  · have hf : l.filter (!·.1.unico) = [] := List.filter_eq_nil_iff.mpr (fun x hx => by simp [hu x hx])
    have hg : l.filter (·.1.unico) = l := List.filter_eq_self.mpr (fun x hx => by simp [hu x hx])
    simp only [hf, hg]
    match l, hu with
    | [], _ => simp [foraDeOrdem, lacunas, Vizinhos]
    | [x], hu => simp [hu x (by simp), foraDeOrdem, lacunas]
    | x :: y :: r, hu => simp [hu x (by simp)]
  · by_cases hn : ∀ x ∈ l, x.1.unico = false
    · have hf : l.filter (!·.1.unico) = l := List.filter_eq_self.mpr (fun x hx => by simp [hn x hx])
      have hg : l.filter (·.1.unico) = [] := List.filter_eq_nil_iff.mpr (fun x hx => by simp [hn x hx])
      have h1 : ¬ ∃ x, l = [x] ∧ x.1.unico = true := by
        rintro ⟨x, rfl, hx⟩; simp [hn x (by simp)] at hx
      simp only [hf, hg, List.length_nil, Nat.zero_le, true_and, iff_false_intro h1, false_or,
        and_iff_right hn]
      constructor
      · intro h
        simp only [List.append_eq_nil_iff] at h
        obtain ⟨⟨h1, h2⟩, h3⟩ := h
        rw [mergeSort_de_foraDeOrdem h2] at h1 h3
        refine ⟨?_, lacunas_nil h3⟩
        intro a ha
        obtain ⟨x, xs, rfl⟩ : ∃ x xs, l = x :: xs :=
          List.exists_cons_of_ne_nil (by rintro rfl; simp at ha)
        simp only [List.head?_cons, Option.mem_def, Option.some.injEq] at ha
        subst ha
        simp only at h1
        split at h1
        · rename_i hb; simpa using hb
        · simp at h1
      · rintro ⟨h1, h2⟩
        have hfo := foraDeOrdem_de_vizinhos (n := n) h2
        rw [mergeSort_de_foraDeOrdem hfo, hfo, lacunas_de_vizinhos h2]
        match l, h1 with
        | [], _ => rfl
        | (a, d) :: _, h1 => simp_all
    · simp only [Classical.not_forall] at hu hn
      obtain ⟨x, hx, hx'⟩ := hu
      obtain ⟨y, hy, hy'⟩ := hn
      have hf : l.filter (!·.1.unico) ≠ [] := by
        intro h
        have := List.filter_eq_nil_iff.mp h x hx
        simp_all
      have hg : l.filter (·.1.unico) ≠ [] := by
        intro h
        have := List.filter_eq_nil_iff.mp h y hy
        simp_all
      obtain ⟨u, us, hu⟩ := List.exists_cons_of_ne_nil hg
      obtain ⟨z, zs, hz⟩ := List.exists_cons_of_ne_nil hf
      have h1 : ¬ ∃ w, l = [w] ∧ w.1.unico = true := by
        rintro ⟨w, rfl, -⟩
        simp only [List.mem_singleton] at hx hy
        subst hx hy; simp_all
      have h2 : ¬ ∀ w ∈ l, w.1.unico = false := fun h => by simp [h y hy] at hy'
      rw [iff_false_intro h1, iff_false_intro h2, false_and, or_false, iff_false]
      simp [hu, hz]

/-- Só parágrafos únicos: o grupo passa se e só se tem no máximo um. -/
theorem falhasIrmaos_unicos {n : Norma} {l : List (Rotulo × Dispositivo)}
    (h : ∀ x ∈ l, x.1.unico = true) : falhasIrmaos n l = [] ↔ l.length ≤ 1 := by
  rw [falhasIrmaos_eq_nil]
  match l, h with
  | [], _ => simp [Vizinhos]
  | [x], h => simp [h x (by simp)]
  | x :: y :: r, h => simp [h x (by simp)]

/-- Os dois casos que a verificação deixava passar: dois parágrafos únicos no mesmo grupo dão
`repeticao` no segundo, e um grupo que começa em `1-A` sem o `1` dá lacuna no começo. -/
theorem falhasIrmaos_unico_repetido (n : Norma) (nv : String) (d d' : Dispositivo) :
    falhasIrmaos n [(⟨nv, 0, [], true⟩, d), (⟨nv, 0, [], true⟩, d')] =
      [⟨.repeticao, n.id, d'.endereco, nv ++ ".unico duas vezes", d'.origem, ""⟩] := by
  simp [falhasIrmaos, falhasOrdenados, foraDeOrdem, lacunas]

theorem falhasIrmaos_comeca_1A (n : Norma) (nv : String) (d : Dispositivo) :
    falhasIrmaos n [(⟨nv, 1, [1], false⟩, d)] =
      [⟨.lacuna, n.id, d.endereco, nv ++ " começa em " ++ "[1, 1]", d.origem, ""⟩] := by
  simp only [falhasIrmaos, falhasOrdenados, List.filter, Bool.not_false,
    List.drop, List.map_nil, List.mergeSort_singleton, List.nil_append, foraDeOrdem, lacunas,
    List.append_nil, Rotulo.chave]
  have : mostrarChave [1, 1] = "[1, 1]" := by decide +kernel
  simp only [this]
  rfl

/-- Uma lista de números que começa em `k` e anda de um em um é `k, k+1, …`. -/
theorem vizinhos_succ_iff : ∀ (ns : List Nat) (k : Nat),
    (Vizinhos (fun a b => b = a + 1) ns ∧ ∀ a ∈ ns.head?, a = k) ↔ ns = List.range' k ns.length
  | [], _ => by simp [Vizinhos]
  | [x], k => by simp [Vizinhos]
  | x :: y :: r, k => by
    have ih := vizinhos_succ_iff (y :: r) (k + 1)
    simp only [Vizinhos, List.head?_cons, Option.mem_def, Option.some.injEq, forall_eq'] at ih ⊢
    simp only [List.length_cons, List.range'_succ, List.cons.injEq] at ih ⊢
    constructor
    · rintro ⟨⟨rfl, h⟩, rfl⟩
      exact ⟨rfl, ih.mp ⟨h, rfl⟩⟩
    · rintro ⟨rfl, h⟩
      have := ih.mpr h
      exact ⟨⟨this.2, this.1⟩, rfl⟩

theorem vizinhos_map {α β : Type _} {R : β → β → Prop} (f : α → β) :
    ∀ {l : List α}, Vizinhos R (l.map f) ↔ Vizinhos (fun a b => R (f a) (f b)) l
  | [] => Iff.rfl
  | [_] => Iff.rfl
  | a :: b :: r => by
    have ih := vizinhos_map (R := R) f (l := b :: r)
    simp only [List.map_cons, Vizinhos] at ih ⊢
    rw [ih]

theorem vizinhos_congr {α : Type _} {R S : α → α → Prop} :
    ∀ {l : List α}, (∀ a ∈ l, ∀ b ∈ l, (R a b ↔ S a b)) → (Vizinhos R l ↔ Vizinhos S l)
  | [], _ => Iff.rfl
  | [_], _ => Iff.rfl
  | a :: b :: r, h => by
    simp only [Vizinhos]
    rw [h a (by simp) b (by simp), vizinhos_congr (l := b :: r) (fun x hx y hy => h x (by simp [hx]) y (by simp [hy]))]

/-- Números sem letra acrescida (artigos, parágrafos, incisos, itens): o grupo não tem falha se e
só se é um parágrafo único sozinho, ou não tem parágrafo único e os números são exatamente
1, 2, …, n, nesta ordem. -/
theorem falhasIrmaos_simples {n : Norma} {l : List (Rotulo × Dispositivo)}
    (h : ∀ x ∈ l, x.1.nivel ≠ "ali" ∧ x.1.sufixos = []) :
    falhasIrmaos n l = [] ↔
      (∃ x, l = [x] ∧ x.1.unico = true) ∨
      ((∀ x ∈ l, x.1.unico = false) ∧ l.map (·.1.base) = List.range' 1 l.length) := by
  rw [falhasIrmaos_eq_nil]
  have hseg : ∀ a ∈ l, ∀ b ∈ l, (segue a.1 b.1 = true ↔ b.1.base = a.1.base + 1) := by
    intro a ha b hb
    obtain ⟨hna, hsa⟩ := h a ha
    obtain ⟨-, hsb⟩ := h b hb
    simp [segue, hsa, hsb, passo, hna]
  rw [vizinhos_congr hseg]
  have hv : ((∀ a ∈ l.head?, a.1.base = 1 ∧ a.1.sufixos = []) ∧
      Vizinhos (fun a b => b.1.base = a.1.base + 1) l) ↔
      l.map (·.1.base) = List.range' 1 l.length := by
    rw [← List.length_map (f := (·.1.base)), ← vizinhos_succ_iff, vizinhos_map]
    cases l with
    | nil => simp [Vizinhos]
    | cons x xs => simp [(h x (by simp)).2, and_comm]
  rw [hv]

theorem sufixo_iff {s t : List Nat} {i : Nat} {P : Nat → Prop} (hi : i < t.length) :
    (s.length = i + 1 ∧ s.take i = t.take i ∧ P (s.getD i 0)) ↔
      ∃ y, s = t.take i ++ [y] ∧ P y := by
  constructor
  · rintro ⟨hl, ht, hp⟩
    obtain ⟨y, hy⟩ : ∃ y, s.drop i = [y] :=
      List.length_eq_one_iff.mp (by simp [List.length_drop, hl])
    have hs : s = s.take i ++ [y] := by rw [← hy, List.take_append_drop]
    refine ⟨y, ht ▸ hs, ?_⟩
    have : s.getD i 0 = y := by
      rw [hs]; simp [List.getD_eq_getElem?_getD, List.length_take, hl]
    exact this ▸ hp
  · rintro ⟨y, rfl, hp⟩
    have hl : (t.take i).length = i := by simp; omega
    refine ⟨by simp [hl], by simp [List.take_left' hl], ?_⟩
    simpa [List.getD_eq_getElem?_getD, List.getElem?_append_right, hl] using hp

/-- O que o verificador aceita logo depois de um rótulo `a`: o mesmo número com a letra seguinte
num dos sufixos (`54-A` → `54-B`, `359-M-A` → `359-N`) ou uma letra nova (`54` → `54-A`), ou o
número seguinte sem letra (nas alíneas, com o pulo de k, w e y). -/
theorem segue_iff {a b : Rotulo} :
    segue a b = true ↔
      (b.base = a.base ∧ (b.sufixos = a.sufixos ++ [1] ∨
        ∃ i < a.sufixos.length, ∃ y, b.sufixos = a.sufixos.take i ++ [y] ∧
          letraSegue (a.sufixos.getD i 0) y = true)) ∨
      (b.sufixos = [] ∧ passo a.nivel a.base b.base = true) := by
  simp only [segue, Bool.or_eq_true, Bool.and_eq_true, beq_iff_eq, List.any_eq_true,
    List.mem_range, List.isEmpty_iff]
  have : ∀ i, i < a.sufixos.length →
      ((b.sufixos.length = i + 1 ∧ b.sufixos.take i = a.sufixos.take i) ∧
        letraSegue (a.sufixos.getD i 0) (b.sufixos.getD i 0) = true ↔
      ∃ y, b.sufixos = a.sufixos.take i ++ [y] ∧ letraSegue (a.sufixos.getD i 0) y = true) :=
    fun i hi => and_assoc.trans (sufixo_iff (P := fun y => letraSegue (a.sufixos.getD i 0) y = true) hi)
  constructor
  · rintro (⟨hb, h | ⟨i, hi, h⟩⟩ | h)
    · exact .inl ⟨hb, .inl h⟩
    · exact .inl ⟨hb, .inr ⟨i, hi, (this i hi).mp h⟩⟩
    · exact .inr h
  · rintro (⟨hb, h | ⟨i, hi, h⟩⟩ | h)
    · exact .inl ⟨hb, .inl h⟩
    · exact .inl ⟨hb, .inr ⟨i, hi, (this i hi).mpr h⟩⟩
    · exact .inr h

/-- Alíneas sem letra acrescida: sem falha se e só se são um parágrafo único sozinho, ou não têm
parágrafo único, começam em `a` e cada uma é a letra seguinte da anterior, pulando no máximo k, w
ou y. -/
theorem falhasIrmaos_alineas {n : Norma} {l : List (Rotulo × Dispositivo)}
    (h : ∀ x ∈ l, x.1.nivel = "ali" ∧ x.1.sufixos = []) :
    falhasIrmaos n l = [] ↔
      (∃ x, l = [x] ∧ x.1.unico = true) ∨
      ((∀ x ∈ l, x.1.unico = false) ∧ (∀ a ∈ (l.map (·.1.base)).head?, a = 1) ∧
        Vizinhos (fun x y => y = x + 1 ∨ (y = x + 2 ∧ (x = 10 ∨ x = 22 ∨ x = 24)))
          (l.map (·.1.base))) := by
  rw [falhasIrmaos_eq_nil, vizinhos_map]
  have hseg : ∀ a ∈ l, ∀ b ∈ l, (segue a.1 b.1 = true ↔
      (b.1.base = a.1.base + 1 ∨ (b.1.base = a.1.base + 2 ∧
        (a.1.base = 10 ∨ a.1.base = 22 ∨ a.1.base = 24)))) := by
    intro a ha b hb
    obtain ⟨hna, hsa⟩ := h a ha
    obtain ⟨-, hsb⟩ := h b hb
    simp [segue, hsa, hsb, passo, hna, letraSegue, or_assoc]
  rw [vizinhos_congr hseg]
  have hh : (∀ a ∈ l.head?, a.1.base = 1 ∧ a.1.sufixos = []) ↔
      (∀ a ∈ (l.map (·.1.base)).head?, a = 1) := by
    cases l with
    | nil => simp
    | cons x xs => simp [(h x (by simp)).2]
  rw [hh]

theorem falhasNumeracao_eq_nil {n : Norma} :
    falhasNumeracao n = [] ↔ ∀ g ∈ grupos n, falhasIrmaos n g = [] := by
  simp [falhasNumeracao, List.flatMap_eq_nil_iff]

/-! ### As decisões do STF -/

/-- Toda remissão que passa contra as normas citadas em vigor passa contra o texto delas. Dito ao
contrário: a mesma remissão que falha no texto falha na norma; a norma só acrescenta falhas.
Vale para cada remissão, com as decisões aplicadas às normas citadas. Não vale para a lista do
relatório, se a norma que cita também receber as decisões: um dispositivo anulado deixa de
responder pelas suas remissões (`citaVigente`), e as falhas dele saem da lista. -/
theorem passa_na_norma_passa_no_texto {b : String → Option Norma} {ds : List Decisao}
    {n : Norma} {r : Remissao} :
    verificarRemissaoEm (fun i => (b i).map (aplicar ds)) n r = none →
      verificarRemissaoEm b n r = none := by
  rw [verificarRemissaoEm_eq_none, verificarRemissaoEm_eq_none]
  rintro ⟨alvo', d', h1, h2, h3⟩
  obtain ⟨alvo, hb, rfl⟩ := Option.map_eq_some_iff.mp h1
  rw [buscar_aplicar] at h2
  obtain ⟨d, hd, rfl⟩ := Option.map_eq_some_iff.mp h2
  exact ⟨alvo, d, hb, hd, marcar_vigente h3⟩

/-- Mais decisões, mais falhas: se toda decisão de `ds` está em `ds'`, uma remissão que passa na
norma com `ds'` passa na norma com `ds`. -/
theorem passa_com_mais_passa_com_menos {b : String → Option Norma} {ds ds' : List Decisao}
    (h : ∀ x ∈ ds, x ∈ ds') {n : Norma} {r : Remissao} :
    verificarRemissaoEm (fun i => (b i).map (aplicar ds')) n r = none →
      verificarRemissaoEm (fun i => (b i).map (aplicar ds)) n r = none := by
  rw [verificarRemissaoEm_eq_none, verificarRemissaoEm_eq_none]
  rintro ⟨alvo', d', h1, h2, h3⟩
  obtain ⟨alvo, hb, rfl⟩ := Option.map_eq_some_iff.mp h1
  rw [buscar_aplicar] at h2
  obtain ⟨d, hd, rfl⟩ := Option.map_eq_some_iff.mp h2
  refine ⟨aplicar ds alvo, marcar (ds.filter (·.norma == alvo.id)) d, by simp [hb],
    by simp [buscar_aplicar, hd], ?_⟩
  rw [marcar_vigente_iff] at h3 ⊢
  refine ⟨h3.1, ?_⟩
  rw [Bool.eq_false_iff] at h3 ⊢
  intro hc
  obtain ⟨x, hx, hxa⟩ := List.any_eq_true.mp hc
  rw [List.mem_filter] at hx
  exact h3.2 (List.any_eq_true.mpr ⟨x, List.mem_filter.mpr ⟨h x hx.1, hx.2⟩, hxa⟩)

/-- Só o conjunto das decisões importa para que cada remissão passe ou falhe. -/
theorem passa_congr {b : String → Option Norma} {ds ds' : List Decisao}
    (h : ∀ x, x ∈ ds ↔ x ∈ ds') {n : Norma} {r : Remissao} :
    verificarRemissaoEm (fun i => (b i).map (aplicar ds)) n r = none ↔
      verificarRemissaoEm (fun i => (b i).map (aplicar ds')) n r = none :=
  ⟨passa_com_mais_passa_com_menos (fun x hx => (h x).mpr hx),
   passa_com_mais_passa_com_menos (fun x hx => (h x).mp hx)⟩

/-- Só o conjunto das decisões importa também para o tipo da falha de cada remissão. A causa
não: na norma, a origem anotada é o processo da primeira decisão que alcança o dispositivo. -/
theorem tipo_congr {b : String → Option Norma} {ds ds' : List Decisao}
    (h : ∀ x, x ∈ ds ↔ x ∈ ds') {n : Norma} {r : Remissao} :
    (verificarRemissaoEm (fun i => (b i).map (aplicar ds)) n r).map (·.tipo) =
      (verificarRemissaoEm (fun i => (b i).map (aplicar ds')) n r).map (·.tipo) := by
  cases hb : b r.norma with
  | none => simp [verificarRemissaoEm, hb]
  | some alvo =>
    cases hd : alvo.buscar r.alvo with
    | none => simp [verificarRemissaoEm, hb, buscar_aplicar, hd]
    | some d =>
      rw [tipo_da_falha (alvo := aplicar ds alvo) (d := marcar (ds.filter (·.norma == alvo.id)) d)
          (by simp [hb]) (by simp [buscar_aplicar, hd]),
        tipo_da_falha (alvo := aplicar ds' alvo) (d := marcar (ds'.filter (·.norma == alvo.id)) d)
          (by simp [hb]) (by simp [buscar_aplicar, hd])]
      have : ∀ f : Decisao → Bool,
          (ds.filter (·.norma == alvo.id)).any f = (ds'.filter (·.norma == alvo.id)).any f := by
        intro f; rw [Bool.eq_iff_iff]; simp [List.any_eq_true, h]
      simp only [marcar_situacao, situacaoNova, this]

end Direito
