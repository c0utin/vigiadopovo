"""Lê os textos oficiais de direito/.fontes/ e grava direito/lean/dados/<ID>.tsv:
uma linha por dispositivo (D) e uma por remissão (R), no formato que o Lean lê.

  D <tab> endereço <tab> situação <tab> linha <tab> norma que deu a redação atual
    situação: V vigente, R revogado, X vetado, I declarado inconstitucional
  R <tab> origem <tab> norma alvo <tab> endereço alvo <tab> trecho citado

Endereço: art.5/par.1/inc.XII/ali.a/item.1, com sufixos como art.54-A e par.2-A;
o parágrafo único é par.unico. Remissões sem norma expressa ("art. 5º",
"§ 2º deste artigo", "desta Lei") são internas; as que nomeiam outra norma do
corpus ("da Constituição Federal", "da Lei nº 8.078") apontam para ela; as que
nomeiam norma fora do corpus são ignoradas.

Uso: python3 -I direito/scripts/estruturar.py
"""

import hashlib
import html
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FONTES = RAIZ / ".fontes"
SAIDA = RAIZ / "lean" / "dados"

NUM = r"(\d+(?:\.\d{3})*)"
ORD = r"\s*(?:º|°|o(?![a-z])|ª)?"
SUF = r"((?:-[A-Z]{1,2}(?![A-Za-z]))+|\s*-\s+[A-Z](?=\.))?"  # "54-A", "359-M-A", "4º- B."

ROTULO_ART = re.compile(r"^Art(?:igo)?\.?\s*" + NUM + ORD + SUF + r"\s*(?:[.\-–—:]\s*)?")
ROTULO_UNICO = re.compile(r"^Art(?:igo)?\.?\s*[úu]nico\s*(?:[.\-–—:]\s*)?", re.I)
ROTULO_ARTS = re.compile(r"^Arts?\.?\s*" + NUM + ORD + r"\.?\s*(?:a|e|até)\s*" + NUM + ORD + r"\s*[.\-–—]?\s*")
ROTULO_PAR = re.compile(r"^§\s*" + NUM + ORD + SUF + r"\s*(?:[.\-–—:]\s*)?")
FAIXA_PAR = re.compile(r"^§§\s*(\d+)[ºo°]?\s*(a|até|e)\s*(\d+)[ºo°]?\.?\s*")
ROTULO_PU = re.compile(r"^Par[áa]grafo\s+[úu]nico\s*(?:[.\-–—:]\s*)?", re.I)
ROTULO_INC = re.compile(r"^([IVXLCDM]+)" + SUF + r"\s*[–—\-]\s*(?!\d)")  # não \"CC-1\" (símbolo de cargo)
# Inciso com parêntese, de leis antigas: "I) pelo franquiamento ...". Só vale em sequência (ver estruturar).
ROTULO_INC_PAR = re.compile(r"^([IVXL]+)()\)\s+")
# Dispositivo de outra norma, sem aspas de abertura de linha: 'A) "Art. 1º ...', 'B) "Art. 5º ....'.
ALTERACAO_ROTULADA = re.compile(r"^[A-Z]\)\s*[\"“]\s*Art")
ROTULO_ALI = re.compile(r"^([a-z])" + SUF + r"\)\s*")
# Item: \"1 - texto\", \"1) texto\", \"1. texto\". O rótulo é seguido de espaço, para não ler valores de
# tabela (\"1.050,00\") como itens.
ROTULO_ITEM = re.compile(r"^(\d+)" + SUF + r"\s*(?:[.)]|[–—\-])\s+(?=\S)(?!\d{3}(?:[.,]\d|$))")  # nem "124. 540,00"

REVOGADO = re.compile(r"^\(?\s*(revogad|suprimid|exclu[íi]d)", re.I)
VETADO = re.compile(r"^\(?\s*vetad", re.I)

# Notas editoriais entre parênteses: citam a norma que mudou o dispositivo e não fazem parte do texto.
NOTA = re.compile(
    r"\((?:[^()]|\([^()]*\))*?(?:Reda[çc][ãa]o|Inclu[íi]d|Acrescid|Revogad|Vide|Vig[êe]ncia|Regulamento|Regulamentad|"
    r"Renumerad|Produ[çc][ãa]o de efeito|Execu[çc][ãa]o suspensa|Declarad|Promulga[çc][ãa]o|Convers[ãa]o|"
    r"Vetad|VETAD|Suprimid|Restabelecid|Ren[úu]merad|ADI|ADC|ADPF|Emenda Constitucional|Medida Provis[óo]ria|"
    r"Lei n|Lei Complementar|acrescid|inclu[íi]d|revogad|reda[çc][ãa]o dada|Decreto|Resolu[çc][ãa]o|Mensagem)(?:[^()]|\([^()]*\))*\)"
)
FIM = re.compile(r"^(Bras[íi]lia|Rio de Janeiro|Pal[áa]cio|Assembl[ée]ia Legislativa do Estado de S[ãa]o Paulo, aos|S[ãa]o Paulo, \d)", re.I)


def linhas(caminho: pathlib.Path) -> list[str]:
    t = caminho.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"(?is)<(script|style|head)\b.*?</\1>", " ", t)
    t = re.sub(r"(?is)<s>.*?</s>", " ", t)  # texto substituído (Constituição de SP)
    t = re.sub(r"(?i)</p>|<br\s*/?>|</h\d>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    out = []
    for l in t.split("\n"):
        l = re.sub(r"\s+", " ", l.replace("\xa0", " ").replace("\xad", "")).strip()
        # Rubrica ou título colado ao artigo ("Anterioridade da leiArt. 1º ..."): vira linha própria.
        if (m := re.match(r"^([^.,;:()]{1,150}?)\s*(Art(?:igo)?\.?\s*\d+\s*(?:º|°)?\s*[A-Z\-–])", l)) and not l.startswith("Art"):
            out.append(m.group(1).strip())
            l = l[m.start(2):]
        # Parágrafo colado ao anterior na compilação ("...1,5 ...).§ 4º O f..."): vira linha própria.
        for parte in re.split(r"(?<=[.;:])\s*(?=§\s*\d)", l):
            if parte:
                out.append(parte)
    return out


def num(s: str) -> str:
    return s.replace(".", "")


def inteiro(romano: str) -> int:
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    if not romano or any(c not in v for c in romano):
        return -1
    return sum(-v[a] if v[a] < v[b] else v[a] for a, b in zip(romano, romano[1:])) + v[romano[-1]]


def rotulo(base: str, suf: str | None) -> str:
    return num(base) + re.sub(r"\s+", "", suf or "")


class Norma:
    def __init__(self, ident: str):
        self.id = ident
        # endereço, situação, linha, texto, norma que deu a redação atual ("" = texto original)
        self.disp: list[list] = []

    def add(self, end: str, sit: str, n: int, texto: str) -> None:
        self.disp.append([end, sit, n, texto, origem(texto)])


ORIGEM = re.compile(
    r"(?:acrescid|acrescentad|inclu[íi]d|reda[çc][ãa]o dada|renumerad|transformad|revogad)\w*[^()]*?\bpel[oa]\s+"
    r"(Lei Complementar|Decreto-Lei|Lei|Emenda Constitucional de Revis[ãa]o|Emenda Constitucional|Medida Provis[óo]ria)"
    r"\s+n\s*[º°o]?\.?\s*([\d.]+)(?:[^()\d]{0,12}?(\d{1,2}[º°]?/\d{1,2}/)?(\d{4}))?",
    re.I,
)
SIGLAS = {"lei complementar": "LC", "decreto-lei": "Decreto-Lei", "lei": "Lei", "emenda constitucional": "EC",
          "emenda constitucional de revisao": "ECR", "medida provisoria": "MP"}


def origem(texto: str) -> str:
    ms = list(ORIGEM.finditer(texto))
    if not ms:
        return ""
    m = ms[-1]
    return f"{SIGLAS[sem_acento(m.group(1))]} {m.group(2)}" + (f"/{m.group(4)}" if m.group(4) else "")


def situacao(resto: str) -> str:
    if VETADO.match(resto):
        return "X"
    if REVOGADO.match(resto):
        return "R"
    if re.match(r"^\(?\s*declarad\w*\s+inconstitucion", resto, re.I):
        return "I"
    return "V"


# Nota editorial da Constituição de SP em linha própria: "Artigo 79-A acrescentado pela Emenda ...".
NOTA_LINHA = re.compile(r"^-?\s*(\"?Caput\"?|Artigos?|§|Itens?|Incisos?|Par[áa]grafo|Al[íi]neas?|Se[çc][ãa]o|Cap[íi]tulo|T[íi]tulo|Express[ãa]o)(?:\s+[\w°º\"]+(?:-[A-Z]+)*|\s+[úu]nico)?\s+(acrescentad|acrescid|com reda[çc][ãa]o|revogad|transformad|renumerad|declarad|suprimid|inclu[íi]d)", re.I)
ABRE_ASPAS = re.compile(r"^[\"“‘']")
FECHA_ASPAS = re.compile(r"[\"”’']\s*(?:\(NR\))?\s*[.;,]?\s*(?:\(.*\))?\s*$")
FAIXA = re.compile(r"^(\d+|[IVXLCDM]+)\s+a\s+(\d+|[IVXLCDM]+)\s*[–—\-]\s*")


# Artigo que anuncia texto de outra norma (\"passa a vigorar com as seguintes alterações:\"). Nas leis
# antigas esse texto vem sem aspas; vai até o próximo artigo da própria norma.
ANUNCIA = re.compile(
    r"(passa[m]? a vigorar|seguinte[s]? reda[çc][ãa]o|substitu[ií](r|do|da|em-se)? pel[oa]s? seguintes?|"
    r"ficam? alterad|seguintes altera[çc][õo]es|acrescid[oa]s? d[oa]s? seguintes?|acrescente[m]?-se|"
    r"redigid[oa]s? (?:da|na) seguinte|passa[m]? a ter a seguinte)[^:]*:\s*$",
    re.I,
)
CAIXA_ALTA = re.compile(r"^[A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9 ,.\-–]{2,}$")  # "MINISTÉRIO DA FAZENDA", "CC-1"
ESTRUTURA = re.compile(r"^(T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O|SUBSE[ÇC][ÃA]O|LIVRO|PARTE|DISPOSI[ÇC])", re.I)


def estruturar(ident: str, caminho: pathlib.Path | None = None) -> Norma:
    ls = linhas(caminho or FONTES / f"{ident}.html")
    norma = Norma(ident)
    primeiros = [i for i, l in enumerate(ls) if re.match(r"^Art(?:igo)?\.?\s*1\s*(?:º|°|o)?\D", l)]
    if not primeiros:
        # Norma de artigo único (LC 95/1998, art. 10, I): o artigo é "art.unico".
        k = next((i for i, l in enumerate(ls) if ROTULO_UNICO.match(l)), None)
        if k is not None:
            m = ROTULO_UNICO.match(ls[k])
            norma.add("art.unico", situacao(ls[k][m.end():]), k + 1, ls[k][m.end():])
            for n, l in enumerate(ls[k + 1:], start=k + 2):
                if FIM.match(l) or l.startswith("(") or not (mp := ROTULO_PU.match(l) or ROTULO_PAR.match(l)):
                    if FIM.match(l):
                        break
                    continue
                par = "par.unico" if ROTULO_PU.match(l) else f"par.{rotulo(mp.group(1), mp.group(2))}"
                norma.add(f"art.unico/{par}", situacao(l[mp.end():]), n, l[mp.end():])
        return norma  # sem artigos reconhecíveis (texto em imagem, ou norma de artigo único sem rótulo)
    # A CLT vem precedida do decreto-lei que a aprova, com seu próprio art. 1º.
    inicio = primeiros[1] if ident == "CLT" else primeiros[0]
    art = par = inc = ali = None
    proprio = 0  # número do último artigo da própria norma
    alterando = False  # dentro de texto de outra norma, sem aspas
    grupo, n_grupos, cabecalho = None, 0, False  # incisos agrupados sob títulos em caixa alta, dentro do artigo
    ali_topo = None  # alínea direto sob artigo ou parágrafo, que pode ter incisos (estilo antigo da CLT)
    aspas = False
    embutido = False  # o texto alterado recomeça a numeração ("Art. 1º" de uma consolidação inteira)
    ultima_linha: dict[int, int] = {}  # número do artigo -> última linha em que "Art. N" abre a linha
    for k, l in enumerate(ls[inicio:], start=inicio + 1):
        if (ma := ROTULO_ART.match(l)) and not ma.group(2):
            ultima_linha[int(num(ma.group(1)))] = k
    for n, l in enumerate(ls[inicio:], start=inicio + 1):
        if FIM.match(l) or re.fullmatch(r"A\s*N\s*E\s*X\s*O(\s+[IVXL\d]+)?\.?|ANEXOS?( [IVXL\d]+)?\b.{0,80}", l) or (
                n > inicio + 1 and sem_acento(l).startswith("ato das disposicoes constitucionais transitorias")):
            break  # fim da norma; o ADCT da Constituição de SP fica fora
        # Texto entre aspas é o de outra norma que esta altera ("Art. 1.071 ... passa a vigorar ...: \"Art. 216-A ...\"").
        ma = ROTULO_ART.match(l)
        if (aspas or alterando) and ma and not ma.group(2) and int(num(ma.group(1))) <= proprio:
            embutido = True
        proximo = bool(art and ma and not ma.group(2) and int(num(ma.group(1))) == proprio + 1
                       and (not embutido or ultima_linha.get(proprio + 1) == n))
        if aspas and not proximo:
            aspas = not FECHA_ASPAS.search(l)
            continue
        aspas = False  # o próximo artigo desta norma fecha a citação que ficou sem aspas de fecho
        if ABRE_ASPAS.match(l):
            aspas = len(l) < 3 or not FECHA_ASPAS.search(l[1:])
            continue
        if l.startswith("(") or (ident == "CESP" and (l.startswith("-") or NOTA_LINHA.match(l))):
            # Nota editorial em linha própria: diz qual norma deu a redação do último dispositivo.
            if norma.disp and not norma.disp[-1][4]:
                norma.disp[-1][4] = origem(l)
            continue
        if alterando:
            if not proximo:
                continue
            alterando = False
        if art is not None and ALTERACAO_ROTULADA.match(l):
            alterando = True
            continue
        if CAIXA_ALTA.match(l) and not ESTRUTURA.match(l):
            cabecalho = True
            continue
        if ESTRUTURA.match(l):
            cabecalho, grupo = False, None
        m = ROTULO_ARTS.match(l)
        if m and situacao(l[m.end():]) != "V":
            sit = situacao(l[m.end():])
            for k in range(int(num(m.group(1))), int(num(m.group(2))) + 1):
                art, par, inc, ali = f"art.{k}", None, None, None
                norma.add(art, sit, n, l)
            continue
        if (m := ROTULO_ART.match(l)):
            art, par, inc, ali, ali_topo = f"art.{rotulo(m.group(1), m.group(2))}", None, None, None, None
            grupo, n_grupos, cabecalho = None, 0, False
            if not m.group(2):
                proprio, embutido = int(num(m.group(1))), False
            norma.add(art, situacao(l[m.end():]), n, l[m.end():])
            alterando = bool(ANUNCIA.search(re.sub(r"\s*\([^()]*\)\s*$", "", NOTA.sub("", l))))
            continue
        if art is None:
            continue
        if (m := FAIXA.match(l)) and situacao(l[m.end():]) != "V":
            # "5 a 15 - declarados inconstitucionais": cada item da faixa, com a mesma situação.
            pai = (par or art) if ident == "CESP" else (ali or inc or par or art)
            nivel = "inc" if m.group(1)[0] in "IVXLCDM" else "item"
            if nivel == "item":
                for k in range(int(m.group(1)), int(m.group(2)) + 1):
                    norma.add(f"{pai}/item.{k}", situacao(l[m.end():]), n, l[m.end():])
            continue
        if (m := FAIXA_PAR.match(l)) and situacao(l[m.end():]) != "V":
            # "§§ 4 a 7 (Revogados ...)": cada parágrafo da faixa, com a mesma situação.
            ks = range(int(m.group(1)), int(m.group(3)) + 1) if m.group(2) != "e" else (int(m.group(1)), int(m.group(3)))
            for k in ks:
                par, inc, ali, ali_topo = f"{art}/par.{k}", None, None, None
                norma.add(par, situacao(l[m.end():]), n, l[m.end():])
            grupo, cabecalho = None, False
            continue
        if (m := ROTULO_PU.match(l) or ROTULO_PAR.match(l)):
            grupo, cabecalho = None, False
        if (m := ROTULO_PU.match(l)):
            par, inc, ali, ali_topo = f"{art}/par.unico", None, None, None
            norma.add(par, situacao(l[m.end():]), n, l[m.end():])
        elif (m := ROTULO_PAR.match(l)):
            par, inc, ali, ali_topo = f"{art}/par.{rotulo(m.group(1), m.group(2))}", None, None, None
            norma.add(par, situacao(l[m.end():]), n, l[m.end():])
        elif (m := ROTULO_INC.match(l)) or (
            (m := ROTULO_INC_PAR.match(l))
            and inteiro(m.group(1)) == (inteiro(inc.rpartition(".")[2]) + 1 if inc else 1)
        ):
            if cabecalho and m.group(1) == "I":
                n_grupos += 1
                grupo = f"{par or art}/grp.{n_grupos}"
                norma.add(grupo, "V", n - 1, "")
                inc = ali = None
            cabecalho = False
            inc, ali = f"{ali_topo or grupo or par or art}/inc.{rotulo(m.group(1), m.group(2))}", None
            norma.add(inc, situacao(l[m.end():]), n, l[m.end():])
        elif (m := ROTULO_ALI.match(l)):
            letra = m.group(1)
            # Lista de alíneas que recomeça sob um título em caixa alta (créditos por ministério): um grupo novo.
            if cabecalho and letra == "a" and inc is None:
                n_grupos += 1
                grupo = f"{par or art}/grp.{n_grupos}"
                norma.add(grupo, "V", n - 1, "")
                ali = ali_topo = None
            cabecalho = False
            # Alínea seguinte à de cima, depois dos incisos dela: volta ao nível do artigo.
            if ali_topo and inc and inc.startswith(ali_topo + "/") and ord(letra) - ord(ali_topo[-1]) in (1, 2):
                inc = None
            if inc is None:
                ali_topo = f"{grupo or par or art}/ali.{rotulo(letra, m.group(2))}"
            ali = f"{inc or grupo or par or art}/ali.{rotulo(letra, m.group(2))}"
            norma.add(ali, situacao(l[m.end():]), n, l[m.end():])
        elif (m := ROTULO_ITEM.match(l)):
            # Lista que recomeça sob um título em caixa alta (quadros de cargos): um grupo novo.
            if cabecalho and m.group(1) == "1":
                n_grupos += 1
                grupo = f"{par or art}/grp.{n_grupos}"
                norma.add(grupo, "V", n - 1, "")
                inc = ali = None
            cabecalho = False
            # Itens numerados: sob alínea (federal) ou direto sob artigo/parágrafo (Constituição de SP).
            pai = (grupo or par or art) if ident == "CESP" else (ali or inc or grupo or par or art)
            end = f"{pai}/item.{rotulo(m.group(1), m.group(2))}"
            norma.add(end, situacao(l[m.end():]), n, l[m.end():])
            if ident == "CESP":
                inc, ali = end, None  # na Constituição de SP o item faz o papel do inciso e tem alíneas
    norma = sem_quantidades(norma)
    if ident != "CESP":
        # Item com incisos ou alíneas dentro, ou itens e incisos lado a lado: hierarquia invertida, de
        # tabela de créditos e não de texto articulado (LC 95: inciso > alínea > item). Fica só o artigo.
        tipos: dict[str, set[str]] = {}
        for d in norma.disp:
            pai, _, ult = d[0].rpartition("/")
            tipos.setdefault(pai, set()).add(ult.split(".")[0])
        invertidos = {p.split("/")[0] for p, ts in tipos.items()
                      if re.search(r"/item\.[^/]+$", p) and ts & {"inc", "ali"} or {"item", "inc"} <= ts}
        if invertidos:
            norma.disp = [d for d in norma.disp if "/" not in d[0] or d[0].split("/")[0] not in invertidos]
    return norma


def sem_quantidades(norma: Norma) -> Norma:
    """Tira os "itens" de quadros de cargos ("1 - Diretor", "1 - Chefe", "4 - Assistente"), em que o
    número é a quantidade: uma lista de itens em que o mesmo número aparece duas vezes seguidas. Faz o
    mesmo com "incisos" sob um título em caixa alta que se repetem ("I - 1 Transmissor", "I - 2 Antena"),
    que são códigos de uma relação anexa."""
    filhos: dict[tuple[str, str], list[str]] = {}
    for d in norma.disp:
        pai, _, ult = d[0].rpartition("/")
        tipo = ult.split(".")[0] + "."
        if tipo == "item." or (tipo == "inc." and pai.rpartition("/")[2].startswith("grp.")):
            filhos.setdefault((pai, tipo), []).append(ult)
    quadros = {p + "/" + t for (p, t), fs in filhos.items() if any(a == b for a, b in zip(fs, fs[1:]))}
    if quadros:
        norma.disp = [d for d in norma.disp if not any(d[0].startswith(q) for q in quadros)]
    return norma


# --- Remissões ---------------------------------------------------------------

ROMANO = r"[IVXLCDM]+(?:-[A-Z])?"
ALVO_ART = NUM + ORD + r"(?:\s*-\s*([A-Z]{1,2})(?![a-z]))?"
CADEIA = re.compile(
    r"(?:(?P<pre>(?:(?:al[íi]nea|al[íi]neas)\s+\"?(?P<ali>[a-z])\"?\s+d[oa]s?\s+)?"
    r"(?:(?:inciso|incisos)\s+(?P<inc>" + ROMANO + r")\s+d[oa]s?\s+)?"
    r"(?:(?:caput)\s+d[oa]\s+)?"
    r"(?:(?:§|par[áa]grafo)\s*(?P<par>\d+)" + ORD + r"(?:-(?P<parsuf>[A-Z]))?\s+d[oa]\s+|(?P<pu>par[áa]grafo [úu]nico)\s+d[oa]\s+)?))?"
    r"\bart(?:igo)?s?\.?\s*(?P<art>\d+(?:\.\d{3})*)" + ORD + r"(?P<artsuf>(?:-[A-Z]{1,2})+)?\b"
    r"(?P<pos>(?:,\s*(?:caput|§\s*\d+" + ORD + r"(?:-[A-Z])?|par[áa]grafo [úu]nico|" + ROMANO + r"(?![a-z])|\"[a-z]\"|[a-z](?=\s*(?:[,;.)]|$))))*)",
    re.I,
)
# Continuação de uma enumeração ("arts. 51, § 1º, 53, segunda parte, e 54 do Código Penal"): a norma nomeada
# no fim vale para todos os itens.
TOK = (
    r'\s*,?\s*(?:(?:e|ou)\s+)?(?:(?:n[oa]s?|d[oa]s?|a[os]?|à|o)\s+)?'
    r'(?:caput|§§?\s*\d+[º°]?(?:-[A-Z])?(?:\s*(?:,|e)\s*\d+[º°]?)*|par[áa]grafo [úu]nico|incisos?\s+[IVXLC]+(?:-[A-Z])?|'
    r'al[íi]neas?\s+"?[a-z]"?|arts?\.\s*\d[\d.]*[º°]?(?:-[A-Z]+)*|artigos?\s+\d[\d.]*[º°]?(?:-[A-Z]+)*|'
    r'\d[\d.]*[º°]?(?:-[A-Z]+)*(?![\d/])|[IVXLC]+(?:-[A-Z])?\b|"[a-z]"|[a-z](?=\s*,)|segs?\.|seguintes|segunda parte|primeira parte|in fine)'
)
CAUDA = re.compile(f"(?:{TOK})*")
INTERNA = re.compile(r"^\s*,?\s*(?:e\s+[^,;]{0,40}?\s+)?(deste|desta|desse|dessa)\s+(Lei|C[óo]digo|Constitui[çc][ãa]o|Consolida[çc][ãa]o|Estatuto|Ato)", re.I)
EXTERNA = re.compile(
    r"^\s*,?\s*(?:(?:e|a|ao)\s+\d[\w.º°-]*\s+)?(?:,\s*)?d[oa]s?\s+(?P<nome>"
    r"Constitui[çc][ãa]o de \d{4}|Constitui[çc][ãa]o (?:do Estado|Estadual)|(?:mesm|referid|citad|aludid|mencionad)[oa]s?\s+\w+|"
    r"Constitui[çc][ãa]o(?: Federal| da Rep[úu]blica)?|Ato das Disposi[çc][õo]es Constitucionais Transit[óo]rias|ADCT|"
    r"C[óo]digo [A-ZÁÉÍÓÚa-záéíóúç ]+?(?=[,;:.)”\"]|\s(?:e|ou|que|para|com|em|no|na|nos|nas|por|ao|aos|à|às)\s|$)|"
    r"Consolida[çc][ãa]o das Leis do Trabalho|CLT|Estatuto da Crian[çc]a e do Adolescente|Lei Complementar\s+n[ºo°]?\s*[\d.]+|"
    r"Lei\s+n[ºo°]?\s*[\d.]+|Decreto-Lei\s+n[ºo°]?\s*[\d.]+|Decreto|Emenda|Medida|Regimento|Resolu[çc][ãa]o|Conven[çc][ãa]o|Tratado|Pacto|Lei de|Lei Org[âa]nica|"
    r"Lei das|Lei do|Lei da|Lei Federal|Lei Estadual|Lei Municipal|[A-Z]{2,})",
)
NOMES = {
    "constituicao federal": "CF", "constituicao da republica": "CF", "constituicao": "CF",
    "ato das disposicoes constitucionais transitorias": "ADCT", "adct": "ADCT",
    "codigo civil": "CC", "codigo de processo civil": "CPC", "codigo penal": "CP",
    "codigo de processo penal": "CPP", "consolidacao das leis do trabalho": "CLT", "clt": "CLT",
    "codigo tributario nacional": "CTN", "codigo de defesa do consumidor": "CDC",
    "estatuto da crianca e do adolescente": "ECA",
    "lei 10406": "CC", "lei 13105": "CPC", "lei 5172": "CTN", "lei 8078": "CDC", "lei 8069": "ECA",
    "decreto-lei 2848": "CP", "decreto-lei 3689": "CPP", "decreto-lei 5452": "CLT",
    "lei 8112": "L8112", "lei 9504": "LE", "lei complementar 101": "LRF", "lei complementar 95": "LC95",
}


def sem_acento(s: str) -> str:
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def norma_citada(nome: str, origem: str) -> str | None:
    k = sem_acento(nome)
    k = re.sub(r"\s+n[o°]?\s*", " ", k).replace(".", "").strip()
    k = re.sub(r"\s+", " ", k)
    if k == "constituicao" and origem == "CESP":
        return None  # "desta Constituição" já foi tratado; "da Constituição" sozinho é ambíguo em SP
    return NOMES.get(k)


# Código ou Constituição que um nome designava em cada época: (nome no núcleo, primeiro ano em que vale
# a versão, identificador). Sem versão no inventário (Constituições anteriores a 1988, a Consolidação
# das Leis Penais de 1932), None. Anos de entrada em vigor, não de publicação; o ano da troca fica
# ambíguo e também dá None.
EPOCAS = {
    "CF": [(0, None), (1989, "CF")],
    "ADCT": [(0, None), (1989, "ADCT")],
    "CC": [(1917, "LEI-3071-1916"), (2003, None), (2004, "CC")],
    "CPC": [(0, None), (1940, "DEL-1608-1939"), (1974, "LEI-5869-1973"), (2016, None), (2017, "CPC")],
    "CP": [(0, None), (1943, "CP")],
    "CPP": [(0, None), (1943, "CPP")],
    "CLT": [(0, None), (1944, "CLT")],
    "CTN": [(0, None), (1967, "CTN")],
    "CDC": [(0, None), (1991, "CDC")],
    "ECA": [(0, None), (1991, "ECA")],
}


def conforme_epoca(alvo: str | None, ano: int) -> str | None:
    """O código que o nome designava no ano em que o texto foi escrito."""
    if alvo not in EPOCAS:
        return alvo
    escolhido = None
    for inicio, ident in EPOCAS[alvo]:
        if ano >= inicio:
            escolhido = ident
    return escolhido


def ano_do_texto(origem: str, ano_norma: int) -> int:
    """Ano em que o texto do dispositivo foi escrito: o da norma que lhe deu a redação, se anotada."""
    m = re.search(r"/(\d{4})$", origem)
    return int(m.group(1)) if m else ano_norma


NIVEL = {"par": 0, "inc": 1, "ali": 2}


def enderecos(m: re.Match, art_atual: str) -> list[str]:
    """Endereços citados. Partes do mesmo nível são irmãs: "art. 7º, IV, VII" cita dois incisos."""
    a = f"art.{num(m['art'])}" + (m["artsuf"] or "").upper()
    pre_par = f"par.{m['par']}" + (f"-{m['parsuf']}" if m["parsuf"] else "") if m["par"] else ("par.unico" if m["pu"] else None)
    if pre_par or m["inc"] or m["ali"]:
        caminho = [a] + [x for x in (pre_par, m["inc"] and f"inc.{m['inc']}", m["ali"] and f"ali.{m['ali'].lower()}") if x]
        return ["/".join(caminho)]
    partes = []
    for parte in re.split(r",\s*", m["pos"] or "")[1:]:
        parte = parte.strip().strip('"')
        if not parte or parte.lower() == "caput":
            continue
        if parte.startswith("§"):
            pm = re.match(r"§\s*(\d+)" + ORD + r"(?:-([A-Z]))?", parte)
            partes.append(f"par.{pm.group(1)}" + (f"-{pm.group(2)}" if pm.group(2) else ""))
        elif sem_acento(parte).startswith("paragrafo unico"):
            partes.append("par.unico")
        elif re.fullmatch(ROMANO, parte):
            partes.append(f"inc.{parte}")
        elif partes and partes[-1].startswith("inc."):
            partes.append(f"ali.{parte}")
        else:
            break
    out, pilha = [], []
    for p in partes:
        if pilha and NIVEL[p.split(".")[0]] <= NIVEL[pilha[-1].split(".")[0]]:
            out.append("/".join([a] + pilha))
            while pilha and NIVEL[pilha[-1].split(".")[0]] >= NIVEL[p.split(".")[0]]:
                pilha.pop()
        pilha.append(p)
    out.append("/".join([a] + pilha))
    return out


# Lei citada por inteiro: "Lei nº 8.078, de 11 de setembro de 1990", "Decreto-Lei nº 2.848/1940".
LEI_CITADA = re.compile(
    r"(?P<nome>(?:Lei Complementar|Decreto-Lei|Lei)\s+n\s*[ºo°]?\.?\s*(?P<num>\d+(?:\.\d{3})*))"
    r"(?:\s*,?\s*de\s+(?:1º|\d{1,2})[º°]?\s+de\s+[a-zç]+\s+de\s+(?P<ano>\d{4})|\s*/\s*(?P<ano2>\d{4}|\d{2})\b)?"
)


# Dispositivo que revoga ou altera outro: a remissão já cumpriu seu papel quando a norma entrou em vigor,
# e o estado atual do alvo (revogado, renumerado) não diz nada sobre ela.
OPERATIVA = re.compile(
    r"revoga[m]?-se|fica[m]? revogad|\brevoga\b|revogad[oa]s?,? (?:as disposi|expressamente)|passa[m]? a vigorar|passa[m]? a ter a seguinte|d[êe]-se .{0,120}reda[çc][ãa]o|"
    r"acrescente[m]?-se|suprima[m]?-se|renumere[m]?-se|fica[m]? (?:acrescid|suprimid|alterad|renumerad)",
    re.I,
)
TODOS_DA = re.compile(r"\b(?:todos|todas|ambos|ambas|tudo)\s*,?\s+d[oa]s?\s+(?!mesm|refer|cit|aludid)\S", re.I)
# Só rótulos e conectivos entre a remissão e a norma: ", item III, ", " e seu parágrafo único ", " até 99 ".
ENTRE_ROTULOS = re.compile(
    r"(?:[\s,;]|\b(?:e|até|a|seu|sua|caput|combinad[oa]s?|com|itens?|incisos?|letras?|al[íi]neas?|n[ºo°.]?|"
    r"par[áa]grafos?|[úu]nico|todos|[IVXLC]+|\d+[ºo°]?(?:-[A-Z])?|[a-z])\b|[ºª°]|§+|[\"“”'][a-z][\"“”'])*",
    re.I,
)


def remissoes(norma: Norma, resolver=None, leis: bool = False, ano: int | None = None) -> list[tuple[str, str, str, str]]:
    """Remissões do texto vigente. `resolver(texto)` diz qual norma do corpus o início de `texto`
    nomeia ("Lei nº 8.078, de 11 de setembro de 1990"), ou None; sem ele, só as normas de NOMES.
    Com `leis`, também as citações de uma lei inteira, com endereço vazio. Com `ano` (o da norma),
    um código citado pelo nome é o que valia quando o texto foi escrito (`conforme_epoca`)."""
    out = []
    ultimo_art = max((int(re.match(r"\d+", d[0][4:])[0]) for d in norma.disp
                      if "/" not in d[0] and re.match(r"art\.\d", d[0])), default=0)
    for end, sit, _, texto, orig in norma.disp:
        if sit != "V" or OPERATIVA.search(texto):
            continue
        art_atual = end.split("/")[0]
        limpo = NOTA.sub(" ", texto)
        # "parágrafo único, inciso I do art. 34" -> "inciso I do parágrafo único do art. 34"
        limpo = re.sub(r"(par[áa]grafo [úu]nico),\s*(incisos?\s+[IVXLC]+)\s+d[oa]\s+", r"\2 do \1 do ", limpo)
        # "o art. 87, o art. 88 e o art. 90, todos da Lei nº 8.213": a lista inteira é de outra norma.
        fim_listas = [t.start() for t in TODOS_DA.finditer(limpo)]
        for m in CADEIA.finditer(limpo):
            depois = limpo[m.end():m.end() + 400]
            depois = depois[CAUDA.match(depois).end():]
            if INTERNA.match(depois):
                alvo = norma.id
            elif (e := EXTERNA.match(depois)):
                alvo = norma_citada(e["nome"], norma.id)
                if ano is not None and alvo is not None:
                    alvo = conforme_epoca(alvo, ano_do_texto(orig, ano))
                    if alvo is None:
                        continue
                if alvo is None and resolver is not None:
                    alvo = resolver(depois[e.start("nome"):])
                if alvo is None:
                    continue
            elif re.match(r"^\s*,?\s*d[oa]s?\s+(?!caput|artigo|art\b|par[áa]grafo|§|inciso|al[íi]nea|item)\S", depois, re.I):
                continue  # \"do código penal\", \"do decreto-lei n. 2.490\": outra norma, que não se identificou
            else:
                # Sem norma nomeada logo depois: interna, a menos que a frase cite outra norma antes
                # ("a Lei nº 9.096, em seu art. 5º"), caso em que é ambígua e fica de fora.
                antes = re.split(r"[;:]|\.\s+(?=[A-ZÁÉÍÓÚ])", limpo[:m.start()])[-1]
                if re.search(r"(Lei|Decreto|C[óo]digo|Constitui[çc][ãa]o|Emenda|Medida Provis[óo]ria|Conven[çc][ãa]o|CLT|Consolida[çc][ãa]o|Estatuto|Regulamento)\b", antes) and not re.search(r"(desta|deste)\s+\w+[^;]*$", antes):
                    continue
                if norma.id == "ADCT":
                    continue
                if any(f > m.end() and not re.search(r"\.\s+[A-ZÁÉÍÓÚ]|\bdest[ae]\b", limpo[m.end():f]) for f in fim_listas):
                    continue
                # "artigo 178, item III, da Lei nº 1.711", "art. 41 e seu parágrafo único da Consolidação":
                # a norma vem depois de outros rótulos, ainda na mesma oração.
                oracao = re.split(r"[;:]|\.\s", depois[:200])[0]
                outra = re.search(r"\bd[oa]s?\s+(Lei|Decreto|C[óo]digo|Consolida|CLT|Regulamento|Estatuto|Constitui|Medida|Ato|Resolu|Conven)", oracao)
                if outra and ENTRE_ROTULOS.fullmatch(oracao[:outra.start()]):
                    continue
                # Artigo além do último desta norma, sem "desta Lei": cita outra, que o texto não nomeia
                # ("crimes de envenenamento (art. 270, caput, ...)", do Código Penal).
                if ultimo_art and (n_art := re.match(r"art\.(\d+)", next(iter(enderecos(m, art_atual)), ""))) and int(n_art[1]) > ultimo_art:
                    continue
                alvo = norma.id
            trecho = limpo[m.start():m.end()].strip()
            for a in enderecos(m, art_atual):
                out.append((end, alvo, a, trecho))
        # "§ 2º deste artigo", "inciso III do caput deste artigo", "parágrafo único deste artigo"
        for m in re.finditer(
            r"(?:(?:inciso|incisos)\s+(" + ROMANO + r")\s+d[oa]\s+(?:caput\s+d[oa]\s+)?)?(?:(?:§\s*(\d+)" + ORD + r"(?:-([A-Z]))?|(par[áa]grafo [úu]nico))\s+)?deste\s+artigo",
            limpo,
        ):
            if not (m.group(1) or m.group(2) or m.group(4)):
                continue
            caminho = [art_atual]
            if m.group(2):
                caminho.append(f"par.{m.group(2)}" + (f"-{m.group(3)}" if m.group(3) else ""))
            elif m.group(4):
                caminho.append("par.unico")
            if m.group(1):
                caminho.append(f"inc.{m.group(1)}")
            out.append((end, norma.id, "/".join(caminho), m.group(0)))
        if leis and resolver is not None:
            vistas = set()
            for m in LEI_CITADA.finditer(limpo):
                alvo = resolver(limpo[m.start():])
                if alvo and alvo != norma.id and alvo not in vistas:
                    vistas.add(alvo)
                    out.append((end, alvo, "", m.group(0)))
    return out


def corpus_lean(normas: list[dict]) -> str:
    """Direito/Corpus.lean. Leva o SHA-256 de cada arquivo de dados: o Lake só recompila o que
    mudou, e include_str não conta como dependência, então o hash muda o arquivo quando os dados mudam."""
    out = ["import Direito.Basico", "", "/-! O corpus: cada norma lida do seu arquivo em `dados/`, gerado do texto oficial",
           "por `scripts/estruturar.py`, que também gera este arquivo. -/", "", "namespace Direito", ""]
    for n in normas:
        h = hashlib.sha256((SAIDA / f"{n['id']}.tsv").read_bytes()).hexdigest()
        out += [f"/-- {n['nome']}. Dados: SHA-256 `{h}`. -/",
                f'def {n["id"]} : Norma := Norma.ler "{n["id"]}" (include_str "../dados/{n["id"]}.tsv")', ""]
    out += ["def corpus : List Norma :=", "  [" + ", ".join(n["id"] for n in normas) + "]", "", "end Direito", ""]
    return "\n".join(out)


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    normas = json.loads((RAIZ / "fontes.json").read_text())["normas"]
    ids = [n["id"] for n in normas]
    if len(sys.argv) > 1:
        ids = sys.argv[1:]
    for ident in ids:
        norma = estruturar(ident)
        refs = remissoes(norma)
        with open(SAIDA / f"{ident}.tsv", "w", encoding="utf-8") as f:
            for end, sit, n, _, orig in norma.disp:
                f.write(f"D\t{end}\t{sit}\t{n}\t{orig}\n")
            for origem, alvo, a, trecho in refs:
                f.write(f"R\t{origem}\t{alvo}\t{a}\t{trecho.replace(chr(9), ' ')}\n")
        arts = sum(1 for d in norma.disp if "/" not in d[0])
        print(f"{ident}: {arts} artigos, {len(norma.disp)} dispositivos, {len(refs)} remissões")
    (RAIZ / "lean" / "Direito" / "Corpus.lean").write_text(corpus_lean(normas))


if __name__ == "__main__":
    main()
