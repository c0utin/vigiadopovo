/-!
# O sentido das regras de votação da Câmara

Os outros módulos representam o texto das leis e verificam a estrutura: remissões e numeração.
Aqui o objeto é o que uma regra quer dizer. Escolhemos um domínio pequeno, em que a resposta pode
ser conferida com dados: quando uma votação nominal do Plenário da Câmara aprova o que foi posto a
voto.

O texto fixa a forma das regras:

* CF, art. 47; RICD, art. 183: "as deliberações [...] serão tomadas por maioria dos votos, presente a
  maioria absoluta de seus membros".
* CF, art. 69; RICD, art. 183, § 1º: lei complementar exige "maioria absoluta" dos membros. O mesmo
  quórum vale para a urgência do RICD, art. 155, para a sustação de ação penal (CF, art. 53, § 3º),
  para a perda de mandato (CF, art. 55, § 2º) e para a medida cautelar contra deputado (CF, art. 53,
  § 2º; STF, ADI 5526; a própria Câmara votou esse quórum, votação 2236326-12).
* CF, art. 60, § 2º; RICD, art. 202, § 7º: emenda à Constituição exige três quintos dos votos dos
  membros, em dois turnos.
* RICD, art. 183, § 2º: abstenções "só serão computadas para efeito de quorum".
* RICD, art. 162, VI: a parte destacada "somente integrará o texto se for aprovada".

O texto não fixa tudo o que é preciso para decidir uma votação. Cada lacuna vira um campo de
`Leitura`, e a leitura do Vigia do Povo (`vigia`) diz qual opção escolhemos e por quê:

| Lacuna | Opções | Escolha | Quem decide |
| --- | --- | --- | --- |
| "membros" | composição (513) ou deputados em exercício | 513 | CF, art. 45, § 1º; LC 78/1993 |
| que contagem vale | a proclamada (descrição) ou a do painel | proclamada | RICD, art. 182: o Presidente proclama |
| quem está "presente" | votantes; mais o Presidente; mais a obstrução | votantes e Presidente | RICD, art. 82, § 6º: obstrução é ausência; o Presidente está presente (decisão nossa) |
| "maioria dos votos" | Sim contra Não, ou Sim contra todos os votantes | Sim contra Não | RICD, art. 183, § 2º |

Os teoremas mostram o que cada escolha muda: na maioria qualificada só o Sim conta, então
obstruir é o mesmo que votar Não (`qualificada_obstrucao_igual_nao`); na maioria simples a
obstrução pode derrubar o quórum que o voto Não manteria (`obstrucao_derruba_quorum`); a abstenção
nunca prejudica a aprovação na leitura do Regimento (`abstencao_nao_prejudica`), mas pode
prejudicar na leitura "maioria dos votantes" (`abstencao_prejudica_sobre_votantes`).

Fora deste módulo, e fora do kernel, ficam as decisões que dependem do texto de cada votação: qual
regra vale para ela (`Votacao.materia`) e se o registro diz que o lado "Sim" venceu
(`Votacao.declarado`). `scripts/sentido.py` as toma por regras nomeadas, gravadas em
`dados/sentido/votacoes.tsv` (`regra_materia`, `regra_declarado`).
-/

namespace Direito.Sentido

/-- Composição da Câmara (CF, art. 45, § 1º; LC 78/1993, art. 1º). Decisão: "membros" é a
composição fixada em lei, não os deputados em exercício. -/
def membros : Nat := 513

/-- O menor número que é mais da metade dos membros. -/
def maioriaAbsoluta : Nat := membros / 2 + 1

/-- O menor número que alcança três quintos dos membros. -/
def tresQuintos : Nat := (3 * membros + 4) / 5

/-- A regra de aprovação que vale para a votação. -/
inductive Materia
  /-- Maioria dos votos, presente a maioria absoluta (CF, art. 47). -/
  | comum
  /-- Maioria absoluta dos membros. -/
  | absoluta
  /-- Três quintos dos membros (CF, art. 60, § 2º). -/
  | constitucional
  deriving DecidableEq, Repr

/-- Votos registrados. `pres` conta o registro "Artigo 17": o Presidente, que preside e só vota
para desempatar (RICD, art. 180, § 3º). -/
structure Contagem where
  sim : Nat
  nao : Nat
  abst : Nat
  obst : Nat
  pres : Nat
  deriving DecidableEq, Repr

/-- Sim, Não e abstenções como proclamados na descrição da votação. A proclamação não traz
obstrução nem o Presidente; esses vêm sempre do painel. -/
structure Proclamacao where
  sim : Nat
  nao : Nat
  abst : Nat
  deriving DecidableEq, Repr

structure Votacao where
  materia : Materia
  /-- Os votos do painel eletrônico, deputado por deputado (`votacoesVotos`). -/
  painel : Contagem
  /-- A contagem proclamada, quando a descrição a traz. -/
  proclamado : Option Proclamacao
  /-- O registro diz que o lado "Sim" venceu. -/
  declarado : Bool
  deriving DecidableEq, Repr

/-- Que contagem vale quando o painel e a proclamação discordam. -/
inductive Fonte
  /-- A proclamada pelo Presidente (RICD, art. 182); o painel, se a descrição não traz números. -/
  | proclamado
  /-- A do painel eletrônico. -/
  | painel
  deriving DecidableEq, Repr

inductive Presenca
  /-- Sim, Não e abstenção: o "total" que a Câmara proclama. -/
  | votantes
  /-- Os votantes e o Presidente. -/
  | comPresidente
  /-- Também quem registrou obstrução. -/
  | comObstrucao
  deriving DecidableEq, Repr

inductive Maioria
  /-- Mais Sim do que Não; abstenção só conta para o quórum (RICD, art. 183, § 2º). -/
  | simContraNao
  /-- Mais Sim do que Não e abstenções somados. -/
  | sobreVotantes
  deriving DecidableEq, Repr

/-- Uma resposta a cada lacuna que o texto deixa. -/
structure Leitura where
  fonte : Fonte
  presenca : Presenca
  maioria : Maioria
  deriving DecidableEq, Repr

inductive Resultado | aprovada | rejeitada | semQuorum
  deriving DecidableEq, Repr

def presentes : Presenca → Contagem → Nat
  | .votantes, c => c.sim + c.nao + c.abst
  | .comPresidente, c => c.sim + c.nao + c.abst + c.pres
  | .comObstrucao, c => c.sim + c.nao + c.abst + c.pres + c.obst

def passa : Maioria → Materia → Contagem → Prop
  | .simContraNao, .comum, c => c.nao < c.sim
  | .sobreVotantes, .comum, c => c.nao + c.abst < c.sim
  | _, .absoluta, c => maioriaAbsoluta ≤ c.sim
  | _, .constitucional, c => tresQuintos ≤ c.sim

instance (mj : Maioria) (m : Materia) (c : Contagem) : Decidable (passa mj m c) := by
  cases mj <;> cases m <;> unfold passa <;> infer_instance

/-- O resultado que a regra dá, numa leitura, para uma contagem. -/
def resultadoDe (l : Leitura) (m : Materia) (c : Contagem) : Resultado :=
  if presentes l.presenca c < maioriaAbsoluta then .semQuorum
  else if passa l.maioria m c then .aprovada else .rejeitada

def contagem (l : Leitura) (v : Votacao) : Contagem :=
  match l.fonte, v.proclamado with
  | .proclamado, some p => { v.painel with sim := p.sim, nao := p.nao, abst := p.abst }
  | _, _ => v.painel

def resultado (l : Leitura) (v : Votacao) : Resultado := resultadoDe l v.materia (contagem l v)

def declaradoComo (v : Votacao) : Resultado := if v.declarado then .aprovada else .rejeitada

/-- A leitura do Vigia do Povo (ver a tabela no topo). -/
def vigia : Leitura := ⟨.proclamado, .comPresidente, .simContraNao⟩

/-- Todas as leituras admitidas: 2 × 3 × 2. -/
def leituras : List Leitura :=
  [Fonte.proclamado, .painel].flatMap fun f =>
    [Presenca.votantes, .comPresidente, .comObstrucao].flatMap fun p =>
      [Maioria.simContraNao, .sobreVotantes].map fun m => ⟨f, p, m⟩

/-- As leituras que diferem de `vigia` numa só lacuna. -/
def outraFonte : List Leitura := [⟨.painel, .comPresidente, .simContraNao⟩]
def outraPresenca : List Leitura :=
  [⟨.proclamado, .votantes, .simContraNao⟩, ⟨.proclamado, .comObstrucao, .simContraNao⟩]
def outraMaioria : List Leitura := [⟨.proclamado, .comPresidente, .sobreVotantes⟩]

/-- Posições (a partir de `i`) das votações que satisfazem `p`. -/
def posicoes (p : Votacao → Bool) : List Votacao → Nat → List Nat
  | [], _ => []
  | v :: vs, i => if p v then i :: posicoes p vs (i + 1) else posicoes p vs (i + 1)

/-- A leitura `l` não dá o resultado que o registro declara. -/
def diverge (l : Leitura) (v : Votacao) : Bool := resultado l v != declaradoComo v

/-- Alguma das leituras `ls` dá resultado diferente da leitura do Vigia. -/
def muda (ls : List Leitura) (v : Votacao) : Bool := ls.any fun l => resultado l v != resultado vigia v

/-- O Sim superou o Não, com quórum, e a matéria caiu por exigir maioria qualificada. -/
def vencida (v : Votacao) : Bool :=
  let c := contagem vigia v
  v.materia != .comum && c.nao < c.sim && resultado vigia v == .rejeitada

def divergencias (l : Leitura) (vs : List Votacao) : List Nat := posicoes (diverge l) vs 0
def mudaCom (ls : List Leitura) (vs : List Votacao) : List Nat := posicoes (muda ls) vs 0
def vencidasPeloQuorum (vs : List Votacao) : List Nat := posicoes vencida vs 0

/-- `posicoes p vs 0` são exatamente as posições de `vs` em que `p` vale. Com isso, as listas de
`Resultados.lean` dizem o que dizem: `j` está na lista se e só se a votação `j` satisfaz o
critério. -/
theorem mem_posicoes (p : Votacao → Bool) (vs : List Votacao) (i k : Nat) :
    k ∈ posicoes p vs i ↔ ∃ j v, vs[j]? = some v ∧ k = i + j ∧ p v = true := by
  induction vs generalizing i with
  | nil => simp [posicoes]
  | cons w ws ih =>
    simp only [posicoes]
    constructor
    · intro h
      have h' : (p w = true ∧ k = i) ∨ k ∈ posicoes p ws (i + 1) := by
        split at h <;> simp_all
      rcases h' with ⟨hw, rfl⟩ | h'
      · exact ⟨0, w, rfl, by omega, hw⟩
      · obtain ⟨j, v, hv, rfl, hp⟩ := (ih (i + 1)).1 h'
        exact ⟨j + 1, v, by simpa using hv, by omega, hp⟩
    · rintro ⟨j, v, hv, rfl, hp⟩
      cases j with
      | zero =>
        simp only [List.getElem?_cons_zero, Option.some.injEq] at hv
        subst hv; simp [hp]
      | succ j =>
        have : i + (j + 1) ∈ posicoes p ws (i + 1) :=
          (ih (i + 1)).2 ⟨j, v, by simpa using hv, by omega, hp⟩
        split <;> simp_all

theorem mem_posicoes_zero (p : Votacao → Bool) (vs : List Votacao) (j : Nat) (v : Votacao)
    (hv : vs[j]? = some v) : j ∈ posicoes p vs 0 ↔ p v = true := by
  rw [mem_posicoes]
  constructor
  · rintro ⟨j', v', hv', hj, hp⟩
    simp only [Nat.zero_add] at hj; subst hj
    rw [hv] at hv'; cases hv'; exact hp
  · intro hp; exact ⟨j, v, hv, by omega, hp⟩

/-! ## Os números -/

theorem maioriaAbsoluta_eq : maioriaAbsoluta = 257 := by decide
theorem tresQuintos_eq : tresQuintos = 308 := by decide

/-- 257 é o menor número que passa da metade de 513. -/
theorem maioriaAbsoluta_minima :
    membros < 2 * maioriaAbsoluta ∧ 2 * (maioriaAbsoluta - 1) ≤ membros := by decide

/-- 308 é o menor número que alcança três quintos de 513 (307,8). -/
theorem tresQuintos_minimo :
    3 * membros ≤ 5 * tresQuintos ∧ 5 * (tresQuintos - 1) < 3 * membros := by decide

/-! ## As leituras -/

/-- `leituras` tem toda resposta possível às três lacunas, cada uma uma vez: são exatamente 12. -/
theorem mem_leituras (l : Leitura) : l ∈ leituras := by
  rcases l with ⟨f, p, m⟩
  cases f <;> cases p <;> cases m <;> decide

theorem leituras_nodup : leituras.Nodup := by decide
theorem leituras_length : leituras.length = 12 := by decide

/-- `outraFonte`, `outraPresenca` e `outraMaioria` são exatamente as leituras que diferem de
`vigia` numa só lacuna, a indicada. -/
theorem mem_outraFonte (l : Leitura) : l ∈ outraFonte ↔
    l.fonte ≠ vigia.fonte ∧ l.presenca = vigia.presenca ∧ l.maioria = vigia.maioria := by
  rcases l with ⟨f, p, m⟩
  cases f <;> cases p <;> cases m <;> decide

theorem mem_outraPresenca (l : Leitura) : l ∈ outraPresenca ↔
    l.fonte = vigia.fonte ∧ l.presenca ≠ vigia.presenca ∧ l.maioria = vigia.maioria := by
  rcases l with ⟨f, p, m⟩
  cases f <;> cases p <;> cases m <;> decide

theorem mem_outraMaioria (l : Leitura) : l ∈ outraMaioria ↔
    l.fonte = vigia.fonte ∧ l.presenca = vigia.presenca ∧ l.maioria ≠ vigia.maioria := by
  rcases l with ⟨f, p, m⟩
  cases f <;> cases p <;> cases m <;> decide

/-! ## O que vale em qualquer leitura -/

/-- Aprovar é ter quórum e passar na maioria da matéria. -/
theorem aprovada_iff (l : Leitura) (m : Materia) (c : Contagem) :
    resultadoDe l m c = .aprovada ↔
      maioriaAbsoluta ≤ presentes l.presenca c ∧ passa l.maioria m c := by
  unfold resultadoDe
  split
  · simp only [reduceCtorEq, false_iff, not_and]; intro h; omega
  · split <;> simp_all <;> omega

/-- Na maioria absoluta, em qualquer leitura, só o número de Sim decide a aprovação: quem chega a
257 Sim já tem o quórum. -/
theorem absoluta_aprova_iff (l : Leitura) (c : Contagem) :
    resultadoDe l .absoluta c = .aprovada ↔ maioriaAbsoluta ≤ c.sim := by
  rw [aprovada_iff]
  rcases l with ⟨_, p, mj⟩
  cases p <;> cases mj <;> simp only [presentes, passa] <;> omega

/-- Nos três quintos, em qualquer leitura, só o número de Sim decide a aprovação. -/
theorem constitucional_aprova_iff (l : Leitura) (c : Contagem) :
    resultadoDe l .constitucional c = .aprovada ↔ tresQuintos ≤ c.sim := by
  rw [aprovada_iff]
  rcases l with ⟨_, p, mj⟩
  cases p <;> cases mj <;>
    simp only [presentes, passa, maioriaAbsoluta_eq, tresQuintos_eq] <;> omega

/-- Quem aprova por três quintos aprova por maioria absoluta, em qualquer leitura. -/
theorem constitucional_aprova_absoluta (l : Leitura) (c : Contagem)
    (h : resultadoDe l .constitucional c = .aprovada) : resultadoDe l .absoluta c = .aprovada := by
  rw [constitucional_aprova_iff, tresQuintos_eq] at h
  rw [absoluta_aprova_iff, maioriaAbsoluta_eq]
  omega

/-- Quem aprova por maioria absoluta aprova por maioria simples, em qualquer leitura, desde que Sim,
Não e abstenções caibam nos 513 membros. Sem esse teto a implicação é falsa
(`absoluta_aprova_comum_precisa_do_teto`). -/
theorem absoluta_aprova_comum (l : Leitura) (c : Contagem) (hc : c.sim + c.nao + c.abst ≤ membros)
    (h : resultadoDe l .absoluta c = .aprovada) : resultadoDe l .comum c = .aprovada := by
  rw [absoluta_aprova_iff] at h
  rw [aprovada_iff]
  simp only [membros, maioriaAbsoluta_eq] at hc h ⊢
  rcases l with ⟨_, p, mj⟩
  cases p <;> cases mj <;> simp only [presentes, passa] <;> omega

/-- 300 Sim aprovam por maioria absoluta, mas não contra 400 Não, que a Câmara não comporta. -/
theorem absoluta_aprova_comum_precisa_do_teto :
    resultadoDe vigia .absoluta ⟨300, 400, 0, 0, 0⟩ = .aprovada ∧
    resultadoDe vigia .comum ⟨300, 400, 0, 0, 0⟩ = .rejeitada := by decide

/-- Passar um voto de Não para Sim nunca tira uma aprovação. -/
theorem monotona (l : Leitura) (m : Materia) (c : Contagem) (hn : 0 < c.nao)
    (h : resultadoDe l m c = .aprovada) :
    resultadoDe l m { c with sim := c.sim + 1, nao := c.nao - 1 } = .aprovada := by
  rw [aprovada_iff] at h ⊢
  rcases l with ⟨_, p, mj⟩
  cases p <;> cases mj <;> cases m <;> simp only [presentes, passa] at h ⊢ <;> omega

/-- Na maioria qualificada só o Sim decide a aprovação (`absoluta_aprova_iff`,
`constitucional_aprova_iff`): para aprovar ou não, obstruir é o mesmo que votar Não. Só para isso:
a obstrução pode trocar uma rejeição por falta de quórum. -/
theorem qualificada_obstrucao_igual_nao (l : Leitura) (m : Materia) (hm : m ≠ .comum)
    (c : Contagem) :
    (resultadoDe l m c = .aprovada) ↔
      (resultadoDe l m { c with nao := c.nao - 1, obst := c.obst + 1 } = .aprovada) := by
  cases m with
  | comum => exact absurd rfl hm
  | absoluta => rw [absoluta_aprova_iff, absoluta_aprova_iff]
  | constitucional => rw [constitucional_aprova_iff, constitucional_aprova_iff]

/-! ## O que cada lacuna muda -/

/-- Quando a obstrução não conta como presença (`vigia`, RICD, art. 82, § 6º), passar um voto de
Não para obstrução pode derrubar uma aprovação por falta de quórum, que o voto Não mantinha. -/
theorem obstrucao_derruba_quorum (l : Leitura) (hl : l.presenca ≠ .comObstrucao) :
    ∃ c : Contagem, resultadoDe l .comum c = .aprovada ∧
      resultadoDe l .comum { c with nao := c.nao - 1, obst := c.obst + 1 } = .semQuorum := by
  rcases l with ⟨f, p, m⟩
  cases p with
  | votantes => exact ⟨⟨200, 57, 0, 0, 1⟩, by cases m <;> rfl, by cases m <;> rfl⟩
  | comPresidente => exact ⟨⟨200, 56, 0, 0, 1⟩, by cases m <;> rfl, by cases m <;> rfl⟩
  | comObstrucao => exact absurd rfl hl

/-- Na leitura do Regimento, abster-se em vez de faltar nunca tira uma aprovação. -/
theorem abstencao_nao_prejudica (l : Leitura) (hl : l.maioria = .simContraNao) (m : Materia)
    (c : Contagem) (h : resultadoDe l m c = .aprovada) :
    resultadoDe l m { c with abst := c.abst + 1 } = .aprovada := by
  rcases l with ⟨_, p, mj⟩
  cases hl
  rw [aprovada_iff] at h ⊢
  cases p <;> cases m <;> simp only [presentes, passa] at h ⊢ <;> omega

/-- Se "maioria dos votos" fosse a maioria dos votantes, uma abstenção a mais derrubaria uma
aprovação: 200 Sim, 150 Não e 49 abstenções aprovam; com 50 abstenções, não. -/
theorem abstencao_prejudica_sobre_votantes :
    resultadoDe ⟨.proclamado, .comPresidente, .sobreVotantes⟩ .comum ⟨200, 150, 49, 0, 1⟩ = .aprovada ∧
    resultadoDe ⟨.proclamado, .comPresidente, .sobreVotantes⟩ .comum ⟨200, 150, 50, 0, 1⟩ = .rejeitada ∧
    resultadoDe vigia .comum ⟨200, 150, 50, 0, 1⟩ = .aprovada := by decide

/-- Um destaque em PEC pode ter a maioria da sala e cair: 296 Sim contra 174 Não (PEC 3/2021,
segundo turno, 17/9/2025) não alcançam 308. -/
theorem destaque_pec_maioria_e_cai :
    resultadoDe vigia .comum ⟨296, 174, 0, 0, 1⟩ = .aprovada ∧
    resultadoDe vigia .constitucional ⟨296, 174, 0, 0, 1⟩ = .rejeitada := by decide

end Direito.Sentido
