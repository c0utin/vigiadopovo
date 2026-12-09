import Direito.Teoremas

/-!
# Hierarquia das normas e competência para o controle concentrado

Dados e funções decidíveis sobre espécies normativas brasileiras: de que normas cada espécie
deriva a validade (`parametros`), e por que ação e em que tribunal ela pode ser levada ao controle
concentrado de constitucionalidade (`vias`, conferida contra as regras escritas à parte em `Cabe`
por `vias_iff`). Os teoremas são provados pelo kernel, por casos sobre os tipos finitos (`decide`).

Regras usadas (cada uma vai citada onde é usada):

* CF, art. 102, I, a: o STF julga a ADI de lei ou ato normativo federal ou estadual e a ADC de
  lei ou ato normativo federal, em face da Constituição Federal.
* Lei nº 9.882/1999, art. 1º, parágrafo único, I: a ADPF alcança lei ou ato normativo federal,
  estadual ou municipal, incluídos os anteriores à Constituição. Art. 4º, § 1º: a ADPF não é
  admitida quando houver outro meio eficaz (subsidiariedade).
* CF, art. 125, § 2º: os Estados instituem a representação de inconstitucionalidade de leis ou atos
  normativos estaduais ou municipais em face da Constituição Estadual, julgada pelo TJ.
* CF, art. 32, *caput* e § 1º: o DF rege-se por lei orgânica e tem as competências legislativas
  reservadas aos Estados e aos Municípios. Súmula 642 do STF: não cabe ADI contra lei do DF
  derivada da sua competência municipal. Lei nº 11.697/2008, art. 8º, I, n: o TJDFT julga a ADI de
  lei ou ato normativo do DF em face da sua Lei Orgânica.
* STF, ADI 815 (1996): normas constitucionais originárias não podem ser declaradas
  inconstitucionais; emendas, sim, em face dos limites do art. 60 (cláusulas pétreas, § 4º).
* STF, ADI 2 (1992): lei anterior à Constituição não é declarada inconstitucional, e sim revogada
  (não recepcionada); não cabe ADI contra ela. A via no STF é a ADPF.
* STF, RE 377.457 (2008): não há hierarquia entre lei complementar e lei ordinária; a diferença é a
  matéria reservada. Por isso nenhuma deriva a validade da outra (`lc_lei_mesmo_nivel`).

Fora do modelo (dito para não sugerir o contrário): decretos (o regulamentar tem por parâmetro a
lei, art. 84, IV, e o STF em regra não admite ADI contra ele; o autônomo do art. 84, VI, admite;
`vias` não decide e `julgar` responde `naoModelado`); ADO e controle difuso; a lei complementar
estadual (tratada como lei estadual); o controle pelo TJ de lei anterior à Constituição estadual.
-/

namespace Direito

inductive Esfera
  | federal | estadual | distrital | municipal
  deriving DecidableEq, Repr

inductive Especie
  /-- Texto originário da Constituição de 1988. -/
  | constituicao
  /-- Emenda constitucional, e o texto da CF ou do ADCT que ela incluiu ou redigiu. -/
  | emenda
  /-- Texto originário do ADCT, promulgado com a CF pelo mesmo poder constituinte originário. -/
  | adct
  | constituicaoEstadual
  /-- Lei orgânica do Município (CF, art. 29) ou do DF (CF, art. 32). -/
  | leiOrganica
  /-- Lei complementar federal. -/
  | lc
  /-- Lei ordinária federal. -/
  | lei
  /-- Decreto-lei (todos anteriores a 5/10/1988; a CF de 1988 não o prevê). -/
  | del
  /-- Medida provisória (CF, art. 62). -/
  | mp
  | leiEstadual
  | leiDistrital
  | leiMunicipal
  | decreto
  deriving DecidableEq, Repr

/-- As combinações de espécie e esfera que existem. -/
def valida : Especie → Esfera → Bool
  | .constituicao, .federal | .emenda, .federal | .adct, .federal | .lc, .federal
  | .lei, .federal | .del, .federal | .mp, .federal => true
  | .constituicaoEstadual, .estadual | .leiEstadual, .estadual => true
  | .leiOrganica, .distrital | .leiOrganica, .municipal => true
  | .leiDistrital, .distrital | .leiMunicipal, .municipal => true
  | .decreto, _ => true
  | _, _ => false

/-- As normas de que uma norma da espécie `e`, na esfera `s`, deriva a validade, e em face das
quais pode ser verificada.

* Constituição e ADCT originários: nada (ADI 815).
* Emenda: a Constituição originária, nos limites do art. 60.
* Constituição estadual: a CF (CF, art. 25, *caput*; ADCT, art. 11).
* Lei orgânica municipal: a Constituição do Estado e a CF (CF, art. 29, *caput*); a do DF, a CF
  (CF, art. 32, *caput*).
* Lei complementar, lei, decreto-lei e medida provisória federais: a CF. A lei complementar não é
  parâmetro da lei ordinária (RE 377.457).
* Lei estadual: a Constituição do Estado (CF, art. 125, § 2º) e a CF.
* Lei distrital: a Lei Orgânica do DF (Lei nº 11.697/2008, art. 8º, I, n) e a CF.
* Lei municipal: a lei orgânica e a Constituição do Estado (CF, arts. 29 e 125, § 2º) e a CF.
  A lei orgânica municipal é parâmetro de validade, mas (diferente da do DF) não de ADI no TJ:
  ali o parâmetro é a Constituição do Estado. `parametros` não distingue as duas coisas.
* Decreto (regulamentar): a lei que regulamenta (CF, art. 84, IV). -/
def parametros : Especie → Esfera → List Especie
  | .constituicao, _ | .adct, _ => []
  | .emenda, _ | .constituicaoEstadual, _ => [.constituicao]
  | .leiOrganica, .municipal => [.constituicaoEstadual, .constituicao]
  | .leiOrganica, _ => [.constituicao]
  | .lc, _ | .lei, _ | .del, _ | .mp, _ => [.constituicao]
  | .leiEstadual, _ => [.constituicaoEstadual, .constituicao]
  | .leiDistrital, _ => [.leiOrganica, .constituicao]
  | .leiMunicipal, _ => [.leiOrganica, .constituicaoEstadual, .constituicao]
  | .decreto, .federal => [.lc, .lei, .del, .mp]
  | .decreto, .estadual => [.leiEstadual]
  | .decreto, .distrital => [.leiDistrital]
  | .decreto, .municipal => [.leiMunicipal]

/-- A esfera do parâmetro `p` de uma norma da esfera `s`: a lei orgânica e o decreto são do mesmo
ente; as outras espécies têm esfera fixa. -/
def esferaDo (p : Especie) (s : Esfera) : Esfera :=
  match p with
  | .constituicao | .emenda | .adct | .lc | .lei | .del | .mp => .federal
  | .constituicaoEstadual | .leiEstadual => .estadual
  | .leiDistrital => .distrital
  | .leiMunicipal => .municipal
  | .leiOrganica | .decreto => s

/-- Uma medida para provar que "deriva a validade de" não tem ciclo. Não é uma hierarquia entre
esferas: lei federal e lei estadual têm o mesmo número porque a relação entre elas é de
competência (CF, arts. 22 a 24), não de hierarquia. Lei complementar e lei ordinária têm o mesmo
número (RE 377.457). -/
def nivel : Especie → Nat
  | .constituicao | .adct => 0
  | .emenda | .constituicaoEstadual => 1
  | .leiOrganica | .lc | .lei | .del | .mp | .leiEstadual => 2
  | .leiDistrital | .leiMunicipal => 3
  | .decreto => 4

/-- `b` é parâmetro direto de `a`: a deriva a validade de b. -/
def DerivaDe (a b : Especie × Esfera) : Prop :=
  valida a.1 a.2 = true ∧ b.1 ∈ parametros a.1 a.2 ∧ b.2 = esferaDo b.1 a.2

/-- Fecho transitivo de `DerivaDe`. -/
inductive Deriva : Especie × Esfera → Especie × Esfera → Prop
  | um {a b} : DerivaDe a b → Deriva a b
  | mais {a b c} : DerivaDe a b → Deriva b c → Deriva a c

/-! ## Hierarquia -/

/-- O texto originário da CF não deriva a validade de nada: nada está acima dele. -/
theorem nada_acima_da_constituicao (s : Esfera) (x : Especie × Esfera) :
    ¬ DerivaDe (.constituicao, s) x := by
  rintro ⟨-, h, -⟩
  simp [parametros] at h

/-- Todo parâmetro de uma norma válida é uma norma válida. -/
theorem valida_parametro : ∀ (e : Especie) (s : Esfera), valida e s = true →
    ∀ p ∈ parametros e s, valida p (esferaDo p s) = true := by
  intro e s; cases e <;> cases s <;> decide

/-- Quem deriva a validade de outra norma tem nível maior que ela. -/
theorem nivel_parametro : ∀ (e : Especie) (s : Esfera), ∀ p ∈ parametros e s, nivel p < nivel e := by
  intro e s; cases e <;> cases s <;> decide

theorem nivel_derivaDe {a b : Especie × Esfera} (h : DerivaDe a b) : nivel b.1 < nivel a.1 :=
  nivel_parametro a.1 a.2 b.1 h.2.1

theorem nivel_deriva {a b : Especie × Esfera} (h : Deriva a b) : nivel b.1 < nivel a.1 := by
  induction h with
  | um h => exact nivel_derivaDe h
  | mais h _ ih => exact Nat.lt_trans ih (nivel_derivaDe h)

/-- "Deriva a validade de" é bem fundada: não há cadeia infinita de parâmetros. -/
theorem derivaDe_bemFundada : WellFounded (fun b a => DerivaDe a b) :=
  Subrelation.wf (fun h => nivel_derivaDe h) (InvImage.wf (fun x : Especie × Esfera => nivel x.1) Nat.lt_wfRel.wf)

/-- Nenhuma norma deriva, direta ou indiretamente, a validade de si mesma. -/
theorem deriva_aciclica (a : Especie × Esfera) : ¬ Deriva a a :=
  fun h => Nat.lt_irrefl _ (nivel_deriva h)

/-- Busca com combustível: a CF é alcançável de `(e, s)` pelos parâmetros. -/
def chegaNaCF : Nat → Especie → Esfera → Bool
  | 0, _, _ => false
  | k + 1, e, s => valida e s && (parametros e s).any fun p =>
      p == .constituicao || chegaNaCF k p (esferaDo p s)

theorem chegaNaCF_deriva : ∀ (k : Nat) (e : Especie) (s : Esfera), chegaNaCF k e s = true →
    Deriva (e, s) (.constituicao, .federal)
  | 0, _, _, h => by simp [chegaNaCF] at h
  | k + 1, e, s, h => by
    simp only [chegaNaCF, Bool.and_eq_true, List.any_eq_true, Bool.or_eq_true, beq_iff_eq] at h
    obtain ⟨hv, p, hp, h⟩ := h
    have hd : DerivaDe (e, s) (p, esferaDo p s) := ⟨hv, hp, rfl⟩
    rcases h with rfl | h
    · exact .um hd
    · exact .mais hd (chegaNaCF_deriva k p _ h)

/-- Toda norma que não é o texto originário da CF ou do ADCT tem a CF como parâmetro, direto ou
através de outras normas (a Constituição do Estado, a lei orgânica, a lei regulamentada). -/
theorem chega_na_constituicao (e : Especie) (s : Esfera) (hv : valida e s = true)
    (h1 : e ≠ .constituicao) (h2 : e ≠ .adct) : Deriva (e, s) (.constituicao, .federal) := by
  apply chegaNaCF_deriva 4
  revert hv h1 h2
  cases e <;> cases s <;> decide

/-- Só o texto originário da CF e do ADCT não deriva a validade de nada (ADI 815): toda outra norma
válida tem parâmetro. -/
theorem sem_parametro_iff (e : Especie) (s : Esfera) (hv : valida e s = true) :
    (∀ x, ¬ DerivaDe (e, s) x) ↔ e = .constituicao ∨ e = .adct := by
  constructor
  · intro h
    refine Classical.byContradiction fun hn => ?_
    rw [not_or] at hn
    cases chega_na_constituicao e s hv hn.1 hn.2 with
    | um hd => exact h _ hd
    | mais hd _ => exact h _ hd
  · rintro (rfl | rfl) x ⟨-, hp, -⟩ <;> simp [parametros] at hp

/-- Lei complementar e lei ordinária: nenhuma deriva a validade da outra, nem direta nem
indiretamente, e as duas têm os mesmos parâmetros (RE 377.457). -/
theorem lc_lei_mesmo_nivel :
    ∀ s s', ¬ Deriva (.lc, s) (.lei, s') ∧ ¬ Deriva (.lei, s) (.lc, s') ∧
      Especie.lc ∉ parametros .lei s ∧ Especie.lei ∉ parametros .lc s ∧
      parametros .lc s = parametros .lei s :=
  fun s s' => ⟨fun h => absurd (nivel_deriva h) (Nat.lt_irrefl 2), fun h => absurd (nivel_deriva h) (Nat.lt_irrefl 2),
    by cases s <;> decide⟩

/-! ## Competência -/

inductive Tribunal
  | stf | tj
  deriving DecidableEq, Repr

inductive Via
  /-- Ação direta de inconstitucionalidade no STF (CF, art. 102, I, a). -/
  | adi
  /-- Ação declaratória de constitucionalidade no STF, só de norma federal (CF, art. 102, I, a). -/
  | adc
  /-- Arguição de descumprimento de preceito fundamental no STF (CF, art. 102, § 1º; Lei nº 9.882/1999). -/
  | adpf
  /-- Representação de inconstitucionalidade no TJ (CF, art. 125, § 2º; no DF, Lei nº 11.697/2008). -/
  | adiTJ
  deriving DecidableEq, Repr

def Via.tribunal : Via → Tribunal
  | .adi | .adc | .adpf => .stf
  | .adiTJ => .tj

def Via.nome : Via → String
  | .adi => "ADI" | .adc => "ADC" | .adpf => "ADPF" | .adiTJ => "ADI-TJ"

/-- Lê a classe do processo: `ADI 571 MC` → ADI. -/
def Via.doProcesso (p : String) : Option Via :=
  match (p.splitOn " ").head? with
  | some "ADI" => some .adi
  | some "ADC" => some .adc
  | some "ADPF" => some .adpf
  | _ => none

/-- Um ato normativo: espécie, esfera, se é anterior à CF de 1988 (promulgada em 5/10/1988) e, só
para o DF, se a lei foi editada na competência municipal (CF, art. 32, § 1º). -/
structure Ato where
  especie : Especie
  esfera : Esfera
  anterior : Bool
  competenciaMunicipal : Bool
  deriving DecidableEq, Repr

/-- As vias principais de controle concentrado do ato.

* Texto originário da CF ou do ADCT: nenhuma (ADI 815).
* Decreto: não modelado (lista vazia; ver `julgar`).
* Anterior a 1988: só ADPF (ADI 2; Lei nº 9.882/1999, art. 1º, parágrafo único, I).
* Emenda, LC, lei, decreto-lei, MP federais: ADI e ADC (CF, art. 102, I, a; ADC de MP: ADC 9).
  ADC de emenda: o texto ("ato normativo federal") a admite, mas não conferi precedente.
* Constituição estadual: ADI (ato normativo estadual, art. 102, I, a).
* Lei orgânica do DF: ADI (o STF a julga, p. ex. ADI 1166 e ADI 7205; não é objeto da ADI do
  TJDFT, que a tem por parâmetro).
* Lei estadual, e lei distrital de competência estadual: ADI no STF e ADI no TJ (art. 125, § 2º).
* Lei municipal, lei orgânica municipal e lei distrital de competência municipal: ADI no TJ e
  ADPF no STF; ADI no STF não (art. 102, I, a não fala de lei municipal; Súmula 642 para o DF).

`vias_iff` prova que, em todo ato válido que não é decreto, esta lista é a que dão as regras
escritas à parte em `Cabe`. -/
def vias (a : Ato) : List Via :=
  match a.especie with
  | .constituicao | .adct | .decreto => []
  | e => if a.anterior then [.adpf] else
    match e, a.esfera with
    | .emenda, _ | .lc, _ | .lei, _ | .del, _ | .mp, _ => [.adi, .adc]
    | .constituicaoEstadual, _ => [.adi]
    | .leiOrganica, .distrital => [.adi]
    | .leiOrganica, _ => [.adiTJ, .adpf]
    | .leiEstadual, _ => [.adi, .adiTJ]
    | .leiDistrital, _ => if a.competenciaMunicipal then [.adiTJ, .adpf] else [.adi, .adiTJ]
    | .leiMunicipal, _ => [.adiTJ, .adpf]
    | _, _ => []

/-- Tribunais que podem julgar o ato em controle concentrado. -/
def tribunais (a : Ato) : List Tribunal :=
  ((vias a).map Via.tribunal).eraseDups

/-- A ADPF alcança o ato (Lei nº 9.882/1999, art. 1º): tudo menos o texto constitucional
originário. Ela é subsidiária (art. 4º, § 1º), então só é via principal quando não há ADI. -/
def cabeADPF (a : Ato) : Bool :=
  a.especie != .constituicao && a.especie != .adct

inductive Veredito
  /-- A via é uma das vias principais do ato. -/
  | competente
  /-- ADPF onde cabia ADI ou ADC: contraria a subsidiariedade (Lei nº 9.882/1999, art. 4º, § 1º),
  mas o STF às vezes a conhece como ADI (fungibilidade). Não é falta de competência. -/
  | subsidiaria
  /-- A via não alcança o ato. -/
  | incompetente
  /-- Decreto: o modelo não decide. -/
  | naoModelado
  deriving DecidableEq, Repr

def Veredito.nome : Veredito → String
  | .competente => "competente" | .subsidiaria => "adpf-subsidiaria"
  | .incompetente => "incompetente" | .naoModelado => "nao-modelado"

def julgar (v : Via) (a : Ato) : Veredito :=
  if a.especie = .decreto then .naoModelado
  else if v ∈ vias a then .competente
  else if v = .adpf ∧ cabeADPF a then .subsidiaria
  else .incompetente

/-! ### As regras, uma a uma

`vias` decide por espécie. `Cabe` escreve as mesmas regras como a lei as dá, pelo âmbito do ato
(federal, estadual ou municipal), sem passar por `vias`; `vias_iff` prova que as duas coincidem. -/

/-- O âmbito do ato no controle concentrado: o da sua esfera; no DF, o da competência que a lei
exerceu (CF, art. 32, § 1º; Súmula 642). A Lei Orgânica do DF é de âmbito estadual. -/
def ambito (a : Ato) : Esfera :=
  match a.esfera with
  | .distrital => if a.especie = .leiDistrital ∧ a.competenciaMunicipal = true then .municipal
      else .estadual
  | s => s

/-- O parâmetro da representação no TJ: a Constituição do Estado (CF, art. 125, § 2º); no DF, a
Lei Orgânica (Lei nº 11.697/2008, art. 8º, I, n). O parâmetro não é objeto da mesma ação. -/
def parametroTJ : Esfera → Especie
  | .distrital => .leiOrganica
  | _ => .constituicaoEstadual

/-- Quando cada via cabe, regra por regra.

* ADI: ato federal ou estadual (CF, art. 102, I, a), posterior à CF (ADI 2), fora do texto
  originário (ADI 815).
* ADC: ato federal (CF, art. 102, I, a), posterior à CF, fora do texto originário.
* ADI no TJ: ato estadual ou municipal (CF, art. 125, § 2º) posterior à CF, que não seja o próprio
  parâmetro.
* ADPF como via principal: fora do texto originário (Lei nº 9.882/1999, art. 1º), quando não cabe
  ADI (art. 4º, § 1º). -/
def Cabe : Via → Ato → Prop
  | .adi, a => a.especie ≠ .constituicao ∧ a.especie ≠ .adct ∧ a.anterior = false ∧
      (ambito a = .federal ∨ ambito a = .estadual)
  | .adc, a => a.especie ≠ .constituicao ∧ a.especie ≠ .adct ∧ a.anterior = false ∧
      ambito a = .federal
  | .adiTJ, a => a.anterior = false ∧ (ambito a = .estadual ∨ ambito a = .municipal) ∧
      a.especie ≠ parametroTJ a.esfera
  | .adpf, a => a.especie ≠ .constituicao ∧ a.especie ≠ .adct ∧
      ¬ (a.anterior = false ∧ (ambito a = .federal ∨ ambito a = .estadual))

instance (v : Via) (a : Ato) : Decidable (Cabe v a) := by
  cases v <;> unfold Cabe <;> infer_instance

/-- **`vias` segue as regras.** Para todo ato válido que não é decreto, as vias principais são
exatamente as que `Cabe` dá. -/
theorem vias_iff (a : Ato) (hv : valida a.especie a.esfera = true) (hd : a.especie ≠ .decreto)
    (v : Via) : v ∈ vias a ↔ Cabe v a := by
  obtain ⟨e, s, an, m⟩ := a
  revert hv hd
  cases e <;> cases s <;> cases an <;> cases m <;> cases v <;> decide

/-- O texto originário da CF e do ADCT não tem via de controle, nem a ADPF (ADI 815). -/
theorem originario_sem_controle (a : Ato) (h : a.especie = .constituicao ∨ a.especie = .adct) :
    vias a = [] ∧ tribunais a = [] ∧ cabeADPF a = false ∧ ∀ v, julgar v a = .incompetente := by
  obtain ⟨e, s, an, m⟩ := a
  rcases h with h | h <;> simp only at h <;> subst h <;> simp [vias, tribunais, cabeADPF, julgar]

/-- Emenda posterior à CF pode ser objeto de ADI (ADI 815, art. 60, § 4º). -/
theorem emenda_controlavel (a : Ato) (h : a.especie = .emenda) (ha : a.anterior = false) :
    Via.adi ∈ vias a := by
  obtain ⟨e, s, an, m⟩ := a
  simp only at h ha; subst h; subst ha
  cases s <;> cases m <;> decide

/-- Lei municipal: o TJ julga (art. 125, § 2º) se for posterior à CF; no STF, só ADPF, nunca ADI
nem ADC. -/
theorem municipal_tj_e_adpf (a : Ato) (h : a.especie = .leiMunicipal) :
    Via.adi ∉ vias a ∧ Via.adc ∉ vias a ∧ Via.adpf ∈ vias a ∧
    (∀ v ∈ vias a, v.tribunal = .stf → v = .adpf) ∧
    (a.anterior = false → Tribunal.tj ∈ tribunais a) := by
  obtain ⟨e, s, an, m⟩ := a
  simp only at h; subst h
  cases s <;> cases an <;> cases m <;> decide

/-- Lei do DF de competência municipal: não cabe ADI no STF (Súmula 642); de competência
estadual, cabe. -/
theorem distrital_sumula_642 (s : Esfera) (m : Bool) :
    (Via.adi ∈ vias ⟨.leiDistrital, s, false, m⟩ ↔ m = false) := by
  cases s <;> cases m <;> decide

/-- A ADC é só de norma federal. -/
theorem adc_so_federal (a : Ato) (hv : valida a.especie a.esfera = true) (h : Via.adc ∈ vias a) :
    a.esfera = .federal := by
  obtain ⟨e, s, an, m⟩ := a
  revert hv h
  cases e <;> cases s <;> cases an <;> cases m <;> decide

/-- Norma anterior à CF (que não seja o texto constitucional nem decreto): só ADPF; nunca ADI
(ADI 2: o caso é de recepção, não de inconstitucionalidade). -/
theorem anterior_so_adpf (a : Ato) (h : a.anterior = true)
    (h1 : a.especie ≠ .constituicao) (h2 : a.especie ≠ .adct) (h3 : a.especie ≠ .decreto) :
    vias a = [.adpf] := by
  obtain ⟨e, s, an, m⟩ := a
  simp only at h h1 h2 h3; subst h
  revert h1 h2 h3
  cases e <;> cases s <;> cases m <;> decide

/-- Lei complementar e lei ordinária federais têm as mesmas vias de controle. -/
theorem lc_lei_mesmas_vias (s : Esfera) (an m : Bool) :
    vias ⟨.lc, s, an, m⟩ = vias ⟨.lei, s, an, m⟩ := by
  cases s <;> cases an <;> cases m <;> rfl

/-- O veredito segue as regras: num ato válido, a via é competente se e só se cabe (`Cabe`); a
ADPF onde não cabe, fora do texto originário, é subsidiária (cabia ADI); o resto é incompetente. E,
em qualquer ato, a ADPF nunca é `incompetente` fora do texto originário. -/
theorem julgar_vias (a : Ato) (v : Via) (h : a.especie ≠ .decreto) :
    (valida a.especie a.esfera = true →
      julgar v a = if Cabe v a then .competente
        else if v = .adpf ∧ a.especie ≠ .constituicao ∧ a.especie ≠ .adct then .subsidiaria
        else .incompetente) ∧
    (v = .adpf → cabeADPF a = true → julgar v a ≠ .incompetente) := by
  constructor
  · intro hv
    obtain ⟨e, s, an, m⟩ := a
    revert hv h
    cases e <;> cases s <;> cases an <;> cases m <;> cases v <;> decide
  · rintro rfl hc
    simp only [julgar, h, ↓reduceIte, hc, and_self]
    split <;> simp

/-! ## Decisões do STF -/

/-- A decisão vem de uma via que alcança o ato. Sem dado (processo de outra classe, ou ato que não
se sabe classificar), não se filtra. `ato` classifica o dispositivo que a decisão alcança. -/
def Decisao.competente (ato : Decisao → Option Ato) (x : Decisao) : Bool :=
  match Via.doProcesso x.processo, ato x with
  | some v, some a => julgar v a != .incompetente
  | _, _ => true

def competentes (ato : Decisao → Option Ato) (ds : List Decisao) : List Decisao :=
  ds.filter (·.competente ato)

/-- Uma ADI sobre o texto originário da CF é filtrada (ADI 815). -/
theorem adi_no_originario {ato : Decisao → Option Ato} {x : Decisao} {a : Ato}
    (hv : Via.doProcesso x.processo = some .adi) (ha : ato x = some a)
    (he : a.especie = .constituicao ∨ a.especie = .adct) : x.competente ato = false := by
  simp [Decisao.competente, hv, ha, (originario_sem_controle a he).2.2.2]

/-- Uma ADI ou ADC sobre lei municipal é filtrada. -/
theorem adi_em_lei_municipal {ato : Decisao → Option Ato} {x : Decisao} {a : Ato} {v : Via}
    (hv : Via.doProcesso x.processo = some v) (hv' : v = .adi ∨ v = .adc) (ha : ato x = some a)
    (he : a.especie = .leiMunicipal) : x.competente ato = false := by
  obtain ⟨h1, h2, -⟩ := municipal_tj_e_adpf a he
  have : julgar v a = .incompetente := by
    obtain ⟨e, s, an, m⟩ := a
    simp only at he h1 h2; subst he
    rcases hv' with rfl | rfl <;> simp [julgar, h1, h2]
  simp [Decisao.competente, hv, ha, this]

theorem marcar_sem_alcance {ds : List Decisao} {d : Dispositivo}
    (h : ds.any (·.alcanca d.endereco) = false) : marcar ds d = d := by
  unfold marcar
  simp [(situacaoNova_eq_none).mpr h]

/-- Filtrar as decisões sem competência só tira falhas: uma remissão que passa com todas as
decisões passa com as competentes. -/
theorem passa_com_todas_passa_com_competentes {b : String → Option Norma} {ato : Decisao → Option Ato}
    {ds : List Decisao} {n : Norma} {r : Remissao} :
    verificarRemissaoEm (fun i => (b i).map (aplicar ds)) n r = none →
      verificarRemissaoEm (fun i => (b i).map (aplicar (competentes ato ds))) n r = none :=
  passa_com_mais_passa_com_menos (fun _ hx => (List.mem_filter.mp hx).1)

/-- Se todas as decisões são competentes, filtrar não muda a norma. -/
theorem aplicar_competentes {ato : Decisao → Option Ato} {ds : List Decisao}
    (h : ∀ x ∈ ds, x.competente ato = true) (n : Norma) :
    aplicar (competentes ato ds) n = aplicar ds n := by
  rw [competentes, List.filter_eq_self.mpr h]

/-- Um dispositivo que só decisões sem competência alcançam fica, na norma com as decisões
filtradas, exatamente como no texto. -/
theorem incompetente_nao_anula {ato : Decisao → Option Ato} {ds : List Decisao} {n : Norma}
    {e : String} (h : ∀ x ∈ ds, x.norma = n.id → x.alcanca e = true → x.competente ato = false) :
    (aplicar (competentes ato ds) n).buscar e = n.buscar e := by
  rw [buscar_aplicar]
  cases hb : n.buscar e with
  | none => rfl
  | some d =>
    have he : d.endereco = e := by
      have := List.find?_some hb
      simpa using this
    simp only [Option.map_some]
    congr 1
    apply marcar_sem_alcance
    rw [List.any_eq_false]
    intro x hx hxa
    simp only [competentes, List.filter_filter, List.mem_filter, Bool.and_eq_true, beq_iff_eq] at hx
    obtain ⟨hx, hn, hc⟩ := hx
    rw [h x hx hn (he ▸ hxa)] at hc
    cases hc

end Direito
