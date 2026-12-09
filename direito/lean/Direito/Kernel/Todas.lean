import Direito.Todas
import Direito.Kernel.Ponte

/-!
# Todas as leis federais, em números, para o kernel

`verificarT` é `verificarRemissaoTodas` (`Direito/Todas.lean`) em números, já com o filtro
`citaVigente`:

* só o texto vigente de uma lei vigente responde pelas suas remissões;
* remissão a lei sem texto no Senado: não verificável (o gerador não a transcreve);
* remissão a lei revogada por inteiro: `leiRevogada`;
* remissão à lei inteira (endereço vazio) de lei vigente: passa;
* remissão a dispositivo de lei sem compilação, ou sem dispositivos: não verificável;
* senão, a verificação do núcleo: o dispositivo citado tem de existir e estar vigente.

`scripts/gerar_lean.py todas` gera, em `dados/kernel/` (fora do Git), lotes de cerca de 200 leis.
Cada lote (`LoteT`) traz as leis vigentes do lote com as suas remissões (`S`), as leis que elas
citam (`A`; `RemT.norma` é a posição nesta lista) e, para cada lei, o identificador e a tabela dos
endereços (`Textos`). Cada lote tem um teorema, provado por `decide +kernel`: dada a hipótese
`conferirLote b lote = true`, as falhas de `verificarRemissaoTodas b` nas leis vigentes do lote são a
lista escrita no teorema, com o texto (tipo, lei, dispositivo, lei citada, endereço citado).

A ponte é `lote_ponte`. A hipótese, `conferirLote b lote = true`, diz que as leis que `b` dá (as
lidas dos arquivos por `carregarTodas`) são as dos números: mesmo identificador, mesma situação,
mesmos dispositivos (endereço e situação, na ordem do texto) e as mesmas remissões a leis do conjunto
(dispositivo, lei e endereço citados, na ordem do texto); e as tabelas de endereços em ordem estrita.
O kernel não lê os arquivos (`String.splitOn`) e compara textos devagar; por isso `lake exe
conferir-todas` confere a hipótese, em tempo de execução, em todos os lotes. A máscara de cada lei,
o kernel a prova junto da lei (`LeiT.m_eq`). A numeração não é verificada aqui.
-/

namespace Direito.Kernel

structure DispT where
  e : Nat
  s : Situacao
  deriving DecidableEq, Repr

instance : TemSituacao DispT := ⟨DispT.e, DispT.s⟩

@[simp] theorem TemSituacao.s_dispT (d : DispT) : TemSituacao.s d = d.s := rfl

/-- Uma remissão: dispositivo que cita, posição da lei citada na lista `A` do lote, endereço citado
(`none`: a lei inteira). -/
structure RemT where
  site : Nat
  norma : Nat
  alvo : Option Nat
  deriving DecidableEq, Repr

/-- Uma lei: dispositivos (em blocos, na ordem do texto), máscara (um literal, com a prova de que é
a dos dispositivos), vigente (não revogada por inteiro) e com compilação. As revogadas entram sem
dispositivos: só se usa a situação delas. -/
structure LeiT where
  disp : List (List DispT)
  m : M
  m_eq : m = maskC disp
  vigente : Bool
  compilada : Bool

structure FalhaT where
  /-- Posição da lei em `S`. -/
  lei : Nat
  tipo : Tipo
  onde : Nat
  norma : Nat
  alvo : Option Nat
  deriving DecidableEq, Repr

def verificarT (A : List LeiT) (own : M) (r : RemT) : Option Tipo :=
  if own.sit r.site != some .vigente then none else
  match A[r.norma]? with
  | none => none
  | some a =>
    if !a.vigente then some .leiRevogada else
    match r.alvo with
    | none => none
    | some e =>
      if !a.compilada || a.disp.flatten.isEmpty then none else
      match a.m.sit e with
      | none => some .inexistente
      | some s => situacaoParaTipo s

def falhasLote (A : List LeiT) : Nat → List (LeiT × List RemT) → List FalhaT
  | _, [] => []
  | k, (L, rs) :: S =>
    rs.filterMap (fun r => (verificarT A L.m r).map fun t => ⟨k, t, r.site, r.norma, r.alvo⟩) ++
      falhasLote A (k + 1) S

/-- Um lote: as leis citadas (`A`) e as suas tabelas (`TA`), as leis vigentes do lote com as suas
remissões (`S`) e as suas tabelas (`TS`). -/
structure LoteT where
  A : List LeiT
  TA : List Textos
  S : List (LeiT × List RemT)
  TS : List Textos

/-! ## De volta ao texto -/

/-- Uma remissão em números, com o texto de volta: (dispositivo, lei citada, endereço citado). -/
def RemT.dec (TA : List Textos) (t : Textos) (r : RemT) : String × String × String :=
  (t.E r.site, (TA.getD r.norma default).id, r.alvo.elim "" (TA.getD r.norma default).E)

/-- Uma falha em números, com o texto de volta: (tipo, lei, dispositivo, lei citada, endereço
citado). -/
def FalhaT.dec (TA TS : List Textos) (f : FalhaT) : Tipo × String × String × String × String :=
  (f.tipo, (TS.getD f.lei default).id, (TS.getD f.lei default).E f.onde,
   (TA.getD f.norma default).id, f.alvo.elim "" (TA.getD f.norma default).E)

/-- As remissões do texto vigente que `verificarRemissaoTodas` reprova, projetadas em (tipo, lei,
dispositivo, lei citada, endereço citado): as falhas de remissão de `todas` (`verificarTexto`). -/
def remissoesTodasComFalha (b : String → Option LeiFederal) (n : Norma) :
    List (Tipo × String × String × String × String) :=
  (n.remissoes.filter (citaVigente n)).filterMap fun r =>
    (verificarRemissaoTodas b n r).join.map fun f => (f.tipo, f.norma, f.onde, r.norma, r.alvo)

/-- As falhas de remissão das leis de `TS`, as leis que `b` dá com esses identificadores. -/
def falhasTodasLote (b : String → Option LeiFederal) (TS : List Textos) :
    List (Tipo × String × String × String × String) :=
  TS.flatMap fun t => ((b t.id).map fun l => remissoesTodasComFalha b l.norma).getD []

/-! ## A hipótese, conferida em tempo de execução -/

/-- A lei `l` é a lei `L` em números, com os endereços de `t`: mesmo identificador e situação e,
se vigente, a mesma compilação e os mesmos dispositivos (endereço e situação, na ordem do texto),
com a tabela em ordem estrita e os números dentro dela. -/
def representa (L : LeiT) (t : Textos) (l : LeiFederal) : Bool :=
  l.norma.id == t.id && l.vigente == L.vigente &&
  (!L.vigente || (l.compilada == L.compilada && crescente t.enderecos &&
    L.disp.flatten.all (·.e < t.enderecos.length) &&
    l.norma.dispositivos.map (fun d => (d.endereco, d.situacao)) ==
      L.disp.flatten.map fun d => (t.E d.e, d.s)))

/-- As remissões de `l` a leis do conjunto (as que `b` acha) são, na ordem do texto, as de `rs`:
mesmo dispositivo, lei e endereço citados. Os números caem dentro das tabelas, e o endereço citado
de um dispositivo nunca é o vazio (que cita a lei inteira). -/
def remissoesConferem (b : String → Option LeiFederal) (A : List LeiT) (TA : List Textos) (t : Textos)
    (l : LeiFederal) (rs : List RemT) : Bool :=
  rs.all (fun r => r.site < t.enderecos.length && r.norma < A.length &&
    r.alvo.all fun e => (TA.getD r.norma default).E e != "") &&
  (l.norma.remissoes.filter fun r => (b r.norma).isSome).map (fun r => (r.dispositivo, r.norma, r.alvo)) ==
    rs.map (RemT.dec TA t)

/-- A hipótese dos teoremas dos lotes: as leis que `b` dá são as dos números. -/
def conferirLote (b : String → Option LeiFederal) (X : LoteT) : Bool :=
  X.A.length == X.TA.length && X.S.length == X.TS.length &&
  (X.A.zip X.TA).all (fun p => (b p.2.id).any (representa p.1 p.2)) &&
  (X.S.zip X.TS).all fun p =>
    p.1.1.vigente && (b p.2.id).any fun l => representa p.1.1 p.2 l && remissoesConferem b X.A X.TA p.2 l p.1.2

/-! ## A ponte -/

/-- O tipo da falha de `verificarRemissaoTodas`, só da lei e do endereço citados. -/
def tipoTodas (b : String → Option LeiFederal) (nm al : String) : Option Tipo :=
  match b nm with
  | none => none
  | some a =>
    if !a.vigente then some .leiRevogada
    else if al == "" then none
    else if !a.compilada || a.norma.dispositivos.isEmpty then none
    else match (a.norma.buscar al).map (·.situacao) with
      | none => some .inexistente
      | some s => situacaoParaTipo s

theorem verificarRemissaoTodas_proj (b : String → Option LeiFederal) (n : Norma) (r : Remissao) :
    (verificarRemissaoTodas b n r).join.map (fun f => (f.tipo, f.norma, f.onde, r.norma, r.alvo)) =
      (tipoTodas b r.norma r.alvo).map fun ty => (ty, n.id, r.dispositivo, r.norma, r.alvo) := by
  unfold verificarRemissaoTodas tipoTodas
  cases hb : b r.norma with
  | none => rfl
  | some a =>
    by_cases hv : a.vigente = true
    · by_cases ha : (r.alvo == "") = true
      · simp [hv, ha]
      · by_cases hc : (!a.compilada || a.norma.dispositivos.isEmpty) = true
        · simp [hv, ha, hc]
        · simp only [hv, ha, hc, Bool.not_true, Bool.false_eq_true, ite_false, verificarRemissaoEm, hb,
            Option.map_some]
          cases hd : a.norma.buscar r.alvo with
          | none => rfl
          | some d => cases hs : d.situacao <;> simp [situacaoParaTipo, hs]
    · simp [hv]

/-- Uma remissão, projetada, só do dispositivo que cita, da lei e do endereço citados. -/
def falhaTodas (b : String → Option LeiFederal) (n : Norma) (x : String × String × String) :
    Option (Tipo × String × String × String × String) :=
  if (n.buscar x.1).any (·.situacao == .vigente) then
    (tipoTodas b x.2.1 x.2.2).map fun ty => (ty, n.id, x.1, x.2.1, x.2.2)
  else none

theorem remissoesTodasComFalha_eq (b : String → Option LeiFederal) (n : Norma) :
    remissoesTodasComFalha b n = ((n.remissoes.filter fun r => (b r.norma).isSome).map
      fun r => (r.dispositivo, r.norma, r.alvo)).filterMap (falhaTodas b n) := by
  unfold remissoesTodasComFalha
  rw [List.filterMap_map, List.filterMap_filter, List.filterMap_filter]
  apply filterMap_congr'
  intro r _
  rw [verificarRemissaoTodas_proj]
  cases hb : b r.norma <;> simp [citaVigente, falhaTodas, tipoTodas, hb]

theorem rep_lei (L : LeiT) : Rep L.m L.disp.flatten := by
  rw [L.m_eq]; exact rep_maskC _

/-- Buscar o endereço `k` na lei que `L` representa é ler a máscara de `L`. -/
theorem buscar_sit {L : LeiT} {t : Textos} {n : Norma} (hc : crescente t.enderecos = true)
    (hd : ∀ d ∈ L.disp.flatten, d.e < t.enderecos.length)
    (heq : n.dispositivos.map (fun d => (d.endereco, d.situacao)) =
      L.disp.flatten.map fun d => (t.E d.e, d.s))
    {k : Nat} (hk : k < t.enderecos.length) :
    (n.buscar (t.E k)).map (·.situacao) = L.m.sit k := by
  have h1 : (n.buscar (t.E k)).map (·.situacao) =
      ((n.dispositivos.map fun d => (d.endereco, d.situacao)).find? (·.1 == t.E k)).map (·.2) := by
    simp [Norma.buscar, List.find?_map, Option.map_map, Function.comp_def]
  rw [h1, heq, List.find?_map, Option.map_map, sit_eq (rep_lei L), achar]
  have : L.disp.flatten.find? ((·.1 == t.E k) ∘ fun d => (t.E d.e, d.s)) =
      L.disp.flatten.find? (TemSituacao.e · == k) := by
    apply find?_congr
    intro d hdm
    exact E_inj hc (hd d hdm) hk
  rw [this]
  rfl

theorem lt_de_E {t : Textos} {k : Nat} (h : (t.E k != "") = true) : k < t.enderecos.length := by
  apply Classical.byContradiction
  intro hk
  simp [Textos.E, List.getD_eq_getElem?_getD, List.getElem?_eq_none (Nat.le_of_not_lt hk)] at h

/-- Os fatos de `representa` de uma lei vigente. -/
theorem representa_vigente {L : LeiT} {t : Textos} {l : LeiFederal} (h : representa L t l = true)
    (hv : L.vigente = true) :
    l.norma.id = t.id ∧ l.vigente = true ∧ l.compilada = L.compilada ∧ crescente t.enderecos = true ∧
      (∀ d ∈ L.disp.flatten, d.e < t.enderecos.length) ∧
      l.norma.dispositivos.map (fun d => (d.endereco, d.situacao)) =
        L.disp.flatten.map fun d => (t.E d.e, d.s) := by
  simp only [representa, hv, Bool.not_true, Bool.false_or, Bool.and_eq_true, beq_iff_eq,
    List.all_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨h1, h2⟩, ⟨⟨⟨h3, h4⟩, h5⟩, h6⟩⟩ := h
  exact ⟨h1, h2, h3, h4, h5, h6⟩

theorem representa_situacao {L : LeiT} {t : Textos} {l : LeiFederal} (h : representa L t l = true) :
    l.norma.id = t.id ∧ l.vigente = L.vigente := by
  simp only [representa, Bool.and_eq_true, beq_iff_eq] at h
  exact ⟨h.1.1, h.1.2⟩

/-- Uma remissão: o que o kernel calcula é o que `verificarRemissaoTodas` diz. -/
theorem verificarT_ponte {b : String → Option LeiFederal} {A : List LeiT} {TA : List Textos}
    (hA : A.length = TA.length) (hAok : (A.zip TA).all (fun p => (b p.2.id).any (representa p.1 p.2)) = true)
    {L : LeiT} {t : Textos} {l : LeiFederal} (hr : representa L t l = true) (hv : L.vigente = true)
    {r : RemT} (hsite : r.site < t.enderecos.length) (hn : r.norma < A.length)
    (hal : r.alvo.all (fun e => (TA.getD r.norma default).E e != "") = true) :
    falhaTodas b l.norma (r.dec TA t) =
      (verificarT A L.m r).map fun ty => (ty, t.id, t.E r.site, (TA.getD r.norma default).id,
        r.alvo.elim "" (TA.getD r.norma default).E) := by
  obtain ⟨hid, -, -, hc, hd, heq⟩ := representa_vigente hr hv
  -- A lei citada.
  have hTn : r.norma < TA.length := hA ▸ hn
  have hmem : (A[r.norma], TA[r.norma]) ∈ A.zip TA := by
    have hz : r.norma < (A.zip TA).length := by simp only [List.length_zip]; omega
    have : (A.zip TA)[r.norma] = (A[r.norma], TA[r.norma]) := by simp
    rw [← this]; exact List.getElem_mem _
  have hT : TA.getD r.norma default = TA[r.norma] := getD_of_lt hTn
  obtain ⟨l', hb', hr'⟩ : ∃ l', b TA[r.norma].id = some l' ∧ representa A[r.norma] TA[r.norma] l' = true := by
    have := List.all_eq_true.mp hAok _ hmem
    simp only at this
    cases hx : b TA[r.norma].id with
    | none => simp [hx] at this
    | some l' => exact ⟨l', rfl, by simpa [hx] using this⟩
  have hsit := buscar_sit hc hd heq hsite
  have hown : (l.norma.buscar (t.E r.site)).any (·.situacao == .vigente) = (L.m.sit r.site == some .vigente) := by
    rw [← hsit]; cases l.norma.buscar (t.E r.site) <;> simp
  obtain ⟨-, hv'⟩ := representa_situacao hr'
  unfold falhaTodas verificarT
  simp only [RemT.dec, hT, hid, hown]
  rw [List.getElem?_eq_getElem hn]
  cases hs : L.m.sit r.site with
  | none => rfl
  | some s0 =>
    cases s0 <;> try rfl
    simp only [beq_self_eq_true, bne_self_eq_false, ite_true, Bool.false_eq_true, ite_false]
    unfold tipoTodas
    rw [hb']
    cases ha : A[r.norma].vigente
    · simp [hv', ha]
    · simp only [hv', ha, Bool.not_true, Bool.false_eq_true, ite_false]
      cases hra : r.alvo with
      | none => rfl
      | some e =>
        rw [hra, hT] at hal
        simp only [Option.all_some] at hal
        have hne : (TA[r.norma].E e == "") = false := by simpa using hal
        obtain ⟨-, -, hcomp, hc', hd', heq'⟩ := representa_vigente hr' ha
        have hvazio : l'.norma.dispositivos.isEmpty = A[r.norma].disp.flatten.isEmpty := by
          simpa only [List.isEmpty_map] using congrArg List.isEmpty heq'
        simp only [Option.elim, hne, Bool.false_eq_true, ite_false, hcomp, hvazio]
        rw [buscar_sit hc' hd' heq' (lt_de_E hal)]

/-- Uma lei: as falhas de remissão que `verificarRemissaoTodas` dá são as que o kernel calcula. -/
theorem lei_ponte {b : String → Option LeiFederal} {A : List LeiT} {TA : List Textos}
    (hA : A.length = TA.length) (hAok : (A.zip TA).all (fun p => (b p.2.id).any (representa p.1 p.2)) = true)
    {L : LeiT} {t : Textos} {l : LeiFederal} {rs : List RemT} (hr : representa L t l = true)
    (hv : L.vigente = true) (hrs : remissoesConferem b A TA t l rs = true) :
    remissoesTodasComFalha b l.norma = rs.filterMap fun r =>
      (verificarT A L.m r).map fun ty => (ty, t.id, t.E r.site, (TA.getD r.norma default).id,
        r.alvo.elim "" (TA.getD r.norma default).E) := by
  simp only [remissoesConferem, Bool.and_eq_true, List.all_eq_true, beq_iff_eq] at hrs
  rw [remissoesTodasComFalha_eq, hrs.2, List.filterMap_map]
  apply filterMap_congr'
  intro r hm
  have := hrs.1 r hm
  simp only [decide_eq_true_eq] at this
  exact verificarT_ponte hA hAok hr hv this.1.1 this.1.2 this.2

theorem getD_drop {α} {l : List α} {k j : Nat} {d : α} : (l.drop k).getD j d = l.getD (k + j) d := by
  simp [List.getD_eq_getElem?_getD]

theorem lote_ponte_de {b : String → Option LeiFederal} {A : List LeiT} {TA : List Textos}
    (hA : A.length = TA.length) (hAok : (A.zip TA).all (fun p => (b p.2.id).any (representa p.1 p.2)) = true)
    (TS₀ : List Textos) :
    ∀ (k : Nat) (S : List (LeiT × List RemT)), S.length = (TS₀.drop k).length →
      (S.zip (TS₀.drop k)).all (fun p => p.1.1.vigente && (b p.2.id).any fun l =>
        representa p.1.1 p.2 l && remissoesConferem b A TA p.2 l p.1.2) = true →
      falhasTodasLote b (TS₀.drop k) = (falhasLote A k S).map (FalhaT.dec TA TS₀)
  | k, [], h, _ => by
    simp only [List.length_nil] at h
    rw [List.eq_nil_of_length_eq_zero h.symm]; rfl
  | k, (L, rs) :: S, h, hok => by
    have hk : k < TS₀.length := by simp at h; omega
    have hd : TS₀.drop k = TS₀[k] :: TS₀.drop (k + 1) := List.drop_eq_getElem_cons hk
    rw [hd] at h hok ⊢
    simp only [List.zip_cons_cons, List.all_cons, Bool.and_eq_true] at hok
    simp only [List.length_cons, Nat.add_right_cancel_iff] at h
    have ih := lote_ponte_de hA hAok TS₀ (k + 1) S h hok.2
    obtain ⟨hv, hl⟩ := hok.1
    obtain ⟨l, hb, hl⟩ : ∃ l, b TS₀[k].id = some l ∧ representa L TS₀[k] l = true ∧
        remissoesConferem b A TA TS₀[k] l rs = true := by
      cases hx : b TS₀[k].id with
      | none => simp [hx] at hl
      | some l => simp only [hx, Option.any_some, Bool.and_eq_true] at hl; exact ⟨l, rfl, hl⟩
    simp only [falhasTodasLote, List.flatMap_cons] at ih ⊢
    rw [ih, hb, Option.map_some, Option.getD_some, lei_ponte hA hAok hl.1 hv hl.2, falhasLote,
      List.map_append, List.map_filterMap]
    congr 1
    apply filterMap_congr'
    intro r _
    simp only [Option.map_map, Function.comp_def, FalhaT.dec, getD_of_lt hk]

/-- **A ponte dos lotes.** Se as leis que `b` dá são as dos números (`conferirLote`), as falhas de
remissão que `verificarRemissaoTodas b` dá nas leis vigentes do lote são, com o texto de volta, as
que o kernel calcula em números (`falhasLote`), na mesma ordem. -/
theorem lote_ponte {b : String → Option LeiFederal} {X : LoteT} (h : conferirLote b X = true) :
    falhasTodasLote b X.TS = (falhasLote X.A 0 X.S).map (FalhaT.dec X.TA X.TS) := by
  simp only [conferirLote, Bool.and_eq_true, beq_iff_eq] at h
  have := lote_ponte_de h.1.1.1 h.1.2 X.TS 0 X.S (by simpa using h.1.1.2) (by simpa using h.2)
  simpa using this

end Direito.Kernel
