# Correlações: projetos, votações e leis federais

Gerado por `direito/scripts/correlacoes.py` a partir dos dados do site e dos resultados do `direito/`. Números exatos e intervalos em cada TSV desta pasta. Intervalos são de 95%. Ao todo foram feitos **37 testes de hipótese** (lista em `testes.tsv`, com p corrigido por Holm e por Benjamini-Hochberg). Nada aqui é causal: são associações em dados observacionais, e os achados dos projetos vêm de extração automática de PDFs (o README avisa que é menos confiável).

## 1. Qualidade de redação dos projetos

**1.1** 54 de 175 projetos analisados (31%, IC 24%–38%) têm ao menos um achado; são 87 achados, 0,50 por projeto. Os achados se concentram em poucos projetos (o PL 504/2021 sozinho tem 7).

**1.2 O fator mais forte é estrutural: alterar outra lei.** Dos projetos que reescrevem ou acrescentam dispositivos em outra norma, 50 de 105 (48%) têm achado; dos que não alteram nenhuma, 4 de 70 (6%). Fisher: OR=15.00, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001. Isso é em boa parte mecânico: a maioria das regras (sem "(NR)", acréscimo que já existe, lacuna na numeração da lei alterada) só pode disparar quando o projeto altera outra lei. Qualquer comparação entre grupos de autores precisa ser lida com isso em mente.

**1.3 Tamanho.** Spearman entre número de achados e: dispositivos alterados rho = 0,43 (IC 0,29 a 0,55; rho=0.426, p = 0,0002, p corrigido (Holm, 37 testes) = 0,0052); artigos rho = 0,04 (rho=0.036, p = 0,639, p corrigido (Holm, 37 testes) = 1,000); remissões rho = 0,30 (rho=0.302, p = 0,0002, p corrigido (Holm, 37 testes) = 0,0052). Projetos maiores têm mais oportunidades de errar; isso não diz que são "piores" por dispositivo.

**1.4 Partido do primeiro autor: sem diferença detectável.** Entre 158 projetos de deputados, agrupando partidos com menos de 5 projetos, 14 grupos: qui² por permutação X²=17.33, p = 0,179, p corrigido (Holm, 37 testes) = 1,000. A tabela `projetos_por_grupo.tsv` dá, por partido, a fração com achado e os achados por projeto com IC por bootstrap; os intervalos são largos (5 a 20 projetos por partido) e se sobrepõem. Não dá para dizer que um partido redige pior.

| Partido (1º autor) | Projetos | Com achado | Fração (IC 95%) | Achados/projeto (IC bootstrap) |
|---|---:|---:|---|---|
| PT | 38 | 11 | 29% (17%–45%) | 0,34 (0,16–0,55) |
| PL | 24 | 10 | 42% (24%–61%) | 0,62 (0,29–1,00) |
| PSD | 15 | 5 | 33% (15%–58%) | 0,33 (0,13–0,60) |
| MDB | 10 | 1 | 10% (2%–40%) | 0,20 (0,00–0,60) |
| outros (<5 projetos) | 9 | 1 | 11% (2%–44%) | 0,78 (0,00–2,33) |
| PP | 9 | 5 | 56% (27%–81%) | 0,89 (0,22–1,78) |
| UNIÃO | 8 | 3 | 38% (14%–69%) | 0,50 (0,12–1,00) |
| PSOL | 8 | 4 | 50% (22%–78%) | 1,25 (0,38–2,38) |
| REPUBLICANOS | 7 | 1 | 14% (3%–51%) | 0,29 (0,00–0,86) |
| PSB | 7 | 1 | 14% (3%–51%) | 0,14 (0,00–0,43) |
| PODE | 6 | 2 | 33% (10%–70%) | 0,33 (0,00–0,67) |
| MISSÃO | 6 | 4 | 67% (30%–90%) | 1,00 (0,33–1,67) |
| SOLIDARIEDADE | 6 | 3 | 50% (19%–81%) | 0,83 (0,17–1,50) |
| PDT | 5 | 0 | 0% (0%–43%) | 0,00 (0,00–0,00) |

| Tipo de autor | Projetos | Com achado | Fração (IC 95%) |
|---|---:|---:|---|
| Deputado(a) | 158 | 51 | 32% (25%–40%) |
| Senado | 8 | 2 | 25% (7%–59%) |
| Executivo | 5 | 1 | 20% (4%–62%) |
| Judiciário | 2 | 0 | 0% (0%–66%) |
| Comissão da Câmara | 2 | 0 | 0% (0%–66%) |

**1.5 Tipo de autor, tema, tipo de proposição, idade.** Deputado × demais: OR=2.22, p = 0,276, p corrigido (Holm, 37 testes) = 1,000. Antes de 2026 × 2026: OR=1.24, p = 0,797, p corrigido (Holm, 37 testes) = 1,000. Temas com ao menos 8 projetos, cada um contra o resto (Fisher):
- Direitos Humanos e Minorias: 15/66 com achado (23%) contra 36% no resto; OR=0.53, p = 0,091, p corrigido (Holm, 37 testes) = 1,000.
- Saúde: 8/30 com achado (27%) contra 32% no resto; OR=0.78, p = 0,668, p corrigido (Holm, 37 testes) = 1,000.
- Direito Penal e Processual Penal: 16/27 com achado (59%) contra 26% no resto; OR=4.21, p = 0,0011, p corrigido (Holm, 37 testes) = 0,026.
- Finanças Públicas e Orçamento: 6/25 com achado (24%) contra 32% no resto; OR=0.67, p = 0,491, p corrigido (Holm, 37 testes) = 1,000.
- Administração Pública: 5/23 com achado (22%) contra 32% no resto; OR=0.58, p = 0,468, p corrigido (Holm, 37 testes) = 1,000.
- Defesa e Segurança: 6/22 com achado (27%) contra 31% no resto; OR=0.82, p = 0,808, p corrigido (Holm, 37 testes) = 1,000.
- Homenagens e Datas Comemorativas: 3/18 com achado (17%) contra 32% no resto; OR=0.42, p = 0,280, p corrigido (Holm, 37 testes) = 1,000.
- Educação: 6/18 com achado (33%) contra 31% no resto; OR=1.14, p = 0,793, p corrigido (Holm, 37 testes) = 1,000.
- Trabalho e Emprego: 5/13 com achado (38%) contra 30% no resto; OR=1.44, p = 0,543, p corrigido (Holm, 37 testes) = 1,000.
- Arte, Cultura e Religião: 1/12 com achado (8%) contra 33% no resto; OR=0.19, p = 0,108, p corrigido (Holm, 37 testes) = 1,000.
- Viação, Transporte e Mobilidade: 3/12 com achado (25%) contra 31% no resto; OR=0.73, p = 0,757, p corrigido (Holm, 37 testes) = 1,000.
- Direito Civil e Processual Civil: 4/10 com achado (40%) contra 30% no resto; OR=1.53, p = 0,500, p corrigido (Holm, 37 testes) = 1,000.
- Economia: 1/9 com achado (11%) contra 32% no resto; OR=0.27, p = 0,278, p corrigido (Holm, 37 testes) = 1,000.
- Meio Ambiente e Desenvolvimento Sustentável: 3/8 com achado (38%) contra 31% no resto; OR=1.36, p = 0,703, p corrigido (Holm, 37 testes) = 1,000.

O tema penal é o único que passa na correção, mas boa parte é o fator estrutural: projetos penais quase sempre alteram o CP, o CPP ou a LEP. Só entre os projetos que alteram outra norma: penal 16 de 24 (67%) contra 34 de 81 (42%); OR=2.76, p = 0,039, p corrigido (Holm, 37 testes) = 0,853.
Só há 1 PLP, 3 MPVs e nenhuma PEC entre os projetos analisados: o tipo de proposição não pode ser testado. Executivo (5), Senado (8), comissões (2) e Judiciário (2) também são poucos demais para comparar entre si.

**1.6 Andamento.** Projetos aprovados em alguma votação (projeto, substitutivo, parecer ou redação final): 12 de 33 com achado (36%), contra 42 de 142 (30%) dos demais; OR=1.36, p = 0,531, p corrigido (Holm, 37 testes) = 1,000. Cuidado: o lint lê o texto original do PDF; o que é votado costuma ser um substitutivo, que pode ter corrigido o erro.

## 2. Projetos que mexem em lei já quebrada ou anulada

**2.1** 9 projetos, 80 casos (lista completa em `projetos_lei_quebrada.tsv`). Para cada dispositivo que o projeto altera, revoga ou cita, o script procura: decisão do STF sobre ele (ou sobre o artigo que o contém), situação revogada/vetada no texto do Senado, lei revogada por inteiro, e falha de remissão já existente (`todas.tsv`, `corpus.tsv`, `norma.tsv`). "Acrescenta" (dispositivo novo) não é comparado com a situação do endereço. Cada caso abaixo é ponto de partida para leitura, não conclusão.

| Projeto | Ação | Norma | Dispositivo | Problema | Detalhe |
|---|---|---|---|---|---|
| PL 3220/2019 | altera | LEI-9472-1997 | art.19/inc.XXXIII | STF: conforme | ADI 1668 (2021-03-01), dentro de art.19; texto anota: S. ata |
| PL 3220/2019 | altera | LEI-9472-1997 | art.19/inc.XXXIV | STF: conforme | ADI 1668 (2021-03-01), dentro de art.19; texto anota: S. ata |
| PL 3220/2019 | altera | LEI-9472-1997 | art.19/par.1 | STF: conforme | ADI 1668 (2021-03-01), dentro de art.19; texto anota: S. ata |
| PL 3220/2019 | altera | LEI-9472-1997 | art.19/par.2 | STF: conforme | ADI 1668 (2021-03-01), dentro de art.19; texto anota: S. ata |
| PL 3220/2019 | altera | LEI-9472-1997 | art.19/par.2/inc.I | STF: conforme | ADI 1668 (2021-03-01), dentro de art.19; texto anota: S. ata |
| PL 3220/2019 | altera | LEI-9472-1997 | art.19/par.2/inc.II | STF: conforme | ADI 1668 (2021-03-01), dentro de art.19; texto anota: S. ata |
| PL 479/2015 | altera | LEI-9394-1996 | art.35-A | dispositivo revogado | situação no texto compilado do Senado |
| PL 5848/2026 | cita | CC | art.927 | STF: conforme | ADI 6792 (2024-05-22), o próprio dispositivo; texto anota: S. ata |
| PL 5848/2026 | cita | CC | art.927 | STF: conforme | ADI 7055 (2024-05-22), o próprio dispositivo; texto anota: N. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.2 | STF: conforme | ADI 6792 (2024-05-22), dentro de art.927; texto anota: S. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.2 | STF: conforme | ADI 7055 (2024-05-22), dentro de art.927; texto anota: N. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3 | STF: conforme | ADI 6792 (2024-05-22), dentro de art.927; texto anota: S. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3 | STF: conforme | ADI 7055 (2024-05-22), dentro de art.927; texto anota: N. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3/inc.I | STF: conforme | ADI 6792 (2024-05-22), dentro de art.927; texto anota: S. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3/inc.I | STF: conforme | ADI 7055 (2024-05-22), dentro de art.927; texto anota: N. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3/inc.II | STF: conforme | ADI 6792 (2024-05-22), dentro de art.927; texto anota: S. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3/inc.II | STF: conforme | ADI 7055 (2024-05-22), dentro de art.927; texto anota: N. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3/inc.III | STF: conforme | ADI 6792 (2024-05-22), dentro de art.927; texto anota: S. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3/inc.III | STF: conforme | ADI 7055 (2024-05-22), dentro de art.927; texto anota: N. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3/inc.IV | STF: conforme | ADI 6792 (2024-05-22), dentro de art.927; texto anota: S. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3/inc.IV | STF: conforme | ADI 7055 (2024-05-22), dentro de art.927; texto anota: N. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3/inc.V | STF: conforme | ADI 6792 (2024-05-22), dentro de art.927; texto anota: S. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.3/inc.V | STF: conforme | ADI 7055 (2024-05-22), dentro de art.927; texto anota: N. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.4 | STF: conforme | ADI 6792 (2024-05-22), dentro de art.927; texto anota: S. ata |
| PL 5848/2026 | acrescenta | CC | art.927/par.4 | STF: conforme | ADI 7055 (2024-05-22), dentro de art.927; texto anota: N. ata |
| PL 5854/2026 | altera | LEI-9249-1995 | art.10 | já tem remissão quebrada (inexistente) | art.10 cita LEI-9250-1995 art.6-A «arts. 6º-A»; o projeto reescreve o dispositivo |
| PL 5854/2026 | cita | LEI-9250-1995 | art.16-A | lint do projeto: remissao-inexistente | em LEI-9250-1995:art.6-A/par.4: LEI-9250-1995 art.16-A «art. 16-A» |
| PL 5864/2026 | cita | CC | art.20/par.unico | STF: conforme | ADI 4815 (2015-06-10), dentro de art.20; texto anota: S. ata |
| PL 5966/2026 | cita | LEI-9605-1998 | art.55/par.2/inc.IV | lint do projeto: remissao-inexistente | em LEI-9605-1998:art.55-A/par.2: LEI-9605-1998 art.55/par.2/inc.IV «inciso IV do § 2º do art. 55» |
| PL 5994/2026 | cita | CP | art.25 | STF: conforme | ADPF 779 (2023-08-01), o próprio dispositivo; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.10 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.11 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.11/inc.I | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.11/inc.II | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.12 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.13 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.13/inc.I | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.13/inc.II | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.13/inc.III | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.13/inc.IV | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.13/inc.V | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.2 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.3 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.3/inc.I | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.3/inc.II | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.3/inc.III | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.3/inc.IV | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.3/inc.V | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.3/inc.VI | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.4 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.4/inc.I | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.4/inc.II | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.4/inc.III | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.4/inc.IV | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.4/inc.V | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.4/inc.VI | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.4/inc.VII | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.4/inc.VIII | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.5 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.5/inc.I | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.5/inc.II | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.5/inc.III | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.5/inc.IV | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.6 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.7 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.7/inc.I | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.7/inc.II | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.7/inc.III | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.7/inc.IV | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.7/inc.V | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.7/inc.VI | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.8 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.9 | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.9/inc.I | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.9/inc.II | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.9/inc.III | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 5994/2026 | acrescenta | CP | art.25/par.9/inc.IV | STF: conforme | ADPF 779 (2023-08-01), dentro de art.25; texto anota: S. ata |
| PL 6040/2026 | cita | LEI-15392-2026 | art.4-B | lint do projeto: remissao-inexistente | em LEI-15392-2026:art.4-A/par.4: LEI-15392-2026 art.4-B «Art. 4º-B» |
| PLP 299/2026 | cita | LCP-200-2023 | art.3 | STF: conforme | ADI 7641 (2025-04-14), o próprio dispositivo; texto anota: N. ata |
| PLP 299/2026 | cita | LCP-200-2023 | art.3/inc.I | STF: conforme | ADI 7641 (2025-04-14), dentro de art.3; texto anota: N. ata |

## 3. Votações

**3.1** Só há votos individuais (nominais) em 13 votações de 3 projetos analisados: PL 1969/2022 (1 achado), PL 2812/2022 (0 achados), PLP 299/2026 (4 achados). Todos os projetos analisados com voto nominal têm achado, então não há grupo de comparação: não dá para dizer se um partido ou deputado vota "mais" em projetos com erro de redação. Além disso, os erros apontados são formais (ordinal, "(NR)", revogar dispositivo inexistente) e o texto votado é em geral um substitutivo. Abaixo, só a descrição.

| Projeto | Votação | Data | Órgão | Resultado | Sim | Não | Abst./Obstr. |
|---|---|---|---|---|---:|---:|---:|
| PL 1969/2022 | 2332174-59 — Aprovado o Substitutivo ao Projeto de Lei nº 1.969, de 2022, da Comiss | 2026-11-24 | PLEN | aprovada | 292 | 147 | 2 |
| PL 2812/2022 | 2338753-88 — Aprovado o Parecer com o seguinte resultado: 37 votos "Sim", 28 votos  | 2025-12-03 | CCJC | aprovada | 37 | 28 | 0 |
| PL 2812/2022 | 2338753-75 — Rejeitado o Requerimento de Retirada de Pauta. Resultado:  25 votos "S | 2025-12-03 | CCJC | rejeitada | 25 | 31 | 0 |
| PLP 299/2026 | 2655570-60 — Mantido o texto. Sim: 319; Não: 127; Abstenção: 1; Total: 447. | 2026-11-23 | PLEN | outro | 319 | 127 | 8 |
| PLP 299/2026 | 2655570-57 — Mantido o texto. Sim: 310; Não: 132; Total: 442. | 2026-11-23 | PLEN | outro | 310 | 132 | 6 |
| PLP 299/2026 | 2655570-53 — Mantido o texto. Sim: 333; Não: 138; Abstenção: 1; Total: 472. | 2026-11-23 | PLEN | outro | 333 | 138 | 1 |
| PLP 299/2026 | 2655570-50 — Rejeitada a Emenda de Plenário nº 38. Sim: 172; Não: 282; Abstenção: 2 | 2026-11-23 | PLEN | rejeitada | 172 | 282 | 6 |
| PLP 299/2026 | 2655570-47 — Rejeitada a Emenda de Plenário nº 23. Sim: 146; Não: 315; Abstenção: 1 | 2026-11-23 | PLEN | rejeitada | 146 | 315 | 7 |
| PLP 299/2026 | 2655570-44 — Mantido o texto. Sim: 413; Não: 29; Total: 442. | 2026-11-23 | PLEN | outro | 413 | 29 | 0 |
| PLP 299/2026 | 2655570-41 — Rejeitadas as Emendas de Plenário. Sim: 129; Não: 319; Abstenção: 4; T | 2026-11-23 | PLEN | rejeitada | 129 | 319 | 13 |
| PLP 299/2026 | 2655570-39 — Aprovado o Projeto de Lei Complementar nº 299, de 2026, ressalvados os | 2026-11-23 | PLEN | aprovada | 353 | 128 | 15 |
| PLP 299/2026 | 2655570-30 — Rejeitado o Requerimento. Sim: 127; Não: 347; Abstenção: 7; Total: 481 | 2026-11-23 | PLEN | rejeitada | 127 | 347 | 7 |
| PLP 299/2026 | 2655708-8 — Aprovado o Requerimento de Urgência (Art. 155 do RICD). Sim: 318; Não: | 2026-11-23 | PLEN | aprovada | 318 | 135 | 14 |

Votação principal 2332174-59 (PL 1969/2022), fração de Sim por partido (só partidos com ≥10 votos):
PL 6% (n=85), PT 100% (n=63), UNIÃO 64% (n=42), PSD 85% (n=39), PP 75% (n=36), REPUBLICANOS 83% (n=35), MDB 38% (n=29), PODE 83% (n=24), PSB 94% (n=16), PSDB 93% (n=15), PSOL 100% (n=13), PCdoB 100% (n=10).

Votação principal 2338753-88 (PL 2812/2022), fração de Sim por partido (só partidos com ≥10 votos):
PL 0% (n=13).

Votação principal 2655570-39 (PLP 299/2026), fração de Sim por partido (só partidos com ≥10 votos):
PL 8% (n=93), PT 97% (n=66), UNIÃO 88% (n=50), PSD 89% (n=47), PP 73% (n=45), REPUBLICANOS 90% (n=40), MDB 89% (n=37), PODE 85% (n=27), PSB 100% (n=17), PSDB 94% (n=16), PSOL 0% (n=13).

**3.2** Aprovação: ver 1.6. O teste "teve votação × não teve" dá OR=1.22, p = 0,684, p corrigido (Holm, 37 testes) = 1,000.

## 4. Leis federais: onde a lei se quebra

Base: 27983 normas federais vigentes (LEI, LCP, DEL; o núcleo — CF, códigos — fica fora destas contas), 437720 dispositivos, 53117 remissões a normas do conjunto, 4357 falhas de remissão e 478 de numeração. Taxa = falhas ÷ remissões verificáveis × 100, somadas no grupo; o IC trata cada norma como um conglomerado (estimador de razão). Numeração só é verificada nas normas com texto compilado.

**Aviso geral:** a falha mais comum (`lei-revogada`, citar lei revogada depois) depende do tempo de exposição: uma lei de 1950 teve 75 anos para que as leis que cita fossem revogadas. E só se detecta dispositivo revogado quando a norma citada tem texto compilado no Senado. As diferenças por época medem sobretudo isso, não a qualidade de quem redigiu.

| Década | Normas | Remissões | Falhas | Falhas/100 remissões (IC) | Normas com falha / com remissão |
|---|---:|---:|---:|---|---|
| 1850s | 56 | 1 | 0 | 0,0 (nan–nan) | 0/1 |
| 1860s | 46 | 3 | 0 | 0,0 (0,0–0,0) | 0/2 |
| 1870s | 46 | 1 | 0 | 0,0 (nan–nan) | 0/1 |
| 1880s | 81 | 4 | 0 | 0,0 (0,0–0,0) | 0/4 |
| 1920s | 23 | 49 | 0 | 0,0 (0,0–0,0) | 0/4 |
| 1930s | 2407 | 188 | 16 | 8,5 (3,1–13,9) | 11/140 |
| 1940s | 8796 | 543 | 49 | 9,0 (4,8–13,2) | 29/217 |
| 1950s | 2585 | 1470 | 152 | 10,3 (7,1–13,6) | 74/512 |
| 1960s | 2609 | 4410 | 502 | 11,4 (9,6–13,1) | 223/858 |
| 1970s | 1662 | 3616 | 408 | 11,3 (8,8–13,7) | 196/767 |
| 1980s | 1790 | 3559 | 459 | 12,9 (11,0–14,8) | 199/780 |
| 1990s | 1887 | 8281 | 762 | 9,2 (8,0–10,4) | 271/736 |
| 2000s | 2201 | 13310 | 834 | 6,3 (5,4–7,1) | 217/754 |
| 2010s | 1809 | 9191 | 735 | 8,0 (6,7–9,3) | 155/612 |
| 2020s | 1660 | 8491 | 440 | 5,2 (3,8–6,6) | 106/635 |

**4.1** Década × norma ter falha (qui²): X²=153.7, gl=9, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001.

| Governo (data da norma) | Normas | Remissões | Falhas | Falhas/100 remissões (IC) |
|---|---:|---:|---:|---|
| antes de 1930 | 577 | 58 | 0 | 0,0 (0,0–0,0) |
| Vargas 1930-45 | 8457 | 334 | 41 | 12,3 (7,3–17,2) |
| Linhares/Dutra 1945-51 | 3033 | 611 | 28 | 4,6 (1,1–8,1) |
| Vargas 1951-54 | 926 | 439 | 39 | 8,9 (4,6–13,1) |
| Café Filho e interinos 1954-56 | 405 | 158 | 20 | 12,7 (5,2–20,1) |
| JK 1956-61 | 1123 | 856 | 110 | 12,9 (8,4–17,3) |
| Jânio/Jango 1961-64 | 405 | 536 | 60 | 11,2 (7,3–15,0) |
| Castelo Branco 1964-67 | 1133 | 2600 | 284 | 10,9 (8,8–13,1) |
| Costa e Silva 1967-69 | 674 | 723 | 121 | 16,7 (11,7–21,8) |
| Junta/Médici 1969-74 | 856 | 1566 | 157 | 10,0 (6,9–13,1) |
| Geisel 1974-79 | 849 | 2006 | 213 | 10,6 (7,1–14,2) |
| Figueiredo 1979-85 | 1151 | 1820 | 254 | 14,0 (11,3–16,7) |
| Sarney 1985-90 | 851 | 2257 | 264 | 11,7 (9,3–14,1) |
| Collor 1990-92 | 430 | 2226 | 159 | 7,1 (5,2–9,1) |
| Itamar 1992-94 | 486 | 1425 | 213 | 14,9 (11,4–18,5) |
| FHC 1995-2002 | 1634 | 7184 | 496 | 6,9 (5,7–8,1) |
| Lula 2003-10 | 1718 | 11931 | 811 | 6,8 (5,8–7,8) |
| Dilma 2011-16 | 917 | 5366 | 382 | 7,1 (5,6–8,7) |
| Temer 2016-18 | 506 | 1577 | 182 | 11,5 (7,7–15,4) |
| Bolsonaro 2019-22 | 754 | 4814 | 413 | 8,6 (7,0–10,2) |
| Lula 2023-26 | 1098 | 4630 | 110 | 2,4 (1,2–3,5) |

**4.2** Governo × norma ter falha (qui²): X²=184.9, gl=20, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001. Os governos se confundem com a espécie (decretos-leis no Estado Novo e na ditadura) e com o tempo de exposição; não é um ranking de governos.

**4.3 DEL/LEI:** 12,2 contra 8,1 falhas por 100 remissões, razão 1,52 (IC 1,29–1,79); RR=1.52, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001.
**4.3 LCP/LEI:** 3,6 contra 8,1 falhas por 100 remissões, razão 0,45 (IC 0,29–0,71); RR=0.45, p = 0,0006, p corrigido (Holm, 37 testes) = 0,014.
**4.3 C/O:** 7,1 contra 10,1 falhas por 100 remissões, razão 0,70 (IC 0,61–0,81); RR=0.70, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001.

**4.4 Correlações de Spearman (por norma):**
- ano × falhas/100 remissões (normas com ≥1 remissão): rho = 0,021 (IC -0,006 a 0,047, n = 6023); rho=0.021, p = 0,110, p corrigido (Holm, 37 testes) = 1,000.
- dispositivos × falhas/100 remissões (normas com ≥1 remissão): rho = 0,230 (IC 0,204 a 0,255, n = 6023); rho=0.230, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001.
- remissões × falhas de remissão (contagem; normas com ≥1 remissão): rho = 0,408 (IC 0,385 a 0,430, n = 6023); rho=0.408, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001.
- emendas × falhas/100 remissões (compiladas com ≥1 remissão): rho = 0,271 (IC 0,224 a 0,317, n = 1736); rho=0.271, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001.
- emendas × falhas de numeração/100 dispositivos (compiladas): rho = 0,214 (IC 0,170 a 0,257, n = 2084); rho=0.214, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001.
- dispositivos × falhas de numeração/100 dispositivos (compiladas): rho = 0,291 (IC 0,249 a 0,332, n = 2084); rho=0.291, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001.
- ano × falhas de numeração/100 dispositivos (compiladas): rho = 0,004 (IC -0,042 a 0,049, n = 2084); rho=0.004, p = 0,863, p corrigido (Holm, 37 testes) = 1,000.
Com milhares de normas, até rho de 0,05 é "significativo"; olhe o tamanho do rho. A maioria das normas tem zero falha, o que achata os postos.

**4.5 STF.** Das 303 decisões sobre dispositivos federais (sem a Constituição de SP), 189 anulam ou suspendem algo (inclui "expressão"). Dispositivos atingidos por 10 mil, por data da norma: anteriores a 5/10/1988 46 em 238003 (1,93), posteriores 133 em 222318 (5,98); OR=0.32, p = < 0,0001, p corrigido (Holm, 37 testes) = < 0,0001. Esperado: o controle concentrado começa a valer de verdade com a Constituição de 1988, e leis anteriores só caem por não recepção (ADPF). Por década em `stf_por_decada.tsv`.

**4.6 Tempo até a decisão** (data da norma → data do acórdão, decisões que anulam/suspendem, n = 189): mediana 18,7 anos (IC bootstrap 13,7–19,8), quartis 7,0 e 24,7, mínimo 0,2, máximo 80,3. Para 52 dispositivos cuja redação foi dada por norma posterior, contando do ano dessa redação: mediana 4,0 anos. A data da norma superestima o tempo quando o dispositivo foi inserido depois; a base só tem acórdãos, não liminares monocráticas.

## 5. Achados que chamam atenção

**5.1 Leis revogadas ainda muito citadas.** A mais citada é LEI-8666-1993 (318 remissões em 81 normas vigentes). Top 10:
- LEI-8666-1993: 318 remissões, 81 normas vigentes.
- LEI-1711-1952: 252 remissões, 112 normas vigentes.
- LEI-5869-1973: 127 remissões, 64 normas vigentes.
- LEI-8490-1992: 105 remissões, 44 normas vigentes.
- LEI-3071-1916: 88 remissões, 61 normas vigentes.
- LEI-3807-1960: 86 remissões, 32 normas vigentes.
- LEI-5540-1968: 56 remissões, 25 normas vigentes.
- LEI-12101-2009: 51 remissões, 17 normas vigentes.
- LEI-5682-1971: 50 remissões, 17 normas vigentes.
- LEI-2004-1953: 40 remissões, 20 normas vigentes.
Lista em `leis_revogadas_mais_citadas.tsv`. Muitas são leis antigas substituídas por consolidações; parte das remissões pode estar em dispositivos já sem efeito prático.

**5.2 Normas que, ao revogar ou mudar outra, deixaram mais remissões quebradas** (coluna `causa` de `todas.tsv`, só quando o Senado anota quem revogou; 523 falhas de dispositivo revogado/inexistente/vetado não têm a anotação):
- Lei 13.097/2015: 44 remissões quebradas em 7 normas.
- Lei 9.430/1996: 36 remissões quebradas em 11 normas.
- Lei 9.527/1997: 36 remissões quebradas em 27 normas.
- Lei 13.328/2016: 25 remissões quebradas em 1 normas.
- MP 449/2008: 24 remissões quebradas em 11 normas.
- MP 1.152/2022: 18 remissões quebradas em 8 normas.
- MP 2.229: 18 remissões quebradas em 3 normas.
- Lei 13.105/2015: 16 remissões quebradas em 12 normas.

**5.3 Normas vigentes com mais falhas** (`leis_mais_falhas.tsv`):
- LEI-9430-1996 (1996): 34 de remissão e 1 de numeração, 225 remissões, 41 normas de emenda.
- LEI-11907-2009 (2009): 30 de remissão e 2 de numeração, 333 remissões, 21 normas de emenda.
- LEI-14436-2022 (2022): 31 de remissão e 0 de numeração, 410 remissões, 3 normas de emenda.
- LEI-13328-2016 (2016): 28 de remissão e 2 de numeração, 70 remissões, 2 normas de emenda.
- LEI-10833-2003 (2003): 28 de remissão e 1 de numeração, 304 remissões, 42 normas de emenda.
- LEI-13898-2019 (2019): 28 de remissão e 1 de numeração, 442 remissões, 4 normas de emenda.

**5.4 Cadeias de revogação.** Não dá para seguir cadeias (A cita B revogada, que citava C revogada...) com confiança: os dados guardam quem revogou só quando o Senado anota, e as remissões de normas revogadas não são verificadas. Fica fora.

## O que ficou de fora e por quê

- Votos por deputado em projetos com erro: só 3 projetos analisados têm votação nominal, todos com achado; sem controle (ver 3.1).
- PL × PLP × PEC: 1 PLP, 0 PEC entre os projetos analisados.
- Comprimento do texto em caracteres: os PDFs não estão no repositório; usei artigos, dispositivos alterados e remissões.
- Achados com mais de um autor: só o primeiro autor foi usado para partido.

## Testes

37 testes. Depois da correção de Holm, ficam abaixo de 0,05:
- Q1 tema «Direito Penal e Processual Penal» × resto (Fisher): OR=4.21, p corrigido 0,026.
- Q1 altera norma × não altera (Fisher): OR=15.00, p corrigido < 0,0001.
- Q1 Spearman achados × dispositivos alterados (permutação): rho=0.426, p corrigido 0,0052.
- Q1 Spearman achados × remissões (permutação): rho=0.302, p corrigido 0,0052.
- Q4 norma com falha de remissão × década (qui², normas com ≥1 remissão): X²=153.7, gl=9, p corrigido < 0,0001.
- Q4 norma com falha de remissão × governo (qui², normas com ≥1 remissão): X²=184.9, gl=20, p corrigido < 0,0001.
- Q4 taxa de falhas por remissão DEL ÷ LEI: RR=1.52, p corrigido < 0,0001.
- Q4 taxa de falhas por remissão LCP ÷ LEI: RR=0.45, p corrigido 0,014.
- Q4 taxa de falhas por remissão compiladas ÷ só original: RR=0.70, p corrigido < 0,0001.
- Q4 Spearman dispositivos × falhas/100 remissões (normas com ≥1 remissão): rho=0.230, p corrigido < 0,0001.
- Q4 Spearman remissões × falhas de remissão (contagem; normas com ≥1 remissão): rho=0.408, p corrigido < 0,0001.
- Q4 Spearman emendas × falhas/100 remissões (compiladas com ≥1 remissão): rho=0.271, p corrigido < 0,0001.
- Q4 Spearman emendas × falhas de numeração/100 dispositivos (compiladas): rho=0.214, p corrigido < 0,0001.
- Q4 Spearman dispositivos × falhas de numeração/100 dispositivos (compiladas): rho=0.291, p corrigido < 0,0001.
- Q4 dispositivo atingido pelo STF: norma anterior × posterior a 5/10/1988 (Fisher): OR=0.32, p corrigido < 0,0001.

Os demais (lista em `testes.tsv`) não são significativos depois da correção.
