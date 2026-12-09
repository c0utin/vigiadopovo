import Direito.Basico

/-!
# As verificações

Duas verificações mecânicas, sem interpretação do conteúdo:

* **Remissões.** Todo dispositivo vigente que cita outro (`art. 28, parágrafo único`, `§ 1º deste
  artigo`, `art. 73 do Código Penal`) deve citar um dispositivo que existe na norma citada e está
  vigente. A falha diz o que há no lugar: nada, ou um dispositivo revogado, vetado ou declarado
  inconstitucional. Quando o texto oficial anota, diz também qual norma mudou o alvo.
* **Numeração.** Os filhos de cada dispositivo, de cada nível, seguem a sequência da técnica
  legislativa (Lei Complementar nº 95/1998, art. 10): começam em 1 (ou `a`, ou `I`), sem letra, andam
  de um em um, e um acréscimo leva letra depois de um número que existe (`54-A`, `54-B`, `359-M-A`;
  art. 12, III, b). Antes de 2009 o alfabeto português não tinha k, w e y, e as alíneas pulam essas
  letras; o pulo é aceito. Um parágrafo único é o único do seu grupo: não se repete nem convive com
  parágrafos numerados.
-/

namespace Direito

inductive Tipo
  /-- A remissão cita um dispositivo que não existe. -/
  | inexistente
  /-- A remissão cita um dispositivo revogado. -/
  | revogado
  /-- A remissão cita um dispositivo vetado. -/
  | vetado
  /-- A remissão cita um dispositivo declarado inconstitucional. -/
  | inconstitucional
  /-- A remissão cita uma lei revogada por inteiro, ou um dispositivo dela. -/
  | leiRevogada
  /-- A remissão cita uma norma fora do corpus (não deve ocorrer: o extrator só gera remissões
  para normas do corpus). -/
  | normaForaDoCorpus
  /-- A numeração pula um número ou letra. -/
  | lacuna
  /-- Dois irmãos com o mesmo rótulo. -/
  | repeticao
  /-- Um rótulo menor depois de um maior. -/
  | foraDeOrdem
  /-- Parágrafo único ao lado de parágrafos numerados. -/
  | unicoComOutros
  deriving DecidableEq, Repr

def Tipo.nome : Tipo → String
  | .inexistente => "inexistente" | .revogado => "revogado" | .vetado => "vetado"
  | .inconstitucional => "inconstitucional" | .normaForaDoCorpus => "norma-fora-do-corpus"
  | .leiRevogada => "lei-revogada"
  | .lacuna => "lacuna" | .repeticao => "repeticao" | .foraDeOrdem => "fora-de-ordem"
  | .unicoComOutros => "unico-com-outros"

structure Falha where
  tipo : Tipo
  norma : String
  /-- Dispositivo onde está a falha. -/
  onde : String
  /-- O que ele cita (remissões) ou a sequência que falha (numeração). -/
  detalhe : String
  /-- Norma que deu a redação ao dispositivo onde está a falha (vazio: texto original ou não anotado). -/
  redacao : String
  /-- Norma que mudou o alvo da remissão, quando o texto oficial anota. -/
  causa : String
  deriving DecidableEq, Repr

/-! ## Remissões -/

def situacaoParaTipo : Situacao → Option Tipo
  | .vigente => none
  | .revogado => some .revogado
  | .vetado => some .vetado
  | .inconstitucional => some .inconstitucional

/-- Os segmentos de um endereço: `art.5/inc.XII` → `["art.5", "inc.XII"]`. Divide a lista de
caracteres (e não usa `String.splitOn`, de recursão bem fundada) para que o kernel a calcule. -/
def segmentos (e : String) : List String := (e.toList.splitOn '/').map String.ofList

/-- Endereço do pai: `art.5/inc.XII` → `art.5`. -/
def pai (e : String) : String := "/".intercalate (segmentos e).dropLast

/-- Norma que mudou o alvo, com `buscar` achando os dispositivos da norma citada. Se o alvo
existe, a que lhe deu a situação atual. Se não existe e era um parágrafo único, a que o transformou
em § 1º. Senão, a que deu a redação ao ancestral mais próximo que existe. -/
def causaEm (buscar : String → Option Dispositivo) (e : String) : String :=
  match buscar e with
  | some d => d.origem
  | none =>
    if (segmentos e).getLast? == some "par.unico" then
      match buscar (pai e ++ "/par.1") with
      | some d => d.origem
      | none => ancestral (segmentos e).length (pai e)
    else ancestral (segmentos e).length (pai e)
where
  ancestral : Nat → String → String
    | 0, _ => ""
    | n + 1, e => match buscar e with
      | some d => d.origem
      | none => if e = "" then "" else ancestral n (pai e)

/-- `causaEm` na norma citada. -/
def causa (alvo : Norma) (e : String) : String := causaEm alvo.buscar e

/-- Verifica uma remissão, achando a norma citada com `buscarNorma` (uma lista, ou um índice
quando o corpus é grande). -/
def verificarRemissaoEm (buscarNorma : String → Option Norma) (n : Norma) (r : Remissao) : Option Falha :=
  let redacao := (n.buscar r.dispositivo).map (·.origem) |>.getD ""
  let alvoTxt := s!"{r.norma} {r.alvo} «{r.trecho}»"
  match buscarNorma r.norma with
  | none => some ⟨.normaForaDoCorpus, n.id, r.dispositivo, alvoTxt, redacao, ""⟩
  | some alvo =>
    match alvo.buscar r.alvo with
    | none => some ⟨.inexistente, n.id, r.dispositivo, alvoTxt, redacao, causa alvo r.alvo⟩
    | some d => (situacaoParaTipo d.situacao).map fun t =>
        ⟨t, n.id, r.dispositivo, alvoTxt, redacao, d.origem⟩

def verificarRemissao (corpus : List Norma) (n : Norma) (r : Remissao) : Option Falha :=
  verificarRemissaoEm (fun i => corpus.find? (·.id == i)) n r

/-- Só o texto vigente responde pelas suas remissões. -/
def citaVigente (n : Norma) (r : Remissao) : Bool :=
  (n.buscar r.dispositivo).any (·.situacao == .vigente)

def falhasRemissoes (corpus : List Norma) (n : Norma) : List Falha :=
  (n.remissoes.filter (citaVigente n)).filterMap (verificarRemissao corpus n)

/-! ## Numeração -/

/-- Rótulo de um dispositivo: base numérica (1 para `I`, `a` ou `1`) e sufixos (`A` = 1).
O parágrafo único tem `unico`. -/
structure Rotulo where
  nivel : String
  base : Nat
  sufixos : List Nat
  unico : Bool
  deriving DecidableEq, Repr

def valorRomano (s : String) : Option Nat :=
  let v : Char → Option Nat
    | 'I' => some 1 | 'V' => some 5 | 'X' => some 10 | 'L' => some 50
    | 'C' => some 100 | 'D' => some 500 | 'M' => some 1000 | _ => none
  let rec go : List Nat → Option Nat
    | [] => some 0
    | [a] => some a
    | a :: b :: r => (go (b :: r)).map fun t => if a < b then t - a else t + a
  if s.isEmpty then none else (s.toList.mapM v).bind go

def valorLetra (s : String) : Option Nat :=
  match s.toList with
  | [c] => if c.isLower then some (c.toNat - 'a'.toNat + 1)
           else if c.isUpper then some (c.toNat - 'A'.toNat + 1) else none
  | _ => none

/-- Lê o último segmento do endereço: `inc.XLVI-A`, `par.unico`, `art.359-M-B`, `ali.j`. -/
def Rotulo.ler (e : String) : Option Rotulo := do
  let seg ← (e.splitOn "/").getLast?
  match seg.splitOn "." with
  | [nivel, r] =>
    if r == "unico" then pure ⟨nivel, 0, [], true⟩ else
    match r.splitOn "-" with
    | [] => none
    | b :: sufs =>
      let base ← match nivel with
        | "inc" => valorRomano b
        | "ali" => valorLetra b
        | _ => b.toNat?
      let sufixos ← sufs.mapM valorLetra
      pure ⟨nivel, base, sufixos, false⟩
  | _ => none

/-- Letra seguinte, aceitando o pulo de k, w e y (alfabeto anterior a 2009). -/
def letraSegue (x y : Nat) : Bool :=
  y == x + 1 || (y == x + 2 && (x == 10 || x == 22 || x == 24))

def passo (nivel : String) (x y : Nat) : Bool :=
  if nivel == "ali" then letraSegue x y else y == x + 1

/-- `b` pode vir logo depois de `a` entre irmãos. -/
def segue (a b : Rotulo) : Bool :=
  (b.base == a.base && (
    b.sufixos == a.sufixos ++ [1] ||
    (List.range a.sufixos.length).any fun i =>
      b.sufixos.length == i + 1 && b.sufixos.take i == a.sufixos.take i &&
      letraSegue (a.sufixos.getD i 0) (b.sufixos.getD i 0))) ||
  (b.sufixos.isEmpty && passo a.nivel a.base b.base)

def Rotulo.chave (r : Rotulo) : List Nat := r.base :: r.sufixos

def menor : List Nat → List Nat → Bool
  | [], [] => false
  | [], _ :: _ => true
  | _ :: _, [] => false
  | x :: xs, y :: ys => x < y || (x == y && menor xs ys)

/-- Uma chave como texto: `[46, 1]`. -/
def mostrarChave (c : List Nat) : String := "[" ++ ", ".intercalate (c.map toString) ++ "]"

/-- Pares vizinhos na ordem do texto: um rótulo menor depois de um maior está fora de ordem. -/
def foraDeOrdem (n : Norma) : List (Rotulo × Dispositivo) → List Falha
  | (a, _) :: (b, d) :: r =>
    let resto := foraDeOrdem n ((b, d) :: r)
    if menor b.chave a.chave then
      ⟨.foraDeOrdem, n.id, d.endereco, s!"{a.nivel} {mostrarChave a.chave} antes de {mostrarChave b.chave}", d.origem, ""⟩ :: resto
    else resto
  | _ => []

/-- Pares vizinhos em ordem crescente: iguais se repetem; um que não segue o outro deixa lacuna. -/
def lacunas (n : Norma) : List (Rotulo × Dispositivo) → List Falha
  | (a, _) :: (b, d) :: r =>
    let resto := lacunas n ((b, d) :: r)
    if a.chave == b.chave then
      ⟨.repeticao, n.id, d.endereco, s!"{a.nivel} {mostrarChave b.chave} duas vezes", d.origem, ""⟩ :: resto
    else if segue a b then resto
    else ⟨.lacuna, n.id, d.endereco, s!"{a.nivel} {mostrarChave a.chave} → {mostrarChave b.chave}", d.origem, ""⟩ :: resto
  | _ => []

/-- As falhas de um grupo de irmãos, dados os numerados em ordem crescente (`crescentes`). -/
def falhasOrdenados (n : Norma) (irmaos crescentes : List (Rotulo × Dispositivo)) : List Falha :=
  let unicos := irmaos.filter (·.1.unico)
  let numerados := irmaos.filter (!·.1.unico)
  (unicos.drop 1).map (fun x =>
    ⟨.repeticao, n.id, x.2.endereco, x.1.nivel ++ ".unico duas vezes", x.2.origem, ""⟩) ++
  match unicos, numerados with
  | (_, d) :: _, _ :: _ =>
    -- O parágrafo único faz as vezes do § 1º; a falha é uma só.
    [⟨.unicoComOutros, n.id, d.endereco, "parágrafo único e parágrafos numerados", d.origem, ""⟩] ++
      foraDeOrdem n numerados ++ lacunas n crescentes
  | _, _ =>
    let inicio := match crescentes with
      | (a, d) :: _ => if a.base == 1 && a.sufixos.isEmpty then []
          else [⟨.lacuna, n.id, d.endereco, s!"{a.nivel} começa em {mostrarChave a.chave}", d.origem, ""⟩]
      | [] => []
    inicio ++ foraDeOrdem n numerados ++ lacunas n crescentes

/-- As falhas de um grupo de irmãos, na ordem do texto. Um parágrafo único não se repete (cada um
depois do primeiro é `repeticao`) nem convive com parágrafos numerados (`unicoComOutros`). Os
numerados começam no `1` sem letra: `1-A` é acréscimo depois de um `1` que existe (LC 95/1998,
art. 12, III, b), e um grupo sem o `1` tem lacuna no começo. -/
def falhasIrmaos (n : Norma) (irmaos : List (Rotulo × Dispositivo)) : List Falha :=
  falhasOrdenados n irmaos
    ((irmaos.filter (!·.1.unico)).mergeSort fun x y => !(menor y.1.chave x.1.chave))

/-- Agrupa os dispositivos por pai e nível, mantendo a ordem do texto em cada grupo. -/
def grupos (n : Norma) : List (List (Rotulo × Dispositivo)) :=
  let comChave := n.dispositivos.filterMap fun d =>
    (Rotulo.ler d.endereco).map fun r => (pai d.endereco ++ "|" ++ r.nivel, r, d)
  let ordenados := comChave.mergeSort fun x y => !(decide (y.1 < x.1))
  (ordenados.splitBy fun x y => x.1 == y.1).map (·.map fun x => x.2)

def falhasNumeracao (n : Norma) : List Falha :=
  (grupos n).flatMap (falhasIrmaos n)

/-- Endereços que não se leem como rótulo (não deve haver nenhum). -/
def rotulosInvalidos (n : Norma) : List String :=
  n.dispositivos.filterMap fun d => if (Rotulo.ler d.endereco).isNone then some d.endereco else none

def falhas (corpus : List Norma) : List Falha :=
  corpus.flatMap fun n => falhasRemissoes corpus n ++ falhasNumeracao n

end Direito
