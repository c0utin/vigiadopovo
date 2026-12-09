import Direito.Sentido.Dados

/-!
`lake exe sentido`: uma linha por votação, com o resultado na leitura do Vigia e as lacunas que o
mudariam. `lake exe sentido lean` escreve `Direito/Sentido/Resultados.lean`: cada lista é calculada aqui
pelas mesmas funções e depois conferida pelo kernel. O teorema fixa a saída (uma mudança nos dados
ou nas regras quebra o build) e, com `_iff`, diz o que cada posição significa; não confere que a
saída está certa, porque `materia` e `declarado` vêm de `scripts/sentido.py`.
-/

open Direito.Sentido

def nome : Resultado → String
  | .aprovada => "aprovada"
  | .rejeitada => "rejeitada"
  | .semQuorum => "sem-quorum"

def materiaNome : Materia → String
  | .comum => "comum"
  | .absoluta => "absoluta"
  | .constitucional => "constitucional"

def bit (b : Bool) : String := if b then "1" else "0"

def lista (vs : List Nat) : String :=
  "[" ++ ", ".intercalate (vs.map toString) ++ "]"

def comIds (vs : List Nat) : String :=
  "\n".intercalate (vs.map fun i => s!"  -- {i}: {ids[i]!}")

/-- A lista calculada, fixada por `decide +kernel`, e o que ela quer dizer: a votação `j` satisfaz
o critério `crit` se e só se `j` está na lista (`mem_posicoes_zero`). -/
def teorema (nome doc : String) (expr crit : String) (vs : List Nat) : String :=
  s!"/-- {doc} ({vs.length}) -/\ntheorem {nome} : {expr} =\n    {lista vs} := by\n  decide +kernel\n{comIds vs}\n\n" ++
  s!"theorem {nome}_iff (j : Nat) (v : Votacao) (hv : votacoes[j]? = some v) :\n    {crit} v = true ↔ j ∈ {lista vs} := by\n  rw [← {nome}]\n  exact (mem_posicoes_zero _ _ _ _ hv).symm\n\n"

def main (args : List String) : IO Unit := do
  if args == ["lean"] then
    IO.print <| "-- Gerado por `lake exe sentido lean`. Não edite.\nimport Direito.Sentido.Dados\n\n" ++
      "namespace Direito.Sentido\n\n" ++
      s!"theorem votacoes_length : votacoes.length = {votacoes.length} := by decide +kernel\n\n" ++
      teorema "divergencias_vigia"
        "Votações em que a leitura do Vigia não dá o resultado que o registro declara."
        "divergencias vigia votacoes" "diverge vigia" (divergencias vigia votacoes) ++
      teorema "muda_com_qualquer_leitura"
        "Votações cujo resultado muda em alguma das 12 leituras."
        "mudaCom leituras votacoes" "muda leituras" (mudaCom leituras votacoes) ++
      teorema "muda_com_fonte"
        "Votações cujo resultado muda se valer o painel em vez da contagem proclamada."
        "mudaCom outraFonte votacoes" "muda outraFonte" (mudaCom outraFonte votacoes) ++
      teorema "muda_com_presenca"
        "Votações cujo resultado muda se o quórum não contar o Presidente, ou contar a obstrução."
        "mudaCom outraPresenca votacoes" "muda outraPresenca" (mudaCom outraPresenca votacoes) ++
      teorema "muda_com_maioria"
        "Votações cujo resultado muda se a maioria for sobre todos os votantes."
        "mudaCom outraMaioria votacoes" "muda outraMaioria" (mudaCom outraMaioria votacoes) ++
      teorema "vencidas_pelo_quorum"
        "Votações com mais Sim do que Não, com quórum, que caem por exigir maioria qualificada."
        "vencidasPeloQuorum votacoes" "vencida" (vencidasPeloQuorum votacoes) ++
      "end Direito.Sentido\n"
    return
  IO.println "id\tmateria\tdeclarado\tvigia\tdiverge\tmuda_fonte\tmuda_presenca\tmuda_maioria\tvencida_pelo_quorum"
  let mut i := 0
  for v in votacoes do
    IO.println s!"{ids[i]!}\t{materiaNome v.materia}\t{nome (declaradoComo v)}\t{nome (resultado vigia v)}\t{bit (diverge vigia v)}\t{bit (muda outraFonte v)}\t{bit (muda outraPresenca v)}\t{bit (muda outraMaioria v)}\t{bit (vencida v)}"
    i := i + 1
