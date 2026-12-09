/-!
# Modelo de uma norma

Uma norma é a lista dos seus dispositivos, na ordem do texto oficial, e a lista das remissões
que o texto vigente faz. Cada dispositivo tem um endereço, como `art.5/inc.XII` ou
`art.37/par.11` (o parágrafo único é `par.unico`), a sua situação e a norma que lhe deu a
redação atual, quando o texto oficial a anota.

Os dados vêm de `dados/<ID>.tsv`, gerados de cada texto oficial por
`scripts/estruturar.py`. O formato tem uma linha por dispositivo e uma por remissão:

    D  endereço  situação  linha  origem
    R  dispositivo  norma citada  endereço citado  trecho
-/

namespace Direito

inductive Situacao
  | vigente
  | revogado
  | vetado
  | inconstitucional
  deriving DecidableEq, Repr

def Situacao.ler : String → Option Situacao
  | "V" => some .vigente
  | "R" => some .revogado
  | "X" => some .vetado
  | "I" => some .inconstitucional
  | _ => none

structure Dispositivo where
  endereco : String
  situacao : Situacao
  /-- Linha do texto oficial (depois de extraído) onde o dispositivo começa. -/
  linha : Nat
  /-- Norma que deu a redação atual, como `EC 19/1998`; vazio quando o texto não anota. -/
  origem : String
  deriving DecidableEq, Repr

structure Remissao where
  /-- Dispositivo que faz a remissão. -/
  dispositivo : String
  /-- Norma citada (identificador do corpus, como `CF`). -/
  norma : String
  /-- Endereço citado. -/
  alvo : String
  /-- Palavras do texto que fazem a remissão. -/
  trecho : String
  deriving DecidableEq, Repr

structure Norma where
  id : String
  dispositivos : List Dispositivo
  remissoes : List Remissao
  /-- Linhas do arquivo que não se leram como dispositivo nem como remissão. -/
  invalidas : List String

def lerLinha : List String → Option (Dispositivo ⊕ Remissao)
  | ["D", e, s, k, o] => do
      let s ← Situacao.ler s
      let k ← k.toNat?
      pure (.inl ⟨e, s, k, o⟩)
  | ["R", d, n, a, t] => some (.inr ⟨d, n, a, t⟩)
  | _ => none

def Norma.ler (id texto : String) : Norma :=
  let linhas := (texto.splitOn "\n").filter (· ≠ "")
  let lidas := linhas.map fun l => (l, lerLinha (l.splitOn "\t"))
  { id
    dispositivos := lidas.filterMap fun | (_, some (.inl d)) => some d | _ => none
    remissoes := lidas.filterMap fun | (_, some (.inr r)) => some r | _ => none
    invalidas := lidas.filterMap fun | (l, none) => some l | _ => none }

def Norma.buscar (n : Norma) (e : String) : Option Dispositivo :=
  n.dispositivos.find? (·.endereco == e)

end Direito
