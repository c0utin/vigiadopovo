import Direito.Verificacao

/-!
# Verificação de projetos (lint)

Aplica um projeto à lei como ele a deixaria e procura os erros que ele criaria, com as regras
de técnica legislativa da Lei Complementar nº 95/1998:

* numeração dos artigos do próprio projeto, e o ordinal até o nono e cardinal a partir do décimo
  (art. 10, I);
* cláusula de vigência (art. 8º) e cláusula de revogação que enumere o que revoga, sem
  "revogam-se as disposições em contrário" (art. 9º);
* em cada alteração de outra norma (art. 12): não acrescentar o que já existe; "(NR)" só em artigo que existe; texto novo para
  dispositivo que já existe só com "(NR)"; acréscimo só sob dispositivo que existe; e a numeração
  da norma depois do projeto sem lacunas, repetições ou parágrafo único ao lado de numerados que
  ela não tinha (a ordem não: um acréscimo vai para o fim da lista de dispositivos);
* revogação só de dispositivo que existe e está vigente;
* remissões do texto do projeto, inclusive do texto novo entre aspas, contra a lei como o projeto
  a deixaria.

Os fatos vêm de `projetos/<id>.tsv`, extraídos do inteiro teor oficial por
`scripts/projetos.py`.
-/

namespace Direito

inductive Achado
  | numeracao (f : Falha)
  | ordinal (rotulo : String)
  | semVigencia
  | revogacaoGenerica
  | nrSemArtigo (norma endereco : String)
  | semNR (norma endereco : String)
  | acrescimoExistente (norma endereco : String)
  | semPai (norma endereco : String)
  | revogaInexistente (norma endereco : String)
  | revogaRevogado (norma endereco : String)
  | remissao (f : Falha)
  | numeracaoAlvo (f : Falha)
  deriving DecidableEq, Repr

structure Alteracao where
  norma : String
  endereco : String
  nr : Bool
  completo : Bool
  /-- O artigo do projeto só acrescenta dispositivos ("acrescida do seguinte art. 11-A"). -/
  acrescimo : Bool
  deriving DecidableEq, Repr

structure Projeto where
  sigla : String
  metadados : List (String × String)
  artigos : List (String × String)
  alteracoes : List Alteracao
  revogacoes : List (String × String)
  /-- Artigos cujo parágrafo único o projeto renumera como § 1º. -/
  renumerados : List (String × String)
  remissoes : List Remissao

def Projeto.ler (texto : String) : Projeto :=
  let ls := ((texto.splitOn "\n").filter (· ≠ "")).map (·.splitOn "\t")
  let metadados := ls.filterMap fun | ["P", k, v] => some (k, v) | _ => none
  { sigla := (metadados.lookup "sigla").getD "?"
    metadados
    artigos := ls.filterMap fun | ["A", r, e] => some (r, e) | _ => none
    alteracoes := ls.filterMap fun
      | ["M", n, e, nr, c, ac] => some ⟨n, e, nr == "1", c == "1", ac == "1"⟩ | _ => none
    revogacoes := ls.filterMap fun | ["X", n, e] => some (n, e) | _ => none
    renumerados := ls.filterMap fun | ["U", n, a] => some (n, a) | _ => none
    remissoes := ls.filterMap fun | ["R", d, n, a, t] => some ⟨d, n, a, t⟩ | _ => none }

/-- Ordinal até o nono, cardinal a partir do décimo (LC 95/1998, art. 10, I). -/
def ordinalCerto (rotulo : String) : Bool :=
  let digitos := (rotulo.toList.dropWhile (!·.isDigit)).takeWhile (·.isDigit)
  let resto := (rotulo.toList.dropWhile (!·.isDigit)).dropWhile (·.isDigit)
  let ordinal := match resto.dropWhile (· == ' ') with
    | c :: _ => c == 'º' || c == '°' || c == 'o'
    | [] => false
  match (String.ofList digitos).toNat? with
  | some k => if k ≤ 9 then ordinal else !ordinal
  | none => true

/-- O endereço depois de o parágrafo único do artigo virar § 1º. -/
def renumerar (art e : String) : String :=
  let pu := art ++ "/par.unico"
  if e == pu then art ++ "/par.1"
  else if e.startsWith (pu ++ "/") then art ++ "/par.1" ++ (e.drop pu.length).toString else e

/-- A norma como o projeto a deixaria: os parágrafos únicos renumerados viram § 1º, os
dispositivos novos entram vigentes e os revogados mudam de situação. -/
def depois (p : Projeto) (n₀ : Norma) : Norma :=
  let arts := (p.renumerados.filter (·.1 == n₀.id)).map (·.2)
  let n : Norma := { n₀ with dispositivos := n₀.dispositivos.map fun (d : Dispositivo) =>
    { d with endereco := arts.foldl (fun e a => renumerar a e) d.endereco } }
  let novos := (p.alteracoes.filter fun a => a.norma == n.id && (n.buscar a.endereco).isNone).map
    fun a => (⟨a.endereco, .vigente, 0, p.sigla⟩ : Dispositivo)
  let revogados := (p.revogacoes.filter (·.1 == n.id)).map (·.2)
  { n with dispositivos := (n.dispositivos.map fun (d : Dispositivo) =>
      if revogados.contains d.endereco then { d with situacao := .revogado } else d) ++ novos }

def achados (p : Projeto) (alvos : List Norma) : List Achado :=
  let proprio : Norma := ⟨p.sigla, p.artigos.map fun (_, e) => ⟨e, .vigente, 0, ""⟩, [], []⟩
  let numeracao := (falhasNumeracao proprio).map .numeracao
  let ordinais := (p.artigos.filter fun (r, _) => !ordinalCerto r).map fun (r, _) => .ordinal r
  let vigencia := if (p.metadados.lookup "vigencia") == some "1" then [] else [Achado.semVigencia]
  let generica := if (p.metadados.lookup "revogacao_generica") == some "1" then [Achado.revogacaoGenerica] else []
  let buscar (n e : String) := (alvos.find? (·.id == n)).bind (·.buscar e)
  let depoisDe := alvos.map (depois p)
  let buscarDepois (n e : String) := (depoisDe.find? (·.id == n)).bind (·.buscar e)
  let nrArtigo (n art : String) := p.alteracoes.any fun a => a.norma == n && a.endereco == art && a.nr
  let alteracoes := p.alteracoes.flatMap fun a =>
    let art := (a.endereco.splitOn "/").headD ""
    let existe := (buscar a.norma a.endereco).isSome
    (if a.nr && !a.endereco.contains '/' && !existe then [Achado.nrSemArtigo a.norma a.endereco] else []) ++
    -- Uma vez por dispositivo acrescentado: não repete para os filhos dele.
    (if a.acrescimo && a.completo && existe &&
        !p.alteracoes.any (fun b => b.norma == a.norma && b.acrescimo && b.completo &&
          a.endereco.startsWith (b.endereco ++ "/") && (buscar b.norma b.endereco).isSome)
      then [Achado.acrescimoExistente a.norma a.endereco] else []) ++
    -- Uma vez por artigo: o primeiro dispositivo dele com texto novo.
    (if !a.acrescimo && a.completo && existe && !nrArtigo a.norma art &&
        (p.alteracoes.find? fun b => b.norma == a.norma && b.completo &&
          ((b.endereco.splitOn "/").headD "") == art && (buscar b.norma b.endereco).isSome) == some a
      then [.semNR a.norma art] else []) ++
    (if a.endereco.contains '/' && (buscarDepois a.norma (pai a.endereco)).isNone then
      [.semPai a.norma a.endereco] else [])
  let revogacoes := p.revogacoes.flatMap fun (n, e) =>
    match buscar n e with
    | none => [Achado.revogaInexistente n e]
    | some d => if d.situacao == .vigente then [] else [.revogaRevogado n e]
  -- Falhas de numeração que a norma só passa a ter com o projeto, fora `foraDeOrdem`: `depois`
  -- põe os dispositivos novos no fim, e a ordem do texto se perde.
  let tocadas := alvos.filter fun n => p.alteracoes.any (·.norma == n.id)
  let numeracaoAlvo := tocadas.flatMap fun n =>
    let antes := falhasNumeracao n
    ((falhasNumeracao (depois p n)).filter fun f =>
      f.tipo != .foraDeOrdem && !antes.any fun g => g.tipo == f.tipo && g.onde == f.onde).map .numeracaoAlvo
  let remissoes := p.remissoes.filterMap fun r =>
    (verificarRemissao depoisDe ⟨p.sigla, [], [], []⟩ r).map .remissao
  numeracao ++ ordinais ++ vigencia ++ generica ++ alteracoes ++ revogacoes ++ numeracaoAlvo ++ remissoes

def Achado.linha : Achado → String × String × String
  | .numeracao f => (s!"numeracao-{f.tipo.nome}", f.onde, f.detalhe)
  | .ordinal r => ("ordinal", r, "ordinal até o nono, cardinal a partir do décimo (LC 95, art. 10, I)")
  | .semVigencia => ("sem-vigencia", "", "falta a cláusula de vigência (LC 95, art. 8º)")
  | .revogacaoGenerica => ("revogacao-generica", "", "\"revogam-se as disposições em contrário\" (LC 95, art. 9º)")
  | .nrSemArtigo n e => ("nr-sem-artigo", s!"{n} {e}", "\"(NR)\" num artigo que a norma não tem")
  | .semNR n e => ("sem-nr", s!"{n} {e}", "artigo alterado sem \"(NR)\" (LC 95, art. 12, III, d)")
  | .acrescimoExistente n e => ("acrescimo-existente", s!"{n} {e}", "acrescenta dispositivo que a norma já tem")
  | .semPai n e => ("sem-pai", s!"{n} {e}", "acrescenta dispositivo sob outro que a norma não tem")
  | .revogaInexistente n e => ("revoga-inexistente", s!"{n} {e}", "revoga dispositivo que a norma não tem")
  | .revogaRevogado n e => ("revoga-revogado", s!"{n} {e}", "revoga dispositivo que não está vigente")
  | .remissao f => (s!"remissao-{f.tipo.nome}", f.onde, f.detalhe)
  | .numeracaoAlvo f => (s!"numeracao-alvo-{f.tipo.nome}", s!"{f.norma} {f.onde}", f.detalhe)

/-! ## O que o lint acusa, exatamente -/

/-- O lint acusa "acrescenta dispositivo que a norma já tem" exatamente quando uma alteração do
projeto acrescenta, com texto, um endereço que a norma alterada já tem, e nenhum ancestral dele
foi já acusado do mesmo modo. -/
theorem acrescimoExistente_iff {p : Projeto} {alvos : List Norma} {m e : String} :
    Achado.acrescimoExistente m e ∈ achados p alvos ↔
      ∃ a ∈ p.alteracoes, a.norma = m ∧ a.endereco = e ∧ a.acrescimo = true ∧ a.completo = true ∧
        ((alvos.find? (·.id == m)).bind (·.buscar e)).isSome = true ∧
        ¬ ∃ b ∈ p.alteracoes, b.norma = m ∧ b.acrescimo = true ∧ b.completo = true ∧
          e.startsWith (b.endereco ++ "/") = true ∧
          ((alvos.find? (·.id == m)).bind (·.buscar b.endereco)).isSome = true := by
  simp [achados]
  rw [or_iff_left (by
    rintro ⟨a, b, -, h⟩
    split at h
    · simp at h
    · split at h <;> simp at h)]
  constructor
  · rintro ⟨a, ha, ⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, rfl, rfl⟩
    exact ⟨a, ha, rfl, rfl, h1, h2, h3, fun x hx hn => hn ▸ h4 x hx hn⟩
  · rintro ⟨a, ha, rfl, rfl, h1, h2, h3, h4⟩
    exact ⟨a, ha, ⟨⟨⟨h1, h2⟩, h3⟩, fun x hx hn => hn ▸ h4 x hx hn⟩, rfl, rfl⟩

/-- O lint acusa "revoga dispositivo que a norma não tem" exatamente quando o projeto revoga um
endereço que a norma não tem. -/
theorem revogaInexistente_iff {p : Projeto} {alvos : List Norma} {m e : String} :
    Achado.revogaInexistente m e ∈ achados p alvos ↔
      (m, e) ∈ p.revogacoes ∧ (alvos.find? (·.id == m)).bind (·.buscar e) = none := by
  simp [achados]
  constructor
  · rintro ⟨a, b, hab, h⟩
    split at h
    · rename_i hn
      simp at h
      obtain ⟨rfl, rfl⟩ := h
      exact ⟨hab, by simpa using hn⟩
    · split at h <;> simp at h
  · rintro ⟨hab, hn⟩
    refine ⟨m, e, hab, ?_⟩
    cases hf : alvos.find? (·.id == m) with
    | none => simp
    | some a => simp [hn a hf]

/-- O lint acusa "revoga dispositivo que não está vigente" exatamente quando o projeto revoga um
endereço que a norma tem revogado, vetado ou declarado inconstitucional. -/
theorem revogaRevogado_iff {p : Projeto} {alvos : List Norma} {m e : String} :
    Achado.revogaRevogado m e ∈ achados p alvos ↔
      (m, e) ∈ p.revogacoes ∧ ∃ d, (alvos.find? (·.id == m)).bind (·.buscar e) = some d ∧
        d.situacao ≠ .vigente := by
  simp [achados]
  constructor
  · rintro ⟨a, b, hab, h⟩
    split at h
    · simp at h
    · rename_i d hd
      split at h
      · simp at h
      · rename_i hv
        simp at h
        obtain ⟨rfl, rfl⟩ := h
        exact ⟨hab, d, hd, hv⟩
  · rintro ⟨hab, d, hd, hv⟩
    refine ⟨m, e, hab, ?_⟩
    obtain ⟨a, ha, hd⟩ := Option.bind_eq_some_iff.mp hd
    simp [ha, hd, hv]

end Direito
