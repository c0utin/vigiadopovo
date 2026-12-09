import Direito.Kernel.Nucleo
import Direito.Corpus

open Direito Direito.Kernel Direito.Kernel.Nucleo

deriving instance DecidableEq for Norma

/-- `conferir`: confere, em tempo de execução (código compilado, não o kernel), as duas hipóteses
dos teoremas do kernel sobre o núcleo (`Direito/Kernel/Teoremas.lean`):

* `transcrito C T = true`: endereços e chaves em ordem estrita, e o rótulo e a chave do grupo de
  cada dispositivo iguais aos que `Rotulo.ler` e `pai` dão (os índices, `indices C T`, o kernel já
  provou: `Nucleo.indices_CT`);
* `corpusDe C T = corpus`: os números e textos gerados por `scripts/gerar_lean.py` dão as mesmas
  normas que `Norma.ler` lê dos TSV (a igualdade de `List Norma`, decidida).

Sai com código 1 se algo não confere, dizendo onde. -/
def main : IO UInt32 := do
  let mut ok := true
  if !transcrito C T then
    IO.eprintln "transcrito C T = false"
    for (L, t) in C.zip T do
      if !L.transcrita t then IO.eprintln s!"{t.id}: não transcrita"
    ok := false
  let gerado := corpusDe C T
  if !decide (gerado = corpus) then
    IO.eprintln "corpusDe C T ≠ corpus"
    if gerado.length != corpus.length then
      IO.eprintln s!"{gerado.length} normas geradas, {corpus.length} no corpus"
    for (g, n) in gerado.zip corpus do
      if g.id != n.id then IO.eprintln s!"{g.id} ≠ {n.id}"
      if g.dispositivos != n.dispositivos then IO.eprintln s!"{n.id}: dispositivos diferem"
      if g.remissoes != n.remissoes then IO.eprintln s!"{n.id}: remissões diferem"
      if !n.invalidas.isEmpty then IO.eprintln s!"{n.id}: {n.invalidas.length} linhas inválidas"
    ok := false
  let nd := (gerado.map (·.dispositivos.length)).sum
  let nr := (gerado.map (·.remissoes.length)).sum
  if ok then
    IO.println s!"conferido: {gerado.length} normas, {nd} dispositivos, {nr} remissões; transcrito C T = true e corpusDe C T = corpus"
    return 0
  else
    return 1
