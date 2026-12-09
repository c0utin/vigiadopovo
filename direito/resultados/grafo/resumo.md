# O grafo das normas

Gerado por `scripts/grafo.py` (Python, só biblioteca padrão, determinístico). Liga a Constituição e o ADCT (por artigo), as emendas, as leis federais (LEI, LCP, DEL), as normas estaduais, distritais e municipais que o STF julgou, as decisões do STF e os Tribunais de Justiça (agregados por estado).

**37.835 nós e 61.187 arestas.** Por tipo: altera 9.024, anula 1.856, cita 17.333, conforme 286, impugna 6.670, nao-recepciona 32, parametro 22.489, regulamenta 204, revoga 3.214, suspende 79. Por esfera: agregado 27, constitucional 570, distrital 162, estadual 3.085, federal 29.375, judicial 4.518, municipal 98.

## Fontes de cada aresta

| tipo | de onde vem |
|---|---|
| cita | linhas `R` de `lean/dados/*.tsv`, `dados/nucleo/` e `dados/todas/` (remissões extraídas do texto) |
| altera, revoga | `vides` da ficha do Senado (`.fontes/todas/<ID>.json`; da CF e do ADCT, `.fontes/CF.json` e `ADCT.json`) |
| regulamenta | ementa (`inventario.json`), cláusula de objeto do texto ('Esta Lei regulamenta...') ou ficha da CF |
| impugna | índice de legislação do acórdão (`.fontes/stf/acordaos.jsonl`), só se a norma é nomeada na ementa ou na ata |
| anula, suspende, conforme, nao-recepciona | `lean/dados/stf/decisoes.tsv` e `resultados/stf-estados-municipios.tsv` |
| parametro | artigos da CF/ADCT de 1988 no índice do acórdão |
| impugna, anula (TJ → UF) | `resultados/tj-adi.tsv` (7 de 27 tribunais) |

## (a) Artigos da Constituição

- Mais citados por leis federais (remissões): CF:art.166 (794), CF:art.165 (417), CF:art.169 (345), CF:art.167 (276), CF:art.37 (168), CF:art.195 (139), CF:art.100 (115), ADCT:art.107 (108). São os artigos do orçamento: as leis de diretrizes orçamentárias citam os arts. 165 a 169 centenas de vezes.
- Mais regulamentados (leis distintas): CF:art.165 (30), CF:art.37 (13), CF:art.5 (13), CF:art.225 (6), CF:art.48 (6), CF:art.21 (5), CF:art.226 (5), ADCT:art.60 (4).
- Mais usados como parâmetro em decisões que derrubaram norma estadual, distrital ou municipal: CF:art.22 (553), CF:art.24 (441), CF:art.37 (386), CF:art.61 (309), CF:art.5 (296), CF:art.1 (250), CF:art.25 (241), CF:art.21 (213). Só com o artigo também nomeado na ementa ou na ata: CF:art.22 (411), CF:art.37 (228), CF:art.24 (189), CF:art.61 (184), CF:art.21 (112), CF:art.5 (108), CF:art.2 (78), CF:art.155 (74).
- Por dispositivo: CF:art.22/inc.I (296), CF:art.61/par.1 (296), CF:art.30/inc.I (156), CF:art.37/inc.II (156), CF:art.24/par.3 (146), CF:art.24/par.1 (143), CF:art.24/par.2 (142), CF:art.24/inc.V (117).
- O art. 22 (competência privativa da União) é o parâmetro mais usado para derrubar norma local e quase não é citado por lei federal (4 leis): o artigo vive no controle de constitucionalidade, não na legislação. Os arts. 102 e 103 aparecem no índice por serem do processo (cabimento, legitimidade) e ficam marcados `processual`.
- Detalhe por UF em `cf_parametro_uf.tsv`; por dispositivo de primeiro nível em `cf_parametro_dispositivo.tsv`.

## (b) Federalismo por UF

1.599 decisões do STF derrubaram (anularam, suspenderam ou não recepcionaram) norma estadual, distrital ou municipal. Normalizamos pelo número de processos do STF com norma da UF no índice (`taxa_processos_que_derrubam`), não pela população: não há fonte de população no repositório.

| UF | decisões que derrubam | processos com norma da UF | taxa | parâmetros principais |
|---|--:|--:|--:|---|
| RJ | 138 | 269 | 0.513 | art.22:63 art.24:52 art.5:31 art.1:25 art.21:24 |
| SC | 108 | 205 | 0.527 | art.22:41 art.24:32 art.61:26 art.1:23 art.5:21 |
| DF | 96 | 138 | 0.696 | art.22:49 art.1:23 art.24:23 art.21:22 art.37:22 |
| RO | 92 | 138 | 0.667 | art.61:34 art.22:22 art.37:22 art.24:19 art.25:18 |
| SP | 92 | 223 | 0.413 | art.24:33 art.22:32 art.61:23 art.5:22 art.2:16 |
| RS | 91 | 167 | 0.545 | art.61:34 art.22:26 art.24:20 art.37:20 art.2:17 |
| ES | 83 | 154 | 0.539 | art.61:28 art.37:23 art.22:21 art.25:18 art.5:14 |
| MG | 73 | 129 | 0.566 | art.22:25 art.24:21 art.37:20 art.21:12 art.30:12 |
| PR | 72 | 168 | 0.429 | art.22:24 art.24:21 art.37:21 art.1:13 art.25:12 |
| MT | 67 | 143 | 0.469 | art.22:26 art.24:19 art.5:13 art.37:11 art.2:10 |
| PB | 58 | 98 | 0.592 | art.22:21 art.24:20 art.37:14 art.5:14 art.1:13 |
| BA | 52 | 81 | 0.642 | art.22:15 art.37:13 art.1:10 art.24:10 art.5:10 |
| AL | 49 | 89 | 0.551 | art.22:17 art.37:16 art.24:12 art.5:11 art.61:11 |
| CE | 48 | 98 | 0.490 | art.24:14 art.5:13 art.37:12 art.22:10 art.1:7 |
| GO | 48 | 97 | 0.495 | art.37:18 art.22:17 art.24:15 art.5:12 art.39:9 |
| MS | 47 | 70 | 0.671 | art.22:21 art.24:18 art.21:10 art.5:10 art.37:9 |
| PE | 46 | 92 | 0.500 | art.22:16 art.24:16 art.5:11 art.2:9 art.37:9 |
| PA | 44 | 75 | 0.587 | art.22:15 art.37:14 art.25:9 art.5:9 art.24:8 |
| RR | 44 | 64 | 0.688 | art.24:16 art.22:15 art.37:9 art.25:8 ADCT:art.113:7 |
| MA | 40 | 78 | 0.513 | art.37:13 art.22:12 art.24:10 art.5:7 art.1:5 |
| RN | 38 | 71 | 0.535 | art.22:15 art.37:15 art.61:10 art.1:9 art.2:8 |
| AM | 37 | 85 | 0.435 | art.22:11 art.37:11 art.3:10 art.24:9 art.61:8 |
| PI | 36 | 76 | 0.474 | art.37:14 art.5:10 art.22:9 art.40:8 art.21:7 |
| AP | 33 | 77 | 0.429 | art.61:12 art.24:9 art.25:7 art.37:7 art.1:6 |
| TO | 30 | 61 | 0.492 | art.22:10 art.24:9 art.1:8 art.37:8 art.5:6 |
| SE | 26 | 47 | 0.553 | art.22:10 art.24:7 art.37:7 art.25:6 art.61:5 |
| AC | 11 | 38 | 0.289 | art.144:3 art.22:3 art.24:3 art.25:3 art.37:3 |

Os TJs só respondem para 7 estados (AC, AL, AM, AP, BA, CE, DF): 1.059 ADIs. Nos sete, o TJ julga mais ADIs que o STF derruba normas da UF (BA: 428 contra 48), mas o DataJud não diz qual lei foi impugnada.

## (c) Dispositivos constitucionais sem lei

377 dispositivos vigentes da CF e do ADCT pedem lei federal ('na forma da lei', 'lei complementar disporá' etc.). 218 não têm lei no corpus que os cite ou regulamente (no próprio dispositivo, num filho ou num pai abaixo do artigo), pela ementa, pelo texto ou pela ficha da CF. 56 deles estão em artigos que nenhuma lei cita.

**Precisão da amostra de 15 (`sem_lei_amostra.tsv`): 2 de 15** são omissão de fato; 9 têm lei que o extrator não liga ao dispositivo (lei anterior a 1988, lei que cita só o artigo, lei que não cita a CF); 4 não pedem lei federal nova. A lista é um ponto de partida, não um rol de omissões.

Confirmados por ADO procedente (16 ADOs procedentes em `ado.tsv`): CF:art.5/inc.XLII (ADO 26), CF:art.7/inc.X (ADO 82), CF:art.7/inc.XXIII (ADO 74), CF:art.7/inc.XXVII (ADO 73), CF:art.155/par.1/inc.III (ADO 67). As outras ADOs procedentes ou citam dispositivo sem expressão de reserva (ADCT art. 91, CF art. 144, § 9º), ou o dispositivo tem lei no corpus que regula outra parte dele (art. 7º, XI: a Lei 10.101/2000 regula a participação nos lucros, não na gestão, que a ADO 85 julgou omissa; art. 153, VII: o imposto sobre grandes fortunas, ADO 55, aparece citado pela LC 111/2001).

## (d) Estrutura do grafo das leis federais

- Mais centrais (PageRank × n; grau de entrada): LRF (LC 101/2000) (260.689; 211), Lei 4.320/1964 (170.314; 281), Lei 3.780/1960 (134.758; 67), CP (DL 2.848/1940) (120.172; 130), CLT (DL 5.452/1943) (119.926; 199), Lei 5.869/1973 (104.010; 68), Lei 5.645/1970 (102.548; 209), Lei 1.711/1952 (102.240; 113).
- 9 componentes fortemente conexos com 2+ leis. O maior tem 928 leis (LRF, Lei 4.320/1964, CLT, CP, Lei 8.112/1990...): o núcleo do direito federal se cita em ciclo. Os demais têm 2 ou 3.
- Revogar hoje estas leis vigentes quebraria mais remissões: LRF (LC 101/2000) (2167 em 211 normas), Lei 4.320/1964 (1385 em 281 normas), L8112 (Lei 8.112/1990) (541 em 169 normas), Lei 8.212/1991 (451 em 99 normas), Lei 5.645/1970 (399 em 209 normas), CLT (DL 5.452/1943) (379 em 199 normas).
- Leis já revogadas seguem centrais (Lei 1.711/1952, CPC de 1973, Lei 8.666/1993): é a origem das falhas `lei-revogada`.

## (e) Falhas e decisões

7 testes de Spearman com p de permutação (1.999 permutações, semente fixa) e correção de Holm sobre os 7:

| teste | n | rho | p | p Holm |
|---|---|--:|--:|--:|
| leis: dispositivos derrubados pelo STF x falhas de remissão por remissão | 1349 leis vigentes com 10+ remissões | 0.047 | 0.0835 | 0.2505 |
| leis: decisões do STF (inclui interpretação conforme) x falhas por remissão | 1349 leis vigentes com 10+ remissões | 0.058 | 0.0375 | 0.1500 |
| leis: tem dispositivo derrubado (0/1) x falhas por remissão | 1349 leis vigentes com 10+ remissões | 0.047 | 0.0955 | 0.2505 |
| artigos da CF: emendas x remissões quebradas que recebem | 276 artigos | 0.183 | 0.0025 | 0.0125 |
| artigos da CF: emendas x remissões quebradas por remissão recebida | 88 artigos com 5+ remissões | 0.147 | 0.1685 | 0.2505 |
| artigos da CF: emendas x remissões recebidas (controle) | 276 artigos | 0.553 | 0.0005 | 0.0035 |
| artigos da CF: emendas x decisões que derrubam norma estadual/municipal | 276 artigos | 0.356 | 0.0005 | 0.0035 |

Leis com dispositivo derrubado pelo STF não têm mais falhas de remissão (rho ≈ 0). Artigos mais emendados recebem mais remissões quebradas, mas também mais remissões no total (rho 0,55); por remissão recebida, a associação some (p Holm 0,58). É exposição, não fragilidade. Os artigos mais emendados também são mais usados para derrubar normas locais.

## Conferência das arestas

10 arestas sorteadas de cada tipo, conferidas na fonte (`amostra_arestas.tsv`):

| tipo | certas | erradas | não verificáveis na ementa/ata |
|---|--:|--:|--:|
| cita | 0 | 0 | 0 |
| altera | 10 | 0 | 0 |
| revoga | 9 | 0 | 1 |
| regulamenta | 10 | 0 | 0 |
| impugna | 9 | 1 | 0 |
| anula | 0 | 0 | 0 |
| suspende | 8 | 0 | 0 |
| conforme | 0 | 0 | 0 |
| nao-recepciona | 4 | 0 | 0 |
| parametro | 1 | 0 | 2 |

Erros achados: a nota de redação lida como remissão (Lei 9.249/1995 → LC 167/2019); a lei revogadora tomada pelo objeto (ADI 3261); a lei citada como marco temporal tomada pelo objeto (ADI 4233); o índice do STF que põe na CF um artigo da lei impugnada (ADI 6123, art. 136); o art. 103 como parâmetro (legitimidade). Metade dos `parametro` só se confirma no inteiro teor; a coluna `derrubam_subnacional_nomeado_na_ementa` de `cf_artigos.tsv` dá o piso conservador.

Alvo das decisões sobre normas locais: pelo número 1196, pela Constituição estadual 366, única no índice 118, não identificado 159 (nó `NI`), não é norma 45 (decisões judiciais, atos concretos; sem aresta).

## Limites

- O texto das normas estaduais, distritais e municipais não está no corpus: esses nós vêm só dos acórdãos do STF (controle concentrado). Leis municipais chegam ao STF quase só por ADPF; a maioria é julgada nos TJs, que aqui são contagens por estado de 7 tribunais.
- `parametro` é o índice de legislação do acórdão: inclui artigos citados nos votos, não só o fundamento.
- `regulamenta` por texto exige 'Esta Lei' ou o verbo regulamentar; leis anteriores a 1988 e leis que regulam sem citar a CF ficam de fora, e por isso (c) superestima omissões.
- Altera e revoga entre leis vêm da ficha do Senado; medidas provisórias, decretos e acórdãos que a ficha registra não viram nó.
- Tempo de execução: 77 s.
