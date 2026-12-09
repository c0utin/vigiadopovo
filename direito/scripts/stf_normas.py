"""O que o STF fez com cada dispositivo: lê os acórdãos de controle concentrado baixados por stf.py e
escreve, para `lake exe todas norma`, uma linha por decisão sobre um dispositivo do corpus:

  S <processo> <data> <efeito> <norma> <endereço> <anotado> <fonte> <alvo original> <prazo> <trecho>

efeito: nula (declarado inconstitucional), suspensa (cautelar ainda sem mérito, ou execução suspensa
pelo Senado, CF art. 52, X), nao-recepcionada (anterior a 1988 e incompatível com ela: a Constituição
a revogou), conforme (vale só com a leitura fixada, inclusive \"sem redução de texto\" e a declaração de
inconstitucionalidade de uma interpretação), sem-nulidade (inconstitucional, mas mantido em vigor até
o legislador agir, às vezes com prazo) ou expressao (só parte caiu: uma expressão, ou um inciso ou
alínea que o extrator não localizou dentro do endereço). anotado: S quando o texto do Senado cita o
processo no próprio dispositivo, N quando não diz nada. fonte: de onde veio o alvo (ata, ementa, senado).
alvo original: quando a decisão é sobre uma cláusula de alteração (\"O art. 19 da Lei nº 8.742 passa
a vigorar acrescido do seguinte parágrafo único\"), o alvo é o dispositivo da lei alterada, onde o
texto está, e aqui fica a cláusula que a decisão nomeia. prazo: até quando vale o dispositivo
inconstitucional sem pronúncia de nulidade, quando a decisão fixa.

As decisões sobre leis estaduais, distritais e municipais, cujo texto não está no corpus (salvo a
Constituição de SP), vão para resultados/stf-estados-municipios.tsv. Os candidatos a repristinação (o
texto que uma decisão faz voltar) vão para resultados/repristinacao.tsv, só como relatório.

Uso: python3 -I direito/scripts/stf_normas.py
"""

import collections
import datetime
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import estruturar as e  # noqa: E402
import estruturar_todas as t  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ACORDAOS = RAIZ / ".fontes" / "stf" / "acordaos.jsonl"
SAIDA = RAIZ / "lean" / "dados" / "stf" / "decisoes.tsv"
SUBNACIONAL = RAIZ / "resultados" / "stf-estados-municipios.tsv"
REPRISTINACAO = RAIZ / "resultados" / "repristinacao.tsv"
DADOS = RAIZ / "lean" / "dados"

# Mérito e cautelares (com o referendo do Plenário). Embargos e agravos raramente mudam o alcance.
INCIDENTES = {None, "MC", "MC-Ref", "Ref", "TPI-Ref", "MC-Ref-segundo", "MC-Ref-terceiro", "Refsegundo"}

VERBO = r"(?:declar(?:ar|ando|ou|ação|ada|ado)|pronunci(?:ar|ando|ou))"
EFEITOS = [
    ("conforme", r"(?:dar|d[áa]-se|conferi(?:r|ndo|u)|dando|deu|fix(?:ar|ando|ou)|atribui(?:r|ndo|u)|emprestar)\s+"
                 r"(?:\w+\s+){0,6}?interpreta[çc][ãa]o conforme|sem redu[çc][ãa]o de texto|"
                 # "declarar a inconstitucionalidade da interpretação segundo a qual ...": exclui uma leitura (ADPF 54)
                 + VERBO + r"\s+(?:a\s+)?inconstitucional(?:idade)?\s+(?:d[ae]\s+)?(?:a\s+|qualquer\s+|toda\s+)?interpreta[çc][ãa]o\b"),
    ("nao-recepcionada", r"\bn[ãa]o[- ]recep[çc][ãa]o|n[ãa]o (?:foi|foram)? ?recepcionad"),
    ("nula", VERBO + r"\s+(?:a\s+)?(?:\w+\s+){0,4}?inconstitucionalidade|"
             r"(?:declar(?:ar|ando|ou)|pronunci(?:ar|ando|ou))(?:-se)?\s+(?:\w+\s+){0,2}?inconstitucion(?:al|ais)\b"),
    ("suspensa", r"suspend(?:er|endo|eu|ida)\s+(?:a\s+|o\s+|os\s+)?(?:\w+\s+){0,3}?(?:efic[áa]cia|vig[êe]ncia|aplica[çc][ãa]o|efeitos?)"),
]
# A decisão termina antes dos votos vencidos e dos fundamentos, que citam o parâmetro (a Constituição).
FIM = re.compile(r"\.\s+[A-Z]|;|,\s*(?:nos termos|vencid|com efic|com efeitos|tudo nos|conforme o voto|contra os votos)|\bmodul|"
                 r"\bpor (?:ofensa|contrariedade|viola[çc][ãa]o|afronta|incompatibilidade)|\bem face d|\b[àa] luz d|"
                 r"\bcom fundamento\b|\bpara que\b|\bde modo a\b|\bno sentido de\b|\bnos seguintes termos|\bde forma a\b|"
                 r"\binterpreta[çc][ãa]o (?:que|segundo|pela qual|no sentido)|\bque (?:somente|apenas|n[ãa]o|exclua)\b|\btese\b|"
                 r"\bcom a fixa|\be,? assim\b|\bbem como (?:dar|conferir|fixar|atribuir|julgar|declarar a constitucional)|\brestabelec|\be (?:declarar|julgar|dar|conferir|fixar|atribuir|assentar)\b|"
                 r"\bdeclarar(?:am|ando)? (?:a )?constitucional|\bexcluindo\b|\bassentando\b|\bassegurando\b|\be pela declara")
REDACAO = re.compile(r",?\s*(?:com|na)\s+(?:a\s+)?(?:nova\s+)?reda[çc][ãa]o\s+(?:dada|conferida|determinada|atribu[íi]da)\s+pel[oa]s?\s+[^,;)]*|"
                     r",?\s*(?:inclu[íi]d|acrescid|acrescentad|alterad|introduzid|inserid)[oa]s?\s+pel[oa]s?\s+[^,;)]*", re.I)
# "a redação dada pelo art. 29 da Lei nº 8.216, de 13.08.1991, ao art. 7º da Lei nº 3.765" (ADI 574):
# o objeto é o dispositivo alterado; a cláusula que alterou fica como alvo original.
REDACAO_AO = re.compile(r"\b(?:d?a\s+)?(?:nova\s+)?reda[çc][ãa]o\s+(?:dada|conferida|atribu[íi]da)\s+pel[oa]\s+"
                        r"(?P<clausula>art\.\s*[^,;]*?d[ao]\s+(?:Lei Complementar|Lei|Decreto-Lei)\s+nº\s*[\d.]+(?:/\d+)?)"
                        r"(?:,\s*de\s+[\d.]+(?:\s+de\s+\w+\s+de\s+\d{4})?)?,?\s+(?P<ao>a[os]?|à)\s+(?=art)", re.I)
EXPRESSAO = re.compile(r"\b(?:express(?:ão|ões)|palavras?|termos?|vocábulos?|trechos?|parte final|locu[çc][ãa]o)\b|"
                       r"\bna parte em que\b|\bno ponto em que\b|\bno que\b|\bparcial\b", re.I)
ANTES_DO_ARTIGO = re.compile(r"\bd[oa]s?\s+(?:arts?\b|artigos?\b)", re.I)
ESTADOS = ("Acre|Alagoas|Amap[áa]|Amazonas|Bahia|Cear[áa]|Esp[íi]rito Santo|Goi[áa]s|Maranh[ãa]o|Mato Grosso|"
           "Minas Gerais|Par[áa]|Para[íi]ba|Paran[áa]|Pernambuco|Piau[íi]|Rio de Janeiro|Rio Grande do Norte|"
           "Rio Grande do Sul|Rond[ôo]nia|Roraima|Santa Catarina|S[ãa]o Paulo|Sergipe|Tocantins")
SUB = re.compile(r"\bdo Estado\b|\bEstadua(?:l|is)\b|\bestadua(?:l|is)\b|Assembl[ée]ia Legislativa|"
                 r"\bConstitui[çc][ãa]o (?:d[eoa]s?\s+)?(?:" + ESTADOS + r"|estadual|[a-záéíóú]+(?:ense|ana|eira|ina|ista|ucha|iana|ar|xaba))\b|"
                 r"Munic[íi]pio|[Mm]unicipa(?:l|is)|C[âa]mara (?:Municipal|de Vereadores)|Lei Org[âa]nica do|"
                 r"\bDistrito Federal\b|\b[Dd]istrita(?:l|is)\b|Legislativa do Distrito|\b(?:" + ESTADOS + r")\b")
# O objeto é municipal quando a decisão nomeia a norma de um município ("Lei nº 1.516/2015 do Município
# de Novo Gama"), e o índice do acórdão registra norma municipal; "municipal" sozinho costuma ser
# conteúdo de constituição estadual ("Tribunal de Contas dos Municípios").
MUN = re.compile(r"\bdo Munic[íi]pio d[eao]\b|\bMunicipal (?:n[º°o.]|d[eao] [A-Z])|Lei Org[âa]nica do Munic|C[âa]mara Municipal d[eao] [A-Z]")
DIS = re.compile(r"\bDistrito Federal\b|\b[Dd]istrita(?:l|is)\b|Legislativa do Distrito")
SP = re.compile(r"Constitui[çc][ãa]o (?:do Estado(?: de S[ãa]o Paulo)?|Estadual|paulista|de S[ãa]o Paulo)")
# Texto entre aspas é a expressão que caiu, não o objeto: não diz a esfera nem nomeia alvos.
ASPAS = re.compile(r"“[^”]{4,600}”|\"[^\"]{4,600}\"")
NIVEL = {"par": 1, "inc": 2, "ali": 3, "item": 4}
PALAVRA_NIVEL = [(4, r"\bite(?:m|ns)\b"), (3, r"\bal[íi]neas?\b|\bletras?\b"), (2, r"\bincisos?\b"),
                 (1, r"§|\bpar[áa]grafos?\b")]
# Na interpretação conforme, a Constituição é o parâmetro: "conforme a Constituição ao art. 5º",
# "conforme o caput do art. 226 da Constituição ao: a) § 3º do art. 107". Fica só o objeto.
PARAMETRO = re.compile(r"\bconforme\s+(?:[àa]s?\s+|o\s+|os\s+)?.*?(?=\s(?:ao|aos|[àa]s?)(?:\s|:))", re.I)
# Interpretação excluída (\"declarar a inconstitucionalidade da interpretação segundo a qual\"): é leitura, não nulidade.
INTERPRETACAO = re.compile(r"inconstitucional(?:idade)?\s+(?:d[ae]\s+)?(?:a\s+|qualquer\s+|toda\s+)?interpreta[çc][ãa]o", re.I)
# Prazo da inconstitucionalidade sem nulidade: \"mantendo sua vigência pelo prazo de 18 (dezoito) meses\".
PRAZO = re.compile(r"prazo\s+(?:m[áa]ximo\s+)?de\s+(\d+)\s*(?:\([^)]*\)\s*)?(meses|anos?)", re.I)
REPRISTINA = re.compile(r"repristin\w*|\bmodul\w*", re.I)


def limpa(s: str | None) -> str:
    s = re.sub(r"\s+", " ", s or "")
    s = re.sub(r"\b(Lei Complementar|Lei|Decreto-Lei)\s+(?:n\.?\s*[º°o]?\.?\s*|nº\s*)?(?=\d)", r"\1 nº ", s)
    s = re.sub(r"\bLC\s+(?:n\.?\s*[º°o]?\.?\s*)?(?=\d)", "Lei Complementar nº ", s)
    s = re.sub(r"\bDL\s+(?:n\.?\s*[º°o]?\.?\s*)?(?=\d)", "Decreto-Lei nº ", s)
    s = re.sub(r"\b(arts?)\.\s*(?=\d)", r"\1. ", s)
    return s


def decisao(ata: str | None) -> str:
    """A última decisão da ata, sem os votos vencidos."""
    d = re.split(r"Decis[ãa]o\s*:", limpa(ata))[-1]
    # Ata sem o rótulo "Decisão:" (ADPF 54): o que vem depois da penúltima sessão ("Plenário, 11.04.2012.").
    sessoes = [x for x in re.split(r"Plen[áa]rio,\s*(?:Sess[ãa]o Virtual de\s*)?[\d.]+(?:\s*a\s*[\d.]+)?\.?", d) if x.strip()]
    if re.match(r"\s*Ap[óo]s os? votos?", d):
        # Votos de uma sessão anterior: vale a última sessão; se só há essa, não houve decisão (pedido de vista).
        d = sessoes[-1] if len(sessoes) > 1 else ""
    return re.split(r"\bvencid[oa]s?\b|\bAp[óo]s os? votos?\b", d)[0]


def clausulas(d: str):
    for efeito, p in EFEITOS:
        for m in re.finditer(p, d, re.I):
            resto = d[m.end():]
            fim = FIM.search(resto)
            yield efeito, d[m.start(): m.end() + (fim.start() if fim else 400)]


def ementa_dispositivo(a: dict, total: bool) -> str:
    """O dispositivo da ementa: a frase \"julgada (parcialmente) procedente para ...\", a seção
    \"Dispositivo\" das ementas novas ou, quando a ata só diz \"julgou procedente a ação\", o cabeçalho e o
    item 1, onde a ementa resume o que se decidiu (\"NÃO RECEPÇÃO EM BLOCO DA LEI Nº 5.250/1967\")."""
    em = re.sub(r"\s+", " ", a.get("ementa_texto") or "")
    em = re.sub(r"\bLEI COMPLEMENTAR\b", "Lei Complementar", em)
    em = re.sub(r"\bDECRETO-LEI\b", "Decreto-Lei", em)
    em = re.sub(r"\bLEI\b(?=\s+N)", "Lei", em)
    em = re.sub(r"\bN[º°]\s*(?=\d)", "nº ", em)
    em = re.sub(r"\bARTS?\.", lambda m: m[0].lower(), em)
    em = re.sub(r"[“\"](interpreta[çc][ãa]o conforme[^”\"]{0,40})[”\"]", r"\1", em, flags=re.I)
    em = limpa(em)
    partes = [m[0] for m in re.finditer(r"julgad[ao]s?\s+(?:parcialmente\s+)?procedentes?,?\s+(?:em parte\s+)?para\b[^.]*(?:\.(?!\s+(?:\d+\.\s|[A-ZÁÉÍÓÚ]))[^.]*)*", em, re.I)]
    if (m := re.search(r"\b[IVX]+\.\s+Dispositivo\b(?: e tese)?\s*[:.]?(.*?)(?:Tese de julgamento|Dispositivos relevantes|$)", em)):
        partes.append(m[1])
    if not partes and total:
        partes.append(re.split(r"\s2\.\s+(?=[A-ZÁÉÍÓÚ])", em, maxsplit=1)[0])
    return " ".join(partes)


def codigo(ident: str) -> str | None:
    """`LEI-8666-1993` -> `LEI-008666 ANO-1993`, como o índice de legislação do STF escreve."""
    m = re.fullmatch(r"(LEI|LCP|DEL)-(\d+)-(\d{4})", ident)
    return f"{m[1]}-{int(m[2]):06d} ANO-{m[3]}" if m else None


def nucleo_codigos() -> dict[str, str]:
    por_senado = {n["senado"]: n for n in json.loads((RAIZ / "inventario.json").read_text())}
    out = {}
    for n in json.loads((RAIZ / "fontes.json").read_text())["normas"]:
        i = por_senado.get(n.get("senado"))
        if i:
            out[n["id"]] = f"{i['sigla']}-{int(i['numero']):06d} ANO-{i['ano']}"
    return out


NUCLEO_COD = nucleo_codigos()
NUCLEO = {n["id"] for n in json.loads((RAIZ / "fontes.json").read_text())["normas"]}


def artigos_do_indice(indice_bruto: list[str], cod: str) -> set[str]:
    """Os artigos que o índice de legislação do acórdão cita de uma norma (\"ART-0041A\" -> art.41-A)."""
    out = set()
    for bloco in indice_bruto:
        if cod in re.sub(r"\s+", " ", bloco):
            for m in re.finditer(r"\bART-0*(\d+)([A-Z]?)\b", bloco):
                out.add(f"art.{int(m[1])}" + (f"-{m[2]}" if m[2] else ""))
    return out


def parcial(trecho: str, end: str) -> bool:
    """O trecho fala de um nível mais fino (inciso, alínea, item) que o endereço extraído: a decisão
    alcança só parte dele, e o extrator não soube qual."""
    antes = ANTES_DO_ARTIGO.split(trecho, maxsplit=1)[0]
    if "/" not in end and (m := re.match(r"art\.(\d+)(-[A-Z]+)?$", end)):
        # "art. 10, §§ 1º, incisos II e III": o endereço ficou no artigo, mas a decisão é sobre partes dele.
        if re.search(rf"\bart(?:igo)?s?\.?\s*{m[1]}\s*[º°o]?{m[2] or ''}\s*,\s*(?:§|incis|[IVXL]+\b|al[íi]n|par[áa]g|caput)", trecho, re.I):
            return True
    if (m := re.search(r"/par\.(\d+)$", end)) and re.search(
            rf"§\s*{m[1]}\s*[º°o]?\s*,\s*(?:\d+\b|[IVXL]+\b|incis|al[íi]n|item|letra)", trecho, re.I):
        return True  # "art. 24, § 2º, 6": um item do parágrafo
    nivel_trecho = max((k for k, p in PALAVRA_NIVEL if re.search(p, antes, re.I)), default=0)
    ultimo = end.rpartition("/")[2].split(".")[0]
    return nivel_trecho > NIVEL.get(ultimo, 0)


# Enumeração de artigos com uma só norma no fim (\"arts. 790-B, caput e § 4º, e 791-A, § 4º, da CLT\",
# \"artigos 124, 126, 128, incisos I e II, todos do Código Penal\"): o extrator de remissões só pega o
# primeiro artigo; a lista vira uma remissão completa por artigo.
ITEM_ART = r"\d+(?:\.\d{3})*\s*[º°o]?(?:\s*-\s*[A-Z]{1,2}(?![a-z]))?"
PARTE = r"caput|§§?\s*\d+\s*[º°o]?(?:-[A-Z])?|par[áa]grafo [úu]nico|incisos?\s+[IVXLC]+\b|[IVXLC]+\b"
LISTA = re.compile(r"\b(?:arts?\.|artigos?)\s*(?P<corpo>" + ITEM_ART + r"(?:\s*(?:,\s*e\b|,|\be\b)\s*(?:" + PARTE + "|" + ITEM_ART + r"))+)"
                   r"(?P<fim>\s*,?\s*(?:tod[oa]s\s*(?:os\s+(?:preceitos|dispositivos)\s*)?,?\s*|ambos\s*,?\s*)?(?=d[oa]s?\s))", re.I)


def expandir(texto: str) -> str:
    def troca(m: re.Match) -> str:
        arts: list[list[str]] = []
        plural_par = False
        anterior = ""
        for tok in re.finditer(PARTE + "|" + ITEM_ART, m["corpo"], re.I):
            s = re.sub(r"\s+", " ", tok[0]).strip()
            if anterior.startswith("§") and re.fullmatch(r"\d+", s):
                return m[0]  # "art. 24, § 2º, 6": o 6 é item do parágrafo
            anterior = s
            if re.fullmatch(ITEM_ART, s) and not plural_par:
                arts.append([re.sub(r"\s+", "", s), ""])
                continue
            if not arts:
                return m[0]
            if re.fullmatch(ITEM_ART, s):  # \"§§ 1º e 2º\"
                arts.append([arts[-1][0], f"§ {s}"])
            elif s.lower() == "caput":
                arts.append([arts[-1][0], "caput"])
            elif s.startswith("§"):
                plural_par = s.startswith("§§")
                arts.append([arts[-1][0], "§ " + s.lstrip("§ ")])
            elif s.lower().startswith("par"):
                arts.append([arts[-1][0], "parágrafo único"])
            else:
                for r in re.findall(r"[IVXLC]+", s.split(" ")[-1] if " " in s else s):
                    pai = arts[-1][1] if arts[-1][1].startswith("§") or arts[-1][1].startswith("parágrafo") else ""
                    arts.append([arts[-1][0], f"{pai + ', ' if pai else ''}{r}"])
        if len({a for a, _ in arts}) < 2:
            return m[0]
        # O artigo nu que depois aparece com partes só valia como cabeça da enumeração.
        com_partes = {a for a, p in arts if p}
        itens = [f"art. {a}" + (f", {p}" if p else "") for a, p in arts if p or a not in com_partes]
        return " e ".join(dict.fromkeys(itens)) + " "
    return LISTA.sub(troca, texto)


def preparar(trecho: str) -> str:
    """O trecho sem o que confunde o extrator de remissões: a expressão entre aspas (é o que caiu, não
    o endereço), \"Lei federal\", datas com pontos, \"constante do\"/\"inserta no\" e a lista de artigos."""
    s = ASPAS.sub(" ", trecho).replace("°", "º")
    s = re.sub(r"\bd[ao] mesm[ao] (?=Lei|Decreto)", "da ", s)
    s = re.sub(r"\bLei [Ff]ederal\s+(?:n[º°.]*\s*)?(?=\d)", "Lei nº ", s)
    s = re.sub(r"(nº\s*[\d.]+),\s*de\s+\d{1,2}\.\d{1,2}\.(\d{4})", r"\1/\2", s)
    s = re.sub(r",?\s*(?:constantes?|contid[oa]s?|insert[oa]s?|previst[oa]s?)\s+(?:n[oa]s?|d[oa]s?)\s+(?=art|§|inc|par)", " do ", s, flags=re.I)
    s = re.sub(r",?\s*tod[oa]s\s+(?:os\s+(?:preceitos|dispositivos)\s+)?(?=d[oa]s?\s)", " ", s)
    return expandir(s)


def alvos(trecho: str, cesp: bool) -> list[tuple[str, str]]:
    n = e.Norma("STF")
    n.disp = [["x", "V", 1, PARAMETRO.sub("", REDACAO.sub("", preparar(trecho)), count=1), ""]]
    if cesp:
        antes = dict(e.NOMES)
        e.NOMES.update({"constituicao do estado": "CESP", "constituicao estadual": "CESP"})
        try:
            rs = e.remissoes(n, t.resolver)
        finally:
            e.NOMES.clear()
            e.NOMES.update(antes)
        return sorted({(r[1], r[2]) for r in rs if r[1] == "CESP"})
    rs = {(r[1], r[2]) for r in e.remissoes(n, t.resolver) if r[1] not in ("STF", "CESP")}
    # A Constituição como objeto vem logo no começo (\"ao art. 100, § 11, da Constituição\"); mais adiante
    # ela é a leitura fixada ou o fundamento.
    m = re.search(r"Constitui[çc][ãa]o|\bADCT\b|Disposi[çc][õo]es Constitucionais", n.disp[0][3])
    if not m or m.start() > 140:
        rs = {r for r in rs if r[0] not in ("CF", "ADCT")}
    if not rs and (li := lei_inteira(n.disp[0][3])):
        rs = {(li, "")}
    return sorted(rs)


# A lei inteira como objeto, logo depois do efeito: \"não recepção em bloco da Lei nº 5.250/1967\",
# \"declarar a inconstitucionalidade da Lei nº 9.000/1995\". Uma remissão a artigo tem precedência.
INTEIRA = re.compile(r"(?:inconstitucionalidade|inconstitucion(?:al|ais)|recep[çc][ãa]o(?:\s+em bloco)?|recepcionad[oa]s?)\s+"
                     r"(?:d[ao]s?\s+|[àa]\s+|a\s+|ao\s+)?(?:integralidade d[ao]\s+|totalidade d[ao]\s+|[íi]ntegra d[ao]\s+)?"
                     r"(?=(?:Lei Complementar|Lei|Decreto-Lei)\s+nº)", re.I)


def lei_inteira(texto: str) -> str | None:
    m = INTEIRA.search(texto)
    if not m:
        return None
    resto = texto[m.end():]
    if re.search(r"\bart(?:igo)?s?\b|§|\bincis|par[áa]grafo", resto[:80], re.I):
        return None
    return t.resolver(resto)


def processo(a: dict) -> str:
    return a["titulo"].strip()


def rotulo_lei(ident: str) -> str | None:
    """`LEI-13714-2018` -> `Lei 13.714/2018`, como estruturar.origem anota a redação."""
    m = re.fullmatch(r"(LEI|LCP|DEL)-(\d+)-(\d{4})", ident)
    if not m:
        return None
    sigla = {"LEI": "Lei", "LCP": "LC", "DEL": "Decreto-Lei"}[m[1]]
    return f"{sigla} {int(m[2]):,}/{m[3]}".replace(",", ".")


TEXTOS: dict[str, list[list]] = {}


def disps(norma: str) -> list[list]:
    if norma not in TEXTOS:
        caminho = None if norma in NUCLEO else t.FONTES / f"{norma}.html"
        try:
            TEXTOS[norma] = e.estruturar(norma, caminho).disp
        except (FileNotFoundError, KeyError):
            TEXTOS[norma] = []
    return TEXTOS[norma]


def texto_de(norma: str, end: str) -> str:
    return next((d[3] for d in disps(norma) if d[0] == end), "")


# Cláusula de alteração: o texto que ela escreve está na lei alterada, não nela.
ALTERA = re.compile(r"passa(?:m)? a vigorar|fica(?:m)? acrescid|acrescente(?:m)?-se|d[êe]-se .{0,80}reda[çc][ãa]o|"
                    r"passa(?:m)? a ter a seguinte|fica(?:m)? alterad", re.I)
REVOGA = re.compile(r"revoga(?:m)?-se|fica(?:m)? revogad", re.I)


def citados(texto: str) -> list[tuple[str, str]]:
    """Normas e dispositivos que uma cláusula de alteração ou de revogação nomeia."""
    n = e.Norma("STF")
    limpo = e.OPERATIVA.sub(" ", e.NOTA.sub(" ", texto))
    n.disp = [["x", "V", 1, limpo, ""]]
    rs = []
    for r in e.remissoes(n, t.resolver, leis=True):
        if r[1] != "STF" and (r[1], r[2]) not in rs:
            rs.append((r[1], r[2]))
    return rs


def hospedeiros(norma: str, end: str, indice_bruto: list[str]) -> list[tuple[str, str]]:
    """Para uma cláusula de alteração, os dispositivos da lei alterada que receberam dela a redação
    (a origem anotada é a lei da cláusula), sob o artigo que a cláusula nomeia ou, se ela altera a lei
    inteira, sob os artigos que o índice do acórdão cita. Vazio quando não se acha."""
    rot = rotulo_lei(norma)
    texto = texto_de(norma, end)
    if not rot or not ALTERA.search(texto):
        return []
    out = []
    for host, addr in citados(texto):
        if host == norma:
            continue
        cod = codigo(host) or NUCLEO_COD.get(host)
        arts = {addr.split("/")[0]} if addr else (artigos_do_indice(indice_bruto, cod) if cod else set())
        if not arts:
            continue
        for d in disps(host):
            if d[4] == rot and d[0].split("/")[0] in arts and (not addr or d[0] == addr or d[0].startswith(addr + "/")):
                if not any(d[0].startswith(o + "/") for _, o in out):
                    out.append((host, d[0]))
    return out


def prazo(a: dict, d: str, ata: str) -> str:
    """Até quando vale o inconstitucional sem nulidade: \"até ~02/2027 (18 meses de 18/08/2025)\"."""
    m = PRAZO.search(d)
    if not m:
        return ""
    # O fim da sessão: "Sessão Virtual de 8.8.2025 a 18.8.2025".
    base = re.findall(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", ata.split(d.strip()[:60])[-1] if d.strip() else ata)
    if base:
        dia, mes, ano = map(int, base[-1])
    else:
        ano, mes, dia = map(int, (a.get("julgamento_data") or "0-0-0").split("-"))
    meses = int(m[1]) * (12 if m[2].startswith("ano") else 1)
    k = ano * 12 + mes - 1 + meses
    return f"até ~{k % 12 + 1:02d}/{k // 12} ({m[1]} {m[2]} de {dia:02d}/{mes:02d}/{ano})"


def main() -> None:
    acordaos = [json.loads(l) for l in open(ACORDAOS, encoding="utf-8")]
    com_merito = {(a["processo_classe_processual_unificada_classe_sigla"], a["processo_numero"])
                  for a in acordaos if not a.get("processo_classe_processual_unificada_incidente_sigla")}
    linhas, sub, vistos, repr_ = [], [], set(), []
    descartes = collections.Counter()
    for a in sorted(acordaos, key=lambda a: a.get("julgamento_data") or ""):
        inc = a.get("processo_classe_processual_unificada_incidente_sigla")
        if inc not in INCIDENTES:
            continue
        chave = (a["processo_classe_processual_unificada_classe_sigla"], a["processo_numero"])
        cautelar = inc is not None
        if cautelar and chave in com_merito:
            descartes["cautelar superada pelo mérito"] += 1
            continue
        indice_bruto = a.get("documental_legislacao_citada_texto") or []
        indice = " ".join(re.sub(r"\s+", " ", c) for c in indice_bruto)
        ata = limpa(a.get("acordao_ata"))
        d = decisao(a.get("acordao_ata"))
        n_antes, sub_antes = len(linhas), len(sub)
        fontes = [("ata", d)]
        proc = re.search(r"julg\w+\s+(parcialmente\s+)?procedentes?\b(?:\s+em parte)?", d, re.I)
        for fonte, texto in fontes:
            novas = []
            for efeito, trecho in clausulas(texto):
                if efeito == "nula" and (chave[0] == "ADO" or re.search(r"por omiss[ãa]o", trecho)):
                    continue  # omissão: falta norma, não há texto a anular
                if efeito == "nula" and INTERPRETACAO.search(texto[texto.find(trecho):][:80]):
                    continue  # a mesma cláusula já entra como leitura (conforme)
                antes = texto[max(0, texto.find(trecho) - 60):texto.find(trecho)]
                if re.search(r"formulad|improcedent", trecho[:160]) or \
                        re.search(r"improcedentes?\s+(?:o|os|a)\s+(?:pedidos?|a[çc][ãa]o)\s+(?:formulados?\s+)?(?:de\s+|para\s+)?$", antes, re.I):
                    # "julgou improcedente o pedido de declaração de inconstitucionalidade ..."
                    continue  # "julgou improcedentes os pedidos de declaração de inconstitucionalidade formulados"
                if fonte == "ementa" and re.search(r"\b(?:pedid|requer|alega|sustent|impugn|pretend|postul)", texto[max(0, texto.find(trecho) - 80):texto.find(trecho)], re.I):
                    continue  # a ementa descrevendo o pedido, não o que se decidiu
                if re.search(r"sem redu[çc][ãa]o d[eo] texto", trecho):
                    efeito = "conforme"
                elif efeito == "conforme" and re.search(r"com redu[çc][ãa]o d[eo] texto", trecho):
                    efeito = "expressao"  # interpretação conforme que também tirou palavras (ADI 3096)
                if re.search(r"sem (?:a )?pron[úu]ncia(?:mento)? de nulidade", trecho):
                    efeito = "sem-nulidade"
                if efeito == "nula" and cautelar:
                    efeito = "suspensa"
                if efeito in ("nula", "suspensa", "nao-recepcionada") and (
                        EXPRESSAO.search(ANTES_DO_ARTIGO.split(trecho, maxsplit=1)[0]) or EXPRESSAO.search(trecho[:300]) and
                        not re.search(r"para excluir a express", trecho[:300])):
                    efeito = "expressao"
                sp = a.get("procedencia_geografica_uf_sigla") == "SP" and SP.search(trecho)
                if SUB.search(trecho) and not sp:
                    if fonte != "ata":
                        continue
                    esfera = ("municipal" if MUN.search(trecho) and "LEG-MUN" in indice else
                              "distrital" if DIS.search(trecho) else "estadual")
                    k = (processo(a), efeito, trecho)
                    if k not in vistos:
                        vistos.add(k)
                        sub.append((processo(a), a.get("julgamento_data") or "", efeito, esfera,
                                    a.get("procedencia_geografica_uf_sigla") or "", trecho[:300]))
                    continue
                ts = []
                for norma, end in alvos(trecho, bool(sp)):
                    if norma == "LEI-9868-1999":
                        continue  # a lei do processo da ADI, citada para modular efeitos
                    cod = codigo(norma) or NUCLEO_COD.get(norma)
                    if cod and cod not in indice:
                        descartes["norma fora do índice do acórdão"] += 1
                        continue
                    if fonte == "ementa" and end and cod and (arts := artigos_do_indice(indice_bruto, cod)) and end.split("/")[0] not in arts:
                        descartes["ementa: artigo fora do índice"] += 1
                        continue
                    ts.append((norma, end))
                # "a redação dada pelo art. 29 da Lei nº 8.216 ao art. 7º da Lei nº 3.765": o alvo é o art. 7º.
                original, ao_alvo = {}, {}
                if (m := REDACAO_AO.search(preparar(trecho))):
                    cl = alvos(m["clausula"], False)
                    for c in cl:
                        if c in ts and len(ts) > 1:
                            ts.remove(c)
                            for x in ts:
                                if x[0] != c[0]:
                                    original.setdefault(x, f"{c[0]} {c[1]}")
                                    ao_alvo[x] = m.end() + 60
                nomeadas = {x[0] for x in ts}
                parte_host = set()
                for norma, end in list(ts):
                    hs = hospedeiros(norma, end, indice_bruto)
                    if not hs:
                        continue
                    ts.remove((norma, end))
                    mesmas = [x for x in ts if x[0] in nomeadas and x[0] in {h for h, _ in hs}]
                    if mesmas:  # a decisão já nomeia o dispositivo da lei alterada
                        for x in mesmas:
                            original.setdefault(x, f"{norma} {end}")
                        descartes["cláusula de alteração: alvo já nomeado na lei alterada"] += 1
                        continue
                    for h in hs:
                        # A cláusula deu a redação só do caput: os filhos com outra origem ficam.
                        if any(d[0].startswith(h[1] + "/") and d[4] != rotulo_lei(norma) for d in disps(h[0])):
                            parte_host.add(h)
                        if h not in ts:
                            ts.append(h)
                            original[h] = f"{norma} {end}"
                    descartes["cláusula de alteração: alvo levado à lei alterada"] += 1
                for norma, end in ts:
                    ef = efeito
                    if ef in ("nula", "suspensa", "nao-recepcionada") and end and not original.get((norma, end)) and parcial(trecho, end):
                        ef = "expressao"
                    if ef in ("nula", "suspensa") and (norma, end) in parte_host:
                        ef = "expressao"
                    if ef == "expressao" and (norma, end) in ao_alvo and not EXPRESSAO.search(preparar(trecho)[:ao_alvo[(norma, end)]]):
                        ef = "suspensa" if cautelar else "nula"  # a expressão é de outro alvo da mesma cláusula
                    k = (processo(a), ef, norma, end)
                    if k in vistos:
                        continue
                    vistos.add(k)
                    pz = prazo(a, d, ata) if ef == "sem-nulidade" else ""
                    novas.append([processo(a), a.get("julgamento_data") or "", ef, norma, end, fonte,
                                  original.get((norma, end), ""), pz, trecho])
            linhas += novas
            # "julgou procedente a ação", sem dizer o objeto na ata: o dispositivo da ementa.
            if fonte == "ata" and len(linhas) == n_antes and len(sub) == sub_antes and proc and \
                    not re.search(r"improcedent", d[max(0, proc.start() - 20):proc.end()]) and chave[0] != "ADO":
                em = ementa_dispositivo(a, total=not proc[1] and "em parte" not in proc[0])
                if em:
                    fontes.append(("ementa", em))
        for l in linhas[n_antes:]:
            repr_.append((l, d + " " + (a.get("ementa_texto") or "")))
    senado = resolucoes_do_senado()
    for l in senado:
        k = (l[0], l[2], l[3], l[4])
        if k not in vistos:
            vistos.add(k)
            linhas.append(l)
    anotar(linhas)
    with open(SAIDA, "w", encoding="utf-8") as f:
        for l in linhas:
            f.write("S\t" + "\t".join(str(x).replace("\t", " ") for x in l) + "\n")
    with open(SUBNACIONAL, "w", encoding="utf-8") as f:
        f.write("processo\tdata\tefeito\tesfera\tuf\tdecisao\n")
        for l in sub:
            f.write("\t".join(x.replace("\t", " ") for x in l) + "\n")
    rep = repristinacao(repr_)
    with open(REPRISTINACAO, "w", encoding="utf-8") as f:
        f.write("processo\tdata\tefeito\tanulado\trevive\tporque\tdecisao_menciona\n")
        for r in rep:
            f.write("\t".join(x.replace("\t", " ") for x in r) + "\n")
    print(f"{len(linhas)} decisões sobre dispositivos federais ou da Constituição de SP "
          f"({len(senado)} de resoluções do Senado), {len(sub)} sobre normas estaduais, distritais e "
          f"municipais, {len(rep)} candidatos a repristinação; descartes: {dict(descartes)}")
    print(collections.Counter(l[2] for l in linhas), collections.Counter(l[6] for l in linhas))


# Nota da compilação que avisa de uma decisão, mesmo citando outro processo (\"declarado
# inconstitucional ... pela ADIN nº 3.937\" sobre a mesma lei que a ADI 3.470 julgou).
NOTA_STF = re.compile(r"declarad[oa]s?\s+inconstitucion|efic[áa]cia suspensa|suspens[oa]s?,? (?:liminarmente|cautelarmente)")


def anotar(linhas: list[list]) -> None:
    """Põe, depois do endereço, S se o texto do Senado avisa da decisão no dispositivo (ou num dos seus
    filhos): cita o processo, ou anota que ele foi declarado inconstitucional ou suspenso. N se não diz
    nada. A resolução do Senado vem da própria nota do texto: S."""
    for l in linhas:
        norma, end = l[3], l[4]
        if l[5] == "senado":
            l.insert(5, "S")
            continue
        classe, num = re.match(r"(\w+)\s+(\d+)", l[0]).groups()
        num_re = r"\.?".join(re.findall(r"\d{1,3}", f"{int(num):,}".replace(",", " ")))
        cita = re.compile(rf"\b{classe}\w*\s*(?:n[º°o.]*s?\.?\s*)?{num_re}\b|{NOTA_STF.pattern}", re.I)
        ts = [d[3] for d in disps(norma) if d[0] == end or d[0].startswith(end + "/") or not end]
        l.insert(5, "S" if any(cita.search(x) for x in ts) else "N")


# Resolução do Senado que suspende a execução de lei declarada inconstitucional pelo STF no controle
# difuso (CF, art. 52, X; antes de 1988, art. 42, VII). estruturar.py tira a nota do texto; aqui ela vira
# uma decisão: \"(Expressão ... com execução suspensa pelo Senado Federal ... pela Resolução nº 5, de 15/2/2012)\".
NOTA_SF = re.compile(r"\(([^()]*?execu[çc][ãa]o suspensa pelo Senado Federal[^()]*)\)?", re.I)
RESOLUCAO = re.compile(r"Resolu[çc][ãa]o(?: do)?(?: Senado Federal)?\s+n[º°o.]*\s*(\d+)\s*,?\s*de\s*(\d{1,2})[º°]?\s*/\s*(\d{1,2})\s*/\s*(\d{4})", re.I)
NIVEL_NOTA = [(r"^\s*(?:Artigo|Arts?\b)", "art"), (r"^\s*[\"“]?Caput", "caput"), (r"^\s*(?:Par[áa]grafo|§)", "par"),
              (r"^\s*Incisos?", "inc"), (r"^\s*Al[íi]neas?", "ali"), (r"^\s*Itens?", "item"),
              (r"^\s*(?:Express|Cl[áa]usula|Locu[çc]|Palavra|Termo|Trecho|Parte)", "expressao")]


def resolucoes_do_senado() -> list[list]:
    caminhos = sorted((RAIZ / ".fontes").glob("*.html")) + sorted(t.FONTES.glob("*.html"))
    out, vistas = [], set()
    for caminho in caminhos:
        ident = caminho.stem
        if not ((DADOS / f"{ident}.tsv").exists() or (DADOS / "todas" / f"{ident}.tsv").exists()):
            continue
        bruto = caminho.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"suspensa\s+pelo\s+Senado", bruto, re.I):
            continue
        ls = e.linhas(caminho)
        ds = disps(ident)
        for i, l in enumerate(ls):
            for m in NOTA_SF.finditer(l):
                nota = m[1] if m[0].endswith(")") else m[1] + " " + " ".join(ls[i + 1:i + 3])
                nota = nota.split(")")[0]
                r = RESOLUCAO.search(nota)
                if not r:
                    continue
                antes = [x for x in ds if x[2] <= i + 1]
                if not antes:
                    continue
                end = antes[-1][0]
                nivel = next((k for p, k in NIVEL_NOTA if re.match(p, nota, re.I)), "")
                efeito = "suspensa"
                if nivel in ("art", "caput"):
                    end = end.split("/")[0]
                    efeito = "expressao" if nivel == "caput" else "suspensa"
                elif nivel in ("par", "inc", "ali", "item"):
                    partes = end.split("/")
                    k = max((j for j, p in enumerate(partes) if p.startswith(nivel + ".")), default=None)
                    if k is not None:
                        end = "/".join(partes[:k + 1])
                elif nivel == "expressao":
                    efeito = "expressao"
                num, dia, mes, ano = r.groups()
                proc = f"Res. SF {int(num)}/{ano}"
                if (proc, ident, end) in vistas:
                    continue
                vistas.add((proc, ident, end))
                out.append([proc, f"{ano}-{int(mes):02d}-{int(dia):02d}", efeito, ident, end, "senado", "", "",
                            re.sub(r"\s+", " ", nota).strip()])
    return out


def acrescimo(texto: str) -> bool:
    """A nota do dispositivo diz que ele foi acrescido (não há redação anterior a restaurar)."""
    notas = re.findall(r"\(([^()]*)\)", texto)
    if any(re.search(r"reda[çc][ãa]o dada", n, re.I) for n in notas):
        return False
    return any(re.search(r"acrescid|acrescentad|inclu[íi]d|inserid", n, re.I) for n in notas)


def com_origem(rotulos: set[str]) -> dict[str, list[tuple[str, str]]]:
    """Os dispositivos do corpus cuja redação anotada é de uma das leis (`Lei 8.155/1990`)."""
    out = collections.defaultdict(list)
    if not rotulos:
        return out
    for caminho in sorted(DADOS.glob("*.tsv")) + sorted((DADOS / "todas").glob("*.tsv")):
        for l in caminho.read_text(encoding="utf-8").splitlines():
            c = l.split("\t")
            if c[0] == "D" and len(c) > 4 and c[4] in rotulos:
                out[c[4]].append((caminho.stem, c[1]))
    return out


def repristinacao(linhas: list[tuple[list, str]]) -> list[tuple[str, ...]]:
    """Relatório, sem mudar a norma: o texto que pode voltar a valer porque a decisão anulou (1) uma
    cláusula de revogação, ou (2) a redação que uma lei deu a um dispositivo, que então volta à anterior.
    A coluna final diz se a decisão fala de repristinação ou de modulação: o STF pode afastar o efeito
    repristinatório (RE 878.694) ou modulá-lo."""
    out, vistos = [], set()
    # Lei inteira anulada: os dispositivos de outras leis que ela redigiu.
    redigidos = com_origem({rotulo_lei(l[3]) for l, _ in linhas
                            if l[2] in ("nula", "suspensa") and not l[4] and rotulo_lei(l[3])})
    for l, texto in linhas:
        proc, data, ef, norma, end, _, fonte, original, _, trecho = l
        if ef not in ("nula", "suspensa", "expressao"):
            continue
        menciona = ", ".join(sorted({m[0].lower()[:9] for m in REPRISTINA.finditer(texto)}))
        if re.search(r"sem efeitos? repristinat", texto, re.I):
            menciona = "sem efeito repristinatório; " + menciona
        on, _, oe = (original or f"{norma} {end}").partition(" ")
        txt = texto_de(on, oe)
        cands = []
        if REVOGA.search(txt):
            fonte_txt = txt
            if ef == "expressao" and (qs := re.findall(r"“([^”]+)”|\"([^\"]+)\"", trecho)):
                fonte_txt = "Revogam-se " + "; ".join(x or y for x, y in qs)
            rs = citados(fonte_txt)
            for n2, e2 in rs:
                if not e2 and any(x == n2 and y for x, y in rs):
                    continue  # a lei já aparece com o dispositivo
                cands.append((f"{n2} {e2}".strip(), f"{on} {oe} revoga; a decisão a anulou"))
        alvo_txt = texto_de(norma, end)
        if original and ALTERA.search(texto_de(on, oe)) and not acrescimo(alvo_txt):
            cands.append((f"{norma} {end} (redação anterior)", f"{on} {oe} deu a redação; anulada, volta a anterior"))
        elif (m := REDACAO.search(trecho)) and re.search(r"reda[çc][ãa]o", m[0]) and not original and not acrescimo(alvo_txt) \
                and not re.search(r"reda[çc][ãa]o original", trecho):  # "tanto na redação original quanto na dada": nada volta
            cands.append((f"{norma} {end} (redação anterior)", "a decisão anula a" + re.sub(r"^,?\s*(?:com|na)\s+(?:a\s+)?", " ", m[0])))
        if not end and ef in ("nula", "suspensa"):
            for n2, e2 in redigidos.get(rotulo_lei(norma) or "", []):
                if not acrescimo(texto_de(n2, e2)):
                    cands.append((f"{n2} {e2} (redação anterior)", f"{norma} (lei inteira anulada) deu a redação"))
        for c, porque in cands:
            k = (proc, c)
            if k not in vistos:
                vistos.add(k)
                out.append((proc, data, ef, f"{norma} {end}".strip(), c, porque, menciona or "-"))
    return out


if __name__ == "__main__":
    main()
