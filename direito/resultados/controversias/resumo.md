# Controvérsias: superação legislativa, leis copiadas e projetos

Gerado por `direito/scripts/controversias.py`. Tabelas completas nesta pasta. Toda afirmação de caso vem com o trecho lido em `superacao_evidencias.tsv` (o script tira o trecho do texto na hora e marca o caso como não verificado se não acha). Foram feitos **4 testes de hipótese** (`testes.tsv`, p corrigido por Holm). Nada aqui é causal: são associações em dados observacionais, e a base do STF só tem controle concentrado (ADI, ADC, ADO, ADPF); recursos extraordinários e inquéritos ficam fora e são marcados quando citados.

## 1. Superação legislativa

**1.1 Casos conhecidos.** 15 casos conferidos; em 15 todos os trechos foram achados nos textos. Classe: *superação* reverte ou reedita o que o STF derrubou; *reedição corrigida* volta depois de sanar o vício apontado; *adequação* cumpre a decisão; *tentativa* não virou norma; *não é superação* quando o STF validou a lei.

| Caso | Classe | Decisão | Norma depois | STF depois | Verificado |
|---|---|---|---|---|---|
| Vaquejada | superacao | ADI 4983 (2016-10-06) | LEI-13364-2016 (2016-11-29); EMC-96 (2017-06-06) | ADI 5728 (2025-03-17); ADI 5772 (2026-03-05) | sim |
| Marco temporal das terras indígenas | superacao | RE 1.017.365 (fora da base)  | LEI-14701-2023 (2023-10-20) | ADC 87 (2025-12-19) | sim |
| Financiamento empresarial de campanha | tentativa | ADI 4650 (2015-09-17) | LEI-13165-2015 (2015-09-29) | — | sim |
| Lei da Ficha Limpa | nao-e-superacao | ADC 29 (2012-02-16) | LCP-184-2021 (2021-09-29); LCP-219-2025 (2025-09-29) | — | sim |
| Foro por prerrogativa de ex-autoridades | superacao | Inq 687 (1999, fora da base)  | LEI-10628-2002 (2002-12-24) | ADI 2797 (2005-09-15) | sim |
| Contribuição previdenciária de inativos | superacao | ADI 2010 MC (1999-09-30) | EMC-41 (2003-12-19) | ADI 3105 (2004-08-18) | sim |
| Cláusula de barreira | superacao | ADI 1351 (2006-12-07) | EMC-97 (2017-10-04) | — | sim |
| Novos partidos: fundo partidário e propaganda | superacao | ADI 4430 (2012-06-29) | LEI-12875-2013 (2013-10-30) | ADI 5105 (2015-10-01) | sim |
| Contribuição sobre autônomos e administradores | superacao | ADI 1102 (1995-10-05) | EMC-20 (1998-12-15); LEI-9876-1999 (1999-11-26) | — | sim |
| Contribuição da agroindústria | reedicao-corrigida | ADI 1103 (1996-12-18) | LEI-10256-2001 (2001-07-09) | — | sim |
| Criação irregular de municípios | superacao | ADI 2240 (2007-05-09) | EMC-57 (2008-12-18) | ADI 2921 (2017-08-09) | sim |
| Precatórios: compensação com dívida ativa | superacao | ADI 4357 (2013-03-14) | EMC-113 (2021-12-08) | ADI 7047 (2023-12-01); ADI 7064 (2023-12-01) | sim |
| Número de vereadores | superacao | RE 197.917 (fora da base)  | EMC-58 (2009-09-23) | ADI 4307 (2013-04-11) | sim |
| Piso nacional da enfermagem | adequacao | ADI 7222 MC-Ref (2022-09-19) | EMC-127 (2022-12-22) | ADI 7222 MC-Ref-segundo (2023-07-03) | sim |
| Recursos do fundo partidário para mulheres | adequacao | ADI 5617 (2018-03-15) | EMC-117 (2022-04-05) | ADI 6230 (2022-08-08); ADI 6338 (2023-04-03) | sim |

- **Vaquejada.** A lei de 2016 veio 54 dias depois da ADI 4983; a EC 96/2017 mudou o parâmetro (art. 225). O STF declarou a EC 96 constitucional (ADI 5728, 2025) e deu interpretação conforme à lei (ADI 5772, 2026).
  - decisão (ADI 4983): «julgou procedente o pedido formulado para declarar a inconstitucionalidade da Lei nº 15.299/2013, do Estado do Ceará, vencidos os Ministros Edson Fachin, Gilmar Mendes, Teori Zavascki, Luiz Fux e Dias Toffoli. Ausentes, justificadamente, os Ministros Celso de Mello e Gilmar Mendes, que proferiram votos em assentada anterior. Pr…»
  - fundamento (ADI 4983): «VAQUEJADA – MANIFESTAÇÃO CULTURAL – ANIMAIS – CRUELDADE MANIFESTA – PRESERVAÇÃO DA FAUNA E DA FLORA – INCONSTITUCIONALIDADE. A obrigação de o Estado garantir a todos o pleno exercício de direitos culturais, incentivando a valorização e a difusão das manifestações, não prescinde da observância do disposto no inciso VII do artigo…»
  - lei posterior (LEI-13364-2016): «Art. 1º Esta Lei reconhece o rodeio, a vaquejada e o laço, bem como as respectivas expressões artísticas e esportivas, como manifestações culturais nacionais, eleva essas atividades à condição de bens de natureza imaterial integrantes do patrimônio cultural brasileiro e dispõe sobre as modalidades esportivas equestres tradicion…»
  - emenda (EC 96): «Acrescenta § 7º ao art. 225 da Constituição Federal para determinar que práticas desportivas que utilizem animais não são consideradas cruéis, nas condições que especifica.»
  - texto da emenda na CF (CF): «§ 7º Para fins do disposto na parte final do inciso VII do § 1º deste artigo, não se consideram cruéis as práticas desportivas que utilizem animais, desde que sejam manifestações culturais, conforme o § 1º do art. 215 desta Constituição Federal, registradas como bem de natureza imaterial integrante do patrimônio cultural brasil…»
  - STF depois (ADI 5728): «julgou-a improcedente, declarando a constitucionalidade da Emenda Constitucional nº 96, de 6 de junho de 2017, nos termos do voto do Relator. Os Ministros Cármen Lúcia e Alexandre de Moraes acompanharam o Relator com ressalvas. Plenário, Sessão Virtual de 7.3.2025 a 14.3.2025.»
- **Marco temporal das terras indígenas.** O RE 1.017.365 não é controle concentrado e não está na base: só aparece citado na ementa da ADC 87; a data do julgamento do RE não foi conferida aqui. A Lei 14.701/2023 teve vetos derrubados (publicação de 28/12/2023); o texto compilado do Senado ainda mostra o art. 4º como vetado, e o teor do art. 4º foi lido na decisão da ADC 87, que derrubou a expressão do marco temporal.
  - decisão original citada (ADC 87): «RE 1.017.365/SC - rel. Min. Edson Fachin.»
  - veto derrubado (LEI-14701-2023): «l": "https://pesquisa.in.gov.br/imprensa/jsp/visualiza/index.jsp?jornal=515&pagina=27&data=28/12/2023", "dispositivo": "Publicação de Veto Parcialmente Rejeitado (Seq. 1) [Diário Oficial da União de 28/12/2023] (p. 27,»
  - STF depois (ADC 87): «declarando a inconstitucionalidade: a) da expressão “na data da promulgação da Constituição Federal”, do caput do art. 4º, bem ainda dos §§ 2º, 3º e 4º do art. 4º da Lei 14.701/2023; b) com redução de texto, da interpretação que exija o registro em “áudio e vídeo”. Tal expressão deve ser compreendida como alternativa, ou seja, …»
- **Financiamento empresarial de campanha.** A Lei 13.165, sancionada 12 dias depois da ADI 4650, teve os arts. 24-A e 24-B da Lei 9.504 vetados; o texto vetado não está no corpus e não foi lido, então não dá para afirmar que reeditava a doação empresarial. Nenhuma norma posterior autorizou doação de pessoa jurídica. As PECs estão na questão 3.
  - decisão (ADI 4650): «declarar a inconstitucionalidade dos dispositivos legais que autorizavam as contribuições de pessoas jurídicas às campanhas eleitorais, vencidos, em menor extensão, os Ministros Teori Zavascki, Celso de Mello e Gilmar Mendes, que davam interpretação conforme, nos termos do voto ora reajustado do Ministro Teori Zavascki. O Tribu…»
  - vetos na lei posterior (LEI-9504-1997): «Art. 24-A. (VETADO na Lei nº 13.165, de 29/9/2015) Art. 24-B. (VETADO na Lei nº 13.165, de 29/9/2015) Art. 24-C. O limite de doação previsto no § 1º do art. 23 será apurado anualmente pelo Tribunal Superior Eleitoral e pela Secretaria da Receita Federal do Brasil. § 1º O Tribunal Superior Eleitoral deverá consolidar as informaç…»
- **Lei da Ficha Limpa.** O STF julgou a LC 135/2010 constitucional (ADC 29, ADC 30, ADI 4578). As LCs 184/2021 e 219/2025 abrandaram inelegibilidades: é o Congresso mudando uma lei que o STF validou, não reação a uma derrubada. Nenhum acórdão da base cita as LCs 184 ou 219.
  - decisão (ADC 29): «julgou procedente a ação, contra os votos dos Senhores Ministros Luiz Fux (Relator), que a julgava parcialmente procedente, e Gilmar Mendes, Marco Aurélio, Celso de Mello e Cezar Peluso (Presidente), que a julgavam improcedente. Plenário, 16.02.2012.»
  - objeto (ADC 29): «LEI COMPLEMENTAR Nº 135/10. HIPÓTESES DE INELEGIBILIDADE. ART. 14, § 9º, DA CONSTITUIÇÃO FEDERAL. MORALIDADE PARA O EXERCÍCIO DE MANDATOS ELETIVOS. INEXISTÊNCIA DE AFRONTA À IRRETROATIVIDADE DAS LEIS: AGRAVAMENTO DO REGIME JURÍDICO ELEITORAL. ILEGITIMIDADE DA EXPECTATIVA DO INDIVÍDUO ENQUADRADO NAS HIPÓTESES LEGAIS DE INELEGIBI…»
  - lei posterior (LCP-184-2021): «para excluir da incidência de inelegibilidade prevista na alínea "g" do inciso I do caput do art. 1º da referida Lei os responsáveis que tenham tido suas contas julgadas irregulares sem imputação de débito e com condenação exclusiva ao pagamento de multa. Art. 2º O art. 1º da Lei Complementar nº 64, de 18 de maio de 1990, passa…»
  - lei posterior (LCP-219-2025): «para modificar prazos de duração e de fixação dos termos iniciais e finais de contagem de inelegibilidades, e a Lei nº 9.504, de 30 de setembro de 1997 (Lei das Eleições), para prever a criação do Requerimento de Declaração de Elegibilidade (RDE). O PRESIDENTE DA REPÚBLICA Faço saber que o Congresso Nacional decreta e eu sancio…»
- **Foro por prerrogativa de ex-autoridades.** A Lei 10.628/2002 estendeu o foro a ex-ocupantes depois de o STF ter cancelado a Súmula 394 (Inq 687, 1999, fora da base: não conferido aqui). A ADI 2797 derrubou a lei em 2005.
  - lei posterior (LEI-10628-2002): «§ 1º A competência especial por prerrogativa de função, relativa a atos administrativos do agente, prevalece ainda que o inquérito ou a ação judicial sejam iniciados após a cessação do exercício da função pública. § 2º A ação de improbidade, de que trata a Lei nº 8.429, de 2 de junho de 1992, será proposta perante o tribunal co…»
  - STF depois (ADI 2797): «declarar a inconstitucionalidade da Lei nº 10.628, de 24 de dezembro de 2002, que acresceu os §§ 1º e 2º ao artigo 84 do Código de Processo Penal, vencidos os Senhores Ministros Eros Grau, Gilmar Mendes e a Presidente. Ausente, justificadamente, neste julgamento, o Senhor Ministro Nelson Jobim (Presidente). Presidiu o julgament…»
- **Contribuição previdenciária de inativos.** A cautelar suspendeu a contribuição de inativos e pensionistas da Lei 9.783/1999; a EC 41/2003 a instituiu na Constituição; o STF manteve o caput do art. 4º da EC (ADI 3105, 2004), derrubando só os percentuais do parágrafo único.
  - decisão (ADI 2010 MC): «a eficácia das expressões "e inativo, e dos pensionistas" e "do provento ou da pensão". O Tribunal, por maioria, vencidos os Senhores Ministros Nelson Jobim e Moreira Alves, também deferiu o pedido de medida cautelar, para suspender a eficácia do art. 2º e seu parágrafo único da mesma lei (nº 9.783/99), e, por unanimidade, defe…»
  - emenda (EC 41): «Modifica os arts. 37, 40, 42, 48, 96, 149 e 201 da Constituição Federal, revoga o inciso IX do § 3º do art. 142 da Constituição Federal e dispositivos da Emenda Constitucional nº 20, de 15 de dezembro de 1998, e dá outras providências.»
  - texto na CF (CF): «§ 18. Incidirá contribuição sobre os proventos de aposentadorias e pensões concedidas pelo regime de que trata este artigo que superem o limite máximo estabelecido para os benefícios do regime geral de previdência social de que trata o art. 201, com percentual igual ao estabelecido para os servidores titulares de cargos efetivo…»
  - STF depois (ADI 3105): «julgou improcedente a ação em relação ao caput do artigo 4º da Emenda Constitucional nº 41, de 19 de dezembro de 2003, vencidos a Senhora Ministra Ellen Gracie, Relatora, e os Senhores Ministros Carlos Britto, Marco Aurélio e Celso de Mello. Por unanimidade, o Tribunal julgou inconstitucionais as expressões "cinqüenta por cento…»
- **Cláusula de barreira.** A ADI 1351 derrubou o art. 13 da Lei 9.096, que, pela votação obtida, afastava o funcionamento parlamentar do partido. A EC 97/2017 pôs na Constituição uma cláusula de desempenho com outro desenho (acesso a fundo partidário e propaganda gratuita). É a mesma ideia por emenda, não a mesma regra.
  - decisão (ADI 1351): «declarar a inconstitucionalidade dos seguintes dispositivos da Lei nº 9.096, de 19 de setembro de 1995: artigo 13; a expressão "obedecendo aos seguintes critérios", contida no caput do artigo 41; incisos I e II do mesmo artigo 41; artigo 48; a expressão "que atenda ao disposto no art. 13", contida no caput do artigo 49, com red…»
  - emenda (EC 97): «Altera a Constituição Federal para vedar as coligações partidárias nas eleições proporcionais, estabelecer normas sobre acesso dos partidos políticos aos recursos do fundo partidário e ao tempo de propaganda gratuito no rádio e na televisão e dispor sobre regras de transição.»
  - texto na CF (CF): «§ 3º Somente terão direito a recursos do fundo partidário e acesso gratuito ao rádio e à televisão, na forma da lei, os partidos políticos que alternativamente: I – obtiverem, nas eleições para a Câmara dos Deputados, no mínimo, 3% (três por cento) dos votos válidos, distribuídos em pelo menos um terço das unidades da Federação…»
- **Novos partidos: fundo partidário e propaganda.** A ADI 4430 (2012) garantiu a partidos novos parte do tempo de propaganda; a Lei 12.875/2013 restringiu de novo pela votação na eleição anterior; a ADI 5105 (2015) derrubou a lei e discutiu na ementa a superação legislativa. A Lei 12.875 aparece em norma.tsv como vigente sem nota.
  - decisão (ADI 4430): «inconstitucionalidade da expressão “e representação na Câmara dos Deputados”, contida no § 2º do artigo 47, da Lei nº 9.504/1997; dar interpretação conforme à Constituição Federal ao inciso II do § 2º do artigo 47 da mesa lei, para assegurar aos partidos novos, criados após a realização de eleições para a Câmara dos Deputados, …»
  - lei posterior (LEI-12875-2013): «devem ser somados exclusivamente os votos dos partidos fundidos ou incorporados obtidos na última eleição geral para a Câmara dos Deputados, para efeito da distribuição dos recursos do Fundo Partidário e do acesso gratuito ao rádio e à televisão. ..................................................................................…»
  - STF depois (ADI 5105): «SUPERAÇÃO LEGISLATIVA DA JURISPRUDÊNCIA PELO CONSTITUINTE REFORMADOR OU PELO LEGISLADOR ORDINÁRIO. POSSIBILIDADE DE AS INSTÂNCIAS POLÍTICAS AUTOCORRIGIREM-SE. NECESSIDADE DE A CORTE ENFRENTAR A DISCUSSÃO JURÍDICA SUB JUDICE À LUZ DE NOVOS FUNDAMENTOS. PLURALISMO DOS INTÉRPRETES DA LEI FUNDAMENTAL. DIREITO CONSTITUCIONAL FORA DA…»
  - STF depois (ADI 5105): «declarar a inconstitucionalidade dos artigos 1º e 2º da Lei nº 12.875, de 30 de outubro de 2013, vencidos os Ministros Edson Fachin, Teori Zavascki, Gilmar Mendes, Celso de Mello e Ricardo Lewandowski (Presidente). Plenário, 01.10.2015.»
- **Contribuição sobre autônomos e administradores.** A ADI 1102 tirou 'empresários' e 'autônomos' da base da contribuição sobre a folha; a EC 20/1998 incluiu no art. 195 os rendimentos pagos a quem presta serviço sem vínculo, e a Lei 9.876/1999 voltou a tributá-los.
  - decisão (ADI 1102): «EXPRESSÕES "EMPRESARIOS" E "AUTONOMOS" CONTIDAS NO INC.I DO ART. 22 DA LEI N. 8.212/91. PEDIDO PREJUDICADO QUANTO AS EXPRESSÕES "AUTONOMOS E ADMINISTRADORES" CONTIDAS NO INC. I DO ART. 3. DA LEI N. 7.787/89. 1. O inciso I do art. 22 da Lei n. 8.212, de 25.07.91, derrogou o inciso I do art. 3. da Lei n. 7.787, de 30.06.89, porqu…»
  - emenda (EC 20): «Modifica o sistema de previdência social, estabelece normas de transição e dá outras providências.»
  - texto na CF (CF): «a) a folha de salários e demais rendimentos do trabalho pagos ou creditados, a qualquer título, à pessoa física que lhe preste serviço, mesmo sem vínculo empregatício; b) a receita ou o faturamento; c) o lucro; II – do trabalhador e dos demais segurados da previdência social, podendo ser adotadas alíquotas progressivas de acord…»
  - lei posterior (LEI-8212-1991): «III - vinte por cento sobre o total das remunerações pagas ou creditadas a qualquer título, no decorrer do mês, aos segurados contribuintes individuais que lhe prestem serviços; (Inciso com redação dada pela Lei nº 9.876, de 26/11/1999) IV - quinze por cento sobre o valor bruto da nota fiscal ou fatura de prestação de serviços,…»
- **Contribuição da agroindústria.** A ADI 1103 derrubou a contribuição sobre o valor estimado da produção agrícola própria (base fora do art. 195, I). Depois da EC 20/1998 (receita ou faturamento), a Lei 10.256/2001 tributou a agroindústria sobre a receita bruta: o mesmo contribuinte, com base agora prevista.
  - decisão (ADI 1103): «TENDO POR BASE DE CÁLCULO O VALOR ESTIMADO DA PRODUÇÃO AGRÍCOLA PRÓPRIA, CONSIDERADO O SEU PREÇO DE MERCADO. DUPLA INCONSTITUCIONALIDADE (CF, art. 195, I E SEU § 4º) PRELIMINAR: PERTINÊNCIA TEMÁTICA. 1. Preliminar: ação direta conhecida em parte, quanto ao § 2º do art. 25 da Lei nº 8.870/94; não conhecida quanto ao caput do mes…»
  - lei posterior (LEI-8212-1991): «Art. 22-A. A contribuição devida pela agroindústria, definida, para os efeitos desta Lei, como sendo o produtor rural pessoa jurídica cuja atividade econômica seja a industrialização de produção própria ou de produção própria e adquirida de terceiros, incidente sobre o valor da receita bruta proveniente da comercialização da pr…»
- **Criação irregular de municípios.** A ADI 2240 julgou inconstitucional a criação de Luís Eduardo Magalhães (BA), sem pronunciar nulidade por 24 meses; a EC 57/2008 convalidou os municípios criados até 2006. Depois o STF limitou o alcance da convalidação (ADI 2921, 2017).
  - decisão (ADI 2240): «julgou procedente a ação direta, e, por maioria, ao não pronunciar a nulidade do ato impugnado, manteve sua vigência pelo prazo de 24 (vinte e quatro) meses até que o legislador estadual estabeleça novo regramento, nos termos do voto reajustado do Senhor Ministro Eros Grau (Relator) e do voto-vista do Senhor Ministro Gilmar Men…»
  - emenda (EC 57): «Acrescenta artigo ao Ato das Disposições Constitucionais Transitórias para convalidar os atos de criação, fusão, incorporação e desmembramento de Municípios.»
  - texto no ADCT (ADCT): «Art. 96. Ficam convalidados os atos de criação, fusão, incorporação e desmembramento de Municípios, cuja lei tenha sido publicada até 31 de dezembro de 2006, atendidos os requisitos estabelecidos na legislação do respectivo Estado à época de sua criação. Art. 97. Até que seja editada a lei complementar de que trata o § 15 do ar…»
  - STF depois (ADI 2921): «Ausência de convalidação pela Emenda Constitucional nº 57/2008. Lei nº 2.497, de 28 de dezembro de 1995, do Estado do Rio de Janeiro. Controle de norma de direito pré-constitucional por ação direta. Impossibilidade. Não conhecimento. Ação da qual se conhece parcialmente e a qual se julga parcialmente procedente. 1. A Lei nº 3.1…»
- **Precatórios: compensação com dívida ativa.** A ADI 4357 (2013) derrubou a compensação de precatórios com débitos do credor criada pela EC 62/2009 (art. 100, § 9º); a EC 113/2021 voltou a prever o encontro de contas no mesmo § 9º; a ADI 7047 (2023) derrubou de novo. O texto do Senado ainda mostra o § 9º vigente sem nota (questão 5).
  - decisão (ADI 4357): «INCONSTITUCIONALIDADE DA SISTEMÁTICA DE COMPENSAÇÃO DE DÉBITOS INSCRITOS EM PRECATÓRIOS EM PROVEITO EXCLUSIVO DA FAZENDA PÚBLICA. EMBARAÇO À EFETIVIDADE DA JURISDIÇÃO (CF, ART. 5º, XXXV), DESRESPEITO À COISA JULGADA MATERIAL (CF, ART. 5º XXXVI), OFENSA À SEPARAÇÃO DOS PODERES (CF, ART. 2º) E ULTRAJE À ISONOMIA ENTRE O ESTADO E …»
  - emenda (EC 113): «Altera a Constituição Federal e o Ato das Disposições Constitucionais Transitórias para estabelecer o novo regime de pagamentos de precatórios, modificar normas relativas ao Novo Regime Fiscal e autorizar o parcelamento de débitos previdenciários dos Municípios; e dá outras providências.»
  - texto na CF (CF): «§ 9º Sem que haja interrupção no pagamento do precatório e mediante comunicação da Fazenda Pública ao Tribunal, o valor correspondente aos eventuais débitos inscritos em dívida ativa contra o credor do requisitório e seus substituídos deverá ser depositado à conta do juízo responsável pela ação de cobrança, que decidirá pelo se…»
  - STF depois (ADI 7047): «declarar a inconstitucionalidade dos arts. 100, § 9º, da Constituição Federal, e 101, § 5º, do ADCT, com redação estabelecida pelo art. 1º da EC 113/21, bem como dar interpretação conforme a Constituição ao art. 100, § 11, da Constituição, com redação da EC 113/21, para excluir a expressão “com auto aplicabilidade para a União”…»
- **Número de vereadores.** O RE 197.917 (2004), que reduziu vereadores por proporcionalidade, não está na base e não foi conferido. A EC 58/2009 fixou novas faixas; o STF derrubou só a retroação à eleição de 2008 (ADI 4307).
  - emenda (EC 58): «Altera a redação do inciso IV do caput do art. 29 e do art. 29-A da Constituição Federal, tratando das disposições relativas à recomposição das Câmaras Municipais.»
  - STF depois (ADI 4307): «RETROAÇÃO DE EFEITOS À ELEIÇÃO DE 2008 (ART. 3º, INC. I). POSSE DE NOVOS VEREADORES: IMPOSSIBILIDADE. ALTERAÇÃO DO RESULTADO DE PROCESSO ELEITORAL ENCERRADO: INCONSTITUCIONALIDADE. CONTRARIEDADE AO ART. 16 DA CONSTITUIÇÃO DA REPÚBLICA. AÇÃO JULGADA PROCEDENTE. 1. Cabimento de ação direta de inconstitucionalidade para questionar…»
- **Piso nacional da enfermagem.** A cautelar suspendeu a Lei 14.434/2022 até que se esclarecessem os impactos sobre as finanças de Estados e Municípios e sobre o emprego; a EC 127/2022 pôs a assistência financeira da União. Não reedita nem inverte: responde ao fundamento da decisão.
  - decisão (ADI 7222 MC-Ref): «suspender os efeitos da Lei nº 14.434/2022, até que sejam esclarecidos os seus impactos sobre: (i) a situação financeira de Estados e Municípios, em razão dos riscos para a sua solvabilidade. Intimem-se, para tal fim, o Ministério da Economia; os vinte e seis Estados-membros e o Distrito Federal; e a Confederação Nacional de Mu…»
  - emenda (EC 127): «Altera a Constituição Federal e o Ato das Disposições Constitucionais Transitórias para estabelecer que compete à União prestar assistência financeira complementar aos Estados, ao Distrito Federal e aos Municípios e às entidades filantrópicas, para o cumprimento dos pisos salariais profissionais nacionais para o enfermeiro, o t…»
- **Recursos do fundo partidário para mulheres.** A ADI 5617 equiparou os recursos para candidatas ao piso de 30% de candidaturas. A EC 117/2022 pôs os 30% na Constituição. O texto integral da EC (que também trata de sanções a partidos) não foi lido; só a ementa.
  - decisão (ADI 5617): «declarar a inconstitucionalidade da expressão “três”, contida no art. 9º da Lei 13.165/2015, eliminando o limite temporal até agora fixado; ii) dar interpretação conforme à Constituição ao art. 9º da Lei 13.165/2015 de modo a (a) equiparar o patamar legal mínimo de candidaturas femininas (hoje o do art. 10, § 3º, da Lei 9.504/1…»
  - emenda (EC 117): «Altera o art. 17 da Constituição Federal para impor aos partidos políticos a aplicação de recursos do fundo partidário na promoção e difusão da participação política das mulheres, bem como a aplicação de recursos desse fundo e do Fundo Especial de Financiamento de Campanha e a divisão do tempo de propaganda gratuita no rádio e …»

Dos 10 casos de superação, 3 foram por lei (marco temporal das terras indígenas: derrubada a expressão do marco temporal, foro por prerrogativa de ex-autoridades: lei derrubada, novos partidos: fundo partidário e propaganda: lei derrubada) e 7 por emenda constitucional (vaquejada: EC mantida, lei com interpretação conforme, contribuição previdenciária de inativos: EC mantida, salvo percentuais, cláusula de barreira: sem julgamento na base, contribuição sobre autônomos e administradores: sem julgamento na base, criação irregular de municípios: EC aplicada, com alcance limitado, precatórios: compensação com dívida ativa: derrubada de novo, número de vereadores: derrubada só a retroação). Nesta lista, a reação por lei ordinária caiu sempre que foi julgada; a por emenda que mudou o parâmetro foi mantida quando julgada, e a que só reeditou o texto anulado (precatórios) caiu de novo.

**1.2 Busca sistemática.** Universo: 189 decisões que anularam dispositivo federal em `decisoes.tsv` (gerador A) e 216 acórdãos que derrubaram ou suspenderam norma federal, lidos da ata (gerador B).

- **A — mesmo dispositivo alterado depois** (ficha do Senado, `vides`): 95 candidatos. Rótulos: nao-rotulado 53, adequacao 17, sem-relacao 11, nao-lido 10, nao-verificavel 2, superacao 1, reedicao-corrigida 1. Superação ou reedição entre os lidos: 2 de 30 (precisão 7%, IC 2%–21%). O que mais aparece é o legislador revogando o que o STF anulou (adequação) ou mexendo em outra parte do mesmo artigo.
- **B — ementa mais parecida** (TF-IDF, cosseno ≥ 0,20, até 15 anos depois, lei, LC ou EC): 32 candidatos. Rótulos: mesmo-tema 16, sem-relacao 11, adequacao 4, reedicao-corrigida 1. Superação ou reedição: 1 de 32 (precisão 3%, IC 1%–16%). A ementa do acórdão e a da lei falam línguas diferentes; o gerador acha o mesmo assunto, quase nunca a reação.
- Nenhum dos dois geradores achou os casos conhecidos que passaram por emenda constitucional sem tocar o mesmo dispositivo (vaquejada, inativos, cláusula de barreira, municípios): a superação quase sempre muda o parâmetro ou cria outro dispositivo. Por isso a lista de 1.1 foi montada por conhecimento prévio e conferida, e a busca automática serve para medir o quanto ela falha, não para substituí-la. Lista completa em `superacao_candidatos.tsv`.

## 2. A mesma lei em vários estados e municípios

As 1884 decisões sobre normas estaduais, distritais e municipais foram agrupadas por palavras-chave na ementa e na decisão (36 temas, em ordem do mais específico ao mais amplo; o primeiro que casa vale). TF-IDF dá os termos que explicam cada grupo e uma checagem de coerência (o centróide mais próximo de cada decisão é o do próprio tema?). Conferência manual: numa amostra de 60 decisões (semente fixa), 6 legíveis, o tema atribuído bate com a leitura em 3 (50%, IC 19%–81%); os erros ficam nos temas amplos (tributos, magistratura, remuneração). Nos temas de ideia específica, todas as decisões que derrubaram lei foram lidas; 3 não eram a ideia e saíram do tema. Contamos só as decisões que derrubaram, suspenderam ou não recepcionaram a norma (interpretação conforme fica fora).

**Ideias específicas copiadas** ("leis depois": leis editadas depois da primeira derrubada do mesmo tema, pela data completa quando a decisão a traz, senão pelo ano; leis do mesmo ano sem data completa ficam à parte):

| Tema | Leis derrubadas | UFs | Municípios | Anos das leis | Decisões | Primeira derrubada | Leis depois | Parâmetro CF mais citado |
|---|---:|---:|---|---|---|---|---:|---|
| Porte e posse de armas | 33 | 18 | — | 1991–2023 | 2005–2025 | ADI 3258 (2005-04-06) | 19 de 33 (+2 no mesmo ano, sem data) | art.21 (33) |
| Crimes de responsabilidade definidos pelo Estado (SV 46) | 27 | 19 | — | 1989–2020 | 1989–2025 | ADI 111 MC (1989-10-25) | 10 de 27 (+17 no mesmo ano, sem data) | art.22 (25) |
| Pensão ou benefício vitalício a ex-governador, ex-prefeito, ex-vereador e dependentes | 18 | 11 | 4 | 1963–2014 | 2018–2024 | ADI 4544 (2018-06-13) | 0 de 18 | art.37 (13) |
| Uso de depósitos judiciais pelo Estado | 19 | 17 | — | 1999–2019 | 2019–2023 | ADI 5455 (2019-11-20) | 0 de 19 (+1 no mesmo ano, sem data) | art.22 (16) |
| Proibição de linguagem neutra | 13 | 8 | 9 | 2021–2023 | 2023–2026 | ADI 7019 (2023-02-13) | 1 de 13 (+5 no mesmo ano, sem data) | art.13 (12) |
| Escola sem partido / 'ideologia de gênero' nas escolas | 9 | 6 | 6 | 2014–2018 | 2020–2026 | ADPF 457 (2020-04-27) | 0 de 9 | art.1 (10) |
| Autorização prévia da Assembleia para atos do governador (viagem, processo, convênios) | 8 | 7 | — | 1989–2004 | 2002–2026 | ADI 703 (2002-08-28) | 1 de 8 | art.2 (4) |
| Bíblia / religião oficial em lei | 5 | 5 | — | 1989–2010 | 2018–2025 | ADI 5257 (2018-09-20) | 0 de 5 | art.19 (6) |
| Preço ou gratuidade de estacionamento privado | 5 | 4 | — | 2005–2018 | 2016–2021 | ADI 4862 (2016-08-18) | 2 de 5 | art.1 (4) |
| Eleição, reeleição ou antecipação da eleição da Mesa da Assembleia | 4 | 3 | — | 1992–2023 | 1997–2025 | ADI 793 (1997-04-03) | 3 de 4 | art.57 (4) |
| Loterias e bingos estaduais | 3 | 3 | — | 1999–2003 | 2005–2017 | ADI 2948 (2005-03-03) | 0 de 3 | art.22 (3) |
| Vaquejada, rinhas e práticas com animais | 2 | 2 | — | 1998–2013 | 2011–2016 | ADI 1856 (2011-05-26) | 1 de 2 | art.225 (2) |

**Áreas amplas** (competência da União, regras de servidores):

| Tema | Leis derrubadas | UFs | Anos das decisões | Leis depois da 1ª derrubada | Parâmetros CF | Coerência TF-IDF |
|---|---:|---:|---|---:|---|---|
| Magistratura e organização judiciária | 136 | 26 | 1991–2026 | 89 de 130 | art.93 (46), art.96 (40), art.37 (36), art.5 (30) | 49/152 |
| Outros tributos, taxas, custas e emolumentos | 116 | 28 | 1993–2026 | 71 de 115 | art.24 (56), art.155 (40), art.146 (35), art.5 (23) | 41/141 |
| Remuneração, vinculação e teto | 95 | 25 | 1991–2026 | 58 de 90 | art.37 (51), art.61 (36), art.25 (25), art.39 (21) | 35/106 |
| Organização administrativa e servidores (outros) | 91 | 23 | 1991–2025 | 63 de 91 | art.18 (29), art.30 (27), art.22 (26), art.24 (20) | 28/107 |
| Tribunais de Contas | 91 | 25 | 1989–2026 | 58 de 88 | art.75 (58), art.73 (55), art.37 (29), art.96 (27) | 88/111 |
| Polícias e segurança pública | 87 | 24 | 1990–2026 | 75 de 84 | art.144 (40), art.37 (36), art.61 (32), art.25 (26) | 48/109 |
| Trânsito e transporte | 87 | 24 | 1989–2026 | 84 de 87 | art.22 (66), art.24 (20), art.103 (16), art.5 (13) | 61/93 |
| Sem tema pelas palavras-chave | 84 | 24 | 1990–2026 | 55 de 84 | art.22 (42), art.24 (35), art.1 (20), art.21 (19) |  |
| Ministério Público | 74 | 24 | 1990–2026 | 56 de 73 | art.128 (46), art.127 (40), art.61 (32), art.129 (29) | 66/91 |
| Concurso público e provimento derivado | 71 | 24 | 1992–2026 | 41 de 69 | art.37 (65), art.61 (12), art.103 (11), art.5 (10) | 62/78 |
| Telecomunicações (competência privativa da União) | 73 | 20 | 2003–2026 | 56 de 71 | art.22 (60), art.21 (59), art.24 (47), art.175 (37) | 59/76 |
| Advocacia pública e consultoria jurídica | 62 | 21 | 1994–2026 | 44 de 62 | art.132 (38), art.37 (28), art.103 (24), art.61 (23) | 78/102 |
| Previdência de servidores | 56 | 23 | 1990–2025 | 36 de 55 | art.40 (25), art.61 (20), art.24 (12), art.37 (12) | 22/58 |
| Processo legislativo (iniciativa, emenda parlamentar) | 54 | 20 | 1991–2026 | 39 de 52 | art.61 (38), art.2 (20), art.84 (12), art.25 (9) | 44/54 |
| Bancos, crédito, seguros e planos de saúde | 46 | 17 | 2001–2026 | 40 de 44 | art.22 (40), art.24 (32), art.103 (20), art.5 (18) | 36/48 |
| Direito do trabalho e piso salarial | 42 | 15 | 1993–2026 | 34 de 41 | art.22 (34), art.21 (15), art.24 (15), art.1 (13) | 34/49 |
| Educação (outros) | 35 | 19 | 1998–2026 | 32 de 35 | art.22 (21), art.24 (21), art.5 (15), art.1 (12) | 4/37 |
| Benefício fiscal de ICMS sem convênio (guerra fiscal) | 33 | 19 | 2001–2026 | 21 de 32 | art.155 (28), art.150 (19), art.103 (14), art.170 (9) | 34/36 |
| Meio ambiente, mineração e águas | 31 | 17 | 2001–2025 | 21 de 31 | art.24 (23), art.225 (23), art.22 (19), art.23 (15) | 22/35 |
| Energia elétrica e gás (concessão federal) | 29 | 17 | 2015–2026 | 15 de 29 | art.22 (22), art.24 (19), art.175 (18), art.21 (17) | 32/33 |
| Defensoria Pública | 22 | 13 | 1999–2025 | 16 de 22 | art.134 (20), art.5 (16), art.24 (14), art.61 (12) | 24/25 |
| Processo e direito penal | 18 | 12 | 1992–2026 | 13 de 18 | art.22 (14), art.24 (7), art.27 (4), art.86 (4) | 13/19 |
| Saúde (outros) | 18 | 9 | 1997–2026 | 14 de 17 | art.24 (9), art.22 (7), art.61 (7), art.103 (7) | 11/18 |
| Cargos em comissão | 12 | 10 | 1993–2025 | 6 de 12 | art.37 (9), art.61 (6), art.84 (3), art.25 (2) | 15/16 |
| Precatórios e RPV | 9 | 6 | 1994–2026 | 4 de 6 | art.100 (9), art.167 (3), art.2 (2), art.22 (2) | 16/16 |

Leitura: armas é o caso mais claro de insistência — leis estaduais dando porte de arma a categorias (procuradores, agentes socioeducativos, vigilantes, atiradores) continuaram sendo aprovadas depois de 2005 e caíram em série em 2022–2024. Crimes de responsabilidade e convocação de autoridades nas constituições estaduais caíram desde 1989, mas a maioria das normas é o texto de 1989, derrubado décadas depois (o "depois" baixo mostra isso). Linguagem neutra e gênero nas escolas são ondas curtas: as leis são de 2014–2023 e caíram de 2020 em diante, quase todas aprovadas antes da primeira decisão. Pensões a ex-governadores e uso de depósitos judiciais também são leis antigas derrubadas em lote. Os anos das leis vêm do número citado na decisão (constituições estaduais sem emenda contam como 1989); quando não há ano a lei fica fora da conta.

## 3. Projetos na Câmara

Busca na API da Câmara por palavras de cada tema, só PL, PLP e PEC apresentados depois da decisão (mais alguns projetos conhecidos, marcados), filtro pela ementa e leitura da ementa e da indexação. O texto integral não foi lido; onde a ementa e a indexação não bastam o projeto fica "incerto".

| Tema | Decisão | Projetos achados | Invertem ou reapresentam | Mesma ideia, na esfera da União | Não | Incertos | Outro assunto |
|---|---|---:|---:|---:|---:|---:|---:|
| vaquejada | ADI 4983 | 31 | 8 | 0 | 22 | 0 | 1 |
| marco temporal | RE 1.017.365 (data externa, não conferida: 2023-09-21) | 13 | 1 | 0 | 7 | 5 | 0 |
| doação de pessoa jurídica a campanha | ADI 4650 | 4 | 3 | 0 | 0 | 0 | 1 |
| escola sem partido / gênero na escola | ADPF 457 | 24 | 5 | 0 | 9 | 0 | 10 |
| linguagem neutra | ADI 7019 | 13 | 0 | 11 | 2 | 0 | 0 |
| prisão após segunda instância | ADC 43 | 11 | 7 | 0 | 1 | 1 | 2 |
| união e casamento homoafetivos | ADI 4277 | 17 | 2 | 0 | 13 | 0 | 2 |
| porte de drogas para consumo | RE 635.659 (fora da base; data externa, não conferida: 2024-06-26) | 11 | 1 | 0 | 2 | 1 | 7 |
| amianto | ADI 3937 | 3 | 0 | 0 | 3 | 0 | 0 |

Os que invertem ou reapresentam:

- PL 207/2020 (2020-02-06, Kim Kataguiri, UNIÃO) — doação de pessoa jurídica a campanha, ADI 4650: «Altera a Lei nº 9.504, de 30 de setembro de 1997 (Lei das Eleições), para autorizar a doação eleitoral de pessoas jurídicas, nos termos estabelecidos.». «autorizar a doação eleitoral de pessoas jurídicas». Situação: Tramitando em Conjunto.
- PL 3529/2020 (2020-06-26, Marcelo Moraes, PRD) — doação de pessoa jurídica a campanha, ADI 4650: «Altera a Lei nº 9.504, de 30 de setembro de 1997, para extinguir o Fundo Especial de Financiamento de Campanha (FEFC) público e para permitir doações e contribuições de pessoas jurídicas a campanhas e». «permitir doações e contribuições de pessoas jurídicas a campanhas eleitorais». Situação: Tramitando em Conjunto.
- PL 6528/2019 (2019-12-17, Lucas Redecker, PSDB) — doação de pessoa jurídica a campanha, ADI 4650: «Altera a Lei nº 9.504, de 30 de setembro de 1997 (Lei das Eleições) para dispor sobre a extinção do Fundo Especial de Financiamento de Campanha e autorizar a doação eleitoral de pessoas jurídicas, nos». «autorizar a doação eleitoral de pessoas jurídicas». Situação: Tramitando em Conjunto.
- PL 1176/2022 (2022-05-10, David Soares, UNIÃO) — escola sem partido / gênero na escola, ADPF 457: «Altera a Lei nº 9.394 de 20 de dezembro de 1996, Lei de Base e Diretrizes da Educação Nacional, para dispor sobre a proibição do ensino sobre orientação sexual identidade de gênero nas escolas.». «proibição do ensino sobre orientação sexual identidade de gênero nas escolas». Situação: Tramitando em Conjunto.
- PL 4520/2021 (2021-12-16, Dr. Jaziel, PL) — escola sem partido / gênero na escola, ADPF 457: «Criminaliza a conduta de quem ministra conteúdo nas dependências dos estabelecimentos de ensino relacionado a ideologia de gênero.». criminaliza conteúdo de «ideologia de gênero» nas escolas. Situação: Tramitando em Conjunto.
- PL 4546/2023 (2023-09-19, Olival Marques, MDB) — escola sem partido / gênero na escola, ADPF 457: «Proíbe o ensino de determinados conteúdos relacionados a questões de gênero nas escolas públicas e privadas.». «Proíbe o ensino de determinados conteúdos relacionados a questões de gênero». Situação: Tramitando em Conjunto.
- PL 4893/2020 (2020-10-13, Léo Motta, UNIÃO) — escola sem partido / gênero na escola, ADPF 457: «Tipifica como crime a conduta de quem, nas dependências das instituições da rede municipal, estadual e federal de ensino, adote, divulgue, realize, ou organize política de ensino, currículo escolar, d». tipifica como crime política de ensino sobre gênero. Situação: Tramitando em Conjunto.
- PL 772/2024 (2024-03-14, Felipe Saliba, PRD) — escola sem partido / gênero na escola, ADPF 457: «Proíbe a divulgação da ideologia de gênero em estabelecimentos públicos e privados de ensino.». «Proíbe a divulgação da ideologia de gênero em estabelecimentos ... de ensino». Situação: Tramitando em Conjunto.
- PEC 48/2023 (2025-12-10, Senado Federal - Dr. Hiran) — marco temporal, RE 1.017.365 (data externa, não conferida: 2023-09-21): «Altera o art. 231 da Constituição Federal para dispor sobre a demarcação das terras tradicionalmente ocupadas pelos povos indígenas.». indexação da Câmara: «Marco temporal da ocupação». Situação: Aguardando Designação de Relator(a).
- PEC 45/2023 (2024-04-18, Senado Federal - Rodrigo Pacheco) — porte de drogas para consumo, RE 635.659 (fora da base; data externa, não conferida: 2024-06-26): «Altera o art. 5º da Constituição Federal, para prever como mandado de criminalização a posse e o porte de entorpecentes e drogas afins sem autorização ou em desacordo com determinação legal ou regulam». criminaliza posse e porte para consumo; chegou à Câmara antes do fim do julgamento do RE. Situação: Aguardando Constituição de Comissão Temporária.
- PL 4828/2026 (2026-07-29, Sergio Souza, MDB) — prisão após segunda instância, ADC 43: «Altera a Lei nº 8.072, de 25 de julho de 1990, Lei de Crimes Hediondos, para dispor sobre a execução da pena após acórdão condenatório em segundo grau.». hediondos: execução após acórdão de segundo grau. Situação: Aguardando Designação de Relator(a).
- PL 5932/2019 (2019-11-08, Gilson Marques, NOVO) — prisão após segunda instância, ADC 43: «Altera o art. 283 do Decreto-Lei 3.689, de 03 de outubro de 1941, Código de Processo Penal, para autorizar a execução provisória da pena de prisão aos réus com condenação criminal confirmada por órgão». execução provisória após segundo grau. Situação: Tramitando em Conjunto.
- PL 5936/2019 (2019-11-11, Eli Borges, SOLIDARIEDADE) — prisão após segunda instância, ADC 43: «Altera o artigo 283 do Decreto Lei nº 3.689/1941, o Código de Processo Penal, para permitir a prisão após a segunda instância no caso de decisão condenatória proferida por órgão colegiado». idem. Situação: Tramitando em Conjunto.
- PL 5940/2019 (2019-11-11, José Medeiros, PODE) — prisão após segunda instância, ADC 43: «Altera o Decreto-lei nº 3.689, de 3 de outubro de 1941 (Código de Processo Penal), para autorizar a prisão após sentença penal condenatória em segundo grau de jurisdição.». idem. Situação: Tramitando em Conjunto.
- PL 5972/2019 (2019-11-12, Dr. Jaziel, PL) — prisão após segunda instância, ADC 43: «Altera o Decreto-lei nº 3.689, de 3 de outubro de 1941 (Código de Processo Penal), para autorizar a prisão após sentença penal condenatória em segundo grau de jurisdição.». idem. Situação: Tramitando em Conjunto.
- PL 5973/2019 (2019-11-12, Pastor Eurico, PRD) — prisão após segunda instância, ADC 43: «Dispõe sobre prisão decorrente de sentença penal condenatória em segundo grau de jurisdição.». idem. Situação: Tramitando em Conjunto.
- PL 6061/2019 (2019-11-19, Subtenente Gonzaga, PDT) — prisão após segunda instância, ADC 43: «Inclui artigo 6º-A ao Decreto-Lei n. 4.657, de 4 de setembro de 1942 para definir o conceito de trânsito em julgado para fins de execução da pena.». indexação: trânsito em julgado para execução, «segunda instância». Situação: Tramitando em Conjunto.
- PL 5167/2009 (2009-05-05, Capitão Assumção, PSB) — união e casamento homoafetivos, ADI 4277: «Altera o art. 1.521 da Lei nº 10.406, de 10 de janeiro de 2002, que institui o Código Civil.». indexação: nenhuma relação entre pessoas do mesmo sexo equipara-se a casamento; anterior à ADI 4277. Situação: Tramitando em Conjunto.
- PL 620/2015 (2015-03-06, Júlia Marinho, PODE) — união e casamento homoafetivos, ADI 4277: «Altera a Lei nº 8.069, de 13 de julho de 1990 - Estatuto da Criança e do Adolescente, para vedar a adoção conjunta por casal homoafetivo.». «vedar a adoção conjunta por casal homoafetivo». Situação: Tramitando em Conjunto.
- PEC 269/2016 (2016-10-18, João Fernando Coutinho, PSB) — vaquejada, ADI 4983: «Acrescenta parágrafo § 4º ao art. 215 da Constituição Federal, para preservar rodeios e vaquejadas, e expressões artístico-culturais decorrentes, como patrimônio cultural imaterial brasileiro, assegur». preservar rodeios e vaquejadas, antes da EC 96. Situação: Devolvida ao(à) Autor(a).
- PEC 270/2016 (2016-10-24, João Fernando Coutinho, PSB) — vaquejada, ADI 4983: «Acrescenta o parágrafo § 4º ao art. 215 da Constituição Federal, para preservar rodeios e vaquejadas e expressões artístico-culturais decorrentes, como patrimônio cultural imaterial brasileiro, assegu». idem. Situação: Arquivada.
- PEC 304/2017 (2017-02-15, Senado Federal - Otto Alencar) — vaquejada, ADI 4983: «Acrescenta § 7° ao art. 225 da Constituição Federal para determinar que práticas desportivas que utilizem animais não são consideradas cruéis, nas condições que especifica.». virou a EC 96/2017. Situação: Transformado em Norma Jurídica.
- PL 6298/2016 (2016-10-11, João Daniel, PT) — vaquejada, ADI 4983: «Dispõe sobre a vaquejada e a corrida de jegue como atividades culturais e dá outras providências.». vaquejada como atividade cultural, antes da EC 96. Situação: Arquivada.
- PL 6372/2016 (2016-10-24, Vitor Valim, MDB) — vaquejada, ADI 4983: «Regulamenta a Vaquejada como prática esportiva e cultural em todo o território Nacional e dá outras providências.». regulamenta a vaquejada, antes da EC 96. Situação: Arquivada.
- PL 6373/2016 (2016-10-24, Arthur Oliveira Maia, CIDADANIA) — vaquejada, ADI 4983: «Eleva a Vaquejada, bem como suas respectivas expressões artístico-culturais, à condição de manifestação cultural nacional e de patrimônio cultural imaterial, e a regulamenta como prática esportiva for». idem. Situação: Arquivada.
- PL 6418/2016 (2016-10-26, Marinaldo Rosendo, PSB) — vaquejada, ADI 4983: «Regulamenta a vaquejada como atividade desportiva e cultural em todo o território Nacional.». idem. Situação: Arquivada.
- PL 6505/2016 (2016-11-17, Maia Filho, PP) — vaquejada, ADI 4983: «Dispõe sobre a prática da vaquejada e dá outras providências.». idem. Situação: Arquivada.

Os projetos de linguagem neutra não contrariam a ADI 7019, que derrubou lei estadual só por competência da União: são federais e ficam na coluna "mesma ideia, na esfera da União". Podem esbarrar no fundamento material (liberdade de expressão) que o STF invocou em ADPFs posteriores contra leis municipais (1150, 1151, 1155, 1161, 1165), se for razão de decidir da maioria. Já os de gênero nas escolas batem também no fundamento material das ADPFs 457 e 461 (pluralismo, liberdade de ensinar).

**Projetos do site.** Dos 186 projetos de `static/dados.json`, 1 está entre os achados acima. Cruzando os dispositivos que os projetos do site alteram, revogam ou citam com as decisões do STF (`decisoes.tsv`, qualquer efeito): 17 toques (`projetos_site_stf.tsv`):

- PL 3220/2019 altera LEI-9472-1997 art.19/inc.XXXIII — ADI 1668 (2021-03-01, conforme): «dar interpretação conforme à Constituição da República, sem redução de texto, ao artigo 19, incisos IV e X, da Lei nº 9.472/1997, com o objetivo de fixar exeges»
- PL 3220/2019 altera LEI-9472-1997 art.19/inc.XXXIV — ADI 1668 (2021-03-01, conforme): «dar interpretação conforme à Constituição da República, sem redução de texto, ao artigo 19, incisos IV e X, da Lei nº 9.472/1997, com o objetivo de fixar exeges»
- PL 3220/2019 altera LEI-9472-1997 art.19/par.1 — ADI 1668 (2021-03-01, conforme): «dar interpretação conforme à Constituição da República, sem redução de texto, ao artigo 19, incisos IV e X, da Lei nº 9.472/1997, com o objetivo de fixar exeges»
- PL 3220/2019 altera LEI-9472-1997 art.19/par.2 — ADI 1668 (2021-03-01, conforme): «dar interpretação conforme à Constituição da República, sem redução de texto, ao artigo 19, incisos IV e X, da Lei nº 9.472/1997, com o objetivo de fixar exeges»
- PL 3220/2019 altera LEI-9472-1997 art.19/par.2/inc.I — ADI 1668 (2021-03-01, conforme): «dar interpretação conforme à Constituição da República, sem redução de texto, ao artigo 19, incisos IV e X, da Lei nº 9.472/1997, com o objetivo de fixar exeges»
- PL 3220/2019 altera LEI-9472-1997 art.19/par.2/inc.II — ADI 1668 (2021-03-01, conforme): «dar interpretação conforme à Constituição da República, sem redução de texto, ao artigo 19, incisos IV e X, da Lei nº 9.472/1997, com o objetivo de fixar exeges»
- PL 5847/2026 cita LE art.47 — ADI 5105 (2015-10-01, expressao): «declarar a inconstitucionalidade dos artigos 1º e 2º da Lei nº 12.875, de 30 de outubro de 2013, »
- PL 5848/2026 cita CC art.927 — ADI 6792 (2024-05-22, conforme): «dar interpretação conforme à Constituição aos arts. 186 e 927, caput, do Código Civil, para estabelecer que a responsabilidade civil do jornalista, no caso de d»
- PL 5848/2026 cita CC art.927 — ADI 7055 (2024-05-22, conforme): «dar interpretação conforme à Constituição aos arts. 186 e 927, caput, do Código Civil, para estabelecer que a responsabilidade civil do jornalista, no caso de d»
- PL 5864/2026 cita CC art.20/par.unico — ADI 4815 (2015-06-10, conforme): «dar interpretação conforme à Constituição aos artigos 20 e 21 do Código Civil, sem redução de texto, para, em consonância com os direitos fundamentais à liberda»
- PLP 299/2026 cita LCP-200-2023 art.3 — ADI 7641 (2025-04-14, conforme): «conferir interpretação conforme a Constituição ao art. 3º, caput e § 2º, da Lei Complementar nº 200/2023, »
- PLP 299/2026 cita LCP-200-2023 art.3/inc.I — ADI 7641 (2025-04-14, conforme): «conferir interpretação conforme a Constituição ao art. 3º, caput e § 2º, da Lei Complementar nº 200/2023, »
- PLP 299/2026 cita LEI-9430-1996 art.74 — ADI 4905 (2023-03-18, nula): «declarar a inconstitucionalidade do § 17 do art. 74 da Lei nº 9.430, de 27 de dezembro de 1996, incluído pela Lei nº 12.249, de 11 de junho de 2010, alterado pe»
- PL 5994/2026 cita CP art.25 — ADPF 779 (2023-08-01, conforme): «conferir interpretação conforme à Constituição aos arts. 23, inciso II, e 25, caput e parágrafo único, do Código Penal e ao art. 65 do Código de Processo Penal,»
- PL 5994/2026 cita CP art.25 — ADPF 779 (2023-08-01, conforme): «conferir interpretação conforme à Constituição aos arts. 23, inciso II, e 25, caput e parágrafo único, do Código Penal e ao art. 65 do Código de Processo Penal,»
- PL 6116/2026 cita CPP art.483 — ADPF 779 (2023-08-01, conforme): «conferir interpretação conforme à Constituição ao art. 483, III, § 2º, do Código de Processo Penal, para entender »
- PL 6116/2026 cita CPP art.483 — ADPF 779 (2023-08-01, conforme): «conferir interpretação conforme à Constituição ao art. 483, III, § 2º, do Código de Processo Penal, para entender »

## 4. Votos e partidos

No site há votos nominais em 17 votações, e nenhuma delas é de projeto ligado a estes temas. Os votos abaixo vêm da API da Câmara, para os projetos que invertem ou são incertos.

| Projeto | Votação | Data | Órgão | Descrição | Votos |
|---|---|---|---|---|---:|
| PL 490/2007 | 345311-279 | 2023-05-30 | PLEN | Mantido o texto. Sim: 290; não: 142; abstenção: 1; total: 433. | 434 |
| PL 490/2007 | 345311-276 | 2023-05-30 | PLEN | Mantido o texto. Sim: 288; não: 148; abstenção: 2; total: 438. | 439 |
| PL 490/2007 | 345311-270 | 2023-05-30 | PLEN | Aprovada a Subemenda Substitutiva Global ao Projeto de Lei nº 490, de 2007, adotada pelo r | 440 |
| PL 490/2007 | 345311-257 | 2023-05-30 | PLEN | Aprovado o Requerimento. Sim: 311; não: 137; abstenção: 1; total: 449. | 450 |
| PL 490/2007 | 345311-248 | 2023-05-30 | PLEN | Rejeitado o Requerimento. Sim: 123; não: 257; total: 380. | 381 |
| PL 490/2007 | 2362190-9 | 2023-05-24 | PLEN | Aprovado o Requerimento de Urgência (Art. 155 do RICD). Sim: 324; não: 131; abstenção: 1;  | 457 |
| PL 490/2007 | 345311-215 | 2021-06-29 | CCJC | Mantido o texto proposto pelo Relator. Resultado: Sim: 39; Não: 19.Total: 58. | 58 |
| PL 490/2007 | 345311-211 | 2021-06-29 | CCJC | Mantido o texto proposto pelo Relator: Resultado: Sim: 39; Não: 19. Total: 58. | 58 |
| PL 490/2007 | 345311-199 | 2021-06-29 | CCJC | Mantido o texto proposto pelo Relator: Resultado: Sim: 39; Não: 19. Total: 58. | 58 |
| PL 490/2007 | 345311-195 | 2021-06-29 | CCJC | Mantido o texto proposto pelo Relator: Resultado: Sim, 37; Não: 20 Total: 57. | 57 |
| PL 490/2007 | 345311-183 | 2021-06-29 | CCJC | Rejeitado. Resultado: Sim, 18; Não: 38. Total: 56. | 56 |
| PL 490/2007 | 345311-179 | 2021-06-23 | CCJC | Aprovado o Parecer, ressalvados os destaques. Resultado Final: Sim: 40; Não: 21; Abstenção | 61 |
| PL 490/2007 | 345311-175 | 2021-06-23 | CCJC | Aprovado o Requerimento de Encerramento de Discussão. Encerrada a discussão. Resultado Fin | 59 |
| PL 490/2007 | 345311-168 | 2021-06-23 | CCJC | Rejeitado o Requerimento de Retirada de Pauta. Resultado Final: Sim, 18; Não, 42; Abstençã | 60 |
| PL 490/2007 | 345311-160 | 2021-06-16 | CCJC | Rejeitado o Requerimento de Retirada de Pauta. Resultado Final: Sim, 29; Não, 36; Abstençã | 65 |
| PL 490/2007 | 345311-62 | 2008-07-02 | CAPADR | Aprovado o Parecer, apresentou voto em separado o Deputado Beto Faro. | 22 |
| PEC 45/2023 | 2428236-50 | 2024-06-12 | CCJC | Aprovado o Parecer com o seguinte resultado: 47 votos "Sim", 17 votos "Não". Quórum de vot | 64 |
| PEC 45/2023 | 2428236-36 | 2024-06-12 | CCJC | Rejeitado o Requerimento de Retirada de Pauta. Resultado: 16 votos "Sim", 25 votos "Não".  | 41 |
| PEC 45/2023 | 2428236-27 | 2024-06-04 | CCJC | Rejeitado o Requerimento de Retirada de Pauta. Resultado: 11 votos "Sim", 31 votos "Não".  | 42 |
| PEC 304/2017 | 2123843-93 | 2017-05-31 | PLEN | Aprovada, em segundo turno, a Proposta de Emenda à Constituição n° 304, de 2017. Sim: 373; | 430 |
| PEC 304/2017 | 2123843-66 | 2017-05-10 | PLEN | Aprovada, em primeiro turno, a Proposta de Emenda à Constituição nº 304, de 2017. Sim: 366 | 423 |
| PEC 304/2017 | 2123843-59 | 2017-05-10 | PLEN | Rejeitado o Requerimento. Sim: 36; não: 370; abstenção: 2; total: 408. | 409 |

**PEC 304/2017, votação 2123843-93 (2017-05-31, PLEN, Aprovada, em segundo turno, a Proposta de Emenda à Constituição n° 304).** Fração de Sim por partido (≥5 votos): PMDB 98% (n=54), PT 73% (n=45), PP 98% (n=41), PSDB 89% (n=37), PSB 97% (n=31), PR 97% (n=30), PSD 93% (n=29), DEM 100% (n=24), PRB 76% (n=21), PTB 100% (n=14), PDT 100% (n=14), SD 85% (n=13), PODE 91% (n=11), PCdoB 90% (n=10), PPS 44% (n=9), PSC 89% (n=9), PHS 83% (n=6), PSOL 0% (n=6); p = < 0,0001, p corrigido (Holm, 4 testes) = 0,0002.

**PEC 45/2023, votação 2428236-50 (2024-06-12, CCJC, Aprovado o Parecer com o seguinte resultado: 47 votos "Sim", 17 votos ).** Fração de Sim por partido (≥5 votos): PL 100% (n=13), UNIÃO 100% (n=10), PT 0% (n=7), PP 100% (n=6), MDB 100% (n=5), REPUBLICANOS 100% (n=5), PSD 100% (n=5); p = < 0,0001, p corrigido (Holm, 4 testes) = 0,0002.

**PL 490/2007, votação 345311-270 (2023-05-30, PLEN, Aprovada a Subemenda Substitutiva Global ao Projeto de Lei nº 490, de ).** Fração de Sim por partido (≥5 votos): PL 99% (n=83), PT 0% (n=65), UNIÃO 96% (n=50), PP 90% (n=41), REPUBLICANOS 89% (n=37), PSD 76% (n=33), MDB 73% (n=30), PSB 20% (n=15), PDT 7% (n=15), PSOL 0% (n=12), PSDB 83% (n=12), PODE 70% (n=10), AVANTE 57% (n=7), PV 17% (n=6), PCdoB 0% (n=6); p = < 0,0001, p corrigido (Holm, 4 testes) = 0,0002.

**Partido do autor.** Entre os 81 projetos de deputado rotulados (inverte sim ou não, fora linguagem neutra), a fração que inverte por partido está em `autores_partido.tsv`:

| Partido do 1º autor | Invertem | Não invertem | Fração (IC 95%) |
|---|---:|---:|---|
| PL | 2 | 16 | 11% (3%–33%) |
| MDB | 3 | 9 | 25% (9%–53%) |
| outros (<4 projetos) | 5 | 7 | 42% (19%–68%) |
| PT | 1 | 7 | 12% (2%–47%) |
| UNIÃO | 3 | 2 | 60% (23%–88%) |
| PRD | 3 | 2 | 60% (23%–88%) |
| PSOL | 0 | 5 | 0% (0%–43%) |
| PODE | 2 | 2 | 50% (15%–85%) |
| PSDB | 1 | 3 | 25% (5%–70%) |
| PSD | 0 | 4 | 0% (0%–49%) |
| PSB | 4 | 0 | 100% (51%–100%) |

Qui-quadrado por permutação, sem o tema linguagem neutra: p = 0,0057, p corrigido (Holm, 4 testes) = 0,0057. A amostra é pequena e escolhida por tema; a diferença diz quem apresenta esses projetos, não que um partido "desrespeita" o STF, e a base de projetos não é uma amostra de todos os projetos de cada partido.

## 5. Tempo desde a decisão

Até 2026-12-09: os 32 dispositivos anulados que o Senado mostra vigentes sem nota têm decisão de 1.3 a 35.0 anos atrás (mediana 3.5); as 27 remissões a dispositivo anulado, de 3.0 a 21.5 anos (mediana 9.3).

| Tipo | Norma | Dispositivo | Decisão | Anos | Projetos na Câmara que citam a lei | Que citam o artigo |
|---|---|---|---|---:|---:|---|
| vigente-sem-nota-original | LEI-8197-1991 | art.4/par.unico | ADI 571 MC (1991-11-28) | 35.0 | 0 | — |
| vigente-sem-nota | LEI-8177-1991 | art.29 | ADI 504 MC (1991-12-18) | 35.0 | 15 | — |
| vigente-sem-nota | LEI-8432-1992 | art.39 | ADI 771 MC (1992-08-26) | 34.3 | 2 | — |
| vigente-sem-nota-original | LEI-8625-1993 | art.49 | ADI 1274 (2002-09-11) | 24.2 | 7 | — |
| vigente-sem-nota | ADCT | art.75/par.3 | ADI 2031 (2002-10-03) | 24.2 | 4 | — |
| vigente-sem-nota | LEI-9649-1998 | art.58 | ADI 1717 (2002-11-07) | 24.1 | 1 | — |
| vigente-sem-nota | LEI-8870-1994 | art.19 | ADI 1074 (2007-03-28) | 19.7 | 0 | — |
| vigente-sem-nota | LEI-8906-1994 | art.24/par.3 | ADI 1194 (2009-05-20) | 17.6 | 0 | — |
| vigente-sem-nota-original | LEI-14230-2021 | art.3 | ADI 7042 (2022-08-31) | 4.3 | 1 | — |
| vigente-sem-nota | LEI-13109-2015 | art.3/par.1 | ADI 6603 (2022-09-14) | 4.2 | 0 | — |
| vigente-sem-nota | LEI-9696-1998 | art.4 | ADI 3428 (2023-03-01) | 3.8 | 0 | — |
| vigente-sem-nota-original | LCP-175-2020 | art.10 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota-original | LCP-175-2020 | art.13 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota-original | LCP-175-2020 | art.2 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota-original | LCP-175-2020 | art.3 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota-original | LCP-175-2020 | art.6 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota-original | LCP-175-2020 | art.9 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.6/par.2/inc.III | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.6/par.4 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.3/par.5 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.3/par.6 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.3/par.7 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.3/par.8 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.3/par.9/inc.III | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.3/par.10 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.3/par.11 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.3/par.12 | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | LCP-116-2003 | art.6/par.2/inc.IV | ADI 5835 (2023-06-05) | 3.5 | 0 | — |
| vigente-sem-nota | CF | art.100/par.9 | ADI 7047 (2023-12-01) | 3.0 | 0 | — |
| vigente-sem-nota | CF | art.100/par.9 | ADI 7064 (2023-12-01) | 3.0 | 0 | — |
| vigente-sem-nota | LEI-12844-2013 | art.39/par.4 | ADI 7273 (2025-03-24) | 1.7 | 0 | — |
| vigente-sem-nota | LEI-9096-1995 | art.11-A/par.3/inc.III | ADI 7021 (2025-08-06) | 1.3 | 0 | — |
| remissao-a-anulado | LEI-10522-2002 | art.18/inc.X | Res. SF 28/2005 (2005-06-21) | 21.5 | 0 | — |
| remissao-a-anulado | LEI-7300-1985 | art.1 | não recepcionada (ADPF 130) (2009-04-30) | 17.6 | 0 | — |
| remissao-a-anulado | CF | art.100/par.14 | ADI 7047 (2023-12-01) | 3.0 | 0 | — |
| remissao-a-anulado | LE | art.15/par.2 | ADI 2530 (2021-08-18) | 5.3 | 1 | — |
| remissao-a-anulado | ADCT | art.97/par.9/inc.II | ADI 7047 (2023-12-01) | 3.0 | 0 | — |
| remissao-a-anulado | DEL-207-1967 | art.1 | não recepcionada (ADPF 130) (2009-04-30) | 17.6 | 0 | — |
| remissao-a-anulado | LEI-9656-1998 | art.10/par.3 | ADI 1931 (2018-02-07) | 8.8 | 344 | PL 1567/2022: Altera o art. 10 da Lei n° 9.656, de 3 de junho de 1998, que dispõe sobre os planos e seguros privados de  |
| remissao-a-anulado | LEI-9656-1998 | art.15 | ADI 1931 (2018-02-07) | 8.8 | 344 | PL 601/2026: Acrescenta o art. 15-B à Lei nº 9.656, de 3 de junho de 1998.; PL 610/2026: Acrescenta os arts. 15-A e 15-B |
| remissao-a-anulado | LEI-9656-1998 | art.35/par.1 | ADI 1931 (2018-02-07) | 8.8 | 344 | PL 1629/2023: Inclui o art. 35-N na Lei nº 9.656, de 3 de junho de 1998, que dispõe sobre planos privados de assistência |
| remissao-a-anulado | LEI-9055-1995 | art.1/inc.II | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9055-1995 | art.1/inc.III | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9055-1995 | art.4 | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9055-1995 | art.5 | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9055-1995 | art.5/par.unico | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9055-1995 | art.6 | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9055-1995 | art.6/par.unico | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9055-1995 | art.7 | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9055-1995 | art.8 | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9055-1995 | art.9 | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9055-1995 | art.10 | ADI 3937 (2017-08-24) | 9.3 | 0 | — |
| remissao-a-anulado | LEI-9639-1998 | art.6/par.1 | Res. SF 15/2017 (2017-09-12) | 9.2 | 0 | — |
| remissao-a-anulado | LEI-9639-1998 | art.7/par.6 | Res. SF 15/2017 (2017-09-12) | 9.2 | 0 | — |
| remissao-a-anulado | LEI-8212-1991 | art.30/inc.I/ali.b | Res. SF 10/2016 (2016-03-30) | 10.7 | 0 | — |
| remissao-a-anulado | LEI-10233-2001 | art.78-C | ADI 5371 (2022-03-02) | 4.8 | 25 | — |
| remissao-a-anulado | LEI-13109-2015 | art.3/par.2 | ADI 6603 (2022-09-14) | 4.2 | 0 | — |
| remissao-a-anulado | LEI-7739-1989 | art.16 | Res. SF 28/2005 (2005-06-21) | 21.5 | 0 | — |
| remissao-a-anulado | CLT | art.702/par.4 | ADI 6188 (2023-08-22) | 3.3 | 1 | — |

Busca: projetos (PL, PLP, PEC) apresentados depois da decisão, achados por palavras do assunto da lei e cuja ementa cita o número da lei. Em 3 das 59 linhas algum projeto cita o artigo na ementa; ler o texto para saber se corrige o problema ficou fora. A maioria das ementas cita só a lei. Corrigir o texto compilado (pôr a nota da decisão) é trabalho do Senado, não exige lei; revogar o dispositivo anulado é que exigiria. Nenhum projeto do site toca esses dispositivos.

## Limites

- Base do STF: só controle concentrado. RE 1.017.365 (marco temporal), RE 635.659 (drogas), RE 197.917 (vereadores) e Inq 687 (foro) ficam fora; as datas desses julgamentos não foram conferidas aqui.
- Projetos: busca por palavras na API da Câmara (que casa termos indexados, não frases), leitura da ementa e da indexação, não do texto integral. Projetos do Senado só entram quando tramitam na Câmara.
- Leis copiadas: o ano da lei vem do número citado na decisão; temas amplos misturam ideias diferentes; só leis que chegaram ao STF (a maioria das leis municipais é julgada nos Tribunais de Justiça).
- Vetos: o texto vetado não está no corpus (Lei 13.165/2015, arts. 24-A e 24-B; Lei 14.365/2022, art. 7º, IX-A); esses casos ficam como não verificados.
- Partido do autor: pela legislatura (`deputados-mandatos.json`) e, quando o deputado trocou de partido, pelo histórico da Câmara na data da apresentação.
