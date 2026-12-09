import Direito.Kernel.Basico

/-!
# Todas as leis federais, em números, para o kernel

As regras de `lake exe todas` (`Todas.lean`, `verificarTexto`) para as remissões:

* só o texto vigente de uma lei vigente responde pelas suas remissões;
* remissão a lei sem texto no Senado: não verificável (o gerador não a transcreve);
* remissão a lei revogada por inteiro: `leiRevogada`;
* remissão à lei inteira (endereço vazio) de lei vigente: passa;
* remissão a dispositivo de lei sem compilação, ou sem dispositivos: não verificável;
* senão, a verificação do núcleo: o dispositivo citado tem de existir e estar vigente.

`scripts/gerar_lean.py todas` gera, em `dados/kernel/` (fora do Git), lotes de cerca de 200 leis com
um teorema cada (`falhasLote … = […]`, por `decide`). Cada lote tem a sua lista `A` de leis citadas;
`RemT.norma` é a posição nela. A numeração não é verificada aqui.
-/

namespace Direito.Kernel

structure DispT where
  e : Nat
  s : Situacao
  deriving DecidableEq, Repr

instance : TemSituacao DispT := ⟨DispT.e, DispT.s⟩

/-- Uma remissão: dispositivo que cita, posição da lei citada na lista do lote, endereço citado
(`none`: a lei inteira). -/
structure RemT where
  site : Nat
  norma : Nat
  alvo : Option Nat
  deriving DecidableEq, Repr

/-- Uma lei: dispositivos (em blocos, na ordem do texto), máscara (literal; o módulo de dados prova
`m = maskC disp`), vigente (não revogada por inteiro) e verificável (com compilação e com
dispositivos). As revogadas entram sem dispositivos: só se usa a situação delas. -/
structure LeiT where
  disp : List (List DispT)
  m : M
  vigente : Bool
  verificavel : Bool

structure FalhaT where
  /-- Posição da lei no lote. -/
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
      if !a.verificavel then none else
      match a.m.sit e with
      | none => some .inexistente
      | some s => situacaoParaTipo s

def falhasLote (A : List LeiT) : Nat → List (LeiT × List RemT) → List FalhaT
  | _, [] => []
  | k, (L, rs) :: S =>
    rs.filterMap (fun r => (verificarT A L.m r).map fun t => ⟨k, t, r.site, r.norma, r.alvo⟩) ++
      falhasLote A (k + 1) S

end Direito.Kernel
