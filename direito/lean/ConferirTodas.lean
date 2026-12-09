import KTodas

open Direito Direito.Kernel

/-- `conferir-todas`: confere, em tempo de execução (código compilado, não o kernel), a hipótese dos
teoremas dos lotes (`KTodas.todas_<lote>`): `conferirLote b X = true` em cada lote, com `b` as leis
que `lake exe todas` lê (`carregarTodas`). Confere também que os lotes cobrem cada lei vigente uma
vez, para que a união dos teoremas seja a de todas as leis. Sai com código 1 se algo não confere. -/
def main : IO UInt32 := do
  let leis ← carregarTodas
  let b := fun (i : String) => leis.get? i
  let mut ok := true
  let mut cobertas : Std.HashMap String Nat := {}
  for (X, k) in KTodas.lotes.zipIdx do
    if !conferirLote b X then
      ok := false
      IO.eprintln s!"lote {k}: conferirLote = false"
      for (L, t) in X.A.zip X.TA do
        if !(b t.id).any (representa L t) then IO.eprintln s!"  citada {t.id}: não confere"
      for ((L, rs), t) in X.S.zip X.TS do
        if !(b t.id).any (fun l => representa L t l && remissoesConferem b X.A X.TA t l rs) then
          IO.eprintln s!"  {t.id}: não confere"
    for t in X.TS do
      cobertas := cobertas.insert t.id (cobertas.getD t.id 0 + 1)
  let vigentes := leis.toList.filter (·.2.vigente)
  for (i, _) in vigentes do
    if cobertas.getD i 0 != 1 then
      ok := false
      IO.eprintln s!"{i}: em {cobertas.getD i 0} lotes"
  if cobertas.size != vigentes.length then
    ok := false
    IO.eprintln s!"{cobertas.size} leis nos lotes, {vigentes.length} vigentes"
  if ok then
    IO.println s!"conferido: {KTodas.lotes.length} lotes, {vigentes.length} leis vigentes; conferirLote = true em todos"
    return 0
  else
    return 1
