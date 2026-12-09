import Direito.Todas
import Direito.Norma
import Direito.Hierarquia
import Direito.Alcance
import Std.Data.HashMap

open Direito

/-!
`todas`: as verificações do núcleo sobre todas as leis federais de `dados/` e `dados/todas/`,
com as remissões do núcleo a outras leis em `dados/nucleo/` (`carregarTodas`).

Lê os arquivos em tempo de execução, porque são ~29 mil. As remissões passam por
`verificarRemissaoTodas` (`Direito/Todas.lean`: a verificação do núcleo, `verificarRemissaoEm`, com as
regras de lei revogada, lei sem compilação e lei sem texto), e a numeração por `falhasNumeracao`, só
nas leis com compilação. Os lotes de `scripts/gerar_lean.py todas` provam pelo kernel as falhas de
remissão de cada lei vigente (`Kernel/Todas.lean`); a numeração das leis fora do núcleo é só a
saída deste programa.

Saída: uma falha por linha, separada por tabulação; o resumo vai para stderr.
-/

/-- As verificações do texto: a numeração das leis vigentes com compilação (`falhasNumeracao`) e
as remissões do texto vigente das leis vigentes (`verificarRemissaoTodas`). -/
def verificarTexto (leis : Std.HashMap String LeiFederal) : IO Unit := do
  let buscarLei := fun (i : String) => leis.get? i
  let mut falhas : Array Falha := #[]
  let mut verificadas := 0
  let mut naoVerificadas := 0
  let mut dispositivos := 0
  for (_, lei) in leis.toList do
    let n := lei.norma
    dispositivos := dispositivos + n.dispositivos.length
    if !lei.vigente then continue
    if lei.compilada then
      falhas := falhas ++ (falhasNumeracao n)
    for r in n.remissoes.filter (citaVigente n) do
      match verificarRemissaoTodas buscarLei n r with
      | none => naoVerificadas := naoVerificadas + 1
      | some v =>
        verificadas := verificadas + 1
        if let some f := v then falhas := falhas.push f
  IO.println "tipo\tnorma\tdispositivo\tdetalhe\tredacao\tcausa"
  -- Por norma e dispositivo, e pela linha inteira no empate: a ordem não depende da do `HashMap`.
  let linhas := falhas.map fun f =>
    (f.norma, f.onde, s!"{f.tipo.nome}\t{f.norma}\t{f.onde}\t{f.detalhe}\t{f.redacao}\t{f.causa}")
  for (_, _, l) in linhas.qsort (fun a b => a.1 < b.1 || (a.1 == b.1 &&
      (a.2.1 < b.2.1 || (a.2.1 == b.2.1 && a.2.2 < b.2.2)))) do
    IO.println l
  IO.eprintln s!"{leis.size} leis, {dispositivos} dispositivos, {verificadas} remissões verificadas, {naoVerificadas} não verificáveis, {falhas.size} falhas"

/-- O ano da redação anotada (`Lei 13.954/2019` -> 2019); 0 quando a origem não traz ano. -/
def anoDaRedacao (origem : String) : Nat :=
  ((origem.splitOn "/").getLast?.bind (·.toNat?)).getD 0

/-- O dispositivo tem redação de lei posterior ao ano da decisão: o texto que o STF julgou já não está
lá (ADI 574 julgou o art. 7º da Lei 3.765/1960 na redação de 1991; o de hoje é da Lei 13.954/2019). -/
def redacaoPosterior (lei : LeiFederal) (x : Decisao) : Bool :=
  match lei.norma.buscar x.endereco with
  | some d => d.situacao == .vigente && anoDaRedacao d.origem > ((x.data.splitOn "-").head?.bind (·.toNat?)).getD 0
  | none => false

/-- Como o texto mostra o dispositivo que o STF alcançou. -/
def comoOTextoMostra (lei : LeiFederal) (x : Decisao) : String :=
  match lei.norma.buscar x.endereco, x.endereco with
  | none, "" =>
    if x.efeito == .naoRecepcionada then "lei-inteira-nao-recepcionada"
    else if x.efeito.anula then "lei-inteira" else "lei-inteira-leitura"
  | none, _ => "endereco-inexistente"
  | some d, _ =>
    match d.situacao, x.efeito with
    | .inconstitucional, _ => "texto-ja-marca"
    | .revogado, _ | .vetado, _ => "texto-revogado"
    | .vigente, _ =>
      if redacaoPosterior lei x then "redacao-posterior" else
      match x.efeito with
      | .conforme => if x.anotado then "leitura-com-nota" else "leitura-sem-nota"
      | .semNulidade _ => "inconstitucional-em-vigor"
      | .expressao => if x.anotado then "parcial-com-nota" else "parcial-sem-nota"
      | .naoRecepcionada => if x.anotado then "nao-recepcionada-com-nota" else "nao-recepcionada-sem-nota"
      | _ => if x.anotado then "vigente-so-com-nota" else "vigente-sem-nota"

/-- As decisões que a norma aplica: fora as que julgaram uma redação que o texto já trocou. -/
def aplicaveis (leis : Std.HashMap String LeiFederal) (ds : List Decisao) : List Decisao :=
  ds.filter fun x => !(leis.get? x.norma).any (redacaoPosterior · x)

/-- As leis com a norma em vigor: cada uma com as decisões do STF aplicáveis (`aplicaveis`,
`LeiFederal.emVigor`). Guardadas num mapa para não reaplicar a cada busca; a busca dá
`(leis.get? i).map (LeiFederal.emVigor ds)`, a forma de `passa_na_norma_passa_no_texto_todas`. -/
def normasEmVigor (leis : Std.HashMap String LeiFederal) (decisoes : List Decisao) :
    Std.HashMap String LeiFederal :=
  leis.map fun _ l => l.emVigor (aplicaveis leis decisoes)

def lerDecisoes : IO (List Decisao) := do
  return ((← IO.FS.readFile "dados/stf/decisoes.tsv").splitOn "\n").filterMap
    fun l => Decisao.ler (l.splitOn "\t")

/-- `todas norma`: aplica as decisões do STF (`dados/stf/decisoes.tsv`) e compara a norma com o texto.
Cada linha traz a `chave` do dispositivo (`norma dispositivo`), para contar dispositivos distintos e
não linhas: o mesmo dispositivo aparece uma vez por decisão (CF, art. 100, § 9º, nas ADIs 7047 e 7064). -/
def verificarNorma (leis : Std.HashMap String LeiFederal) : IO Unit := do
  let decisoes ← lerDecisoes
  IO.println "tipo\tnorma\tdispositivo\tprocesso\tdata\tefeito\tdetalhe\tchave\talvo_original\tprazo"
  let mut n := 0
  let mut porTipo : Std.HashMap String (Nat × List String) := {}
  for x in decisoes do
    let prazo := match x.efeito with | .semNulidade (some p) => p | _ => ""
    let tipo := match leis.get? x.norma with
      | none => "lei-sem-texto"
      | some lei =>
        let tipo := comoOTextoMostra lei x
        if lei.compilada || tipo == "endereco-inexistente" then tipo else tipo ++ "-original"
    let chave := s!"{x.norma} {x.endereco}"
    let (k, cs) := porTipo.getD tipo (0, [])
    porTipo := porTipo.insert tipo (k + 1, if cs.contains chave then cs else chave :: cs)
    IO.println s!"{tipo}\t{x.norma}\t{x.endereco}\t{x.processo}\t{x.data}\t{x.efeito.nome}\t{x.trecho}\t{chave}\t{x.alvoOriginal}\t{prazo}"
  -- A norma em vigor de cada lei alcançada; as outras ficam como o texto.
  let aplicadas := aplicaveis leis decisoes
  let alcancadas := (aplicadas.map (·.norma)).eraseDups
  let normas := normasEmVigor leis decisoes
  let noTexto := fun (i : String) => leis.get? i
  let naNorma := fun (i : String) => normas.get? i
  let mut remissoes : List String := []
  for (_, lei) in leis.toList do
    if !lei.vigente then continue
    let c := lei.norma
    let cn := ((normas.get? c.id).map (·.norma)).getD c
    -- Só o que segue vigente na norma responde pelas suas remissões.
    for r in c.remissoes.filter (citaVigente cn) do
      -- As mesmas regras de `todas` (`verificarRemissaoTodas`), no texto e na norma. O contrário
      -- (passa na norma e falha no texto) não ocorre: `passa_na_norma_passa_no_texto_todas`.
      if verificarRemissaoTodas noTexto c r == some none then
        if let some (some f) := verificarRemissaoTodas naNorma c r then
          n := n + 1
          let chave := s!"{c.id} {r.dispositivo}"
          if !remissoes.contains chave then remissoes := chave :: remissoes
          IO.println s!"remissao-a-anulado\t{c.id}\t{r.dispositivo}\t{f.causa}\t\t{f.tipo.nome}\t{f.detalhe}\t{chave}\t\t"
  porTipo := porTipo.insert "remissao-a-anulado" (n, remissoes)
  let resumo := (porTipo.toList.toArray.qsort (·.1 < ·.1)).toList.map fun (t, k, cs) => s!"{t} {k} ({cs.length} distintos)"
  IO.eprintln s!"{decisoes.length} decisões, {aplicadas.length} aplicadas a {alcancadas.length} normas; {n} remissões válidas no texto e não na norma"
  IO.eprintln s!"por tipo: {", ".intercalate resumo}"

/-! ## `todas cadeias`: remissões que chegam a um dispositivo caído por uma cadeia -/

/-- `todas cadeias`: o grafo das remissões verificáveis do texto vigente de todas as leis, com as
decisões do STF. Um nó mau é um alvo onde a remissão falha (inexistente, revogado, vetado,
inconstitucional ou anulado pelo STF, ou de lei revogada); as arestas saem só de dispositivos
vigentes na norma em vigor e vão a alvos verificáveis pelas regras de `todas` (lei com texto no
Senado; dispositivo de lei com compilação), verificados na norma em vigor de `todas norma`. `Grafo.cadeia` dá, para cada
dispositivo, a menor cadeia até um nó mau (`Grafo.cadeia_correta`, `Grafo.cadeia_completa`).
Saída: as cadeias de 2 ou mais remissões. -/
def cadeias (leis : Std.HashMap String LeiFederal) : IO Unit := do
  let decisoes ← lerDecisoes
  let normas := normasEmVigor leis decisoes
  let naNorma := fun (i : String) => normas.get? i
  let mut idx : Std.HashMap String Nat := {}
  let mut nomes : Array String := #[]
  let mut arestas : Array (Nat × Nat) := #[]
  let mut motivos : Std.HashMap Nat String := {}
  -- Percorre as leis em ordem de id, para a numeração dos nós (e a saída) não depender do hash.
  let ids := (leis.toList.map (·.1)).toArray.qsort (· < ·)
  for i in ids do
    let some lei := leis.get? i | continue
    if !lei.vigente then continue
    let c := lei.norma
    let cn := ((normas.get? c.id).map (·.norma)).getD c
    for r in c.remissoes.filter (citaVigente cn) do
      -- Só as remissões verificáveis, e a lei inteira só quando revogada.
      let some v := verificarRemissaoTodas naNorma c r | continue
      if r.alvo == "" && v.isNone then continue
      let ruim := v.map fun f => if f.causa == "" then f.tipo.nome else s!"{f.tipo.nome} ({f.causa})"
      let de := s!"{c.id} {r.dispositivo}"
      let para := if r.alvo == "" then r.norma else s!"{r.norma} {r.alvo}"
      -- O número de cada nó: o que já tem, ou o próximo livre (`de` primeiro, como na ordem da saída).
      let a := idx.getD de nomes.size
      if !idx.contains de then
        idx := idx.insert de a
        nomes := nomes.push de
      let b := idx.getD para nomes.size
      if !idx.contains para then
        idx := idx.insert para b
        nomes := nomes.push para
      arestas := arestas.push (a, b)
      if let some m := ruim then motivos := motivos.insert b m
  let n := nomes.size
  let mut succ : Array (List Nat) := Array.replicate n []
  for (a, b) in arestas do
    succ := succ.modify a (b :: ·)
  succ := succ.map (·.eraseDups)
  let G : Direito.Grafo := ⟨n, fun i => succ.getD i [], fun i => motivos.contains i⟩
  let L := G.camadas
  let mut porComprimento : Std.HashMap Nat Nat := {}
  let mut linhas : Array String := #[]
  for v in [0:n] do
    let some l := G.cadeia L v | continue
    let k := l.length - 1
    porComprimento := porComprimento.insert k (porComprimento.getD k 0 + 1)
    if k < 2 then continue
    let ns := l.map (nomes.getD · "")
    -- Cadeias longas: os 6 primeiros nós, "…", os 5 últimos.
    let caminho := if ns.length ≤ 12 then " → ".intercalate ns
      else " → ".intercalate (ns.take 6 ++ ["…"] ++ ns.drop (ns.length - 5))
    let fim := l.getLast?.getD v
    let origem := nomes.getD v ""
    let (norma, disp) := match origem.splitOn " " with
      | a :: b => (a, " ".intercalate b) | [] => ("", "")
    linhas := linhas.push s!"{norma}\t{disp}\t{k}\t{caminho}\t{nomes.getD fim ""}\t{motivos.getD fim ""}"
  IO.println "norma\tdispositivo\tcomprimento\tcaminho\tfinal\tmotivo"
  for l in linhas.qsort (· < ·) do IO.println l
  let resumo := (porComprimento.toList.toArray.qsort (·.1 < ·.1)).toList.map fun (k, c) => s!"{k}: {c}"
  IO.eprintln s!"{n} nós, {arestas.size} remissões, {motivos.size} alvos com falha, {L.size} camadas; cadeias por comprimento: {", ".intercalate resumo}"

/-! ## `todas competencia`: a via de cada decisão do STF alcança o ato? -/

/-- Lê `Lei 13.467/2017`, `LC 95/1998`, `Decreto-Lei 229/1967`, `EC 19/1998` como (sigla, número, ano). -/
def lerOrigem (s : String) : Option (String × Nat × Nat) :=
  match s.splitOn " " with
  | [sigla, resto] => match resto.splitOn "/" with
    | [num, ano] => do pure (sigla, ← (num.replace "." "").toNat?, ← ano.toNat?)
    | _ => none
  | _ => none

/-- A redação que a própria decisão cita, como "na redação dada pela Lei nº 13.484/2017" ou
"na redação dada pelo artigo 3º da mesma Lei nº 9.528/1997": (sigla, número, ano). -/
def redacaoNaDecisao (t : String) : Option (String × Nat × Nat) :=
  match t.splitOn "redação dada pel" with
  | _ :: resto :: _ =>
    match resto.splitOn "Lei " with
    | _ :: depois :: _ =>
      let depois := ((depois.replace "nº " "").replace "n° " "").replace "Federal " ""
      let numAno := depois.takeWhile (fun c => c.isDigit || c == '.' || c == '/')
      lerOrigem s!"Lei {numAno}"
    | _ => none
  | _ => none

/-- A redação de um dispositivo. O texto compilado anota a lei só no último item de um bloco
incluído de uma vez (CLT, art. 791-A: só o § 5º diz "Lei 13.467/2017"), então um item sem
anotação toma a do próximo item anotado do mesmo artigo. -/
def origemDe (n : Norma) (endereco : String) : String :=
  let artigo (e : String) := (e.splitOn "/").headD ""
  match n.dispositivos.dropWhile (·.endereco != endereco) with
  | [] => ""
  | d :: resto =>
    if d.origem != "" then d.origem
    else ((resto.takeWhile (artigo ·.endereco == artigo endereco)).find? (·.origem != "")).map (·.origem) |>.getD ""

/-- Posterior à CF (5/10/1988). Em 1988: Lei nº 7.675 é de 4/10 e a 7.676 de 6/10; a LC 58 é de
janeiro e a LC 59 de dezembro; todo decreto-lei de 1988 é anterior; medida provisória só existe
depois da CF. -/
def posteriorACF (sigla : String) (num ano : Nat) : Bool :=
  ano > 1988 || (ano == 1988 && match sigla with
    | "Lei" | "LEI" => num ≥ 7676
    | "LC" | "LCP" => num ≥ 59
    | "MP" => true
    | _ => false)

/-- Espécie e ano das normas do núcleo. O CTN é lei ordinária na origem (recebido como lei
complementar; para as vias de controle tanto faz, `lc_lei_mesmas_vias`). -/
def especieDoNucleo : String → Option (Especie × Esfera × Nat)
  | "CC" => some (.lei, .federal, 2002) | "CPC" => some (.lei, .federal, 2015)
  | "CDC" => some (.lei, .federal, 1990) | "ECA" => some (.lei, .federal, 1990)
  | "L8112" => some (.lei, .federal, 1990) | "LE" => some (.lei, .federal, 1997)
  | "CTN" => some (.lei, .federal, 1966) | "LRF" => some (.lc, .federal, 2000)
  | "LC95" => some (.lc, .federal, 1998) | "CP" => some (.del, .federal, 1940)
  | "CPP" => some (.del, .federal, 1941) | "CLT" => some (.del, .federal, 1943)
  | "CESP" => some (.constituicaoEstadual, .estadual, 1989)
  | _ => none

/-- Classifica o ato que a decisão alcança, com a base da classificação. `none`: não se sabe.
Usa só a origem anotada do próprio dispositivo: a redação do *caput* não diz nada da dos
parágrafos (o art. 187 do CTN tem o *caput* da LC 118/2005 e o parágrafo único de 1966). Uma
redação posterior à decisão não é o texto julgado: aí não se sabe. -/
def classificar (leis : Std.HashMap String LeiFederal) (x : Decisao) : Option Ato × String :=
  let origem := (leis.get? x.norma).map (origemDe ·.norma x.endereco) |>.getD ""
  let anoDecisao := ((x.data.splitOn "-").head?.bind (·.toNat?)).getD 0
  if x.norma == "CF" || x.norma == "ADCT" then
    if origem.startsWith "EC" then
      (some ⟨.emenda, .federal, false, false⟩, s!"redação {origem}")
    else if (x.trecho.splitOn "Emenda Constitucional").length > 1 || (x.trecho.splitOn "EC ").length > 1 then
      (some ⟨.emenda, .federal, false, false⟩, "a decisão cita a emenda")
    else (none, "texto não anota a redação")
  else
    let base : Option (Especie × Esfera × String × Nat × Nat) :=
      match especieDoNucleo x.norma, x.norma.splitOn "-" with
      | some (e, s, a), _ => some (e, s, x.norma, 0, a)
      | none, [sig, num, ano] => do
        let e ← match sig with | "LEI" => some Especie.lei | "LCP" => some .lc | "DEL" => some .del | _ => none
        pure (e, .federal, sig, ← num.toNat?, ← ano.toNat?)
      | _, _ => none
    match base, lerOrigem origem with
    | none, _ => (none, "espécie desconhecida")
    | some (e, s, sig, num, ano), o =>
      if posteriorACF sig num ano then (some ⟨e, s, false, false⟩, s!"norma de {ano}")
      else match o with
        | some (sg, n, a) =>
          if a > anoDecisao then (none, s!"norma de {ano}, redação {origem} posterior à decisão")
          else (some ⟨e, s, !posteriorACF sg n a, false⟩, s!"norma de {ano}, redação {origem}")
        | none =>
          -- Sem redação anotada no texto, vale a que a própria decisão cita; sem ela, o texto original.
          match redacaoNaDecisao x.trecho with
          | some (sg, n, a) => (some ⟨e, s, !posteriorACF sg n a, false⟩, s!"norma de {ano}, redação {sg} {n}/{a} citada na decisão")
          | none =>
            -- Um dispositivo que não está no texto estruturado (anexo com numeração própria, como o
            -- Estatuto da Lei 7.479/1986) não tem redação conhecida: não se presume o texto original.
            if x.endereco != "" && ((leis.get? x.norma).bind (·.norma.buscar x.endereco)).isNone then
              (none, s!"norma de {ano}, dispositivo fora do texto estruturado")
            else (some ⟨e, s, true, false⟩,
              s!"norma de {ano}, sem redação anotada{if origem == "" then "" else s!" legível ({origem})"}")

/-- `todas competencia`: cada decisão de `dados/stf/decisoes.tsv` com o veredito de `julgar`.
Não muda `todas norma`: é uma verificação à parte. -/
def competencia (leis : Std.HashMap String LeiFederal) : IO Unit := do
  let decisoes ← lerDecisoes
  IO.println "veredito\tprocesso\tnorma\tdispositivo\tefeito\tespecie\tanterior\tbase"
  let mut conta : Std.HashMap String Nat := {}
  for x in decisoes do
    let (a, base) := classificar leis x
    let v := match Via.doProcesso x.processo, a with
      | some v, some a => (julgar v a).nome
      | none, _ => "classe-desconhecida"
      | _, none => "indeterminado"
    conta := conta.insert v (conta.getD v 0 + 1)
    let esp := a.map (fun a => (reprStr a.especie).replace "Direito.Especie." "") |>.getD ""
    let ant := a.map (fun a => if a.anterior then "S" else "N") |>.getD ""
    IO.println s!"{v}\t{x.processo}\t{x.norma}\t{x.endereco}\t{x.efeito.nome}\t{esp}\t{ant}\t{base}"
  IO.eprintln s!"{decisoes.length} decisões: {", ".intercalate ((conta.toList.toArray.qsort (·.1 < ·.1)).toList.map fun (k, c) => s!"{k} {c}")}"

def main (args : List String) : IO Unit := do
  let leis ← carregarTodas
  match args with
  | ["norma"] => verificarNorma leis
  | ["cadeias"] => cadeias leis
  | ["competencia"] => competencia leis
  | _ => verificarTexto leis
