import Direito.Teoremas
import Std.Data.HashMap

/-!
# Todas as leis federais: as regras de remissão

`lake exe todas` verifica as remissões de todas as leis federais de `dados/` e `dados/todas/`. Cada
arquivo de `dados/todas/` começa com `N <situação> <texto>`: a lei está vigente (`V`) ou revogada
por inteiro (`R`), e o texto é a compilação atualizada (`C`) ou só o original (`O`).

`verificarRemissaoTodas` é a verificação de uma remissão nesse conjunto: a do núcleo
(`verificarRemissaoEm`), com três regras a mais. `Kernel/Todas.lean` prova que os lotes que o kernel
verifica dão o que ela dá.
-/

namespace Direito

/-- Uma lei do conjunto: o texto, se está vigente (não revogada por inteiro) e se o texto é a
compilação atualizada. -/
structure LeiFederal where
  norma : Norma
  vigente : Bool
  compilada : Bool

/-- Lê um arquivo de `dados/` ou `dados/todas/`; sem a linha `N`, a lei é vigente e compilada. -/
def LeiFederal.ler (id texto : String) : LeiFederal :=
  let (cab, resto) := match texto.splitOn "\n" with
    | c :: r => if c.startsWith "N\t" then (c.splitOn "\t", "\n".intercalate r) else ([], texto)
    | [] => ([], texto)
  { norma := Norma.ler id resto
    vigente := cab.getD 1 "V" == "V"
    compilada := cab.getD 2 "C" == "C" }

/-- Uma remissão do texto vigente de uma lei vigente, no conjunto de todas as leis:

* `none`: não verificável. A lei citada não tem texto no Senado (não está no conjunto), ou a
  remissão cita um dispositivo de lei sem compilação (o original não mostra as alterações) ou sem
  dispositivos;
* `some (some f)`: falha. A lei citada está revogada por inteiro (`leiRevogada`, cite a lei inteira
  ou um dispositivo dela), ou a verificação do núcleo (`verificarRemissaoEm`) reprova;
* `some none`: passa. Inclui a remissão à lei inteira (endereço vazio) de uma lei vigente. -/
def verificarRemissaoTodas (buscarLei : String → Option LeiFederal) (n : Norma) (r : Remissao) :
    Option (Option Falha) :=
  match buscarLei r.norma with
  | none => none
  | some alvo =>
    if !alvo.vigente then
      some (some ⟨.leiRevogada, n.id, r.dispositivo, s!"{r.norma} {r.alvo} «{r.trecho}»",
        (n.buscar r.dispositivo).map (·.origem) |>.getD "", ""⟩)
    else if r.alvo == "" then some none
    else if !alvo.compilada || alvo.norma.dispositivos.isEmpty then none
    else some (verificarRemissaoEm (fun i => (buscarLei i).map (·.norma)) n r)

/-- As leis com a norma em vigor: as decisões do STF aplicadas ao texto (`aplicar`). Numa lei que
nenhuma decisão alcança, `aplicar` não muda nada, porque só usa as decisões sobre a própria norma. -/
def LeiFederal.emVigor (ds : List Decisao) (l : LeiFederal) : LeiFederal :=
  { l with norma := aplicar ds l.norma }

/-- **Uma remissão que passa na norma em vigor passa no texto**, nas regras de todas as leis:
`passa_na_norma_passa_no_texto` levado a `verificarRemissaoTodas`. Aplicar decisões não muda se a
lei está vigente, se é compilada, nem quantos dispositivos tem; só muda a situação dos dispositivos. -/
theorem passa_na_norma_passa_no_texto_todas {b : String → Option LeiFederal} {ds : List Decisao}
    {n : Norma} {r : Remissao} :
    verificarRemissaoTodas (fun i => (b i).map (LeiFederal.emVigor ds)) n r = some none →
      verificarRemissaoTodas b n r = some none := by
  intro h
  have e : (fun i => ((b i).map (LeiFederal.emVigor ds)).map (·.norma)) =
      fun i => ((b i).map (·.norma)).map (aplicar ds) := by
    funext i; cases b i <;> rfl
  unfold verificarRemissaoTodas at h ⊢
  rw [e] at h
  cases hb : b r.norma with
  | none => simp [hb] at h
  | some alvo =>
    have hd : (aplicar ds alvo.norma).dispositivos.isEmpty = alvo.norma.dispositivos.isEmpty := by
      simp [aplicar]
    simp only [hb, Option.map_some, LeiFederal.emVigor, hd] at h ⊢
    by_cases hv : alvo.vigente <;> by_cases ha : r.alvo = "" <;>
      by_cases hc : (!alvo.compilada || alvo.norma.dispositivos.isEmpty) = true <;>
      simp only [hv, ha, hc, Bool.not_true, Bool.not_false, beq_self_eq_true,
        Bool.false_eq_true, ite_true, ite_false, beq_iff_eq] at h ⊢
    all_goals first
      | rfl
      | exact congrArg some (passa_na_norma_passa_no_texto (Option.some.inj h))
      | simp at h

/-- Lê as leis de `dados/` e `dados/todas/`, com as remissões do núcleo a leis de fora dele
(`dados/nucleo/`). -/
def carregarTodas : IO (Std.HashMap String LeiFederal) := do
  let mut leis : Std.HashMap String LeiFederal := {}
  for dir in ["dados", "dados/todas"] do
    for e in ← System.FilePath.readDir dir do
      if e.path.extension == some "tsv" then
        let id := e.path.fileStem.getD ""
        leis := leis.insert id (LeiFederal.ler id (← IO.FS.readFile e.path))
  for e in ← System.FilePath.readDir "dados/nucleo" do
    let id := e.path.fileStem.getD ""
    if let some lei := leis.get? id then
      let extra := (Norma.ler id (← IO.FS.readFile e.path)).remissoes
      leis := leis.insert id { lei with norma := { lei.norma with remissoes := lei.norma.remissoes ++ extra } }
  return leis

end Direito
