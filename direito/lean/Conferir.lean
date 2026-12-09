import Direito.Kernel.Nucleo
import Direito.Corpus

open Direito Direito.Kernel Direito.Kernel.Nucleo

/-- `conferir`: confere, em tempo de execução (código compilado, não o kernel), as duas hipóteses
dos teoremas do kernel sobre o núcleo (`Direito/Kernel/Teoremas.lean`):

* `transcrito C T = true`: endereços e chaves em ordem estrita, números dentro das tabelas, e o
  rótulo e a chave do grupo de cada dispositivo iguais aos que `Rotulo.ler` e `pai` dão;
* `corpusDe C T = corpus`: os números e textos gerados por `scripts/gerar_lean.py` dão, norma a
  norma, os mesmos dispositivos e remissões que `Norma.ler` lê dos TSV.

Sai com código 1 se algo não confere. -/
def main : IO UInt32 := do
  let mut ok := true
  if !transcrito C T then
    IO.eprintln "transcrito C T = false"
    ok := false
  let gerado := corpusDe C T
  if gerado.length != corpus.length then
    IO.eprintln s!"{gerado.length} normas geradas, {corpus.length} no corpus"
    ok := false
  for (g, n) in gerado.zip corpus do
    if g.id != n.id then
      IO.eprintln s!"{g.id} ≠ {n.id}"; ok := false
    if g.dispositivos != n.dispositivos then
      IO.eprintln s!"{n.id}: dispositivos diferem"; ok := false
    if g.remissoes != n.remissoes then
      IO.eprintln s!"{n.id}: remissões diferem"; ok := false
    if !n.invalidas.isEmpty then
      IO.eprintln s!"{n.id}: {n.invalidas.length} linhas inválidas"; ok := false
  let nd := (gerado.map (·.dispositivos.length)).sum
  let nr := (gerado.map (·.remissoes.length)).sum
  if ok then
    IO.println s!"conferido: {gerado.length} normas, {nd} dispositivos, {nr} remissões; transcrito C T = true e corpusDe C T = corpus"
    return 0
  else
    return 1
