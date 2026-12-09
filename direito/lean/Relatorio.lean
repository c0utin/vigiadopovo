import Direito.Verificacao
import Direito.Corpus

open Direito

/-- `relatorio`: as falhas do corpus, uma por linha, separadas por tabulação.
`relatorio lean`: as mesmas falhas como código Lean, para `Direito/Resultados.lean`. -/
def main (args : List String) : IO Unit := do
  if args == ["lean"] then
    IO.println "import Direito.Verificacao\n\n/-! Falhas do corpus, geradas por `lake exe relatorio lean`. O teorema\n`Direito.falhas_do_corpus` prova que a verificação dá exatamente esta lista. -/\n\nnamespace Direito\n\ndef falhasConhecidas : List Falha := ["
    let fs := falhas corpus
    for (f, i) in fs.zipIdx do
      IO.println s!"  {(repr f).pretty 100000}{if i + 1 < fs.length then "," else ""}"
    IO.println "]\n\nend Direito"
  else
    IO.println "tipo\tnorma\tdispositivo\tdetalhe\tredacao\tcausa"
    for f in falhas corpus do
      IO.println s!"{f.tipo.nome}\t{f.norma}\t{f.onde}\t{f.detalhe}\t{f.redacao}\t{f.causa}"
