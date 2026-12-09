import Direito.Projeto
import Direito.Corpus

open Direito

/-- `lint projetos/<id>.tsv ...`: os achados de cada projeto, um por linha, separados por
tabulação. As normas alteradas vêm do corpus ou de `alvos/<id>.tsv`. -/
def main (args : List String) : IO Unit := do
  IO.println "projeto\ttipo\tonde\tdetalhe"
  for arquivo in args do
    let p := Projeto.ler (← IO.FS.readFile arquivo)
    let ids := (p.alteracoes.map (·.norma) ++ p.revogacoes.map (·.1) ++ p.remissoes.map (·.norma)).eraseDups
    let mut alvos := corpus
    for id in ids do
      if !(corpus.any (·.id == id)) then
        let caminho : System.FilePath := "alvos" / s!"{id}.tsv"
        if ← caminho.pathExists then
          alvos := alvos ++ [Norma.ler id (← IO.FS.readFile caminho)]
    for a in achados p alvos do
      let (tipo, onde, detalhe) := a.linha
      IO.println s!"{p.sigla}\t{tipo}\t{onde}\t{detalhe}"
