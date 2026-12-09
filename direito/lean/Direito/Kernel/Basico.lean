import Direito.Verificacao

/-!
# As verificações em números, para o kernel

O kernel do Lean não reduz `String.splitOn`, `String.toNat?` nem `List.mergeSort`, e compara
literais de texto devagar. Aqui as mesmas verificações de `Verificacao.lean` são escritas sobre
números: cada endereço de uma norma ganha um número (por norma, em ordem de texto), cada norma um
índice, e o texto fica em tabelas que o kernel não compara (`Textos`).

* **Remissões.** Os dispositivos de cada norma são dobrados, em blocos de 250, em cinco máscaras de
  bits (`M`): o bit `e` de `vista` diz que há dispositivo com o endereço `e`, e os outros quatro
  dão a situação do *primeiro* deles, como `List.find?` em `Norma.buscar`. Verificar uma remissão
  é testar bits (`Nat.testBit`, que o kernel calcula com GMP).
* **Numeração.** O rótulo de cada endereço (`RotK`) e o grupo de irmãos (`g`, a posição da chave
  `pai|nível` na ordem do texto) vêm prontos do gerador; a ordenação usa `msort`, um merge sort
  com combustível que faz as mesmas divisões de `List.mergeSort` (e é igual a ele:
  `Ordenacao.msort_eq`).

`Ponte.lean` prova que, sobre os dados gerados, estas funções dão o mesmo que `verificarRemissao`,
`falhasRemissoes` e `falhasNumeracao` sobre a mesma `Norma`.
-/

namespace Direito.Kernel

/-! ## Dados -/

/-- Rótulo com o nível como número: 0 `art`, 1 `par`, 2 `inc`, 3 `ali`, 4 `item`, 5 `grp`. -/
structure RotK where
  nivel : Nat
  base : Nat
  sufixos : List Nat
  unico : Bool
  deriving DecidableEq, Repr, Inhabited

def nomeNivel : Nat → String
  | 0 => "art" | 1 => "par" | 2 => "inc" | 3 => "ali" | 4 => "item" | 5 => "grp" | _ => ""

def RotK.dec (r : RotK) : Rotulo := ⟨nomeNivel r.nivel, r.base, r.sufixos, r.unico⟩

def RotK.chave (r : RotK) : List Nat := r.base :: r.sufixos

/-- Um dispositivo: endereço `e`, situação, linha, origem (índice em `Textos.origens`), grupo de
irmãos `g` (índice em `Textos.chaves`) e rótulo. -/
structure Disp where
  e : Nat
  s : Situacao
  linha : Nat
  origem : Nat
  g : Nat
  rot : RotK
  deriving DecidableEq, Repr

/-- Uma remissão: dispositivo que cita, norma citada (índice no corpus), endereço citado (na
numeração da norma citada) e trecho (índice em `Textos.trechos`). -/
structure Rem where
  site : Nat
  norma : Nat
  alvo : Nat
  trecho : Nat
  deriving DecidableEq, Repr, Inhabited

/-! ## Máscaras -/

/-- Endereço e situação: o que a máscara guarda de cada dispositivo. -/
class TemSituacao (α : Type) where
  e : α → Nat
  s : α → Situacao

instance : TemSituacao Disp := ⟨Disp.e, Disp.s⟩

@[simp] theorem TemSituacao.e_disp (d : Disp) : TemSituacao.e d = d.e := rfl
@[simp] theorem TemSituacao.s_disp (d : Disp) : TemSituacao.s d = d.s := rfl

/-- Bit `e` de `vista`: há dispositivo com endereço `e`. Os outros: a situação do primeiro. -/
structure M where
  vista : Nat
  vig : Nat
  rev : Nat
  vet : Nat
  inc : Nat
  deriving DecidableEq, Repr, Inhabited

/-- `a` vem antes no texto: os bits de `b` já vistos em `a` caem. -/
def M.seq (a b : M) : M :=
  let novo (x : Nat) := x ^^^ (x &&& a.vista)
  ⟨a.vista ||| b.vista, a.vig ||| novo b.vig, a.rev ||| novo b.rev, a.vet ||| novo b.vet,
   a.inc ||| novo b.inc⟩

def M.um (e : Nat) : Situacao → M
  | .vigente => ⟨1 <<< e, 1 <<< e, 0, 0, 0⟩
  | .revogado => ⟨1 <<< e, 0, 1 <<< e, 0, 0⟩
  | .vetado => ⟨1 <<< e, 0, 0, 1 <<< e, 0⟩
  | .inconstitucional => ⟨1 <<< e, 0, 0, 0, 1 <<< e⟩

def maskL {α} [TemSituacao α] : List α → M
  | [] => ⟨0, 0, 0, 0, 0⟩
  | d :: l => (M.um (TemSituacao.e d) (TemSituacao.s d)).seq (maskL l)

/-- Em blocos, para a recursão do kernel não passar do tamanho de um bloco. -/
def maskC {α} [TemSituacao α] : List (List α) → M
  | [] => ⟨0, 0, 0, 0, 0⟩
  | c :: cs => (maskL c).seq (maskC cs)

def M.sit (m : M) (e : Nat) : Option Situacao :=
  if !m.vista.testBit e then none
  else if m.vig.testBit e then some .vigente
  else if m.rev.testBit e then some .revogado
  else if m.vet.testBit e then some .vetado
  else some .inconstitucional

/-! ## Normas e corpus -/

/-- Uma norma em números. `m` é a máscara já calculada (um literal); cada módulo de dados prova
`m = maskC disp` pelo kernel. -/
structure Lei where
  disp : List (List Disp)
  rem : List Rem
  m : M
  deriving Inhabited

/-- O texto de uma norma, que o kernel não compara: identificador, endereços (em ordem
estritamente crescente), origens, trechos e chaves dos grupos de irmãos (`pai|nível`, em ordem
estritamente crescente). -/
structure Textos where
  id : String
  enderecos : List String
  origens : List String
  trechos : List String
  chaves : List String
  deriving Inhabited

/-! ## Remissões -/

/-- Uma falha de remissão em números: tipo, dispositivo que cita, norma e endereço citados. -/
structure FalhaR where
  tipo : Tipo
  onde : Nat
  norma : Nat
  alvo : Nat
  deriving DecidableEq, Repr

/-- `verificarRemissaoEm` em números, já com o filtro `citaVigente`. -/
def verificarK (C : List Lei) (own : M) (r : Rem) : Option FalhaR :=
  if own.sit r.site != some .vigente then none else
  match C[r.norma]? with
  | none => some ⟨.normaForaDoCorpus, r.site, r.norma, r.alvo⟩
  | some T =>
    match T.m.sit r.alvo with
    | none => some ⟨.inexistente, r.site, r.norma, r.alvo⟩
    | some s => (situacaoParaTipo s).map fun t => ⟨t, r.site, r.norma, r.alvo⟩

def falhasRemK (C : List Lei) (L : Lei) : List FalhaR :=
  L.rem.filterMap (verificarK C L.m)

/-! ## Ordenação com combustível -/

/-- `List.merge` com combustível (o kernel não reduz a recursão bem fundada de `List.merge`). -/
def mergeF {α} (le : α → α → Bool) : Nat → List α → List α → List α
  | 0, xs, ys => xs ++ ys
  | _ + 1, [], ys => ys
  | _ + 1, x :: xs, [] => x :: xs
  | f + 1, x :: xs, y :: ys =>
    if le x y then x :: mergeF le f xs (y :: ys) else y :: mergeF le f (x :: xs) ys

/-- Merge sort com combustível, com as mesmas divisões de `List.mergeSort`. -/
def msortF {α} (le : α → α → Bool) : Nat → List α → List α
  | 0, l => l
  | _ + 1, [] => []
  | _ + 1, [a] => [a]
  | f + 1, a :: b :: r =>
    let k := (r.length + 3) / 2
    mergeF le (r.length + 2) (msortF le f ((a :: b :: r).take k)) (msortF le f ((a :: b :: r).drop k))

def msort {α} (le : α → α → Bool) (l : List α) : List α := msortF le l.length l

/-! ## Numeração -/

def passoK (ali : Bool) (x y : Nat) : Bool :=
  if ali then letraSegue x y else y == x + 1

/-- `segue` com o nível em número. -/
def segueK (a b : RotK) : Bool :=
  (b.base == a.base && (
    b.sufixos == a.sufixos ++ [1] ||
    (List.range a.sufixos.length).any fun i =>
      b.sufixos.length == i + 1 && b.sufixos.take i == a.sufixos.take i &&
      letraSegue (a.sufixos.getD i 0) (b.sufixos.getD i 0))) ||
  (b.sufixos.isEmpty && passoK (a.nivel == 3) a.base b.base)

def foraDeOrdemK : List (RotK × Disp) → List (Tipo × Nat)
  | (a, _) :: (b, d) :: r =>
    let resto := foraDeOrdemK ((b, d) :: r)
    if menor b.chave a.chave then (.foraDeOrdem, d.e) :: resto else resto
  | _ => []

def lacunasK : List (RotK × Disp) → List (Tipo × Nat)
  | (a, _) :: (b, d) :: r =>
    let resto := lacunasK ((b, d) :: r)
    if a.chave == b.chave then (.repeticao, d.e) :: resto
    else if segueK a b then resto
    else (.lacuna, d.e) :: resto
  | _ => []

def falhasIrmaosK (irmaos : List (RotK × Disp)) : List (Tipo × Nat) :=
  let numerados := irmaos.filter (!·.1.unico)
  let crescentes := msort (fun x y => !(menor y.1.chave x.1.chave)) numerados
  match irmaos.find? (·.1.unico), numerados with
  | some (_, d), _ :: _ =>
    [(.unicoComOutros, d.e)] ++ foraDeOrdemK numerados ++ lacunasK crescentes
  | _, _ =>
    let inicio := match crescentes with
      | (a, d) :: _ => if a.base == 1 then [] else [(.lacuna, d.e)]
      | [] => []
    inicio ++ foraDeOrdemK numerados ++ lacunasK crescentes

/-- Os grupos de irmãos, na ordem das chaves `pai|nível` (o número `g`), cada um na ordem do texto. -/
def gruposK (L : Lei) : List (List (RotK × Disp)) :=
  let comChave := L.disp.flatten.map fun d => (d.g, d.rot, d)
  let ordenados := msort (fun x y => !(decide (y.1 < x.1))) comChave
  (ordenados.splitBy fun x y => x.1 == y.1).map (·.map (·.2))

def falhasNumK (L : Lei) : List (Tipo × Nat) :=
  (gruposK L).flatMap falhasIrmaosK

/-! ## De volta ao texto -/

def Textos.E (t : Textos) (k : Nat) : String := t.enderecos.getD k ""

def Disp.dec (t : Textos) (d : Disp) : Dispositivo :=
  ⟨t.E d.e, d.s, d.linha, t.origens.getD d.origem ""⟩

def Rem.dec (T : List Textos) (t : Textos) (r : Rem) : Remissao :=
  ⟨t.E r.site, (T.getD r.norma default).id, (T.getD r.norma default).E r.alvo,
   t.trechos.getD r.trecho ""⟩

/-- A norma que os dados gerados representam. -/
def normaDe (T : List Textos) (L : Lei) (t : Textos) : Norma :=
  { id := t.id
    dispositivos := L.disp.flatten.map (Disp.dec t)
    remissoes := L.rem.map (Rem.dec T t)
    invalidas := [] }

def corpusDe (C : List Lei) (T : List Textos) : List Norma :=
  (C.zip T).map fun p => normaDe T p.1 p.2

/-! ## O que o gerador transcreve e `lake exe conferir` confere em tempo de execução -/

/-- Estritamente crescente. -/
def crescente {α} [LT α] [DecidableLT α] : List α → Bool
  | a :: b :: r => decide (a < b) && crescente (b :: r)
  | _ => true

/-- Os fatos sobre o texto que o kernel não calcula (usam `String.splitOn`, `String.toNat?` e
comparação de textos): endereços e chaves em ordem estrita (logo distintos), números dentro das
tabelas, o rótulo de cada endereço e a chave do seu grupo. -/
def Lei.transcrita (C : List Lei) (T : List Textos) (L : Lei) (t : Textos) : Bool :=
  crescente t.enderecos && crescente t.chaves &&
  L.disp.flatten.all (fun d =>
    d.e < t.enderecos.length && d.g < t.chaves.length &&
    Rotulo.ler (t.E d.e) == some d.rot.dec &&
    pai (t.E d.e) ++ "|" ++ nomeNivel d.rot.nivel == t.chaves.getD d.g "") &&
  L.rem.all (fun r =>
    r.site < t.enderecos.length && r.norma < C.length &&
    r.alvo < (T.getD r.norma default).enderecos.length)

def transcrito (C : List Lei) (T : List Textos) : Bool :=
  C.length == T.length && decide (T.map (·.id)).Nodup &&
  (C.zip T).all fun p => p.1.transcrita C T p.2

/-- As máscaras são as dos dispositivos (provado pelo kernel, norma a norma). -/
def Mascaras (C : List Lei) : Prop := ∀ L ∈ C, L.m = maskC L.disp

end Direito.Kernel
