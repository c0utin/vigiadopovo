import Direito.Verificacao

/-! # Texto e norma

O texto publicado não é a norma em vigor. O STF pode declarar um dispositivo inconstitucional,
suspendê-lo por cautelar, dizer que ele não foi recepcionado pela Constituição de 1988, ou mantê-lo
só com uma leitura (interpretação conforme). A compilação do Senado continua mostrando o texto, às
vezes com uma nota, às vezes sem nada.

Este módulo aplica as decisões do STF (`dados/stf/decisoes.tsv`, de `scripts/stf_normas.py`) a uma norma e
prova que aplicar decisões não cria nem apaga dispositivos (`aplicar_enderecos`), que o vigente que
uma decisão sobre a norma alcança passa a inconstitucional, ou a revogado na não recepção
(`aplicar_anula`), e que o que a norma tem por vigente o texto também tem (`marcar_vigente`).
`Teoremas` prova daí que a norma só pode acrescentar falhas de remissão, nunca tirar
(`passa_na_norma_passa_no_texto`). Então toda falha que o texto tem, a norma tem também, e
as falhas a mais são exatamente as remissões que o texto deixa passar e a norma não.

O modelo não faz repristinação: anular uma cláusula de revogação, ou a redação que uma lei deu a um
dispositivo, pode fazer voltar o texto anterior (Lei 9.868/1999, art. 11, § 2º; o STF às vezes afasta
esse efeito, como no RE 878.694). Isso não está no modelo, que só tira vigência; os candidatos vão,
como relatório, para `resultados/repristinacao.tsv`.
-/

namespace Direito

inductive Efeito
  /-- Declarado inconstitucional no mérito. -/
  | nula
  /-- Suspenso por cautelar, sem julgamento de mérito, ou com a execução suspensa pelo Senado
  (CF, art. 52, X). -/
  | suspensa
  /-- Anterior a 1988 e incompatível com a Constituição: não é inconstitucional, a Constituição o
  revogou (ADI 2). -/
  | naoRecepcionada
  /-- Vale só com a leitura que o STF fixou (inclusive "sem redução de texto" e a declaração de
  inconstitucionalidade de uma interpretação). -/
  | conforme
  /-- Inconstitucional sem pronúncia de nulidade: continua valendo até o legislador agir, ou até o
  prazo que a decisão fixou (`até ~02/2027`, na ADI 6085). -/
  | semNulidade (prazo : Option String)
  /-- Caiu só parte: uma expressão, ou um inciso ou alínea não localizado dentro do endereço. -/
  | expressao
  deriving DecidableEq, Repr

/-- O efeito escrito em `decisoes.tsv`, com o prazo da coluna à parte (vazio: sem prazo). -/
def Efeito.ler (e : String) (prazo : String := "") : Option Efeito :=
  match e with
  | "nula" => some .nula | "suspensa" => some .suspensa | "nao-recepcionada" => some .naoRecepcionada
  | "conforme" => some .conforme | "expressao" => some .expressao
  | "sem-nulidade" => some (.semNulidade (if prazo.isEmpty then none else some prazo))
  | _ => none

def Efeito.nome : Efeito → String
  | .nula => "nula" | .suspensa => "suspensa" | .naoRecepcionada => "nao-recepcionada"
  | .conforme => "conforme" | .semNulidade _ => "sem-nulidade" | .expressao => "expressao"

/-- O efeito tira o dispositivo inteiro do ordenamento. -/
def Efeito.anula : Efeito → Bool
  | .nula | .suspensa | .naoRecepcionada => true
  | .conforme | .semNulidade _ | .expressao => false

structure Decisao where
  processo : String
  data : String
  efeito : Efeito
  norma : String
  endereco : String
  /-- O texto do Senado cita o processo no dispositivo. -/
  anotado : Bool
  /-- De onde veio o alvo: `ata`, `ementa` ou `senado` (resolução do Senado). -/
  fonte : String
  /-- Quando a decisão nomeia uma cláusula de alteração, a cláusula (`LEI-13714-2018 art.2`); o
  endereço é o dispositivo da lei alterada, onde o texto está. Vazio quando o alvo é o nomeado. -/
  alvoOriginal : String
  trecho : String
  deriving Repr

def Decisao.ler : List String → Option Decisao
  | ["S", p, d, e, n, en, a, f, o, pz, t] => (Efeito.ler e pz).map fun ef => ⟨p, d, ef, n, en, a == "S", f, o, t⟩
  | _ => none

/-- A decisão anula o dispositivo `e`: o próprio endereço, um filho dele, ou toda a norma. -/
def Decisao.alcanca (x : Decisao) (e : String) : Bool :=
  x.efeito.anula && (x.endereco == "" || e == x.endereco || e.startsWith (x.endereco ++ "/"))

/-- A situação que as decisões dão ao dispositivo `e`, se alguma o anula: inconstitucional se o
alcança alguma decisão que não é de não recepção; senão revogado (pela Constituição), se o alcança uma
não recepção. -/
def situacaoNova (ds : List Decisao) (e : String) : Option Situacao :=
  if ds.any (fun x => x.alcanca e && x.efeito != .naoRecepcionada) then some .inconstitucional
  else if ds.any (·.alcanca e) then some .revogado
  else none

/-- A origem que a decisão anota: o processo, e na não recepção "não recepcionada (ADPF 130)". -/
def Decisao.origemNova (x : Decisao) : String :=
  if x.efeito = .naoRecepcionada then s!"não recepcionada ({x.processo})" else x.processo

/-- O dispositivo como a norma o deixa: o vigente que uma decisão anula passa a inconstitucional, ou a
revogado se só a não recepção o alcança, e a origem passa a ser o processo. O que o texto já dá por
revogado, vetado ou inconstitucional fica. -/
def marcar (ds : List Decisao) (d : Dispositivo) : Dispositivo :=
  if d.situacao = .vigente then
    match situacaoNova ds d.endereco with
    | some s => { d with situacao := s,
                         origem := ((ds.find? (·.alcanca d.endereco)).map (·.origemNova)).getD "" }
    | none => d
  else d

/-- A norma em vigor: o texto com as decisões do STF sobre ela. -/
def aplicar (ds : List Decisao) (n : Norma) : Norma :=
  { n with dispositivos := n.dispositivos.map (marcar (ds.filter (·.norma == n.id))) }

theorem situacaoNova_eq_none {ds : List Decisao} {e : String} :
    situacaoNova ds e = none ↔ ds.any (·.alcanca e) = false := by
  unfold situacaoNova
  constructor
  · intro h
    split at h
    · cases h
    · split at h
      · cases h
      · simpa using ‹¬ds.any (·.alcanca e) = true›
  · intro h
    have h' : ds.any (fun x => x.alcanca e && x.efeito != .naoRecepcionada) = false := by
      rw [List.any_eq_false] at h ⊢
      intro x hx hc
      simp only [Bool.and_eq_true] at hc
      exact h x hx hc.1
    simp [h', h]

theorem situacaoNova_ne_vigente {ds : List Decisao} {e : String} {s : Situacao}
    (h : situacaoNova ds e = some s) : s ≠ .vigente := by
  unfold situacaoNova at h
  split at h
  · cases h; decide
  · split at h
    · cases h; decide
    · cases h

theorem marcar_endereco (ds : List Decisao) (d : Dispositivo) : (marcar ds d).endereco = d.endereco := by
  unfold marcar
  split
  · split <;> rfl
  · rfl

/-- Uma decisão nunca devolve vigência ao que o texto já não tem por vigente: o que a norma tem por
vigente, o texto também tem. Isso não nega a repristinação (a lei revogada que volta quando a
revogação cai): o modelo só não a faz. -/
theorem marcar_vigente {ds : List Decisao} {d : Dispositivo} :
    (marcar ds d).situacao = .vigente → d.situacao = .vigente := by
  unfold marcar
  split
  · intro _; assumption
  · intro h; exact h

/-- Uma decisão que anula alcança o dispositivo vigente: na norma ele passa a inconstitucional, ou a
revogado (pela Constituição) se só decisões de não recepção o alcançam. -/
theorem marcar_anula {ds : List Decisao} {d : Dispositivo} (hv : d.situacao = .vigente)
    (hx : ds.any (·.alcanca d.endereco)) :
    (marcar ds d).situacao =
      if ds.any (fun x => x.alcanca d.endereco && x.efeito != .naoRecepcionada) then .inconstitucional
      else .revogado := by
  unfold marcar situacaoNova
  simp only [hv, hx, ↓reduceIte]
  by_cases hc : (ds.any fun x => x.alcanca d.endereco && x.efeito != .naoRecepcionada) = true
    <;> simp only [hc, ↓reduceIte, Bool.false_eq_true]

/-- Aplicar decisões não cria nem apaga dispositivos. -/
theorem aplicar_enderecos (ds : List Decisao) (n : Norma) :
    (aplicar ds n).dispositivos.map (·.endereco) = n.dispositivos.map (·.endereco) := by
  simp [aplicar, List.map_map, Function.comp_def, marcar_endereco]

theorem buscar_aplicar (ds : List Decisao) (n : Norma) (e : String) :
    (aplicar ds n).buscar e = (n.buscar e).map (marcar (ds.filter (·.norma == n.id))) := by
  simp [Norma.buscar, aplicar, List.find?_map, Function.comp_def, marcar_endereco]

/-- O mesmo na norma: uma decisão sobre a norma `n` que alcança o dispositivo vigente `e` torna-o
inconstitucional, ou revogado se só decisões de não recepção sobre `n` o alcançam. -/
theorem aplicar_anula {ds : List Decisao} {n : Norma} {e : String} {d : Dispositivo} {x : Decisao}
    (hb : n.buscar e = some d) (hv : d.situacao = .vigente) (hx : x ∈ ds) (hn : x.norma = n.id)
    (ha : x.alcanca e = true) :
    ((aplicar ds n).buscar e).map (·.situacao) = some
      (if (ds.filter (·.norma == n.id)).any (fun x => x.alcanca e && x.efeito != .naoRecepcionada)
        then .inconstitucional else .revogado) := by
  have he : d.endereco = e := by simpa using List.find?_some hb
  subst he
  rw [buscar_aplicar, hb, Option.map_some, Option.map_some]
  congr 1
  exact marcar_anula hv (List.any_eq_true.mpr ⟨x, List.mem_filter.mpr ⟨hx, by simpa using hn⟩, ha⟩)

/-! ## Álgebra das decisões -/

/-- A situação depois das decisões: o vigente alcançado por alguma decisão que anula passa à
situação de `situacaoNova`; o resto fica como está. Só importa quais decisões alcançam, não a ordem. -/
theorem marcar_situacao (ds : List Decisao) (d : Dispositivo) :
    (marcar ds d).situacao =
      if d.situacao = .vigente then (situacaoNova ds d.endereco).getD d.situacao
      else d.situacao := by
  unfold marcar
  by_cases hv : d.situacao = .vigente
  · simp only [hv, ↓reduceIte]
    split <;> simp_all
  · simp [hv]

/-- Na norma, vigente é o vigente do texto que nenhuma decisão que anula alcança. -/
theorem marcar_vigente_iff {ds : List Decisao} {d : Dispositivo} :
    (marcar ds d).situacao = .vigente ↔ d.situacao = .vigente ∧ ds.any (·.alcanca d.endereco) = false := by
  rw [marcar_situacao]
  by_cases hv : d.situacao = .vigente
  · simp only [hv, ↓reduceIte, true_and]
    cases h : situacaoNova ds d.endereco with
    | none => simp [(situacaoNova_eq_none).mp h]
    | some s =>
      have hs := situacaoNova_ne_vigente h
      have : ds.any (·.alcanca d.endereco) = true := by
        cases hc : ds.any (·.alcanca d.endereco)
        · rw [← situacaoNova_eq_none] at hc; simp [hc] at h
        · rfl
      simp [hs, this]
  · simp [hv]

theorem marcar_marcar (ds : List Decisao) (d : Dispositivo) : marcar ds (marcar ds d) = marcar ds d := by
  unfold marcar
  by_cases hv : d.situacao = .vigente
  · simp only [hv, ↓reduceIte]
    split
    · rename_i s h
      simp [situacaoNova_ne_vigente h]
    · simp only [hv, ↓reduceIte]; split <;> simp_all
  · simp [hv]

/-- Aplicar as mesmas decisões duas vezes é o mesmo que aplicar uma. -/
theorem aplicar_aplicar (ds : List Decisao) (n : Norma) : aplicar ds (aplicar ds n) = aplicar ds n := by
  cases n
  simp [aplicar, List.map_map, Function.comp_def, marcar_marcar]

/-- A situação de cada dispositivo na norma só depende do conjunto das decisões: repetir,
reordenar ou trocar a lista por outra com os mesmos elementos não muda nenhuma situação. (A origem
anotada é o processo da primeira decisão que alcança, e essa depende da ordem.) -/
theorem aplicar_situacao_congr {ds ds' : List Decisao} (h : ∀ x, x ∈ ds ↔ x ∈ ds') (n : Norma) :
    (aplicar ds n).dispositivos.map (·.situacao) = (aplicar ds' n).dispositivos.map (·.situacao) := by
  simp only [aplicar, List.map_map]
  apply List.map_congr_left
  intro d _
  have : ∀ f : Decisao → Bool,
      (ds.filter (·.norma == n.id)).any f = (ds'.filter (·.norma == n.id)).any f := by
    intro f; rw [Bool.eq_iff_iff]; simp [List.any_eq_true, h]
  simp only [Function.comp_apply, marcar_situacao, situacaoNova, this]

end Direito
