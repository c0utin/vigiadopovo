import Direito.Kernel.Ordenacao

/-!
# A ponte: as funções em números dão o que as verificações dão sobre a mesma `Norma`

Sobre o corpus `corpusDe C T` que os dados gerados representam:

* `remissoes_ponte`: as falhas de `falhasRemK` são, com o texto de volta, as remissões que
  `verificarRemissao` reprova, projetadas em (tipo, norma, dispositivo, norma citada, endereço citado).
* `numeracao_ponte`: as falhas de `falhasNumK` são as de `falhasNumeracao`, projetadas em
  (tipo, norma, dispositivo).
* `falhas_ponte`: o mesmo para `falhas`, a lista do relatório.

As hipóteses (`Valido`): `Mascaras C` e `indices C T = true`, que o kernel prova sobre os dados do
núcleo (`Nucleo.mascaras`, `Nucleo.indices_CT`), e `transcrito C T = true` (fatos sobre o texto,
que `lake exe conferir` confere em tempo de execução). A ponte da numeração usa só parte deles.
Os textos `detalhe`, `redacao` e `causa` das falhas ficam de fora das projeções.
-/

namespace Direito.Kernel

/-! ## Máscaras: o bit é `List.find?` -/

/-- O que cada bit da máscara diz da lista de onde veio. -/
def Rep {α} [TemSituacao α] (m : M) (l : List α) : Prop :=
  ∀ e, m.vista.testBit e = (achar l e).isSome ∧
    m.vig.testBit e = ((achar l e).map TemSituacao.s == some .vigente) ∧
    m.rev.testBit e = ((achar l e).map TemSituacao.s == some .revogado) ∧
    m.vet.testBit e = ((achar l e).map TemSituacao.s == some .vetado) ∧
    m.inc.testBit e = ((achar l e).map TemSituacao.s == some .inconstitucional)

theorem rep_nil {α} [TemSituacao α] : Rep (α := α) ⟨0, 0, 0, 0, 0⟩ [] := by
  intro e; simp [achar]

theorem rep_seq {α} [TemSituacao α] {a b : M} {la lb : List α} (ha : Rep a la) (hb : Rep b lb) :
    Rep (a.seq b) (la ++ lb) := by
  intro e
  obtain ⟨a1, a2, a3, a4, a5⟩ := ha e
  obtain ⟨b1, b2, b3, b4, b5⟩ := hb e
  have hf : achar (la ++ lb) e = (achar la e).or (achar lb e) := by
    simp [achar, List.find?_append]
  simp only [M.seq, Nat.testBit_or, Nat.testBit_xor, Nat.testBit_and, hf, a1, a2, a3, a4, a5,
    b1, b2, b3, b4, b5]
  cases achar la e <;> cases achar lb e <;> simp

theorem rep_um {α} [TemSituacao α] (d : α) :
    Rep (M.um (TemSituacao.e d) (TemSituacao.s d)) [d] := by
  intro e
  by_cases h : TemSituacao.e d = e
  · subst h
    cases hs : TemSituacao.s d <;> simp [M.um, achar, Nat.one_shiftLeft, hs]
  · cases hs : TemSituacao.s d <;> simp [M.um, achar, Nat.one_shiftLeft, h]

theorem rep_maskL {α} [TemSituacao α] : ∀ l : List α, Rep (maskL l) l
  | [] => rep_nil
  | d :: l => by
    have := rep_seq (rep_um d) (rep_maskL l)
    simpa [maskL] using this

theorem rep_maskC {α} [TemSituacao α] : ∀ cs : List (List α), Rep (maskC cs) cs.flatten
  | [] => by simpa [maskC] using rep_nil
  | c :: cs => by
    have := rep_seq (rep_maskL c) (rep_maskC cs)
    simpa [maskC] using this

/-- A máscara responde o que `find?` responde na lista em ordem de texto. -/
theorem sit_eq {α} [TemSituacao α] {m : M} {l : List α} (h : Rep m l) (e : Nat) :
    m.sit e = (achar l e).map TemSituacao.s := by
  obtain ⟨h1, h2, h3, h4, h5⟩ := h e
  unfold M.sit
  rw [h1, h2, h3, h4]
  cases hx : achar l e with
  | none => simp
  | some d => cases hs : TemSituacao.s d <;> simp [hs]

/-! ## Tabelas em ordem estrita: endereços distintos -/

theorem crescente_pairwise : ∀ {l : List String}, crescente l = true → l.Pairwise (· < ·)
  | [], _ => .nil
  | [_], _ => List.pairwise_singleton _ _
  | a :: b :: r, h => by
    simp only [crescente, Bool.and_eq_true, decide_eq_true_eq] at h
    have ih := crescente_pairwise h.2
    refine List.Pairwise.cons ?_ ih
    intro c hc
    rcases List.mem_cons.mp hc with rfl | hc
    · exact h.1
    · exact Std.lt_trans h.1 (List.rel_of_pairwise_cons ih hc)

theorem crescente_nodup {l : List String} (h : crescente l = true) : l.Nodup :=
  (crescente_pairwise h).imp fun h' he => by subst he; exact Std.lt_irrefl h'

/-- Endereços distintos: dois números dentro da tabela com o mesmo texto são o mesmo número. -/
theorem E_inj {t : Textos} (h : crescente t.enderecos = true) {a b : Nat}
    (ha : a < t.enderecos.length) (hb : b < t.enderecos.length) :
    (t.E a == t.E b) = (a == b) := by
  have := (crescente_nodup h).getD_inj (fallback := "") ha hb
  unfold Textos.E
  by_cases hab : a = b
  · subst hab; simp
  · simp only [beq_eq_false_iff_ne.mpr hab]
    exact beq_eq_false_iff_ne.mpr fun h' => hab (this.mp h')

theorem getD_of_lt {α} {l : List α} {i : Nat} {d : α} (h : i < l.length) : l.getD i d = l[i] := by
  simp [List.getD_eq_getElem?_getD, h]

theorem find?_congr {α} {p q : α → Bool} :
    ∀ {l : List α}, (∀ x ∈ l, p x = q x) → l.find? p = l.find? q
  | [], _ => rfl
  | x :: l, h => by
    rw [List.find?_cons, List.find?_cons, h x (by simp),
      find?_congr (fun y hy => h y (List.mem_cons_of_mem _ hy))]

/-- Buscar um endereço na norma gerada é buscar o número na lista dos dispositivos. -/
theorem buscar_dec {T : List Textos} {L : Lei} {t : Textos} (hc : crescente t.enderecos = true)
    (hd : ∀ d ∈ L.disp.flatten, d.e < t.enderecos.length) {k : Nat} (hk : k < t.enderecos.length) :
    (normaDe T L t).buscar (t.E k) = (achar L.disp.flatten k).map (Disp.dec t) := by
  simp only [Norma.buscar, normaDe, List.find?_map, achar]
  congr 1
  apply find?_congr
  intro d hdm
  simp only [Function.comp, Disp.dec]
  exact E_inj hc (hd d hdm) hk

/-! ## O corpus: achar a norma pelo identificador -/

theorem find?_zip_id {C : List Lei} {T : List Textos} (hl : C.length = T.length)
    (hn : (T.map (·.id)).Nodup) {j : Nat} (hj : j < C.length) :
    (C.zip T).find? (fun p => p.2.id == (T.getD j default).id) = some (C[j], T[j]'(hl ▸ hj)) := by
  induction C generalizing T j with
  | nil => simp at hj
  | cons L C ih =>
    cases T with
    | nil => simp at hl
    | cons t T =>
      simp only [List.length_cons, Nat.add_right_cancel_iff] at hl
      simp only [List.map_cons, List.nodup_cons, List.mem_map] at hn
      cases j with
      | zero => simp
      | succ j =>
        simp only [List.length_cons, Nat.add_lt_add_iff_right] at hj
        have hne : (t.id == (T.getD j default).id) = false := by
          rw [beq_eq_false_iff_ne]
          intro he
          apply hn.1
          refine ⟨T.getD j default, ?_, he.symm⟩
          rw [getD_of_lt (hl ▸ hj)]
          exact List.getElem_mem _
        simp only [List.zip_cons_cons, List.find?_cons, List.getD_cons_succ, hne]
        simpa using ih hl hn.2 hj

/-! ## Remissões -/

/-- As remissões do texto vigente que a verificação reprova, projetadas em (tipo, norma,
dispositivo, norma citada, endereço citado). -/
def remissoesComFalha (c : List Norma) (n : Norma) : List (Tipo × String × String × String × String) :=
  (n.remissoes.filter (citaVigente n)).filterMap fun r =>
    (verificarRemissao c n r).map fun f => (f.tipo, f.norma, f.onde, r.norma, r.alvo)

/-- Uma falha em números, com o texto de volta. -/
def decR (T : List Textos) (t : Textos) (f : FalhaR) : Tipo × String × String × String × String :=
  (f.tipo, t.id, t.E f.onde, (T.getD f.norma default).id, (T.getD f.norma default).E f.alvo)

/-- O que se usa dos dados gerados: as máscaras e os índices, que o kernel prova
(`Nucleo.mascaras`, `Nucleo.indices_CT`), as pistas, que o kernel também prova (`Nucleo.pistas_CT`),
e os fatos sobre o texto (`transcrito`). -/
structure Valido (C : List Lei) (T : List Textos) : Prop where
  mascaras : Mascaras C
  indices : indices C T = true
  pistas : pistasOk C T = true
  transcricao : transcrito C T = true

theorem Valido.len {C : List Lei} {T : List Textos} (h : Valido C T) : C.length = T.length := by
  have := h.indices
  simp only [Kernel.indices, Bool.and_eq_true, beq_iff_eq] at this
  exact this.1.1

theorem Valido.nodup {C : List Lei} {T : List Textos} (h : Valido C T) : (T.map (·.id)).Nodup := by
  have := h.indices
  simp only [Kernel.indices, Bool.and_eq_true, decide_eq_true_eq] at this
  exact this.1.2

theorem Valido.rep {C : List Lei} {T : List Textos} (h : Valido C T) {L : Lei} (hL : L ∈ C) :
    Rep L.m L.disp.flatten := by
  rw [h.mascaras L hL]; exact rep_maskC _

/-- Os fatos de `Lei.indices` e `Lei.transcrita` de uma norma do corpus gerado, um a um. -/
theorem Valido.lei {C : List Lei} {T : List Textos} (h : Valido C T) {L : Lei} {t : Textos}
    (hm : (L, t) ∈ C.zip T) :
      crescente t.enderecos = true ∧ crescente t.chaves = true ∧
      (∀ d ∈ L.disp.flatten, d.e < t.enderecos.length ∧ d.g < t.chaves.length ∧
        Rotulo.ler (t.E d.e) = some d.rot.dec ∧
        pai (t.E d.e) ++ "|" ++ nomeNivel d.rot.nivel = t.chaves.getD d.g "") ∧
      (∀ r ∈ L.rem, r.site < t.enderecos.length ∧ r.norma < C.length ∧
        r.alvo < (T.getD r.norma default).enderecos.length) := by
  have hi := h.indices
  have ht := h.transcricao
  simp only [Kernel.indices, transcrito, Bool.and_eq_true, List.all_eq_true] at hi ht
  have hi := hi.2 _ hm
  have ht := ht _ hm
  simp only [Lei.indices, Lei.transcrita, Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq,
    beq_iff_eq] at hi ht
  exact ⟨ht.1.1, ht.1.2, fun d hd => ⟨(hi.1 d hd).1, (hi.1 d hd).2, (ht.2 d hd).1, (ht.2 d hd).2⟩,
    fun r hr => ⟨(hi.2 r hr).1.1, (hi.2 r hr).1.2, (hi.2 r hr).2⟩⟩

/-- Uma falha de `verificarK` guarda o dispositivo, a norma, o endereço, o trecho e as pistas da
remissão; só o tipo é calculado. -/
theorem verificarK_tipo (C : List Lei) (m : M) (r : Rem) :
    ∃ o : Option Tipo, verificarK C m r = o.map fun ty => ⟨ty, r.site, r.norma, r.alvo, r.trecho, r.pistas⟩ := by
  unfold verificarK
  repeat' split
  all_goals first | exact ⟨none, rfl⟩ | exact ⟨some _, rfl⟩ | exact ⟨_, rfl⟩

/-- O que `pistasOk` diz de uma remissão de uma norma do corpus gerado. -/
theorem Valido.pistas_rem {C : List Lei} {T : List Textos} (h : Valido C T) {L : Lei} (hL : L ∈ C)
    {r : Rem} (hr : r ∈ L.rem) :
    (C.getD r.norma default).m.sit r.alvo ≠ none ∨
      ((∀ k ∈ r.pistas, k < (T.getD r.norma default).enderecos.length) ∧
        r.pistas.map (T.getD r.norma default).E = consultas ((T.getD r.norma default).E r.alvo)) := by
  have := h.pistas
  simp only [pistasOk, Lei.pistasOk, List.all_eq_true] at this
  have := this L hL r hr
  simpa only [Bool.or_eq_true, bne_iff_ne, ne_eq, Bool.and_eq_true, List.all_eq_true,
    decide_eq_true_eq, beq_iff_eq] using this

/-! ## A causa: só os endereços de `consultas` importam -/

theorem causaEm_ancestral_congr {b b' : String → Option Dispositivo} :
    ∀ (n : Nat) (e : String), (∀ s ∈ consultas.ancestrais n e, b s = b' s) →
      causaEm.ancestral b n e = causaEm.ancestral b' n e
  | 0, _, _ => rfl
  | n + 1, e, h => by
    have he := h e (by simp [consultas.ancestrais])
    unfold causaEm.ancestral
    rw [he]
    cases b' e with
    | some d => rfl
    | none =>
      by_cases h0 : e = ""
      · simp [h0]
      · simp only [h0, ite_false]
        exact causaEm_ancestral_congr n (pai e)
          (fun s hs => h s (by simp [consultas.ancestrais, h0, hs]))

/-- `causaEm` só consulta os endereços de `consultas`. -/
theorem causaEm_congr {b b' : String → Option Dispositivo} {e : String}
    (h : ∀ s ∈ consultas e, b s = b' s) : causaEm b e = causaEm b' e := by
  have ha := causaEm_ancestral_congr (b := b) (b' := b') (segmentos e).length (pai e)
    (fun s hs => h s (by simp [consultas, hs]))
  unfold causaEm
  rw [h e (by simp [consultas]), h (pai e ++ "/par.1") (by simp [consultas]), ha]

/-- Buscar pelas pistas é buscar na norma gerada, para os endereços das pistas. -/
theorem buscarPistas_eq {T : List Textos} {L : Lei} {t : Textos} (hc : crescente t.enderecos = true)
    (hd : ∀ d ∈ L.disp.flatten, d.e < t.enderecos.length) {ks : List Nat}
    (hk : ∀ k ∈ ks, k < t.enderecos.length) {s : String} (hs : s ∈ ks.map t.E) :
    buscarPistas t L ks s = (normaDe T L t).buscar s := by
  obtain ⟨k, hkm, rfl⟩ := List.mem_map.mp hs
  have hsome : (ks.find? (t.E · == t.E k)).isSome := List.find?_isSome.mpr ⟨k, hkm, by simp⟩
  obtain ⟨k', hk'⟩ := Option.isSome_iff_exists.mp hsome
  have hmem := List.mem_of_find?_eq_some hk'
  have heq : t.E k' = t.E k := by simpa using List.find?_some hk'
  rw [buscarPistas, hk', Option.bind_some, ← heq, buscar_dec hc hd (hk k' hmem)]

/-- **Uma remissão, inteira.** O que `citaVigente` e `verificarRemissao` dizem é a falha em números,
com o texto de volta: tipo, norma, dispositivo, detalhe, redação e causa. -/
theorem verificar_completo {C : List Lei} {T : List Textos} (hv : Valido C T) {L : Lei} {t : Textos}
    (hm : (L, t) ∈ C.zip T) {r : Rem} (hr : r ∈ L.rem) :
    (if citaVigente (normaDe T L t) (r.dec T t) then
      verificarRemissao (corpusDe C T) (normaDe T L t) (r.dec T t) else none) =
      (verificarK C L.m r).map (FalhaR.dec C T L t) := by
  obtain ⟨hc, -, hd, hrs⟩ := hv.lei hm
  have hd' : ∀ d ∈ L.disp.flatten, d.e < t.enderecos.length := fun d h => (hd d h).1
  obtain ⟨hsite, hnorma, halvo⟩ := hrs r hr
  have hLC : L ∈ C := (List.of_mem_zip hm).1
  have hTl : r.norma < T.length := hv.len ▸ hnorma
  obtain ⟨L', t', hCL, hTt, hm'⟩ : ∃ L' t', C[r.norma]? = some L' ∧ T.getD r.norma default = t' ∧
      (L', t') ∈ C.zip T := by
    refine ⟨C[r.norma], T[r.norma], List.getElem?_eq_getElem hnorma, getD_of_lt hTl, ?_⟩
    have hz : r.norma < (C.zip T).length := by simp only [List.length_zip]; omega
    have : (C.zip T)[r.norma] = (C[r.norma], T[r.norma]) := by simp
    rw [← this]; exact List.getElem_mem _
  have hCg : C.getD r.norma default = L' := by
    rw [List.getD_eq_getElem?_getD, hCL]; rfl
  have hCg' : C[r.norma]?.getD default = L' := by rw [hCL]; rfl
  have hTt' : T[r.norma]?.getD default = t' := by rw [← hTt, List.getD_eq_getElem?_getD]
  have hL'C : L' ∈ C := (List.of_mem_zip hm').1
  obtain ⟨hc', -, hd2, -⟩ := hv.lei hm'
  have hd2' : ∀ d ∈ L'.disp.flatten, d.e < t'.enderecos.length := fun d h => (hd2 d h).1
  have hp := hv.pistas_rem hLC hr
  rw [hTt, hCg] at hp
  rw [hTt] at halvo
  have e1 : (r.dec T t).norma = t'.id := by simp only [Rem.dec, hTt]
  have e2 : (r.dec T t).alvo = t'.E r.alvo := by simp only [Rem.dec, hTt]
  have e3 : (r.dec T t).dispositivo = t.E r.site := rfl
  have e4 : (normaDe T L t).id = t.id := rfl
  have e5 : (r.dec T t).trecho = t.trechos.getD r.trecho "" := rfl
  have hb : (corpusDe C T).find? (fun x => x.id == t'.id) = some (normaDe T L' t') := by
    have := find?_zip_id hv.len hv.nodup hnorma
    rw [hTt] at this
    simp only [corpusDe, List.find?_map]
    have hp : ((fun x : Norma => x.id == t'.id) ∘ fun p : Lei × Textos => normaDe T p.1 p.2) =
        (fun p : Lei × Textos => p.2.id == t'.id) := rfl
    rw [hp, this]
    have : C[r.norma] = L' := Option.some.inj ((List.getElem?_eq_getElem hnorma).symm.trans hCL)
    subst this
    have : T[r.norma]'(hv.len ▸ hnorma) = t' := (getD_of_lt hTl).symm.trans hTt
    subst this
    rfl
  have hown := buscar_dec (T := T) hc hd' hsite
  have halv := buscar_dec (T := T) (L := L') hc' hd2' halvo
  have hsitK := sit_eq (hv.rep hLC) r.site
  have halvK := sit_eq (hv.rep hL'C) r.alvo
  simp only [citaVigente, verificarRemissao, verificarRemissaoEm, verificarK, e1, e2, e3, e4, e5,
    hown, hb, halv, hsitK, halvK, hCL]
  cases ha : achar L.disp.flatten r.site with
  | none => simp
  | some d =>
    cases hs : d.s with
    | revogado | vetado | inconstitucional => simp [Disp.dec, hs]
    | vigente =>
      simp only [Option.map_some, Option.any_some, Disp.dec, hs, TemSituacao.s_disp,
        beq_self_eq_true, ite_true, bne_self_eq_false, Bool.false_eq_true, ite_false]
      cases hx : achar L'.disp.flatten r.alvo with
      | none =>
        rw [halvK, hx] at hp
        obtain ⟨hk, hmap⟩ := hp.resolve_left (by simp)
        have hcausa : causa (normaDe T L' t') (t'.E r.alvo) =
            causaEm (buscarPistas t' L' r.pistas) (t'.E r.alvo) :=
          causaEm_congr fun s hs => (buscarPistas_eq hc' hd2' hk (hmap ▸ hs)).symm
        simp [FalhaR.dec, hCg', hTt', origemEm, ha, hcausa]
      | some x =>
        cases hxs : x.s <;>
          simp [Disp.dec, hxs, situacaoParaTipo, FalhaR.dec, hCg', hTt', origemEm, hx, ha]

/-- Uma remissão: o que o kernel calcula é o que `citaVigente` e `verificarRemissao` dizem. -/
theorem verificar_ponte {C : List Lei} {T : List Textos} (hv : Valido C T) {L : Lei} {t : Textos}
    (hm : (L, t) ∈ C.zip T) {r : Rem} (hr : r ∈ L.rem) :
    (if citaVigente (normaDe T L t) (r.dec T t) then
      (verificarRemissao (corpusDe C T) (normaDe T L t) (r.dec T t)).map
        fun f => (f.tipo, f.norma, f.onde, (r.dec T t).norma, (r.dec T t).alvo)
     else none) = (verificarK C L.m r).map (decR T t) := by
  have key := verificar_completo hv hm hr
  obtain ⟨o, ho⟩ := verificarK_tipo C L.m r
  calc _ = (if citaVigente (normaDe T L t) (r.dec T t) then
          verificarRemissao (corpusDe C T) (normaDe T L t) (r.dec T t) else none).map
          fun f => (f.tipo, f.norma, f.onde, (r.dec T t).norma, (r.dec T t).alvo) := by
        split <;> rfl
    _ = _ := by
      rw [key, ho]
      cases o <;> simp [FalhaR.dec, decR, Rem.dec]

theorem filterMap_congr' {α β} {f g : α → Option β} :
    ∀ {l : List α}, (∀ x ∈ l, f x = g x) → l.filterMap f = l.filterMap g
  | [], _ => rfl
  | x :: l, h => by
    rw [List.filterMap_cons, List.filterMap_cons, h x (by simp),
      filterMap_congr' (fun y hy => h y (List.mem_cons_of_mem _ hy))]

/-- **Ponte das remissões.** Numa norma do corpus gerado, `falhasRemK` dá, com o texto de volta,
exatamente as remissões do texto vigente que `verificarRemissao` reprova, na mesma ordem. -/
theorem remissoes_ponte {C : List Lei} {T : List Textos} (hv : Valido C T) {L : Lei} {t : Textos}
    (hm : (L, t) ∈ C.zip T) :
    remissoesComFalha (corpusDe C T) (normaDe T L t) = (falhasRemK C L).map (decR T t) := by
  unfold remissoesComFalha falhasRemK
  rw [List.filterMap_filter, List.map_filterMap]
  conv => lhs; rw [show (normaDe T L t).remissoes = L.rem.map (Rem.dec T t) from rfl]
  rw [List.filterMap_map]
  apply filterMap_congr'
  intro r hr
  have := verificar_ponte hv hm hr
  simp only [Function.comp] at this ⊢
  rw [← this]

/-! ## Numeração -/

@[simp] theorem Disp.dec_endereco (t : Textos) (d : Disp) : (d.dec t).endereco = t.E d.e := rfl

def decP (t : Textos) (x : RotK × Disp) : Rotulo × Dispositivo := (x.1.dec, x.2.dec t)

theorem nomeNivel_ali (k : Nat) : (nomeNivel k == "ali") = (k == 3) := by
  match k with
  | 0 | 1 | 2 | 3 | 4 | 5 => decide
  | _ + 6 => simp [nomeNivel]

theorem segue_dec (a b : RotK) : segue a.dec b.dec = segueK a b := by
  simp only [segue, segueK, RotK.dec, passo, passoK, nomeNivel_ali]

theorem foraDeOrdem_dec (n : Norma) (t : Textos) (hn : n.id = t.id) :
    ∀ l : List (RotK × Disp), foraDeOrdem n (l.map (decP t)) = (foraDeOrdemK l).map (FalhaN.dec t)
  | [] => rfl
  | [_] => rfl
  | (a, da) :: (b, db) :: r => by
    have ih := foraDeOrdem_dec n t hn ((b, db) :: r)
    simp only [List.map_cons] at ih
    simp only [List.map_cons, foraDeOrdem, foraDeOrdemK, decP]
    simp only [decP] at ih
    have hc : ∀ x : RotK, (RotK.dec x).chave = x.chave := fun _ => rfl
    rw [hc, hc]
    split <;> simp [ih, hn, FalhaN.dec] <;> exact ⟨rfl, rfl⟩

theorem lacunas_dec (n : Norma) (t : Textos) (hn : n.id = t.id) :
    ∀ l : List (RotK × Disp), lacunas n (l.map (decP t)) = (lacunasK l).map (FalhaN.dec t)
  | [] => rfl
  | [_] => rfl
  | (a, da) :: (b, db) :: r => by
    have ih := lacunas_dec n t hn ((b, db) :: r)
    simp only [List.map_cons] at ih
    simp only [List.map_cons, lacunas, lacunasK, decP]
    simp only [decP] at ih
    have hc : ∀ x : RotK, (RotK.dec x).chave = x.chave := fun _ => rfl
    rw [hc, hc, segue_dec]
    split
    · simp [ih, hn, FalhaN.dec] <;> exact ⟨rfl, rfl⟩
    · split <;> simp [ih, hn, FalhaN.dec] <;> exact ⟨rfl, rfl⟩

theorem crescentes_dec (t : Textos) (l : List (RotK × Disp)) :
    (l.map (decP t)).mergeSort (fun x y => !(menor y.1.chave x.1.chave)) =
      (msort (fun x y => !(menor y.1.chave x.1.chave)) l).map (decP t) := by
  rw [msort_eq, List.map_mergeSort]
  intro a _ b _
  rfl

@[simp] theorem decP_mk (t : Textos) (r : RotK) (d : Disp) : decP t (r, d) = (r.dec, d.dec t) := rfl
@[simp] theorem RotK.dec_base (r : RotK) : r.dec.base = r.base := rfl
@[simp] theorem RotK.dec_unico (r : RotK) : r.dec.unico = r.unico := rfl
@[simp] theorem RotK.dec_sufixos (r : RotK) : r.dec.sufixos = r.sufixos := rfl

theorem falhasIrmaos_dec (n : Norma) (t : Textos) (hn : n.id = t.id) (l : List (RotK × Disp)) :
    falhasIrmaos n (l.map (decP t)) = (falhasIrmaosK l).map (FalhaN.dec t) := by
  have hf : (l.map (decP t)).filter (!·.1.unico) = (l.filter (!·.1.unico)).map (decP t) := by
    rw [List.filter_map]; rfl
  have hu : (l.map (decP t)).filter (·.1.unico) = (l.filter (·.1.unico)).map (decP t) := by
    rw [List.filter_map]; rfl
  unfold falhasIrmaos falhasOrdenados falhasIrmaosK
  simp only [hf, hu, crescentes_dec, List.map_append]
  generalize l.filter (!·.1.unico) = N
  generalize l.filter (·.1.unico) = U
  congr 1
  · cases U <;> simp [hn, decP, FalhaN.dec, RotK.dec, Disp.dec, ← List.map_drop]
  have h1 := foraDeOrdem_dec n t hn N
  generalize hS : msort (fun x y => !(menor y.1.chave x.1.chave)) N = S
  have h2 := lacunas_dec n t hn S
  cases U with
  | cons u U =>
    obtain ⟨ru, du⟩ := u
    cases N with
    | cons x N =>
      simp only [List.map_cons, decP_mk, List.map_append, List.cons_append,
        List.nil_append] at h1 h2 ⊢
      simp [h1, h2, hn, FalhaN.dec, Disp.dec]
    | nil =>
      have : S = [] := by rw [← hS]; simp [msort, msortF]
      subst this
      simp [foraDeOrdem, foraDeOrdemK, lacunas, lacunasK]
  | nil =>
    cases S with
    | nil =>
      simp only [List.map_nil, List.map_append, List.nil_append] at h1 h2 ⊢
      cases N <;> simp_all
    | cons s S =>
      obtain ⟨a, d⟩ := s
      simp only [List.map_cons, decP_mk, List.map_append] at h1 h2 ⊢
      cases N <;>
      · simp only [List.map_cons, List.map_nil] at h1 ⊢
        by_cases hb : a.base = 1 <;> by_cases hs : a.sufixos = [] <;>
          simp [hb, hs, h1, h2, hn, FalhaN.dec] <;> exact ⟨rfl, rfl⟩

/-! ### `splitBy` comuta com `map` -/

theorem splitBy_loop_map {α β} (f : α → β) (R : β → β → Bool) (R' : α → α → Bool) :
    ∀ (l : List α) (b : α) (r : List α) (acc : List (List α)),
      (∀ x ∈ b :: l, ∀ y ∈ b :: l, R (f x) (f y) = R' x y) →
      List.splitBy.loop R (l.map f) (f b) (r.map f) (acc.map (·.map f)) =
        (List.splitBy.loop R' l b r acc).map (·.map f)
  | [], b, r, acc, _ => by
    simp [List.splitBy.loop, List.map_reverse]
  | a :: l, b, r, acc, h => by
    have hab : R (f b) (f a) = R' b a := h b (by simp) a (by simp)
    have h' : ∀ x ∈ a :: l, ∀ y ∈ a :: l, R (f x) (f y) = R' x y :=
      fun x hx y hy => h x (List.mem_cons_of_mem _ hx) y (List.mem_cons_of_mem _ hy)
    simp only [List.map_cons, List.splitBy.loop, hab]
    cases R' b a
    · simp only
      rw [← splitBy_loop_map f R R' l a [] ((b :: r).reverse :: acc) h']
      simp [List.map_reverse]
    · simp only
      rw [← splitBy_loop_map f R R' l a (b :: r) acc h']
      rfl

theorem splitBy_map {α β} (f : α → β) (R : β → β → Bool) (R' : α → α → Bool) (l : List α)
    (h : ∀ x ∈ l, ∀ y ∈ l, R (f x) (f y) = R' x y) :
    (l.map f).splitBy R = (l.splitBy R').map (·.map f) := by
  cases l with
  | nil => rfl
  | cons a l =>
    simp only [List.map_cons, List.splitBy]
    exact splitBy_loop_map f R R' l a [] [] h

/-! ### Os grupos -/

theorem chaves_lt {t : Textos} (h : crescente t.chaves = true) {a b : Nat}
    (ha : a < t.chaves.length) (hb : b < t.chaves.length) :
    decide (t.chaves.getD a "" < t.chaves.getD b "") = decide (a < b) := by
  have hp := crescente_pairwise h
  rw [getD_of_lt ha, getD_of_lt hb]
  rw [List.pairwise_iff_getElem] at hp
  by_cases hab : a < b
  · simp [hab, hp a b ha hb hab]
  · simp only [hab, decide_false, decide_eq_false_iff_not]
    rcases Nat.lt_or_ge b a with hba | hba
    · exact fun h' => Std.lt_irrefl (Std.lt_trans (hp b a hb ha hba) h')
    · have : a = b := by omega
      subst this; exact Std.lt_irrefl

theorem chaves_eq {t : Textos} (h : crescente t.chaves = true) {a b : Nat}
    (ha : a < t.chaves.length) (hb : b < t.chaves.length) :
    (t.chaves.getD a "" == t.chaves.getD b "") = (a == b) := by
  have := (crescente_nodup h).getD_inj (fallback := "") ha hb
  by_cases hab : a = b
  · subst hab; simp
  · simp only [beq_eq_false_iff_ne.mpr hab]
    exact beq_eq_false_iff_ne.mpr fun h' => hab (this.mp h')

/-- Os grupos de irmãos da norma gerada. Só usa, dos dados, as chaves em ordem estrita e, de cada
dispositivo, o grupo dentro da tabela, o rótulo e a chave do grupo. -/
theorem grupos_ponte {T : List Textos} {L : Lei} {t : Textos} (hch : crescente t.chaves = true)
    (hd : ∀ d ∈ L.disp.flatten, d.g < t.chaves.length ∧ Rotulo.ler (t.E d.e) = some d.rot.dec ∧
      pai (t.E d.e) ++ "|" ++ nomeNivel d.rot.nivel = t.chaves.getD d.g "") :
    grupos (normaDe T L t) = (gruposK L).map (·.map (decP t)) := by
  let H : Nat × RotK × Disp → String × Rotulo × Dispositivo :=
    fun x => (t.chaves.getD x.1 "", x.2.1.dec, x.2.2.dec t)
  let X := L.disp.flatten.map fun d => (d.g, d.rot, d)
  have hX : ∀ x ∈ X, x.1 < t.chaves.length := by
    intro x hx
    obtain ⟨d, hdm, rfl⟩ := List.mem_map.mp hx
    exact (hd d hdm).1
  have hcom : (normaDe T L t).dispositivos.filterMap (fun d => (Rotulo.ler d.endereco).map
      fun r => (pai d.endereco ++ "|" ++ r.nivel, r, d)) = X.map H := by
    simp only [normaDe, List.filterMap_map, X, List.map_map]
    rw [← List.filterMap_eq_map]
    apply filterMap_congr'
    intro d hdm
    obtain ⟨-, h1, h2⟩ := hd d hdm
    simp only [Function.comp, Disp.dec, h1, Option.map_some, H, ← h2]
    rfl
  unfold grupos gruposK
  simp only [hcom]
  have hms : (X.map H).mergeSort (fun x y : String × Rotulo × Dispositivo => !(decide (y.1 < x.1))) =
      (X.mergeSort (fun x y : Nat × RotK × Disp => !(decide (y.1 < x.1)))).map H := by
    refine (List.map_mergeSort ?_).symm
    intro a ha b hb
    simp only [H]
    rw [chaves_lt hch (hX b hb) (hX a ha)]
  rw [hms]
  rw [← msort_eq]
  rw [splitBy_map H (fun x y => x.1 == y.1) (fun x y => x.1 == y.1)]
  · simp only [List.map_map]
    congr 1
    funext g
    simp only [Function.comp, List.map_map]
    rfl
  · intro x hx y hy
    have hx' : x ∈ X := by rw [msort_eq] at hx; exact List.mem_mergeSort.mp hx
    have hy' : y ∈ X := by rw [msort_eq] at hy; exact List.mem_mergeSort.mp hy
    simp only [H]
    exact chaves_eq hch (hX x hx') (hX y hy')

/-- **Ponte da numeração.** Numa norma gerada com as hipóteses de `grupos_ponte`, `falhasNumK` dá,
com o texto de volta, exatamente as falhas de `falhasNumeracao`, inteiras e na mesma ordem. -/
theorem numeracao_ponte {T : List Textos} {L : Lei} {t : Textos} (hch : crescente t.chaves = true)
    (hd : ∀ d ∈ L.disp.flatten, d.g < t.chaves.length ∧ Rotulo.ler (t.E d.e) = some d.rot.dec ∧
      pai (t.E d.e) ++ "|" ++ nomeNivel d.rot.nivel = t.chaves.getD d.g "") :
    falhasNumeracao (normaDe T L t) = (falhasNumK L).map (FalhaN.dec t) := by
  unfold falhasNumeracao falhasNumK
  rw [grupos_ponte hch hd, List.flatMap_map, List.map_flatMap]
  congr 1
  funext g
  exact falhasIrmaos_dec _ t rfl g

/-! ## O relatório -/

theorem flatMap_congr' {α β} {f g : α → List β} :
    ∀ {l : List α}, (∀ x ∈ l, f x = g x) → l.flatMap f = l.flatMap g
  | [], _ => rfl
  | x :: l, h => by
    rw [List.flatMap_cons, List.flatMap_cons, h x (by simp),
      flatMap_congr' (fun y hy => h y (List.mem_cons_of_mem _ hy))]

/-- As falhas de remissão de uma norma do corpus gerado, inteiras. -/
theorem falhasRemissoes_ponte {C : List Lei} {T : List Textos} (hv : Valido C T) {L : Lei}
    {t : Textos} (hm : (L, t) ∈ C.zip T) :
    falhasRemissoes (corpusDe C T) (normaDe T L t) = (falhasRemK C L).map (FalhaR.dec C T L t) := by
  unfold falhasRemissoes falhasRemK
  rw [List.filterMap_filter, List.map_filterMap]
  conv => lhs; rw [show (normaDe T L t).remissoes = L.rem.map (Rem.dec T t) from rfl]
  rw [List.filterMap_map]
  apply filterMap_congr'
  intro r hr
  exact verificar_completo hv hm hr

/-- **Ponte do relatório.** `falhas` sobre o corpus gerado é a lista das falhas em números de cada
norma, com o texto de volta: as mesmas falhas, inteiras (tipo, norma, dispositivo, detalhe,
redação e causa), na mesma ordem. -/
theorem falhas_ponte {C : List Lei} {T : List Textos} (hv : Valido C T) :
    falhas (corpusDe C T) =
      (C.zip T).flatMap fun p =>
        (falhasRemK C p.1).map (FalhaR.dec C T p.1 p.2) ++ (falhasNumK p.1).map (FalhaN.dec p.2) := by
  unfold falhas
  conv => lhs; arg 2; rw [corpusDe]
  rw [List.flatMap_map]
  apply flatMap_congr'
  intro p hp
  obtain ⟨L, t⟩ := p
  obtain ⟨-, hch, hd, -⟩ := hv.lei hp
  rw [falhasRemissoes_ponte hv hp, numeracao_ponte hch (fun d h => ⟨(hd d h).2.1, (hd d h).2.2⟩)]

end Direito.Kernel
