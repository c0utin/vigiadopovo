# Direito em Lean

A Constituição Federal, o ADCT, a LC 95/1998, os principais códigos federais e a Constituição do Estado de São Paulo, formalizados em Lean 4 a partir dos textos oficiais. O Lean verifica que toda remissão do texto vigente aponta para um dispositivo que existe e está em vigor, e que a numeração de cada artigo, parágrafo, inciso e alínea segue a técnica legislativa. As mesmas regras, mais as da LC 95/1998, verificam os projetos que o site acompanha antes de virarem lei.

## O que tem

| Pasta                                   | Conteúdo                                                                                       |
| --------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `fontes.json`                           | As 15 normas e de onde vêm (Senado Federal, compilação vigente; Assembleia Legislativa de SP). |
| `fontes.lock.json`                      | URL e SHA-256 de cada texto oficial usado.                                                     |
| `scripts/baixar.py`                     | Baixa os textos para `.fontes/` (fora do Git).                                                 |
| `scripts/estruturar.py`                 | Extrai dispositivos e remissões de cada texto para `lean/dados/<ID>.tsv` e gera `Corpus.lean`. |
| `scripts/projetos.py`                   | Extrai do inteiro teor de cada projeto os fatos para `lean/projetos/<id>.tsv`.                 |
| `lean/Direito/`                         | O modelo (`Basico`), as verificações (`Verificacao`, `Projeto`) e os teoremas (`Teoremas`).    |
| `lean/alvos/`                           | Normas que os projetos alteram e que não estão no corpus, baixadas do Senado e estruturadas.   |
| `resultados/corpus.tsv`                 | As falhas do corpus, uma por linha.                                                            |
| `resultados/projetos.tsv`               | Os achados nos projetos.                                                                       |
| `inventario.json`                       | Todas as leis federais do Senado (29.532); gerado por `inventario.py`, fora do Git.            |
| `todas.lock.json`                       | URL, SHA-256 e situação de cada norma baixada; gerado por `baixar_todas.py`, fora do Git.      |
| `scripts/inventario.py`                 | Monta o inventário a partir da API de dados abertos do Senado.                                 |
| `scripts/baixar_todas.py`               | Baixa todas para `.fontes/todas/` (retoma de onde parou; 8 conexões).                          |
| `scripts/estruturar_todas.py`           | Estrutura todas para `lean/dados/todas/` (fora do Git) e as remissões do núcleo a elas.        |
| `scripts/gerar_lean.py`                 | Transcreve os dados em números para o kernel: o núcleo em `Kernel/Nucleo/`, todas em lotes.    |
| `lean/Todas.lean`                       | `lake exe todas`: as mesmas verificações, provadas acima, sobre todas as leis federais.        |
| `resultados/todas.tsv`                  | As falhas em todas as leis federais vigentes.                                                  |
| `scripts/stf.py`                        | Baixa do STF os 7.806 acórdãos de controle concentrado (ADI, ADC, ADO, ADPF).                  |
| `scripts/stf_normas.py`                 | Extrai de cada acórdão o efeito sobre cada dispositivo para `lean/dados/stf/decisoes.tsv`.     |
| `lean/Direito/Norma.lean`               | Aplica as decisões ao texto e dá a norma em vigor; os teoremas estão em `Teoremas`.            |
| `resultados/norma.tsv`                  | `lake exe todas norma`: onde o texto publicado e a norma em vigor diferem.                     |
| `resultados/stf-estados-municipios.tsv` | Decisões do STF sobre leis estaduais, distritais e municipais (texto fora do corpus).          |
| `scripts/quebras.py`                    | Data cada remissão quebrada pela ficha do Senado; gera `quebras`, `quebradores`, `correcoes`.  |
| `scripts/correlacoes.py`                | Cruza falhas, projetos, votações e decisões; 37 testes em `resultados/correlacoes/`.           |
| `scripts/tj.py`                         | Conta ADIs e desfechos nos Tribunais de Justiça pelo DataJud (CNJ) em `resultados/tj-adi.tsv`. |
| `scripts/sentido.py`                    | Votações nominais do Plenário da Câmara, 2019 em diante, para `lean/dados/sentido/`.           |
| `lean/Direito/Sentido.lean`             | O sentido das regras de aprovação: cada lacuna do texto vira uma escolha nomeada.              |
| `resultados/sentido/votacoes.tsv`       | `lake exe sentido`: o resultado de cada votação na leitura do Vigia e o que o mudaria.         |

## Como rodar

Precisa de Python 3, `pdftotext` (poppler) e do Lean pelo [elan](https://github.com/leanprover/elan) (versão fixada em `lean/lean-toolchain`).

```sh
python3 -I direito/scripts/baixar.py        # textos oficiais
python3 -I direito/scripts/estruturar.py    # dados do corpus
python3 -I direito/scripts/gerar_lean.py nucleo  # os mesmos dados em números, para o kernel
python3 -I direito/scripts/projetos.py      # projetos do site (lê static/dados.json)
cd direito/lean
lake build                                  # verifica e prova tudo
lake exe conferir                           # confere os dados gerados para o kernel contra os TSV
lake env lean CheckAxioms.lean              # axiomas de cada teorema
lake exe relatorio > ../resultados/corpus.tsv
lake exe lint projetos/*.tsv > ../resultados/projetos.tsv
```

Todas as leis federais (cerca de 2 GB de texto e 20 minutos de download):

```sh
python3 -I direito/scripts/inventario.py
python3 -I direito/scripts/baixar_todas.py
python3 -I direito/scripts/estruturar_todas.py
cd direito/lean && lake build todas && ./.lake/build/bin/todas > ../resultados/todas.tsv 2> ../resultados/todas-resumo.txt
python3 -I ../scripts/gerar_lean.py todas            # lotes para o kernel em lean/dados/kernel/ (fora do Git)
lake build KTodas                                    # 146 teoremas por decide (5 a 7 min de relógio, 21 min de CPU)
python3 -I ../scripts/gerar_lean.py todas --conferir # os teoremas dão as falhas de remissão de todas.tsv
```

Texto e norma (precisa das leis acima):

```sh
python3 -I direito/scripts/stf.py          # acórdãos do STF (1 minuto)
python3 -I direito/scripts/stf_normas.py
cd direito/lean && ./.lake/build/bin/todas norma > ../resultados/norma.tsv
```

Quebras, correlações e Tribunais de Justiça (os dois primeiros levam segundos; o DataJud costuma responder 429 e 504, e `tj.py` retoma de uma pasta de cache):

```sh
python3 -I direito/scripts/quebras.py      # --amostra mostra uma amostra com o texto
python3 -I direito/scripts/correlacoes.py
python3 -I direito/scripts/tj.py /tmp/tj-cache
python3 -I direito/scripts/site.py         # resumo para a página /leis/
```

O sentido das regras de votação (cerca de 900 MB de dados da Câmara, alguns minutos de download):

```sh
python3 -I direito/scripts/sentido.py       # baixa para direito/.fontes/camara/ e gera os dados
cd direito/lean && lake build sentido
./.lake/build/bin/sentido lean > Direito/Sentido/Resultados.lean   # fixa as listas pelo kernel
./.lake/build/bin/sentido > ../resultados/sentido/votacoes.tsv
lake build                                  # o kernel confere as listas (cerca de 20 s)
python3 -I ../scripts/site.py --sentido     # atualiza só a parte da página /leis/
```

Se uma nova versão de uma norma criar ou corrigir uma falha, `lake build` falha no teorema `falhas_do_corpus`. Revise a mudança e gere de novo a lista com `lake exe relatorio lean > Direito/Resultados.lean`.

## Todas as leis federais

`lake exe todas` aplica as funções verificadas acima (`verificarRemissaoEm`, `lacunas`, `foraDeOrdem`) a 29.163 leis, leis complementares e decretos-leis federais: 513.472 dispositivos e 55.591 remissões a normas do conjunto. Dá 4.967 falhas em 1.588 normas vigentes:

| Tipo               | Falhas | O que é                                                                                                 |
| ------------------ | -----: | ------------------------------------------------------------------------------------------------------- |
| `lei-revogada`     |  2.568 | Cita uma lei que foi revogada por inteiro depois.                                                       |
| `revogado`         |  1.352 | Cita um dispositivo revogado (ex.: Lei 14.436/2022 e o art. 107 do ADCT).                               |
| `inexistente`      |    475 | Cita um dispositivo que não existe (ex.: LC 141/2012 e o parágrafo único do art. 160 da CF, hoje § 1º). |
| `lacuna`           |    209 | Numeração que pula (ex.: alíneas a, b, c, e no DL 1.658/1979).                                          |
| `repeticao`        |    146 | O mesmo número, ou dois parágrafos únicos, duas vezes entre irmãos.                                     |
| `unico-com-outros` |     74 | Parágrafo único ao lado de parágrafos numerados.                                                        |
| `vetado`           |     72 | Cita um dispositivo vetado.                                                                             |
| `fora-de-ordem`    |     68 | Numeração fora de ordem.                                                                                |
| `inconstitucional` |      3 | Cita um dispositivo declarado inconstitucional.                                                         |

Diferenças em relação ao núcleo: o programa roda as funções provadas em tempo de execução, e as falhas de remissão são fixadas pelo kernel em lotes, com ponte provada até `verificarRemissaoTodas`, a função que o programa usa (ver "O que é provado"); as de numeração, não. A numeração só é verificada nas normas com compilação atualizada; as que só têm o texto original ficam de fora, assim como as 213 sem texto no Senado e as remissões a normas fora do conjunto (decretos, resoluções), contadas como não verificáveis (20.031). Remissões em dispositivos que revogam ou alteram outros não são verificadas: já cumpriram seu papel. "Vigente" é a situação no Senado, que para leis antigas muitas vezes quer dizer só "não revogada expressamente". As falhas foram conferidas por amostra no texto oficial, não uma a uma.

## Texto e norma

O texto publicado não é a norma em vigor. O STF declara dispositivos inconstitucionais, suspende por cautelar, diz que leis anteriores a 1988 não foram recepcionadas, ou mantém o texto com uma só leitura (interpretação conforme). `lake exe todas norma` aplica as decisões dos 7.806 acórdãos de controle concentrado ao corpus (189 decisões sobre 104 normas federais e a Constituição de SP) e compara:

| Tipo (dispositivos distintos)                                 |    Quantos | O que é                                                                                                                                                                                                                                                                   |
| ------------------------------------------------------------- | ---------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `vigente-sem-nota`                                            |     22 + 9 | O texto mostra o dispositivo em vigor, sem nota, mas o STF o declarou inconstitucional ou suspendeu (ex.: Lei 9.649/1998, art. 58, ADI 1717; CF, art. 100, § 9º, ADIs 7047 e 7064; LC 116/2003, art. 3º, §§ 5º a 12, ADI 5835). Os 9 estão em leis só com texto original. |
| `vigente-so-com-nota`                                         |         57 | O texto continua lá; só uma nota avisa da decisão.                                                                                                                                                                                                                        |
| `texto-ja-marca`                                              |          5 | O texto já dá o dispositivo por inconstitucional.                                                                                                                                                                                                                         |
| `leitura-sem-nota` / `leitura-com-nota`                       |    40 / 59 | Vale só com a leitura que o STF fixou, ou sem uma hipótese de aplicação (ex.: CC, art. 1.723, ADI 4277); em 40, o texto não avisa.                                                                                                                                        |
| `parcial-*`                                                   |         70 | Caiu uma expressão ou parte do dispositivo.                                                                                                                                                                                                                               |
| `nao-recepcionada-*`, `lei-inteira-*`                         |      4 + 4 | Revogado pela CF de 1988 (ex.: Lei 5.250/1967 inteira, ADPF 130), ou lei inteira só com texto original.                                                                                                                                                                   |
| `inconstitucional-em-vigor`                                   |          1 | Inconstitucional sem pronúncia de nulidade, com prazo: Lei 8.742/1993, art. 19, parágrafo único (incluído pela Lei 13.714/2018), até ~02/2027 (ADI 6085).                                                                                                                 |
| `texto-revogado`, `endereco-inexistente`, `redacao-posterior` | 19 + 5 + 8 | Revogado depois da decisão, endereço que não existe mais, ou redação dada depois da decisão (não aplicada).                                                                                                                                                               |
| `remissao-a-anulado`                                          |         27 | Remissão que passa no texto e falha na norma (ex.: Lei 9.055/1995 e o art. 2º, do amianto, ADI 3937; leis que citam a Lei de Imprensa).                                                                                                                                   |

Provado pelo kernel (`Norma.lean`, `Teoremas.lean`): aplicar decisões não cria nem apaga dispositivos (`aplicar_enderecos`), uma decisão que anula torna inconstitucional, ou revogado na não recepção, o dispositivo vigente que alcança (`marcar_anula`, `aplicar_anula`), e toda remissão que passa na norma passa no texto (`passa_na_norma_passa_no_texto`): no modelo atual, que não aplica a repristinação, a norma só acrescenta falhas.

As 1.884 decisões sobre normas estaduais (1.739), distritais (99) e municipais (46) ficam em `resultados/stf-estados-municipios.tsv`, porque o texto dessas leis não está no corpus. A exceção é a Constituição de SP, que está: das 13 decisões, 4 já estão marcadas no texto; as outras derrubaram só uma expressão ou um item, e em 7 delas o texto não avisa. Limites: só acórdãos de controle concentrado do STF (leis municipais chegam a ele só por ADPF; a maioria é julgada nos Tribunais de Justiça, contados à parte abaixo); cautelares sem mérito na base contam como em vigor (ADI 504 e ADI 771, de 1991 e 1992, talvez já extintas); a extração lê a ata da decisão e foi conferida por amostra, e quando não localiza a parte exata do dispositivo marca `parcial` em vez de anular.

## Quando as remissões quebraram

`quebras.py` data 4.470 falhas de remissão pela ficha de cada lei na API do Senado (`vides`), contando revogações com efeito adiado: 2.844 (64%) estavam certas quando escritas e quebraram depois; 962 quebraram no mesmo ano (624 são cláusulas de revogação que citam o que revogam); 404 nasceram quebradas (a maioria é referência histórica deliberada); 260 não têm data, quase todas na CF e no ADCT. As quebras vêm de códigos e regimes novos, não de leis que alteram outras: Lei 14.133/2021 (325 remissões em 81 leis), Lei 8.112/1990 (210 em 91), CPC de 2015 (136 em 69). `correcoes.tsv` propõe 43 correções; as 23 de confiança alta foram conferidas na nota e no texto (ex.: Lei 9.602/1998, art. 4º, deve citar o § 1º do art. 320 do CTB).

## Correlações

`correlacoes.py` roda 37 testes com p corrigido por Holm e Benjamini-Hochberg (`resultados/correlacoes/resumo.md`). Os que ficam: projetos que alteram outra lei têm achado em 50 de 105, contra 4 de 70; projetos penais têm mais achados (16 de 27); decretos-leis têm 12,2 falhas por 100 remissões, leis 8,1, leis complementares 3,6; leis pequenas e sem compilação erram mais por remissão; o STF atinge 5,98 dispositivos por 10 mil nas leis pós-1988, contra 1,93 nas anteriores. O partido do autor não fez diferença. Nada disso é causal. Ao conferir os projetos que mexem em lei quebrada, três achados eram falsos positivos do extrator (ementa dentro de cláusula de revogação; cláusula de revogação lida como remissão) e `projetos.py` foi corrigido.

## Tribunais de Justiça

`tj.py` conta as ações de classe 95 (ADI) no DataJud e o desfecho pelos códigos de movimento (219, 221, 12329 procedente; 220 improcedente). Até agora responderam 7 dos 27 tribunais: 1.059 ações, 337 procedentes, 60 em parte, 90 improcedentes. O TJSP (cerca de 5.500) não está: o DataJud não respondeu e a consulta de acórdãos do e-SAJ exige reCAPTCHA. O DataJud não diz qual lei foi impugnada.

## Da Constituição às cidades

- `lean/Direito/Hierarquia.lean`: espécies normativas, parâmetros de validade e vias de controle (CF art. 102, I, a; art. 125, § 2º; Lei 9.882/1999; Súmula 642; ADI 815; RE 377.457). Prova que a relação "deriva validade de" é bem fundada, que só o texto originário da CF e do ADCT não tem parâmetro (`sem_parametro_iff`), que `vias` segue as regras de competência escritas à parte (`vias_iff`) e que lei municipal só chega ao STF por ADPF. `lake exe todas competencia` aplica o filtro às decisões; nenhuma é incompetente.
- `lean/Direito/Alcance.lean` e `lake exe todas cadeias`: cadeias de remissões quebradas indiretamente (A cita B, que cita C revogado), com prova de correção e completude. `resultados/cadeias.tsv`: 538 dispositivos, até 6 passos.
- `scripts/grafo.py` → `resultados/grafo/`: grafo CF, leis federais, normas estaduais e municipais e decisões (37.835 nós, 61.187 arestas, cada uma com a fonte; `nodes.tsv` e `edges.tsv`, 13 MB, ficam fora do Git e saem de `python3 -I direito/scripts/grafo.py` em pouco mais de um minuto). O artigo da CF de cada decisão vem do índice de legislação do acórdão, que inclui o citado nos votos (precisão de cerca de 70% como fundamento).
- `scripts/controversias.py` → `resultados/controversias/`: leis copiadas entre estados depois de derrubadas, respostas do Congresso ao STF (casos escolhidos e conferidos) e projetos que repropõem o que o STF derrubou.
- `resultados/repristinacao.tsv`: decisões que podem ter feito voltar lei revogada; o modelo da norma ainda não aplica a repristinação.

A extração do STF lê também a ementa quando a ata só diz "julgou procedente", leva a decisão sobre cláusula de alteração à lei alterada, descarta pedidos julgados improcedentes e votos antes de pedido de vista, e soma as suspensões por resolução do Senado (CF, art. 52, X). Não recepção vira `revogado`, não `inconstitucional` (ADI 2).

## O sentido das regras de votação

Tudo acima verifica a estrutura: que uma remissão aponta para algo que existe, que a numeração anda de um em um. Isso não diz o que uma regra quer dizer. `Direito/Sentido.lean` dá esse passo num domínio pequeno, em que a resposta pode ser conferida: quando uma votação nominal do Plenário da Câmara aprova o que foi posto a voto.

O texto fixa a forma: maioria dos votos, presente a maioria absoluta (CF, art. 47; RICD, art. 183); maioria absoluta para lei complementar, urgência do art. 155, sustação de ação penal, perda de mandato e medida cautelar contra deputado; três quintos para emenda à Constituição (CF, art. 60, § 2º); a parte destacada só fica se for aprovada (RICD, art. 162, VI). Para decidir uma votação, falta o resto. Cada lacuna virou um campo de `Leitura`, com as opções razoáveis, e `vigia` é a nossa escolha:

| Lacuna                         | Opções                                             | Escolha                         | Quem decide                                                                      | Votações que a escolha decide |
| ------------------------------ | -------------------------------------------------- | ------------------------------- | -------------------------------------------------------------------------------- | ----------------------------: |
| "membros"                      | composição (513) ou deputados em exercício         | 513, logo 257 e 308             | CF, art. 45, § 1º; LC 78/1993                                                    |                             – |
| que contagem vale              | a proclamada ou a do painel                        | proclamada                      | RICD, art. 182: o Presidente proclama                                            |                             3 |
| quem conta como presente       | votantes; mais o Presidente; mais a obstrução      | votantes e Presidente           | RICD, art. 82, § 6º (obstrução é ausência); a prática da Câmara (abaixo)         |                             4 |
| "maioria dos votos"            | Sim contra Não, ou Sim contra Não e abstenções     | Sim contra Não                  | RICD, art. 183, § 2º                                                             |                             2 |
| qual regra vale para a votação | por tipo da proposição e pelo que foi posto a voto | regras nomeadas em `sentido.py` | CF e RICD; procedimentos dentro de PEC e PLP por maioria simples (decisão nossa) |                             – |
| o que "Sim" quis dizer         | pelo verbo da descrição e pelo tipo de destaque    | regras nomeadas em `sentido.py` | RICD, art. 162, VI; leitura nossa de cada fórmula ("Mantido o texto")            |                             – |

As duas últimas dependem do texto de cada votação e ficam no script, fora do kernel; cada linha de `lean/dados/sentido/votacoes.tsv` diz qual regra decidiu (`regra_materia`, `regra_declarado`). As quatro primeiras dependem só dos números e o kernel as aplica.

**O que os dados mostram** (3.118 votações nominais do Plenário, 2019 a dezembro de 2026; 3 eleições de pessoas ficam de fora):

- Na leitura do Vigia, o resultado da regra bate com o declarado em 3.116. As 2 que não batem (`divergencias_vigia`) são problemas do registro, não da regra: a votação 2613731-65 (20/5/2026, destaque de emenda a PL) deu 182 a 182 e consta como aprovada, sem voto de desempate do Presidente no painel (RICD, art. 180, § 3º); na 2236326-19 (5/2/2020, Medida Cautelar nº 1/2020), o parecer foi aprovado por 233, abaixo de 257, 40 minutos depois de a Câmara votar, por 407 a 5, que a manutenção da medida exigia maioria absoluta (2236326-12). O quórum qualificado pesava sobre quem queria manter a medida, e o registro não diz para que lado ia o parecer. É uma lacuna que a própria Câmara fechou por votação, e que o modelo ainda não representa.
- 9 votações mudam de resultado em alguma das 12 leituras (`muda_com_qualquer_leitura`). Em 4 havia 256 votantes e o Presidente: se o Presidente não contasse, faltaria quórum, e a Câmara declarou resultado nas quatro (2190237-111, 2204056-138, 2207613-195, 2260433-167). A prática fecha essa lacuna a favor de contar o Presidente, embora o "total" que a Câmara proclama não o inclua. Em 2 o Sim venceu o Não mas não o Não somado às abstenções (211 × 209 × 3, 195 × 190 × 5), e a Câmara aprovou: a prática segue o art. 183, § 2º. Em 3 o painel e a descrição discordam por completo (2165194-100: 343 Sim no painel, 71 proclamados), e só a contagem proclamada dá o resultado declarado.
- 31 votações tiveram mais Sim do que Não, com quórum, e caíram por exigir maioria qualificada (`vencidas_pelo_quorum`): 13 urgências do art. 155 (ex.: 254 × 156, 2357898-11), 10 votações em PEC (ex.: o destaque da PEC 3/2021 em 17/9/2025, 296 × 174, 2270800-165), 6 em PLP, a perda de mandato da Representação nº 2/2025 (227 × 170) e a medida cautelar de 2020.

**Provado pelo kernel, para qualquer contagem e qualquer das 12 leituras** (`Sentido.lean`, só axiomas padrão): 257 e 308 são o menor número acima da metade e o menor que alcança três quintos de 513 (`maioriaAbsoluta_minima`, `tresQuintos_minimo`); quem aprova por três quintos aprova por maioria absoluta, e quem aprova por maioria absoluta aprova por maioria simples (`constitucional_aprova_absoluta`, `absoluta_aprova_comum`); passar um voto de Não para Sim nunca tira uma aprovação (`monotona`); na maioria qualificada, obstruir é o mesmo que votar Não (`qualificada_obstrucao_igual_nao`), e na maioria simples a obstrução pode derrubar o quórum que o Não manteria (`obstrucao_derruba_quorum`); na leitura do Regimento, abster-se em vez de faltar nunca prejudica a aprovação (`abstencao_nao_prejudica`), e na leitura "maioria dos votantes" pode prejudicar (`abstencao_prejudica_sobre_votantes`). Na maioria absoluta e nos três quintos, em qualquer leitura, a aprovação depende só do número de Sim (`absoluta_aprova_iff`, `constitucional_aprova_iff`); a implicação de maioria absoluta para simples precisa do teto de 513 votantes, e sem ele é falsa (`absoluta_aprova_comum_precisa_do_teto`). `leituras` tem cada uma das 12 respostas às lacunas uma vez (`mem_leituras`, `leituras_nodup`), e `outraFonte`, `outraPresenca` e `outraMaioria` são exatamente as que mudam uma só lacuna (`mem_outraFonte` etc.).

**O que `Sentido/Resultados.lean` prova e o que não prova:** `lake exe sentido lean` calcula cada lista (as 2 divergências, as 9 votações que dependem da leitura e as de cada lacuna, as 31 vencidas pelo quórum) e escreve um teorema que o kernel confere por `decide +kernel`, sem `native_decide`. Isso fixa a saída: se os dados ou as regras mudarem, o build quebra. Com `mem_posicoes_zero`, cada `_iff` diz o que a lista significa: a votação `j` está na lista se e só se satisfaz o critério (`diverge vigia`, `muda leituras`, `vencida`). Não é uma validação independente: a lista e o teorema saem das mesmas funções, e o critério compara com `materia` e `declarado`, que vêm do script.

**Em que isso confia e o que fica de fora:** na leitura do texto de cada votação por `sentido.py` (qual regra vale e para que lado foi o Sim), conferida nos casos que divergiam, não uma a uma; nos arquivos da Câmara, que às vezes discordam de si mesmos (painel e descrição; `aprovacao` e verbo). As 3.116 que batem não são uma confirmação independente. Parte das regras de `declarado` foi ajustada depois de olhar as divergências, e sem elas os casos que cobrem divergiriam: `mantido-destaque-de-mudanca` (2 votações; sem a regra, as 2 divergem) e `mantido-texto-da-camara` (7; sem ela, as 7 divergem). `campo-aprovacao` (2) usa o próprio campo `aprovacao` da Câmara como verdade, e é a regra de uma das duas divergências (2613731-65). Nas outras 3.114, o lado do Sim vem do verbo da descrição (`verbo-aprovado` 1.160, `verbo-rejeitado` 1.375, `mantido-destaque-de-texto` 572), e onde há `aprovacao` (2.461) ele concorda com o verbo em todas. Em `materia`, três ajustes também pesam: ignorar "relevância e urgência" (51 votações; sem isso, 3 divergiriam), não tratar como urgência do art. 155 o texto que cita o art. 154 (8; 1 divergiria) e ler a ementa do requerimento (18 mudam; 3 divergiriam). Procedimentos dentro de PEC e PLP por maioria simples são 189 votações, e 13 divergiriam com a regra da matéria. Fora do modelo: votações simbólicas, sem registro nominal; os dois turnos e o interstício de PEC; votações secretas e eleições; e o caso de 2020, em que a maioria qualificada pesa sobre o Não. A escolha das leituras é nossa e vai declarada; quem discordar troca `vigia` e o kernel diz o que muda.

## O que é provado e o que não é

- **Provado pelo kernel, para qualquer norma:** uma remissão sem falha cita dispositivo que existe e está vigente (`verificarRemissao_eq_none`); uma sequência sem falha está em ordem e anda de um em um (`lacunas_nil`, `foraDeOrdem_nil`, `segue_irrefl`). Só usam os axiomas padrão do Lean.
- **Completude e atribuição:** uma numeração passa se e só se é 1, 2, …, n (alíneas pulando k, w, y) (`falhasIrmaos_simples`, `falhasIrmaos_alineas`, `segue_iff`, `falhasIrmaos_eq_nil`); quando o alvo foi revogado, vetado ou declarado inconstitucional, a causa de cada falha é a norma que lhe deu essa situação; quando o alvo não existe, a causa é só uma pista (o § 1º que substituiu o parágrafo único, ou o ancestral mais próximo) (`causa_da_falha`); aplicar decisões é idempotente (`aplicar_aplicar`), independe da ordem na situação (`aplicar_situacao_congr`) e, a cada remissão, decisões a mais só acrescentam falhas (`passa_com_mais_passa_com_menos`); o tipo da falha depende só do conjunto de decisões (`tipo_congr`); o lint dos projetos acusa exatamente o que diz (`acrescimoExistente_iff`, `revogaInexistente_iff`, `revogaRevogado_iff`). Não há exceção: dois parágrafos únicos no mesmo grupo são `repeticao`, e um grupo que começa em `1-A` sem o `1` é `lacuna` (LC 95/1998, art. 12, III, b).
- **As 82 falhas do núcleo, pelo kernel (`decide`, sem `native_decide`):** o kernel não reduz `String.splitOn`, `String.toNat?` nem `List.mergeSort`, e compara textos devagar. Por isso `scripts/gerar_lean.py nucleo` transcreve os TSV para `lean/Direito/Kernel/Nucleo/`. Cada endereço vira um número (por norma, em ordem de texto), cada rótulo vira números, cada grupo de irmãos vira um número, e os dispositivos de cada norma viram cinco máscaras de bits. Em cada norma, `rem_<ID>` e `num_<ID>` fixam as falhas de remissão e de numeração, com um comentário por falha, e `mascara_<ID>` prova que a máscara é a dos dispositivos. A ponte (`Kernel/Ponte.lean`) prova que, sobre a norma que esses dados representam, as funções em números dão o mesmo que `verificarRemissao` e `falhasNumeracao`: o bit é `List.find?` (`sit_eq`), o merge sort com combustível é `List.mergeSort` (`msort_eq`), e as falhas coincidem em tipo, norma, dispositivo, norma citada e endereço citado (`remissoes_ponte`, `numeracao_ponte`, `falhas_ponte`). Daí `falhas_do_corpus_kernel`: as 82 falhas de `Resultados.lean` (67 de remissão e 15 de numeração), em tipo, norma e dispositivo.
- **Em que esse teorema confia:** na transcrição de TSV para Lean. Ela entra como duas hipóteses que o kernel não consegue calcular. A primeira, `transcrito C T`, diz que os rótulos foram lidos por `Rotulo.ler`, que as chaves dos grupos estão certas e que os endereços estão em ordem estrita: o kernel não reduz `String.splitOn`, e conferir a ordem dos 23.896 endereços passa de 5 GB de memória. Os limites dos índices e a unicidade dos identificadores, que o kernel calcula, saíram dessa hipótese e são provados (`indices_CT`). A segunda, `corpusDe C T = corpus`, diz que os números e textos dão as mesmas normas que `Norma.ler` lê dos TSV. `lake exe conferir` confere as duas em tempo de execução, em código compilado, não no kernel.
- **Nada usa `native_decide`.** As falhas inteiras do núcleo, com `detalhe`, `redacao` e `causa` (`falhas_do_corpus`), o tamanho do corpus (`dados_lidos`, `rotulos_lidos`, `tamanho`) e os exemplos (`cf_art29_XIV`, `eca_art190A`, `cesp_art69`) são provados pelo kernel sobre `corpusDe C T` e levados a `corpus` pelas duas hipóteses acima. `CheckAxioms.lean` mostra que todos os teoremas usam só os axiomas padrão.
- **Todas as leis federais, pelo kernel:** `gerar_lean.py todas` gera, fora do Git, 146 lotes de 200 leis com as regras de remissão de `lake exe todas`. `lake build KTodas` prova por `decide` a lista exata de falhas de cada lote. Depois, `gerar_lean.py todas --conferir` confere que a união dos lotes é igual às 4.470 falhas de remissão de `resultados/todas.tsv` (`lei-revogada`, `revogado`, `inexistente`, `vetado`, `inconstitucional`). A ponte é provada: `lake exe todas` chama `verificarRemissaoTodas` (`Direito/Todas.lean`, a verificação do núcleo, `verificarRemissaoEm`, com as regras de lei revogada por inteiro, lei inteira e lei sem compilação), e `lote_ponte` (`Kernel/Todas.lean`) prova que as falhas que essa função dá nas leis do lote são as que o kernel calcula em números. Cada lote dá `todas_<lote>`, condicionado a `conferirLote`, que `lake exe conferir-todas` confere em tempo de execução para os 146 lotes, junto com a cobertura de cada lei vigente uma vez. Em `todas norma`, as mesmas regras valem no texto e na norma em vigor, e uma remissão que passa na norma passa no texto (`passa_na_norma_passa_no_texto_todas`). A numeração das leis fora do núcleo não está nos lotes.
- **Não provado:** a extração. O Lean verifica os fatos que os scripts tiram do texto oficial; um erro de leitura produz um fato errado. Cada falha do corpus foi conferida no texto. Nos projetos, a extração parte de PDFs e é menos confiável: os achados apontam onde olhar, não substituem a leitura.
- **Fora do alcance:** o conteúdo das leis. Contradições de sentido, valores que não batem e definições circulares exigem leitura humana e não são verificadas aqui. A exceção é o domínio pequeno de "O sentido das regras de votação", acima, em que cada decisão de sentido vai nomeada.

## Regras usadas

- Remissões: todo dispositivo vigente que cita outro deve citar um que existe e está vigente; a falha diz se o alvo não existe, ou se foi revogado, vetado ou declarado inconstitucional, e qual norma o mudou quando o texto oficial anota.
- Numeração (LC 95/1998, art. 10): irmãos começam em 1, andam de um em um, acréscimos levam letra (`54-A`), parágrafo único não convive com parágrafos numerados. Alíneas podem pular k, w e y (alfabeto anterior a 2009).
- Projetos (LC 95/1998, arts. 8º a 12): ordinal até o nono artigo e cardinal a partir do décimo; cláusula de vigência; revogação expressa; não acrescentar dispositivo que já existe; "(NR)" no artigo alterado e só em artigo que existe; acréscimo só sob dispositivo que existe; a lei alterada não pode ganhar lacunas ou repetições na numeração; remissões verificadas contra a lei como o projeto a deixaria.
