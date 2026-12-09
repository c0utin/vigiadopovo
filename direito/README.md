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

Se uma nova versão de uma norma criar ou corrigir uma falha, `lake build` falha no teorema `falhas_do_corpus`. Revise a mudança e gere de novo a lista com `lake exe relatorio lean > Direito/Resultados.lean`.

## Todas as leis federais

`lake exe todas` aplica as funções verificadas acima (`verificarRemissaoEm`, `lacunas`, `foraDeOrdem`) a 29.161 leis, leis complementares e decretos-leis federais: 513.530 dispositivos e 55.585 remissões a normas do conjunto. Dá 4.966 falhas em 1.588 normas vigentes:

| Tipo               | Falhas | O que é                                                                                                 |
| ------------------ | -----: | ------------------------------------------------------------------------------------------------------- |
| `lei-revogada`     |  2.571 | Cita uma lei que foi revogada por inteiro depois.                                                       |
| `revogado`         |  1.352 | Cita um dispositivo revogado (ex.: Lei 14.436/2022 e o art. 107 do ADCT).                               |
| `inexistente`      |    475 | Cita um dispositivo que não existe (ex.: LC 141/2012 e o parágrafo único do art. 160 da CF, hoje § 1º). |
| `lacuna`           |    209 | Numeração que pula (ex.: alíneas a, b, c, e no DL 1.658/1979).                                          |
| `repeticao`        |    142 | O mesmo número duas vezes entre irmãos.                                                                 |
| `unico-com-outros` |     74 | Parágrafo único ao lado de parágrafos numerados.                                                        |
| `vetado`           |     72 | Cita um dispositivo vetado.                                                                             |
| `fora-de-ordem`    |     68 | Numeração fora de ordem.                                                                                |
| `inconstitucional` |      3 | Cita um dispositivo declarado inconstitucional.                                                         |

Diferenças em relação ao núcleo: o programa roda as funções provadas em tempo de execução, e as falhas de remissão são fixadas pelo kernel em lotes sem ponte provada (ver "Texto e norma"); as de numeração, não. A numeração só é verificada nas normas com compilação atualizada; as que só têm o texto original ficam de fora, assim como as 214 sem texto no Senado e as remissões a normas fora do conjunto (decretos, resoluções), contadas como não verificáveis (20.021). Remissões em dispositivos que revogam ou alteram outros não são verificadas: já cumpriram seu papel. "Vigente" é a situação no Senado, que para leis antigas muitas vezes quer dizer só "não revogada expressamente". As falhas foram conferidas por amostra no texto oficial, não uma a uma.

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

Provado pelo kernel (`Norma.lean`, `Teoremas.lean`): aplicar decisões não cria nem apaga dispositivos (`aplicar_enderecos`), uma decisão que anula torna inconstitucional o dispositivo vigente que alcança (`marcar_anula`), e toda remissão que passa na norma passa no texto (`passa_na_norma_passa_no_texto`): no modelo atual, que não aplica a repristinação, a norma só acrescenta falhas.

As 1.884 decisões sobre normas estaduais (1.739), distritais (99) e municipais (46) ficam em `resultados/stf-estados-municipios.tsv`, porque o texto dessas leis não está no corpus. A exceção é a Constituição de SP, que está: das 13 decisões, 4 já estão marcadas no texto; as outras derrubaram só uma expressão ou um item, e em 7 delas o texto não avisa. Limites: só acórdãos de controle concentrado do STF (leis municipais chegam a ele só por ADPF; a maioria é julgada nos Tribunais de Justiça, contados à parte abaixo); cautelares sem mérito na base contam como em vigor (ADI 504 e ADI 771, de 1991 e 1992, talvez já extintas); a extração lê a ata da decisão e foi conferida por amostra, e quando não localiza a parte exata do dispositivo marca `parcial` em vez de anular.

## Quando as remissões quebraram

`quebras.py` data 4.473 falhas de remissão pela ficha de cada lei na API do Senado (`vides`), contando revogações com efeito adiado: 2.844 (64%) estavam certas quando escritas e quebraram depois; 966 quebraram no mesmo ano (628 são cláusulas de revogação que citam o que revogam); 404 nasceram quebradas (a maioria é referência histórica deliberada); 259 não têm data, quase todas na CF e no ADCT. As quebras vêm de códigos e regimes novos, não de leis que alteram outras: Lei 14.133/2021 (325 remissões em 81 leis), Lei 8.112/1990 (210 em 91), CPC de 2015 (136 em 69). `correcoes.tsv` propõe 43 correções; as 23 de confiança alta foram conferidas na nota e no texto (ex.: Lei 9.602/1998, art. 4º, deve citar o § 1º do art. 320 do CTB).

## Correlações

`correlacoes.py` roda 37 testes com p corrigido por Holm e Benjamini-Hochberg (`resultados/correlacoes/resumo.md`). Os que ficam: projetos que alteram outra lei têm achado em 50 de 105, contra 4 de 70; projetos penais têm mais achados (16 de 27); decretos-leis têm 12,2 falhas por 100 remissões, leis 8,1, leis complementares 3,6; leis pequenas e sem compilação erram mais por remissão; o STF atinge 5,98 dispositivos por 10 mil nas leis pós-1988, contra 1,93 nas anteriores. O partido do autor não fez diferença. Nada disso é causal. Ao conferir os projetos que mexem em lei quebrada, três achados eram falsos positivos do extrator (ementa dentro de cláusula de revogação; cláusula de revogação lida como remissão) e `projetos.py` foi corrigido.

## Tribunais de Justiça

`tj.py` conta as ações de classe 95 (ADI) no DataJud e o desfecho pelos códigos de movimento (219, 221, 12329 procedente; 220 improcedente). Até agora responderam 7 dos 27 tribunais: 1.059 ações, 337 procedentes, 60 em parte, 90 improcedentes. O TJSP (cerca de 5.500) não está: o DataJud não respondeu e a consulta de acórdãos do e-SAJ exige reCAPTCHA. O DataJud não diz qual lei foi impugnada.

## Da Constituição às cidades

- `lean/Direito/Hierarquia.lean`: espécies normativas, parâmetros de validade e vias de controle (CF art. 102, I, a; art. 125, § 2º; Lei 9.882/1999; Súmula 642; ADI 815; RE 377.457). Prova que a relação "deriva validade de" é bem fundada, que só o texto originário da CF não tem parâmetro e que lei municipal só chega ao STF por ADPF. `lake exe todas competencia` aplica o filtro às decisões; nenhuma é incompetente.
- `lean/Direito/Alcance.lean` e `lake exe todas cadeias`: cadeias de remissões quebradas indiretamente (A cita B, que cita C revogado), com prova de correção e completude. `resultados/cadeias.tsv`: 538 dispositivos, até 6 passos.
- `lean/Direito/Brechas.lean` e `lake exe todas brechas`: os dois casos que a verificação de numeração deixa passar (dois parágrafos únicos; grupo que começa em 1-A). 3 e 0 ocorrências.
- `scripts/grafo.py` → `resultados/grafo/`: grafo CF, leis federais, normas estaduais e municipais e decisões (37.835 nós, 61.187 arestas, cada uma com a fonte; `nodes.tsv` e `edges.tsv`, 13 MB, ficam fora do Git e saem de `python3 -I direito/scripts/grafo.py` em pouco mais de um minuto). O artigo da CF de cada decisão vem do índice de legislação do acórdão, que inclui o citado nos votos (precisão de cerca de 70% como fundamento).
- `scripts/controversias.py` → `resultados/controversias/`: leis copiadas entre estados depois de derrubadas, respostas do Congresso ao STF (casos escolhidos e conferidos) e projetos que repropõem o que o STF derrubou.
- `resultados/repristinacao.tsv`: decisões que podem ter feito voltar lei revogada; o modelo da norma ainda não aplica a repristinação.

A extração do STF lê também a ementa quando a ata só diz "julgou procedente", leva a decisão sobre cláusula de alteração à lei alterada, descarta pedidos julgados improcedentes e votos antes de pedido de vista, e soma as suspensões por resolução do Senado (CF, art. 52, X). Não recepção vira `revogado`, não `inconstitucional` (ADI 2).

## O que é provado e o que não é

- **Provado pelo kernel, para qualquer norma:** uma remissão sem falha cita dispositivo que existe e está vigente (`verificarRemissao_eq_none`); uma sequência sem falha está em ordem e anda de um em um (`lacunas_nil`, `foraDeOrdem_nil`, `segue_irrefl`). Só usam os axiomas padrão do Lean.
- **Completude e atribuição:** uma numeração passa se e só se é 1, 2, …, n (alíneas pulando k, w, y) (`falhasIrmaos_simples`, `falhasIrmaos_alineas`, `segue_iff`, `falhasIrmaos_eq_nil`); a causa de cada falha é a norma que deu ao alvo a situação atual (`causa_da_falha`); aplicar decisões é idempotente (`aplicar_aplicar`), independe da ordem na situação (`aplicar_situacao_congr`) e decisões a mais só acrescentam falhas (`passa_com_mais_passa_com_menos`); o lint dos projetos acusa exatamente o que diz (`acrescimoExistente_iff`, `revogaInexistente_iff`, `revogaRevogado_iff`). As provas mostraram que dois parágrafos únicos no mesmo grupo e um grupo que começa em `1-A` passam sem falha.
- **As 82 falhas do núcleo, pelo kernel (`decide`, sem `native_decide`):** o kernel não reduz `String.splitOn`, `String.toNat?` nem `List.mergeSort`, e compara textos devagar. Por isso `scripts/gerar_lean.py nucleo` transcreve os TSV para `lean/Direito/Kernel/Nucleo/`. Cada endereço vira um número (por norma, em ordem de texto), cada rótulo vira números, cada grupo de irmãos vira um número, e os dispositivos de cada norma viram cinco máscaras de bits. Em cada norma, `rem_<ID>` e `num_<ID>` fixam as falhas de remissão e de numeração, com um comentário por falha, e `mascara_<ID>` prova que a máscara é a dos dispositivos. A ponte (`Kernel/Ponte.lean`) prova que, sobre a norma que esses dados representam, as funções em números dão o mesmo que `verificarRemissao` e `falhasNumeracao`: o bit é `List.find?` (`sit_eq`), o merge sort com combustível é `List.mergeSort` (`msort_eq`), e as falhas coincidem em tipo, norma, dispositivo, norma citada e endereço citado (`remissoes_ponte`, `numeracao_ponte`, `falhas_ponte`). Daí `falhas_do_corpus_kernel`: as 82 falhas de `Resultados.lean` (67 de remissão e 15 de numeração), em tipo, norma e dispositivo.
- **Em que esse teorema confia:** na transcrição de TSV para Lean. Ela entra como duas hipóteses que o kernel não consegue calcular. A primeira, `transcrito C T`, diz que os rótulos foram lidos por `Rotulo.ler`, que as chaves dos grupos estão certas e que os endereços estão em ordem estrita. A segunda, `corpusDe C T = corpus`, diz que os números e textos dão as mesmas normas que `Norma.ler` lê dos TSV. `lake exe conferir` confere as duas em tempo de execução, em código compilado, não no kernel.
- **Ainda calculado por `native_decide`** (confia também no compilador do Lean): os textos de `detalhe`, `redacao` e `causa` de cada falha (`falhas_do_corpus`), o tamanho do corpus (`dados_lidos`, `rotulos_lidos`, `tamanho`) e os exemplos. Para `cf_art29_XIV` há também a versão do kernel, `cf_art29_XIV_kernel`.
- **Todas as leis federais, pelo kernel:** `gerar_lean.py todas` gera, fora do Git, 146 lotes de 200 leis com as regras de remissão de `lake exe todas`. `lake build KTodas` prova por `decide` a lista exata de falhas de cada lote. Depois, `gerar_lean.py todas --conferir` confere que a união dos lotes é igual às 4.473 falhas de remissão de `resultados/todas.tsv` (`lei-revogada`, `revogado`, `inexistente`, `vetado`, `inconstitucional`). Aqui não há ponte provada, porque `Todas.lean` aplica as regras dentro do programa, não numa função. A transcrição e a equivalência das regras são conferidas só pelo resultado. A numeração das leis fora do núcleo não está nos lotes.
- **Não provado:** a extração. O Lean verifica os fatos que os scripts tiram do texto oficial; um erro de leitura produz um fato errado. Cada falha do corpus foi conferida no texto. Nos projetos, a extração parte de PDFs e é menos confiável: os achados apontam onde olhar, não substituem a leitura.
- **Fora do alcance:** o conteúdo. Contradições de sentido, valores que não batem e definições circulares exigem leitura humana e não são verificadas aqui.

## Regras usadas

- Remissões: todo dispositivo vigente que cita outro deve citar um que existe e está vigente; a falha diz se o alvo não existe, ou se foi revogado, vetado ou declarado inconstitucional, e qual norma o mudou quando o texto oficial anota.
- Numeração (LC 95/1998, art. 10): irmãos começam em 1, andam de um em um, acréscimos levam letra (`54-A`), parágrafo único não convive com parágrafos numerados. Alíneas podem pular k, w e y (alfabeto anterior a 2009).
- Projetos (LC 95/1998, arts. 8º a 12): ordinal até o nono artigo e cardinal a partir do décimo; cláusula de vigência; revogação expressa; não acrescentar dispositivo que já existe; "(NR)" no artigo alterado e só em artigo que existe; acréscimo só sob dispositivo que existe; a lei alterada não pode ganhar lacunas ou repetições na numeração; remissões verificadas contra a lei como o projeto a deixaria.
