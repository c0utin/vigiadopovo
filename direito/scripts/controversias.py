"""Controvérsias: superação legislativa do STF, leis copiadas, projetos e votações.

Liga os achados do direito/ a casos reais. Cinco questões, uma seção cada:

  1. Superação legislativa: leis e emendas posteriores a uma decisão do STF que a reeditam ou a
     invertem. Casos conhecidos conferidos nos textos, mais uma busca sistemática (mesmo dispositivo
     alterado depois da decisão, pela ficha do Senado; e ementa parecida, por TF-IDF), rotulada à mão.
  2. Leis estaduais e municipais derrubadas, agrupadas por tema (palavras-chave + TF-IDF), com as leis
     aprovadas depois de o STF já ter decidido a questão.
  3. Projetos na Câmara que propõem de novo o que o STF derrubou, ou que mexem em dispositivo com
     decisão do STF.
  4. Votos nominais nesses temas e partido dos autores; testes com correção de Holm.
  5. Tempo desde a decisão para os 15 dispositivos anulados que o Senado mostra vigentes sem nota e
     as 18 remissões a dispositivo anulado; e se algum projeto tentou corrigir.

Lê, sem alterar: direito/.fontes/stf/acordaos.jsonl, direito/.fontes/todas/*.json|html,
direito/.fontes/{CF,ADCT}.html, direito/lean/dados/stf/decisoes.tsv, direito/lean/projetos/*.tsv,
direito/resultados/{stf-estados-municipios,norma}.tsv, direito/inventario.json, static/dados.json,
static/legislativo.json, static/deputados-mandatos.json.
Rede (só na primeira vez; as respostas ficam em direito/.fontes/controversias/):
dadosabertos.camara.leg.br e legis.senado.leg.br/dadosabertos.

Escreve direito/resultados/controversias/*.tsv e resumo.md. Só a biblioteca padrão; sementes fixas.

Uso: python3 -I direito/scripts/controversias.py
"""

import hashlib
import html
import json
import math
import pathlib
import random
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import date, datetime

RAIZ = pathlib.Path(__file__).resolve().parent.parent
REPO = RAIZ.parent
FONTES = RAIZ / ".fontes"
CACHE = FONTES / "controversias"
SAIDA = RAIZ / "resultados" / "controversias"
HOJE = date(2026, 12, 9)  # data de referência fixa: rodar de novo dá os mesmos números
CAMARA = "https://dadosabertos.camara.leg.br/api/v2/"
SENADO = "https://legis.senado.leg.br/dadosabertos/legislacao/"
ANULA = {"nula", "suspensa", "nao-recepcionada", "expressao", "sem-nulidade"}
NUCLEO_TODAS = {"CLT": "DEL-5452-1943", "CPP": "DEL-3689-1941", "CP": "DEL-2848-1940", "CC": "LEI-10406-2002",
                "ECA": "LEI-8069-1990", "L8112": "LEI-8112-1990", "LE": "LEI-9504-1997", "CPC": "LEI-13105-2015",
                "CTN": "LEI-5172-1966", "CDC": "LEI-8078-1990", "LRF": "LCP-101-2000", "LC95": "LCP-95-1998"}

# =================================================================================================
# Utilidades
# =================================================================================================


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(c) != "Mn")


def limpo(s):
    return re.sub(r"\s+", " ", s or "").strip()


def get(url, accept="application/json", binario=False):
    """GET com cache em disco. A mesma URL sempre devolve o mesmo conteúdo depois da primeira vez."""
    CACHE.mkdir(parents=True, exist_ok=True)
    arq = CACHE / "http" / (hashlib.sha1(url.encode()).hexdigest() + (".bin" if binario else ".txt"))
    if arq.exists():
        return arq.read_bytes() if binario else arq.read_text(encoding="utf-8")
    arq.parent.mkdir(exist_ok=True)
    erro = None
    for tentativa in range(6):
        try:
            req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "vigiadopovo-direito/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                corpo = r.read()
            break
        except urllib.error.HTTPError as e:
            erro = e
            if e.code == 404:
                corpo = b""
                break
            time.sleep(2 + 3 * tentativa)
        except Exception as e:  # noqa: BLE001 — rede instável: tenta de novo
            erro = e
            time.sleep(2 + 3 * tentativa)
    else:
        raise RuntimeError(f"falhou: {url}: {erro}")
    if binario:
        arq.write_bytes(corpo)
        return corpo
    texto = corpo.decode("utf-8", errors="replace")
    arq.write_text(texto, encoding="utf-8")
    return texto


def get_json(url):
    t = get(url)
    return json.loads(t) if t.strip() else {}


def camara_lista(caminho, params):
    """Todas as páginas de um endpoint de lista da Câmara."""
    out = []
    pagina = 1
    while True:
        q = dict(params, pagina=pagina, itens=100)
        d = get_json(CAMARA + caminho + "?" + urllib.parse.urlencode(q, doseq=True))
        out += d.get("dados", [])
        if not any(link.get("rel") == "next" for link in d.get("links", [])):
            return out
        pagina += 1


def tsv(caminho):
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    cab = linhas[0].split("\t")
    return [dict(zip(cab, l.split("\t"))) for l in linhas[1:] if l.strip()]


def gravar(nome, cab, linhas):
    SAIDA.mkdir(parents=True, exist_ok=True)

    def cel(x):
        if isinstance(x, float):
            return "" if math.isnan(x) else f"{x:.4g}"
        return limpo(str(x)).replace("\t", " ")
    with open(SAIDA / nome, "w", encoding="utf-8") as f:
        f.write("\t".join(cab) + "\n")
        for l in linhas:
            f.write("\t".join(cel(x) for x in l) + "\n")


def data_br(s):
    return datetime.strptime(s, "%d/%m/%Y").date()


def anos_entre(d1, d2=HOJE):
    return (d2 - d1).days / 365.25

# --- Estatística ----------------------------------------------------------------------------------


TESTES = []  # [questão, descrição, n, estatística, p]


def registrar(q, desc, n, estat, p):
    TESTES.append([q, desc, n, estat, p])
    return p


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def chi2_estat(tab):
    lin = [sum(r) for r in tab]
    col = [sum(c) for c in zip(*tab)]
    n = sum(lin)
    x = 0.0
    for i, r in enumerate(tab):
        for j, o in enumerate(r):
            e = lin[i] * col[j] / n
            if e > 0:
                x += (o - e) ** 2 / e
    return x


def chi2_perm(tab, reps=20000, semente=7):
    """Qui-quadrado de independência com p por permutação (válido com caselas pequenas)."""
    obs = chi2_estat(tab)
    rotulos_l = [i for i, r in enumerate(tab) for _ in range(sum(r))]
    rotulos_c = [j for r in tab for j, o in enumerate(r) for _ in range(o)]
    rng = random.Random(semente)
    k = len(tab)
    m = len(tab[0])
    maior = 0
    for _ in range(reps):
        rng.shuffle(rotulos_c)
        t = [[0] * m for _ in range(k)]
        for a, b in zip(rotulos_l, rotulos_c):
            t[a][b] += 1
        if chi2_estat(t) >= obs - 1e-9:
            maior += 1
    return obs, (maior + 1) / (reps + 1)


def holm(ps):
    ordem = sorted(range(len(ps)), key=lambda i: ps[i])
    out = [0.0] * len(ps)
    acum = 0.0
    m = len(ps)
    for pos, i in enumerate(ordem):
        acum = max(acum, min(1.0, (m - pos) * ps[i]))
        out[i] = acum
    return out


def fmt_p(p):
    return "< 0,0001" if p < 1e-4 else f"{p:.4f}".replace(".", ",")

# =================================================================================================
# Fontes locais
# =================================================================================================


def carregar_acordaos():
    acc = {}
    for l in open(FONTES / "stf" / "acordaos.jsonl", encoding="utf-8"):
        r = json.loads(l)
        acc.setdefault(r["titulo"], r)
    return acc


def html_texto(caminho):
    t = caminho.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<(?:p|br|div|tr|li|h\d)[^>]*>", "\n", t)
    s = html.unescape(re.sub(r"<[^>]+>", "", t))
    return re.sub(r"[ \t\xa0]+", " ", s)


_TEXTOS = {}


def texto_lei(ident):
    """Texto compilado (Senado) de uma norma de .fontes/todas, ou CF/ADCT de .fontes."""
    if ident not in _TEXTOS:
        p = FONTES / f"{ident}.html" if ident in ("CF", "ADCT") else FONTES / "todas" / f"{ident}.html"
        _TEXTOS[ident] = html_texto(p) if p.exists() else ""
    return _TEXTOS[ident]


def ficha_lei(ident):
    p = FONTES / "todas" / f"{ident}.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))["DetalheDocumento"]["documentos"]["documento"][0]


def data_lei(ident):
    f = ficha_lei(ident)
    return data_br(f["identificacao"]["dataassinatura"]) if f else None


def lista(x):
    if x is None:
        return []
    return x if isinstance(x, list) else [x]


def vides(ident):
    f = ficha_lei(ident)
    if not f:
        return []
    out = []
    for v in lista((f.get("vides") or {}).get("vide")):
        for it in lista((v.get("itens") or {}).get("item")):
            out.append({"data": data_br(v["datAssinatura"]), "norma": v["nomeNormaPosterior"],
                        "disp": (it.get("dispositivo") or "").strip(), "tipo": it.get("comentario") or ""})
    return out


ROMANOS = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI",
           "XVII", "XVIII", "XIX", "XX", "XXI", "XXII", "XXIII", "XXIV", "XXV", "XXVI", "XXVII", "XXVIII", "XXIX", "XXX",
           "XXXI", "XXXII", "XXXIII", "XXXIV", "XXXV", "XXXVI", "XXXVII", "XXXVIII", "XXXIX", "XL"]


def endereco_vide(disp):
    """'Art. 7, caput, Inciso 21, Alínea b' -> 'art.7/inc.XXI/ali.b' (mesma notação de decisoes.tsv)."""
    out = []
    for p in (x.strip() for x in disp.split(",")):
        if not p or p.startswith("apenas") or p == "caput":
            continue
        m = re.match(r"Art\. (\S+)", p)
        if m:
            out.append("art." + m.group(1))
            continue
        if p.startswith("Parágrafo Único"):
            out.append("par.unico")
            continue
        m = re.match(r"§ (\S+)", p)
        if m:
            out.append("par." + m.group(1))
            continue
        m = re.match(r"Inciso (\d+)(-\w+)?", p)
        if m and int(m.group(1)) < len(ROMANOS):
            out.append("inc." + ROMANOS[int(m.group(1))] + (m.group(2) or ""))
            continue
        m = re.match(r"(?:Alínea|Item) (\S+)", p)
        if m:
            out.append(("ali." if p.startswith("Al") else "ite.") + m.group(1))
            continue
        out.append("?" + p)
    return "/".join(out)


def citacao(texto, padrao, antes=0, depois=420):
    """Trecho do texto a partir do padrão (regex). None se não achar: o caso fica não verificado."""
    m = re.search(padrao, texto, re.S)
    if not m:
        return None
    return "«" + limpo(texto[max(0, m.start() - antes):m.end() + depois]) + "»"

# =================================================================================================
# Questão 2 — leis estaduais e municipais derrubadas, por tema
# =================================================================================================

# Temas por palavras-chave na ementa e na decisão (minúsculas, sem acento). A ordem importa: vale o
# primeiro que casa, dos mais específicos (uma ideia que se repete) aos mais amplos (uma área inteira).
# "especifico" marca os temas que são uma mesma ideia legislativa copiada; os outros são áreas.
TEMAS = [
    ("genero-escola", True, "Escola sem partido / 'ideologia de gênero' nas escolas",
     r"ideologia de genero|genero e orientacao sexual|orientacao sexual.{0,80}(escola|ensino)|escola (sem partido|livre)|doutrinacao|neutralidade (politica|ideologica)"),
    ("linguagem-neutra", True, "Proibição de linguagem neutra",
     r"linguagem neutra|neolinguagem|linguagem inclusiva"),
    ("vaquejada-animais", True, "Vaquejada, rinhas e práticas com animais",
     r"vaquejada|\brinhas?\b|briga de galo|galos? combatente|farra do boi"),
    ("religiao-biblia", True, "Bíblia / religião oficial em lei",
     r"biblia|livros? sagrados?|laicidade|estado laico"),
    ("ex-governador-pensao", True, "Pensão ou benefício vitalício a ex-governador, ex-prefeito, ex-vereador e dependentes",
     r"ex-governador|subsidio mensal e vitalicio|pensao (especial|vitalicia|graciosa)|representacao mensal.{0,30}vitalic"),
    ("crime-responsabilidade", True, "Crimes de responsabilidade definidos pelo Estado (SV 46)",
     r"crimes? de responsabilidade|impeachment|sumula vinculante 46"),
    ("licenca-processar-governador", True, "Autorização prévia da Assembleia para atos do governador (viagem, processo, convênios)",
     r"(autorizacao|licenca) previa.{0,120}(governador|assembleia)|governador.{0,120}(autorizacao|licenca) previa"),
    ("armas", True, "Porte e posse de armas",
     r"porte de arma|armas? de fogo|material belico"),
    ("depositos-judiciais", True, "Uso de depósitos judiciais pelo Estado",
     r"depositos? judicia"),
    ("mesa-reeleicao", True, "Eleição, reeleição ou antecipação da eleição da Mesa da Assembleia",
     r"(reeleicao|reconducao|eleic\w+).{0,80}mesa (diretora|da assembleia|da camara)|mesa (diretora|da assembleia|da camara).{0,120}(reeleicao|reconducao|eleic|bienio)"),
    ("estacionamento", True, "Preço ou gratuidade de estacionamento privado",
     r"estacionamento.{0,150}(preco|tarifa|cobranca|gratuid|isencao|shopping|privad|pagamento)|(preco|tarifa|cobranca|gratuid|isencao|shopping|privad).{0,150}estacionamento"),
    ("loteria", True, "Loterias e bingos estaduais",
     r"loteria|bingo|jogos? de azar"),
    ("telecom", False, "Telecomunicações (competência privativa da União)",
     r"telecomunica|telefon|operadoras? de (servico|internet|celular)|internet|radiodifus|bloqueador"),
    ("energia", False, "Energia elétrica e gás (concessão federal)",
     r"energia eletrica|concessionarias? de energia|servicos? de energia|gas canalizado"),
    ("transito-transporte", False, "Trânsito e transporte",
     r"\btransito\b|habilitacao de condutor|carteira nacional de habilitacao|veiculos? automotores|motocicl|mototaxi|cinto de seguranca|radares?|transporte (individual|coletivo|rodoviario|intermunicipal)"),
    ("trabalho", False, "Direito do trabalho e piso salarial",
     r"direito do trabalho|piso salarial|relacoes? de trabalho|trabalhist|empregador|contrato de trabalho"),
    ("financeiro-seguros-planos", False, "Bancos, crédito, seguros e planos de saúde",
     r"instituicoes? financeiras?|bancari|emprestimos? consignad|consignacoes?|cartao de credito|seguros?|planos? (privados )?de (assistencia a )?saude|operadoras? de planos"),
    ("icms-beneficio-fiscal", False, "Benefício fiscal de ICMS sem convênio (guerra fiscal)",
     r"guerra fiscal|confaz|convenio (icms|interestadual)|beneficios? fiscais|isencao.{0,40}icms|icms.{0,80}(isencao|credito presumido|reducao de base)|incentivos? fiscais"),
    ("tributos-taxas-custas", False, "Outros tributos, taxas, custas e emolumentos",
     r"\btaxas?\b|custas|emolumentos|tributari|\bitcmd\b|\bipva\b|\bicms\b|imposto"),
    ("precatorios-rpv", False, "Precatórios e RPV",
     r"precatori|pequeno valor"),
    ("tribunal-de-contas", False, "Tribunais de Contas",
     r"tribuna(l|is) de contas|conselheiros?"),
    ("ministerio-publico", False, "Ministério Público",
     r"ministerio publico|procurador-geral de justica"),
    ("defensoria", False, "Defensoria Pública",
     r"defensori"),
    ("procuradoria-consultoria", False, "Advocacia pública e consultoria jurídica",
     r"consultoria juridica|assessoramento juridico|representacao judicial|procuradoria|procuradores? do estado|advocacia publica"),
    ("magistratura", False, "Magistratura e organização judiciária",
     r"magistrad|desembargador|loman|tribunal de justica|juiz(es)? de (direito|paz)|serventias?|cartorios?|notari"),
    ("policia-seguranca", False, "Polícias e segurança pública",
     r"policia|seguranca publica|bombeir|agentes? penitenciari|policiais"),
    ("concurso-provimento", False, "Concurso público e provimento derivado",
     r"concurso publico|provimento derivado|transposicao|ascensao funcional|efetivacao|estabilidade excepcional|servidores? nao concursad"),
    ("cargos-comissao", False, "Cargos em comissão",
     r"cargos? em comissao|cargos? comissionad|funcoes? de confianca"),
    ("remuneracao", False, "Remuneração, vinculação e teto",
     r"vinculacao|equiparacao|teto remuneratorio|subteto|reajuste|vencimentos?|remuneracao|subsidios?|gratificac|adicional"),
    ("previdencia", False, "Previdência de servidores",
     r"previdenci|aposentadori|regime proprio|pensao"),
    ("processual-penal", False, "Processo e direito penal",
     r"direito processual|processo penal|processual penal|direito penal|procedimentos? em materia processual|juizados especiais"),
    ("meio-ambiente", False, "Meio ambiente, mineração e águas",
     r"meio ambiente|ambienta|amianto|agrotoxic|florest|mineracao|recursos hidricos|aguas"),
    ("educacao", False, "Educação (outros)",
     r"educacao|ensino|escola|mensalidade|universidade"),
    ("saude", False, "Saúde (outros)",
     r"saude|medicament|hospita|\bsus\b"),
    ("vicio-iniciativa", False, "Processo legislativo (iniciativa, emenda parlamentar)",
     r"vicio de iniciativa|iniciativa (privativa|reservada)|iniciativa do (chefe|governador|poder executivo)|emenda parlamentar|aumento de despesa|processo legislativo"),
    ("organizacao-administrativa", False, "Organização administrativa e servidores (outros)",
     r"servidor|cargo|administracao publica|orgaos?|autarquia|municipi|regime juridico"),
]
TEMAS_RE = [(t, esp, nome, re.compile(p)) for t, esp, nome, p in TEMAS]
STOP = set(("de da do das dos e a o as os em no na nos nas por para com que se ao aos lei leis estado estadual "
            "federal constitucional inconstitucionalidade acao direta art arts artigo artigos n no sobre ou uniao "
            "competencia legislar legislativa privativa materia norma normas constituicao republica ementa "
            "julgada procedente procedencia pedido supremo tribunal caso exame stf precedentes adi nao sua seu "
            "pela pelo pelos pelas ser como mais deste desta este esta ato atos dispositivos dispositivo "
            "paragrafo unico inciso caput sao rel min parcialmente arguicao descumprimento preceito fundamental "
            "medida cautelar questao discussao consiste saber julgamento merito ii iii iv vi vii viii ix xi xii").split())
CIDADE = re.compile(r"Munic[íi]pio de ([A-ZÀ-Ý][\wÀ-ÿ'’ ]{2,40}?)(?:\s*[-–/,(;.]|\s+(?:do|no|de) Estado|\s+[A-Z]{2}\b|$)")


def tema_de(texto):
    for t, esp, nome, p in TEMAS_RE:
        if p.search(texto):
            return t
    return "outros"


def ano_da_lei(dec, citada):
    """Ano da norma derrubada: primeiro pela decisão ("Lei nº 7.800/2016", ", de 5 de dezembro de 1988"),
    depois pelo índice de legislação do acórdão (LEG-EST/LEG-MUN/LEG-DIS ... ANO-yyyy)."""
    m = re.search(r"n[º°o.]*\s*[\d.]+(?:-[A-Z])?\s*/\s*(\d{4})\b", dec) or \
        re.search(r"n[º°o.]*\s*[\d.]+(?:-[A-Z])?,?\s+de\s+\d{1,2}[º°]?\s*(?:de\s+)?[a-zç]+\s+de\s+(\d{4})", dec) or \
        re.search(r"n[º°o.]*\s*[\d.]+,?\s+de\s+\d{1,2}[./]\d{1,2}[./](\d{2,4})\b", dec)
    if m:
        a = m.group(1)
        return int(a) if len(a) == 4 else (1900 + int(a) if int(a) > 30 else 2000 + int(a))
    if re.search(r"Constitui[çc][ãa]o (?:do Estado|Estadual)|Constitui[çc][ãa]o d[oe] [A-Z]", dec) and not re.search(r"Emenda", dec):
        return 1989  # constituições estaduais: outubro de 1989 (texto originário)
    anos = [int(a) for c in citada for a in re.findall(r"LEG-(?:EST|MUN|DIS)\s+\S+\s+ANO-(\d{4})", c)]
    return max(anos) if anos else None


MESES = {m: i + 1 for i, m in enumerate("janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro".split())}


def data_da_lei(dec):
    """Data completa da norma derrubada, quando a decisão a traz ("de 9 de setembro de 2020", "de 25.09.91")."""
    m = re.search(r"n[º°o.]*\s*[\d.]+(?:-[A-Z])?,?\s+de\s+(\d{1,2})[º°]?\s*(?:de\s+)?([a-zç]+)\s+de\s+(\d{4})", dec)
    if m and fold(m.group(2)) in MESES:
        try:
            return date(int(m.group(3)), MESES[fold(m.group(2))], int(m.group(1)))
        except ValueError:
            return None
    m = re.search(r"n[º°o.]*\s*[\d.]+,?\s+de\s+(\d{1,2})[./](\d{1,2})[./](\d{2,4})\b", dec)
    if m:
        a = int(m.group(3))
        a = a if a > 999 else (1900 + a if a > 30 else 2000 + a)
        try:
            return date(a, int(m.group(2)), int(m.group(1)))
        except ValueError:
            return None
    return None


def lei_chave(r, dec):
    m = re.search(r"((?:Lei Complementar|Lei|Emenda Constitucional|Decreto|Resolu[çc][ãa]o|Constitui[çc][ãa]o)"
                  r"[^,;]{0,25}?n[º°o.]*\s*[\d.]+)", dec)
    return (r["uf"], fold(m.group(1)).replace(" ", "") if m else r["processo"])


def parametros_cf(citada):
    """Artigos da CF citados no índice do acórdão (LEG-FED CF ANO-1988 ART-00022 INC-00001 ...)."""
    out = []
    for c in citada:
        c1 = limpo(c)
        if not re.match(r"LEG-FED CF ANO-1988", c1):
            continue
        for m in re.finditer(r"ART-0*(\d+)(?:\s+((?:PAR|INC|LET)-\S+))?", c1):
            out.append("art." + m.group(1))
    return out


def tfidf(docs):
    df = Counter()
    toks = []
    for d in docs:
        t = [w for w in re.findall(r"[a-z]{3,}", fold(d)) if w not in STOP]
        toks.append(Counter(t))
        df.update(set(t))
    n = len(docs)
    vecs = []
    for c in toks:
        v = {w: (1 + math.log(k)) * math.log(n / df[w]) for w, k in c.items() if df[w] < 0.5 * n}
        norma = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({w: x / norma for w, x in v.items()})
    return vecs


def cos(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(w, 0.0) for w, x in a.items())


# Conferência manual: amostra (semente 11) de 60 das 1.811 decisões, lida na ementa e na decisão; o valor
# é o tema que a leitura dá (um dos TEMAS ou "outros"), comparado depois com o atribuído pelas regras.
MANUAL_TEMA = {
    "ADI 5409": "depositos-judiciais", "ADPF 484": "precatorios-rpv", "ADI 6288": "meio-ambiente", "ADPF 222": "outros",
    "ADI 7658": "tributos-taxas-custas", "ADI 5499": "organizacao-administrativa", "ADI 5407": "magistratura",
    "ADI 5818": "tributos-taxas-custas", "ADPF 1341": "processual-penal", "ADI 6500": "?",
    "ADI 2921": "organizacao-administrativa", "ADI 2892": "vicio-iniciativa", "ADI 7821": "outros", "ADI 5852": "outros",
    "ADI 5559": "cargos-comissao", "ADI 6741": "magistratura", "ADI 6647": "crime-responsabilidade",
    "ADI 7728 MC-Ref": "tributos-taxas-custas", "ADI 290": "remuneracao", "ADI 2068": "tribunal-de-contas",
    "ADI 5363": "icms-beneficio-fiscal", "ADI 400": "ministerio-publico", "ADI 260": "icms-beneficio-fiscal",
    "ADI 1977": "remuneracao", "ADI 6150": "processual-penal", "ADI 7866": "energia", "ADI 7124": "tributos-taxas-custas",
    "ADI 6762": "magistratura", "ADI 1328": "previdencia", "ADI 6584": "remuneracao", "ADI 4944": "policia-seguranca",
    "ADI 5412": "transito-transporte", "ADI 6888": "cargos-comissao", "ADI 7400": "tributos-taxas-custas",
    "ADI 6651": "crime-responsabilidade", "ADI 6847": "policia-seguranca", "ADI 2700": "magistratura",
    "ADI 6685": "mesa-reeleicao", "ADI 1064": "trabalho", "ADI 893 MC": "remuneracao", "ADI 6068": "telecom",
    "ADI 1573": "magistratura", "ADI 1509": "vicio-iniciativa", "ADI 1246": "procuradoria-consultoria",
    "ADI 2924": "precatorios-rpv", "ADPF 889": "ex-governador-pensao", "ADI 3394": "vicio-iniciativa",
    "ADI 6608": "ministerio-publico", "ADI 1201": "?", "ADI 7627": "armas", "ADI 5489": "tributos-taxas-custas",
    "ADI 4233": "concurso-provimento", "ADI 532": "transito-transporte", "ADI 6545": "remuneracao", "ADPF 1060": "outros",
    "ADI 2948": "loteria", "ADI 5946": "procuradoria-consultoria", "ADI 3246": "icms-beneficio-fiscal",
    "ADI 679 MC": "magistratura", "ADI 3852": "outros",
}
# Nos temas de ideia específica, todas as decisões derrubadas foram lidas (trecho da ementa em que a regra
# casou). Estas não são a ideia do tema e saem das contas do tema (vão para "outros").
FORA_DO_TEMA = {
    "ADI 1358": "pensão a cônjuge de vítima de homicídio, não a ex-mandatário",
    "ADI 6559": "pensão especial em geral (seguridade), não a ex-mandatário",
    "ADI 5171": "emenda de iniciativa da Mesa sobre lista tríplice do MP, não eleição da Mesa",
}


def q2(acc):
    linhas = tsv(RAIZ / "resultados" / "stf-estados-municipios.tsv")
    regs = []
    for r in linhas:
        a = acc[r["processo"]]
        ementa = limpo(a.get("ementa_texto"))
        citada = a.get("documental_legislacao_citada_texto") or []
        txt = fold(ementa[:1500] + " " + r["decisao"])
        cidade = None
        if r["esfera"] == "municipal":
            m = CIDADE.search(r["decisao"]) or CIDADE.search(ementa)
            cidade = limpo(m.group(1)) if m else "?"
        regs.append({**r, "ementa": ementa, "tema": "outros" if r["processo"] in FORA_DO_TEMA else tema_de(txt), "ano_lei": ano_da_lei(r["decisao"], citada),
                     "data_d": date.fromisoformat(r["data"]), "params": parametros_cf(citada), "data_lei": data_da_lei(r["decisao"]),
                     "lei": lei_chave(r, r["decisao"]), "cidade": cidade, "derrubou": r["efeito"] in ANULA})
    # TF-IDF: termos que explicam cada tema e coerência (vizinho mais próximo tem o mesmo tema?)
    vecs = tfidf([g["ementa"][:1500] for g in regs])
    for g, v in zip(regs, vecs):
        g["vec"] = v
    por_tema = defaultdict(list)
    for g in regs:
        por_tema[g["tema"]].append(g)
    centro = {}
    for t, gs in por_tema.items():
        c = Counter()
        for g in gs:
            for w, x in g["vec"].items():
                c[w] += x / len(gs)
        centro[t] = c
    # Coerência: cada decisão com tema vai para o centróide mais próximo (sem ela própria no centróide)
    coer = Counter()
    for g in regs:
        if g["tema"] == "outros":
            continue
        melhor, mt = -1, None
        for t, c in centro.items():
            if t == "outros":
                continue
            n = len(por_tema[t])
            cc = c if t != g["tema"] else {w: (x * n - g["vec"].get(w, 0)) / max(1, n - 1) for w, x in c.items()}
            s = cos(g["vec"], cc)
            if s > melhor:
                melhor, mt = s, t
        coer[(g["tema"], mt == g["tema"])] += 1

    tabela = []
    for t, esp, nome, _ in TEMAS_RE + [("outros", False, "Sem tema pelas palavras-chave", None)]:
        gs = por_tema.get(t, [])
        if not gs:
            continue
        der = [g for g in gs if g["derrubou"]]
        leis = {g["lei"] for g in der}
        ufs = Counter(g["uf"] for g in der)
        cidades = sorted({f"{g['cidade']}/{g['uf']}" for g in der if g["cidade"]})
        anos_lei = [g["ano_lei"] for g in der if g["ano_lei"]]
        primeira = min((g["data_d"] for g in der), default=None)
        # Leis aprovadas depois da primeira decisão do STF que derrubou lei do mesmo tema
        depois = sorted({(g["lei"], g["ano_lei"], g["processo"]) for g in der
                         if primeira and g["ano_lei"] and (g["ano_lei"] > primeira.year or
                                                           (g["data_lei"] and g["data_lei"] > primeira))}, key=lambda x: (x[1], x[2], x[0]))
        mesmo_ano = {g["lei"] for g in der if primeira and g["ano_lei"] == primeira.year and not g["data_lei"]} - {x[0] for x in depois}
        params = Counter(p for g in der for p in set(g["params"]))
        termos = [w for w, _ in sorted(centro[t].items(), key=lambda kv: (-kv[1], kv[0]))[:8]]
        c_ok = coer[(t, True)]
        c_n = c_ok + coer[(t, False)]
        tabela.append({
            "tema": t, "especifico": esp, "nome": nome, "decisoes": len(gs), "derrubadas": len(der),
            "leis": len(leis), "ufs": len(ufs), "ufs_lista": ", ".join(f"{u} {k}" for u, k in sorted(ufs.items(), key=lambda kv: (-kv[1], kv[0]))),
            "cidades": "; ".join(cidades), "ano_lei_min": min(anos_lei) if anos_lei else "",
            "ano_lei_max": max(anos_lei) if anos_lei else "",
            "anos_decisao": f"{min(g['data_d'] for g in der).year}–{max(g['data_d'] for g in der).year}" if der else "",
            "primeira": f"{min(der, key=lambda g: (g['data_d'], g['processo']))['processo']} ({primeira})" if der else "",
            "leis_depois": len({x[0] for x in depois}), "leis_com_ano": len({g["lei"] for g in der if g["ano_lei"]}),
            "mesmo_ano": len(mesmo_ano),
            "exemplos_depois": "; ".join(f"{x[2]} (lei de {x[1]})" for x in depois[-4:]),
            "params": ", ".join(f"{p} ({k})" for p, k in sorted(params.items(), key=lambda kv: (-kv[1], int(kv[0][4:])))[:4]),
            "termos": ", ".join(termos), "coerencia": f"{c_ok}/{c_n}" if c_n else "",
        })
    tabela.sort(key=lambda x: (not x["especifico"], -x["derrubadas"]))
    gravar("copias_temas.tsv", ["tema", "ideia_especifica", "descricao", "decisoes", "derrubadas", "leis_derrubadas",
                                "ufs", "ufs_lista", "municipios", "ano_lei_min", "ano_lei_max", "anos_decisao",
                                "primeira_derrubada", "leis_com_ano", "leis_aprovadas_depois_da_primeira", "leis_mesmo_ano_sem_data",
                                "exemplos_depois", "parametros_cf", "termos_tfidf", "vizinho_mesmo_tema"],
           [[x["tema"], "sim" if x["especifico"] else "não", x["nome"], x["decisoes"], x["derrubadas"], x["leis"],
             x["ufs"], x["ufs_lista"], x["cidades"], x["ano_lei_min"], x["ano_lei_max"], x["anos_decisao"],
             x["primeira"], x["leis_com_ano"], x["leis_depois"], x["mesmo_ano"], x["exemplos_depois"], x["params"], x["termos"],
             x["coerencia"]] for x in tabela])
    gravar("copias_decisoes.tsv", ["processo", "data", "efeito", "esfera", "uf", "municipio", "tema", "ano_lei",
                                   "parametros_cf", "decisao"],
           [[g["processo"], g["data"], g["efeito"], g["esfera"], g["uf"], g["cidade"] or "", g["tema"],
             g["ano_lei"] or "", ", ".join(sorted(set(g["params"]), key=lambda p: int(p[4:]))), g["decisao"][:300]]
            for g in sorted(regs, key=lambda g: (g["tema"], g["data"], g["processo"]))])
    # Amostra para conferência manual
    # Amostra para conferência manual, tirada de todas as decisões (com ou sem tema), em ordem fixa
    rng = random.Random(11)
    amostra = rng.sample(sorted(regs, key=lambda g: (g["processo"], g["data"], g["decisao"])), 60)
    conf = [[g["processo"], g["tema"], MANUAL_TEMA.get(g["processo"], "não conferido"),
             "certo" if MANUAL_TEMA.get(g["processo"]) == g["tema"] else "errado", g["ementa"][:260]] for g in amostra]
    gravar("copias_conferencia.tsv", ["processo", "tema_atribuido", "tema_lido", "resultado", "ementa"], conf)
    return {"regs": regs, "tabela": tabela, "amostra": amostra, "coer": coer}

# =================================================================================================
# Questão 1 — superação legislativa
# =================================================================================================

INCIDENTES = {None, "MC", "MC-Ref", "Ref", "TPI-Ref"}
DERRUBA = re.compile(r"(?:declar\w*|pronunci\w*)\s+(?:a\s+)?(?:\w+\s+){0,4}?inconstitucionalidade|"
                     r"suspend\w*\s+(?:a\s+|o\s+|os\s+)?(?:\w+\s+){0,3}?(?:efic[áa]cia|vig[êe]ncia|efeitos?)|n[ãa]o[- ]recep", re.I)
REF_FED = re.compile(r"(Lei Complementar|Decreto-Lei|Decreto-lei|Medida Provis[óo]ria|Emenda Constitucional|Lei)\s+(?:federal\s+)?"
                     r"(?:n[º°o.]*\s*)?(\d[\d.]*)(?:\s*[/,]\s*(?:de\s+)?(?:(?:\d{1,2}[º°]?\.?\s*(?:de\s+)?\w+\.?\s*(?:de\s+)?)|"
                     r"(?:\d{1,2}[./]\d{1,2}[./]))?(\d{2,4}))?", re.I)
SIGLA = {"lei complementar": "LCP", "decreto-lei": "DEL", "medida provisória": "MPV", "medida provisoria": "MPV",
         "emenda constitucional": "EMC", "lei": "LEI"}
PROCESSUAIS = {"LEI-9868-1999", "LEI-9882-1999"}  # leis do próprio processo (ADI, ADPF), citadas em quase toda ata


def federais_derrubadas(acc, inventario, subnacionais, ecs):
    """Acórdãos (mérito ou cautelar) que derrubaram ou suspenderam norma federal: a norma é a que aparece
    na frase da decisão, sem 'do Estado'/'municipal' depois, e que existe no inventário do Senado (ou é EC/MP)."""
    out = []
    for t, r in sorted(acc.items()):
        if r["processo_classe_processual_unificada_incidente_sigla"] not in INCIDENTES or t in subnacionais:
            continue
        ata = limpo(r["acordao_ata"])
        normas = set()
        for m in DERRUBA.finditer(ata):
            seg = ata[m.start():m.start() + 500]
            for x in REF_FED.finditer(seg):
                if re.search(r"Estado|estadual|Munic|Distrito|distrital", seg[x.end():x.end() + 40]):
                    continue
                s = SIGLA[x.group(1).lower()]
                num = x.group(2).replace(".", "").lstrip("0")
                y = x.group(3)
                if y and len(y) == 2:
                    y = ("19" if int(y) > 30 else "20") + y
                if s == "EMC":
                    # só emenda à Constituição Federal: número e ano batem com a lista do Senado
                    if y and num.isdigit() and int(num) in ecs and ecs[int(num)]["data"].year == int(y):
                        normas.add(ecs[int(num)]["id"])
                elif s == "MPV":
                    normas.add(f"MPV-{num}")
                elif y and f"{s}-{num}-{y}" in inventario and f"{s}-{num}-{y}" not in PROCESSUAIS:
                    normas.add(f"{s}-{num}-{y}")
        if normas and r["julgamento_data"]:
            out.append({"processo": t, "data": date.fromisoformat(r["julgamento_data"]), "normas": sorted(normas),
                        "ementa": limpo(r["ementa_texto"]), "ata": ata})
    return out


def emendas():
    """Emendas constitucionais (Senado, dados abertos): número, data, ementa, código."""
    out = {}
    for ano in range(1992, HOJE.year + 1):
        d = get_json(f"{SENADO}lista?tipo=EMC&ano={ano}")
        for x in lista(((d.get("ListaDocumento") or {}).get("documentos") or {}).get("documento")):
            if x.get("numero", "").isdigit():
                out[int(x["numero"])] = {"id": f"EMC-{int(x['numero'])}-{x['anoassinatura']}", "senado": x["id"],
                                         "data": data_br(x["dataassinatura"]), "ementa": x.get("ementa", "")}
    return out


def candidatos_mesmo_dispositivo(decisoes):
    """Gerador A: o dispositivo anulado (ou o artigo que o contém, ou um item dele) foi alterado,
    acrescido, renumerado ou revogado por norma posterior à decisão, segundo a ficha do Senado (vides).
    Reedições da mesma medida provisória contam uma vez."""
    out = []
    vistos = set()
    for d in decisoes:
        if d["efeito"] not in ANULA or d["norma"] == "CESP":
            continue
        ident = NUCLEO_TODAS.get(d["norma"], d["norma"])
        data = date.fromisoformat(d["data"])
        for v in vides(ident):
            if v["data"] <= data or v["tipo"] not in ("Alteração", "Acréscimo", "Renumeração", "Revogação",
                                                       "Alteração Vetada", "Acréscimo Vetado", "Revigoração", "Repristinação"):
                continue
            a = endereco_vide(v["disp"])
            if not (a == d["disp"] or d["disp"].startswith(a + "/") or a.startswith(d["disp"] + "/")):
                continue
            base = re.sub(r"-\d+ de", " de", v["norma"]).split(" de ")[0]
            chave = (d["processo"], d["norma"], base, a)
            if chave in vistos:
                continue
            vistos.add(chave)
            out.append({"processo": d["processo"], "data": data, "norma": d["norma"], "disp": d["disp"],
                        "efeito": d["efeito"], "posterior": v["norma"], "data_post": v["data"], "disp_post": a,
                        "tipo": v["tipo"], "trecho": d["trecho"]})
    return out


def candidatos_ementa(fed, inventario, ecs, limiar=0.20, anos=15):
    """Gerador B: para cada decisão que derrubou norma federal, a lei, lei complementar ou emenda
    posterior (até `anos` anos) com ementa mais parecida com a ementa do acórdão (TF-IDF, cosseno)."""
    posteriores = [(k, x["ano"], x["ementa"]) for k, x in inventario.items()
                   if x["sigla"] in ("LEI", "LCP") and x["ano"] >= 1988]
    posteriores += [(e["id"], e["data"].year, e["ementa"]) for e in ecs.values()]
    datas_ec = {e["id"]: e["data"] for e in ecs.values()}
    docs = [f["ementa"][:2000] for f in fed] + [p[2] for p in posteriores]
    vecs = tfidf(docs)
    vf, vp = vecs[:len(fed)], vecs[len(fed):]
    out = []
    for f, v in zip(fed, vf):
        melhor = None
        for (k, ano, em), w in zip(posteriores, vp):
            if not (f["data"].year <= ano <= f["data"].year + anos) or k in f["normas"]:
                continue
            dk = datas_ec.get(k) or (data_lei(k) if ano == f["data"].year else None)
            if ano == f["data"].year and (dk is None or dk <= f["data"]):
                continue
            s = cos(v, w)
            if melhor is None or s > melhor[0]:
                melhor = (s, k, ano, em)
        if melhor and melhor[0] >= limiar:
            out.append({"processo": f["processo"], "data": f["data"], "normas": f["normas"], "posterior": melhor[1],
                        "ano_post": melhor[2], "ementa_post": melhor[3], "similaridade": melhor[0],
                        "ementa": f["ementa"]})
    return out


# Casos conhecidos, conferidos nos textos. Cada evidência é (rótulo, fonte, chave, padrão): fonte "stf"
# (acórdão: chave = processo, padrão procurado na ata e na ementa), "lei" (texto compilado do Senado,
# CF ou ADCT), "ec" (ementa da emenda na lista do Senado: chave = número) ou "ficha" (ficha da norma no
# Senado). O trecho citado é tirado do texto na hora; se o padrão não aparece, o caso fica "não verificado".
# classe: superacao (reverte ou reedita o que o STF derrubou), reedicao-corrigida (reedita depois de
# sanar o vício apontado), adequacao (cumpre ou consolida a decisão), tentativa (não virou norma),
# nao-e-superacao (o STF validou a norma; mudança posterior é outra coisa).
CASOS = [
    {"caso": "Vaquejada", "classe": "superacao", "decisao": "ADI 4983", "posteriores": ["LEI-13364-2016", "EMC-96"],
     "stf_depois": ["ADI 5728", "ADI 5772"],
     "nota": "A lei de 2016 veio 54 dias depois da ADI 4983; a EC 96/2017 mudou o parâmetro (art. 225). O STF declarou a EC 96 constitucional (ADI 5728, 2025) e deu interpretação conforme à lei (ADI 5772, 2026).",
     "evidencias": [
         ("decisão", "stf", "ADI 4983", r"julgou procedente o pedido formulado para declarar a inconstitucionalidade da Lei nº 15\.299/2013, do Estado do Ceará"),
         ("fundamento", "stf", "ADI 4983", r"VAQUEJADA – MANIFESTAÇÃO CULTURAL – ANIMAIS – CRUELDADE MANIFESTA"),
         ("lei posterior", "lei", "LEI-13364-2016", r"Art\. 1º Esta Lei reconhece o rodeio, a vaquejada"),
         ("emenda", "ec", 96, r"não são consideradas cruéis"),
         ("texto da emenda na CF", "lei", "CF", r"§ 7º Para fins do disposto na parte final do inciso VII do § 1º deste artigo, não se consideram cruéis"),
         ("STF depois", "stf", "ADI 5728", r"julgou-a improcedente, declarando a constitucionalidade da Emenda Constitucional nº 96"),
     ]},
    {"caso": "Marco temporal das terras indígenas", "classe": "superacao", "decisao": "RE 1.017.365 (fora da base)",
     "data_decisao": "", "posteriores": ["LEI-14701-2023"], "stf_depois": ["ADC 87"],
     "nota": "O RE 1.017.365 não é controle concentrado e não está na base: só aparece citado na ementa da ADC 87; a data do julgamento do RE não foi conferida aqui. A Lei 14.701/2023 teve vetos derrubados (publicação de 28/12/2023); o texto compilado do Senado ainda mostra o art. 4º como vetado, e o teor do art. 4º foi lido na decisão da ADC 87, que derrubou a expressão do marco temporal.",
     "evidencias": [
         ("decisão original citada", "stf", "ADC 87", r"RE 1\.017\.365/SC"),
         ("veto derrubado", "ficha", "LEI-14701-2023", r"Publicação de Veto Parcialmente Rejeitado"),
         ("STF depois", "stf", "ADC 87", r"declarando a inconstitucionalidade: a\) da expressão “na data da promulgação da Constituição Federal”, do caput do art\. 4º"),
     ]},
    {"caso": "Financiamento empresarial de campanha", "classe": "tentativa", "decisao": "ADI 4650",
     "posteriores": ["LEI-13165-2015"], "stf_depois": [],
     "nota": "A Lei 13.165, sancionada 12 dias depois da ADI 4650, teve os arts. 24-A e 24-B da Lei 9.504 vetados; o texto vetado não está no corpus e não foi lido, então não dá para afirmar que reeditava a doação empresarial. Nenhuma norma posterior autorizou doação de pessoa jurídica. As PECs estão na questão 3.",
     "evidencias": [
         ("decisão", "stf", "ADI 4650", r"declarar a inconstitucionalidade dos dispositivos legais que autorizavam as contribuições de pessoas jurídicas às campanhas eleitorais"),
         ("vetos na lei posterior", "lei", "LEI-9504-1997", r"Art\. 24-A\. \(VETADO na Lei nº 13\.165, de 29/9/2015\)"),
     ]},
    {"caso": "Lei da Ficha Limpa", "classe": "nao-e-superacao", "decisao": "ADC 29", "posteriores": ["LCP-184-2021", "LCP-219-2025"],
     "stf_depois": [],
     "nota": "O STF julgou a LC 135/2010 constitucional (ADC 29, ADC 30, ADI 4578). As LCs 184/2021 e 219/2025 abrandaram inelegibilidades: é o Congresso mudando uma lei que o STF validou, não reação a uma derrubada. Nenhum acórdão da base cita as LCs 184 ou 219.",
     "evidencias": [
         ("decisão", "stf", "ADC 29", r"julgou procedente a ação"),
         ("objeto", "stf", "ADC 29", r"LEI COMPLEMENTAR Nº 135/10\. HIPÓTESES DE INELEGIBILIDADE"),
         ("lei posterior", "lei", "LCP-184-2021", r"para excluir da incidência de inelegibilidade prevista na alínea \"g\""),
         ("lei posterior", "lei", "LCP-219-2025", r"para modificar prazos de duração e de fixação dos termos iniciais e finais de contagem de inelegibilidades"),
     ]},
    {"caso": "Foro por prerrogativa de ex-autoridades", "classe": "superacao", "decisao": "Inq 687 (1999, fora da base)",
     "data_decisao": "", "posteriores": ["LEI-10628-2002"], "stf_depois": ["ADI 2797"],
     "nota": "A Lei 10.628/2002 estendeu o foro a ex-ocupantes depois de o STF ter cancelado a Súmula 394 (Inq 687, 1999, fora da base: não conferido aqui). A ADI 2797 derrubou a lei em 2005.",
     "evidencias": [
         ("lei posterior", "lei", "LEI-10628-2002", r"§ 1º A competência especial por prerrogativa de função, relativa a atos administrativos do agente, prevalece ainda que o inquérito ou a ação judicial sejam iniciados após a cessação"),
         ("STF depois", "stf", "ADI 2797", r"declarar a\s+inconstitucionalidade da Lei nº 10\.628, de 24 de dezembro de 2002"),
     ]},
    {"caso": "Contribuição previdenciária de inativos", "classe": "superacao", "decisao": "ADI 2010 MC", "posteriores": ["EMC-41"],
     "stf_depois": ["ADI 3105"],
     "nota": "A cautelar suspendeu a contribuição de inativos e pensionistas da Lei 9.783/1999; a EC 41/2003 a instituiu na Constituição; o STF manteve o caput do art. 4º da EC (ADI 3105, 2004), derrubando só os percentuais do parágrafo único.",
     "evidencias": [
         ("decisão", "stf", "ADI 2010 MC", r"a eficácia das expressões \"e inativo, e dos pensionistas\" e \"do provento ou da pensão\""),
         ("emenda", "ec", 41, r"\S"),
         ("texto na CF", "lei", "CF", r"§ 18\. Incidirá contribuição sobre os proventos de aposentadorias e pensões"),
         ("STF depois", "stf", "ADI 3105", r"julgou improcedente a ação em relação ao caput do artigo 4º da Emenda Constitucional nº 41"),
     ]},
    {"caso": "Cláusula de barreira", "classe": "superacao", "decisao": "ADI 1351", "posteriores": ["EMC-97"], "stf_depois": [],
     "nota": "A ADI 1351 derrubou o art. 13 da Lei 9.096, que, pela votação obtida, afastava o funcionamento parlamentar do partido. A EC 97/2017 pôs na Constituição uma cláusula de desempenho com outro desenho (acesso a fundo partidário e propaganda gratuita). É a mesma ideia por emenda, não a mesma regra.",
     "evidencias": [
         ("decisão", "stf", "ADI 1351", r"declarar a inconstitucionalidade dos seguintes\s+dispositivos da Lei nº 9\.096, de 19 de setembro de 1995: artigo 13"),
         ("emenda", "ec", 97, r"normas sobre acesso dos partidos políticos aos recursos do fundo partidário"),
         ("texto na CF", "lei", "CF", r"§ 3º Somente terão direito a recursos do fundo partidário e acesso gratuito ao rádio e à televisão"),
     ]},
    {"caso": "Novos partidos: fundo partidário e propaganda", "classe": "superacao", "decisao": "ADI 4430",
     "posteriores": ["LEI-12875-2013"], "stf_depois": ["ADI 5105"],
     "nota": "A ADI 4430 (2012) garantiu a partidos novos parte do tempo de propaganda; a Lei 12.875/2013 restringiu de novo pela votação na eleição anterior; a ADI 5105 (2015) derrubou a lei e discutiu na ementa a superação legislativa. A Lei 12.875 aparece em norma.tsv como vigente sem nota.",
     "evidencias": [
         ("decisão", "stf", "ADI 4430", r"inconstitucionalidade da expressão “e representação na Câmara dos Deputados”"),
         ("lei posterior", "lei", "LEI-12875-2013", r"devem ser somados exclusivamente os votos dos partidos fundidos ou incorporados"),
         ("STF depois", "stf", "ADI 5105", r"SUPERAÇÃO LEGISLATIVA DA JURISPRUDÊNCIA"),
         ("STF depois", "stf", "ADI 5105", r"declarar a\s+inconstitucionalidade dos artigos 1º e 2º da Lei nº 12\.875"),
     ]},
    {"caso": "Contribuição sobre autônomos e administradores", "classe": "superacao", "decisao": "ADI 1102",
     "posteriores": ["EMC-20", "LEI-9876-1999"], "stf_depois": [],
     "nota": "A ADI 1102 tirou 'empresários' e 'autônomos' da base da contribuição sobre a folha; a EC 20/1998 incluiu no art. 195 os rendimentos pagos a quem presta serviço sem vínculo, e a Lei 9.876/1999 voltou a tributá-los.",
     "evidencias": [
         ("decisão", "stf", "ADI 1102", r"EXPRESSÕES \"EMPRESARIOS\" E \"AUTONOMOS\" CONTIDAS NO INC\.I DO ART\. 22 DA LEI N\. 8\.212/91"),
         ("emenda", "ec", 20, r"\S"),
         ("texto na CF", "lei", "CF", r"a\) a folha de salários e demais rendimentos do trabalho pagos ou creditados, a qualquer título, à pessoa física que lhe preste serviço, mesmo sem vínculo empregatício"),
         ("lei posterior", "lei", "LEI-8212-1991", r"III - vinte por cento sobre o total das remunerações pagas ou creditadas a qualquer título, no decorrer do mês, aos segurados contribuintes individuais"),
     ]},
    {"caso": "Contribuição da agroindústria", "classe": "reedicao-corrigida", "decisao": "ADI 1103",
     "posteriores": ["LEI-10256-2001"], "stf_depois": [],
     "nota": "A ADI 1103 derrubou a contribuição sobre o valor estimado da produção agrícola própria (base fora do art. 195, I). Depois da EC 20/1998 (receita ou faturamento), a Lei 10.256/2001 tributou a agroindústria sobre a receita bruta: o mesmo contribuinte, com base agora prevista.",
     "evidencias": [
         ("decisão", "stf", "ADI 1103", r"TENDO POR BASE DE CÁLCULO O VALOR ESTIMADO DA PRODUÇÃO AGRÍCOLA PRÓPRIA"),
         ("lei posterior", "lei", "LEI-8212-1991", r"Art\. 22-A\. A contribuição devida pela agroindústria"),
     ]},
    {"caso": "Criação irregular de municípios", "classe": "superacao", "decisao": "ADI 2240",
     "posteriores": ["EMC-57"], "stf_depois": ["ADI 2921"],
     "nota": "A ADI 2240 julgou inconstitucional a criação de Luís Eduardo Magalhães (BA), sem pronunciar nulidade por 24 meses; a EC 57/2008 convalidou os municípios criados até 2006. Depois o STF limitou o alcance da convalidação (ADI 2921, 2017).",
     "evidencias": [
         ("decisão", "stf", "ADI 2240", r"julgou procedente\s+a ação direta, e, por maioria, ao não pronunciar a nulidade"),
         ("emenda", "ec", 57, r"\S"),
         ("texto no ADCT", "lei", "ADCT", r"Art\. 96\. Ficam convalidados os atos de criação, fusão, incorporação e desmembramento de Municípios"),
         ("STF depois", "stf", "ADI 2921", r"Ausência de convalidação pela Emenda Constitucional nº 57/2008"),
     ]},
    {"caso": "Precatórios: compensação com dívida ativa", "classe": "superacao", "decisao": "ADI 4357",
     "posteriores": ["EMC-113"], "stf_depois": ["ADI 7047", "ADI 7064"],
     "nota": "A ADI 4357 (2013) derrubou a compensação de precatórios com débitos do credor criada pela EC 62/2009 (art. 100, § 9º); a EC 113/2021 voltou a prever o encontro de contas no mesmo § 9º; a ADI 7047 (2023) derrubou de novo. O texto do Senado ainda mostra o § 9º vigente sem nota (questão 5).",
     "evidencias": [
         ("decisão", "stf", "ADI 4357", r"INCONSTITUCIONALIDADE DA SISTEMÁTICA DE COMPENSAÇÃO DE DÉBITOS INSCRITOS EM PRECATÓRIOS"),
         ("emenda", "ec", 113, r"\S"),
         ("texto na CF", "lei", "CF", r"§ 9º Sem que haja interrupção no pagamento do precatório e mediante comunicação da Fazenda Pública ao Tribunal, o valor correspondente aos eventuais débitos inscritos em dívida ativa"),
         ("STF depois", "stf", "ADI 7047", r"declarar a inconstitucionalidade dos arts\. 100, § 9º, da Constituição Federal"),
     ]},
    {"caso": "Número de vereadores", "classe": "superacao", "decisao": "RE 197.917 (fora da base)", "data_decisao": "",
     "posteriores": ["EMC-58"], "stf_depois": ["ADI 4307"],
     "nota": "O RE 197.917 (2004), que reduziu vereadores por proporcionalidade, não está na base e não foi conferido. A EC 58/2009 fixou novas faixas; o STF derrubou só a retroação à eleição de 2008 (ADI 4307).",
     "evidencias": [
         ("emenda", "ec", 58, r"\S"),
         ("STF depois", "stf", "ADI 4307", r"RETROAÇÃO DE EFEITOS À ELEIÇÃO DE 2008"),
     ]},
    {"caso": "Piso nacional da enfermagem", "classe": "adequacao", "decisao": "ADI 7222 MC-Ref",
     "posteriores": ["EMC-127"], "stf_depois": ["ADI 7222 MC-Ref-segundo"],
     "nota": "A cautelar suspendeu a Lei 14.434/2022 até que se esclarecessem os impactos sobre as finanças de Estados e Municípios e sobre o emprego; a EC 127/2022 pôs a assistência financeira da União. Não reedita nem inverte: responde ao fundamento da decisão.",
     "evidencias": [
         ("decisão", "stf", "ADI 7222 MC-Ref", r"suspender os efeitos da Lei nº 14\.434/2022"),
         ("emenda", "ec", 127, r"\S"),
     ]},
    {"caso": "Recursos do fundo partidário para mulheres", "classe": "adequacao", "decisao": "ADI 5617",
     "posteriores": ["EMC-117"], "stf_depois": ["ADI 6230", "ADI 6338"],
     "nota": "A ADI 5617 equiparou os recursos para candidatas ao piso de 30% de candidaturas. A EC 117/2022 pôs os 30% na Constituição. O texto integral da EC (que também trata de sanções a partidos) não foi lido; só a ementa.",
     "evidencias": [
         ("decisão", "stf", "ADI 5617", r"declarar a inconstitucionalidade da expressão “três”, contida no art\. 9º da Lei 13\.165/2015"),
         ("emenda", "ec", 117, r"30% \(trinta por cento\)"),
     ]},
]


# O que o STF fez depois com a norma de reação (lido nas evidências "STF depois" de cada caso).
RESULTADO_STF = {
    "Vaquejada": "EC mantida, lei com interpretação conforme",
    "Marco temporal das terras indígenas": "derrubada a expressão do marco temporal",
    "Foro por prerrogativa de ex-autoridades": "lei derrubada",
    "Contribuição previdenciária de inativos": "EC mantida, salvo percentuais",
    "Novos partidos: fundo partidário e propaganda": "lei derrubada",
    "Criação irregular de municípios": "EC aplicada, com alcance limitado",
    "Precatórios: compensação com dívida ativa": "derrubada de novo",
    "Número de vereadores": "derrubada só a retroação",
}


def evidencia(fonte, chave, padrao, acc, ecs):
    if fonte == "stf":
        r = acc.get(chave)
        if not r:
            return None
        return citacao(limpo(r.get("acordao_ata")), padrao, 0, 300) or citacao(limpo(r.get("ementa_texto")), padrao, 0, 300)
    if fonte == "lei":
        return citacao(limpo(texto_lei(chave)), padrao, 0, 300)
    if fonte == "ec":
        e = ecs.get(chave)
        return citacao(e["ementa"], padrao, 10 ** 6, 400) if e else None
    if fonte == "ficha":
        f = ficha_lei(chave)
        return citacao(json.dumps(f, ensure_ascii=False), padrao, 120, 60) if f else None
    raise ValueError(fonte)


def data_de(ident, acc, ecs):
    if ident.startswith("EMC-"):
        e = ecs.get(int(ident.split("-")[1]))
        return e["data"] if e else None
    if ident in acc:
        return date.fromisoformat(acc[ident]["julgamento_data"])
    return data_lei(ident)


def q1_casos(acc, ecs):
    linhas = []
    resumo = []
    for c in CASOS:
        evs = [(rot, fonte, chave, evidencia(fonte, chave, pad, acc, ecs)) for rot, fonte, chave, pad in c["evidencias"]]
        ok = all(e[3] for e in evs)
        d0 = c.get("data_decisao", None)
        d0 = d0 if d0 is not None else str(data_de(c["decisao"], acc, ecs))
        posts = [f"{p} ({data_de(p, acc, ecs)})" for p in c["posteriores"]]
        depois = [f"{p} ({data_de(p, acc, ecs)})" for p in c["stf_depois"]]
        resumo.append({**c, "data0": d0, "posts": posts, "depois": depois, "ok": ok, "evs": evs})
        for rot, fonte, chave, trecho in evs:
            linhas.append([c["caso"], rot, fonte, chave if not isinstance(chave, int) else f"EC {chave}",
                           trecho or "NÃO ENCONTRADO"])
    gravar("superacao_casos.tsv", ["caso", "classe", "decisao", "data_decisao", "normas_posteriores", "stf_depois",
                                   "verificado", "nota"],
           [[r["caso"], r["classe"], r["decisao"], r["data0"], "; ".join(r["posts"]), "; ".join(r["depois"]),
             "sim" if r["ok"] else "não", r["nota"]] for r in resumo])
    gravar("superacao_evidencias.tsv", ["caso", "o_que", "fonte", "documento", "trecho_lido"], linhas)
    return resumo


# Rótulos da leitura de cada candidato dos geradores A e B (ata/ementa do acórdão + texto ou ementa da
# norma posterior). Mesmas classes dos CASOS, mais: mesmo-tema (mesmo assunto, sem reeditar nem cumprir),
# sem-relacao, nao-lido (reedições de MP que alteram o artigo inteiro, não lidas uma a uma) e
# nao-verificavel (o texto que importa foi vetado e não está no corpus).
ROTULOS_A = {
    ("ADI 513", "Lei nº 8.383 de 30/12/1991", "art.11/par.unico"): ("adequacao", "revoga o parágrafo anulado"),
    ("ADI 571 MC", "Lei nº 9.081 de 19/07/1995", "art.4"): ("sem-relacao", "só o caput do art. 4º: «O caput do art. 4º da Lei nº 8.197 ... passa a vigorar»; a cautelar era sobre o parágrafo único"),
    ("ADI 492", "Lei nº 9.527 de 10/12/1997", "art.240/ali.d"): ("adequacao", "alínea anulada revogada: «d) (Revogada pela Lei nº 9.527, de 10/12/1997)»"),
    ("ADI 492", "Lei nº 9.527 de 10/12/1997", "art.240/ali.e"): ("adequacao", "alínea anulada revogada"),
    ("ADI 492", "Medida Provisória nº 873 de 01/03/2019", "art.240/ali.c"): ("sem-relacao", "alínea c (desconto em folha), não a anulada"),
    ("ADI 574", "Medida Provisória nº 2.131 de 28/12/2000", "art.8"): ("nao-verificavel", "reestruturação da pensão militar; a redação anulada (Lei 8.216) não foi lida"),
    ("ADI 574", "Medida Provisória nº 2.188-7 de 28/06/2001", "art.8"): ("nao-verificavel", "idem"),
    ("ADI 574", "Medida Provisória nº 2.215-10 de 31/08/2001", "art.8"): ("nao-verificavel", "idem"),
    ("ADI 1102", "Medida Provisória nº 1.516-2 de 24/10/1996", "art.22"): ("nao-lido", "reedição de MP"),
    ("ADI 1102", "Medida Provisória nº 1.485-31 de 31/10/1996", "art.22"): ("nao-lido", "reedição de MP"),
    ("ADI 1102", "Medida Provisória nº 1.523-1 de 12/11/1996", "art.22"): ("nao-lido", "reedição de MP"),
    ("ADI 1102", "Medida Provisória nº 1.537 de 18/12/1996", "art.22"): ("nao-lido", "reedição de MP"),
    ("ADI 1102", "Medida Provisória nº 1.546-21 de 10/07/1997", "art.22"): ("nao-lido", "reedição de MP"),
    ("ADI 1102", "Medida Provisória nº 1.596-14 de 10/11/1997", "art.22"): ("nao-lido", "reedição de MP"),
    ("ADI 1102", "Medida Provisória nº 1.729 de 02/12/1998", "art.22"): ("nao-lido", "reedição de MP"),
    ("ADI 1102", "Lei nº 9.876 de 26/11/1999", "art.22"): ("superacao", "inciso III volta a tributar contribuintes individuais, depois da EC 20/1998 (caso na lista de casos)"),
    ("ADI 1102", "Medida Provisória nº 680 de 06/07/2015", "art.22/inc.I"): ("nao-lido", "MP do Programa de Proteção ao Emprego"),
    ("ADI 609", "Medida Provisória nº 1.522-6 de 03/04/1997", "art.101/par.unico"): ("adequacao", "revoga o parágrafo anulado"),
    ("ADI 609", "Medida Provisória nº 1.573-7 de 02/05/1997", "art.101/par.unico"): ("adequacao", "revoga o parágrafo anulado"),
    ("ADI 609", "Medida Provisória nº 1.573-12 de 26/09/1997", "art.101"): ("adequacao", "mesma cadeia de MPs que revogou o parágrafo"),
    ("ADI 609", "Medida Provisória nº 1.595-14 de 10/11/1997", "art.101/par.unico"): ("adequacao", "revoga o parágrafo anulado; hoje «(Revogado pela Lei nº 9.527, de 10/12/1997)»"),
    ("ADI 609", "Medida Provisória nº 2.129-7 de 27/03/2001", "art.101/par.unico"): ("nao-lido", "reedição de MP"),
    ("ADI 449", "Medida Provisória nº 1.522-6 de 03/04/1997", "art.251"): ("adequacao", "revoga o artigo anulado"),
    ("ADI 449", "Medida Provisória nº 1.573-7 de 02/05/1997", "art.251"): ("adequacao", "revoga o artigo anulado"),
    ("ADI 449", "Medida Provisória nº 1.595-14 de 10/11/1997", "art.251"): ("adequacao", "revoga o artigo anulado"),
    ("ADI 449", "Lei nº 9.527 de 10/12/1997", "art.251"): ("adequacao", "hoje «Art. 251. (Revogado pela Lei nº 9.527, de 10/12/1997)»"),
    ("ADI 1103", "Lei nº 10.256 de 09/07/2001", "art.25"): ("reedicao-corrigida", "a mesma lei criou o art. 22-A da Lei 8.212 (agroindústria sobre receita bruta) depois da EC 20 (caso na lista)"),
    ("ADI 1103", "Lei nº 10.256 de 09/07/2001", "art.25/par.2"): ("adequacao", "revoga o parágrafo anulado"),
    ("ADI 1758", "Medida Provisória nº 1.184 de 28/08/2023", "art.28"): ("adequacao", "revoga o artigo"),
    ("ADI 1758", "Lei nº 14.754 de 12/12/2023", "art.28"): ("adequacao", "revoga o artigo"),
    ("ADI 1105", "Lei nº 11.767 de 07/08/2008", "art.7"): ("sem-relacao", "inciso II (inviolabilidade do escritório), não o IX"),
    ("ADI 1105", "Lei nº 13.245 de 12/01/2016", "art.7"): ("sem-relacao", "inciso XIV (acesso a autos de investigação)"),
    ("ADI 1105", "Lei nº 14.365 de 02/06/2022", "art.7"): ("nao-verificavel", "acrescentou «IX-A – (VETADO)» ao lado do IX anulado; o texto vetado não foi lido"),
    ("ADI 3237", "Medida Provisória nº 885 de 17/06/2019", "art.2/inc.VI/ali.n"): ("sem-relacao", "nova hipótese de contratação temporária"),
    ("ADI 3237", "Lei nº 13.886 de 17/10/2019", "art.2/inc.VI/ali.n"): ("sem-relacao", "nova hipótese de contratação temporária"),
    ("ADI 3237", "Medida Provisória nº 922 de 28/02/2020", "art.2"): ("nao-lido", "MP que alterou o art. 2º"),
    ("ADI 3237", "Lei nº 14.600 de 19/06/2023", "art.2/inc.VI/ali.m"): ("sem-relacao", "alínea m, não d nem g"),
    ("ADI 1931", "Medida Provisória nº 1.067 de 02/09/2021", "art.10"): ("sem-relacao", "rol de procedimentos da ANS, não o § 2º anulado"),
    ("ADI 1931", "Lei nº 14.307 de 03/03/2022", "art.10"): ("sem-relacao", "idem"),
    ("ADI 5617", "Lei nº 13.877 de 27/09/2019", "art.44"): ("sem-relacao", "inciso V; os §§ 5º-A e 7º seguem marcados como inconstitucionais"),
    ("ADI 5394", "Lei nº 13.877 de 27/09/2019", "art.28/par.12"): ("adequacao", "nova redação do § 12 sem a expressão «sem individualização dos doadores»"),
    ("ADI 1220", "Lei nº 14.020 de 06/07/2020", "art.39"): ("nao-verificavel", "alteração vetada do caput; texto vetado não lido"),
    ("ADPF 492", "Lei nº 14.790 de 29/12/2023", "art.1"): ("adequacao", "revoga o monopólio da União sobre loterias derrubado na ADPF 492"),
    ("ADPF 492", "Lei nº 14.790 de 29/12/2023", "art.1/par.unico"): ("adequacao", "idem"),
    ("ADI 7020", "Lei nº 14.612 de 03/07/2023", "art.37/inc.I"): ("sem-relacao", "nova redação do inciso I; ainda cita o intervalo «XVII a XXV» do art. 34, que inclui o XXIII anulado"),
}
ROTULOS_B = {
    ("ADI 449", "LEI-12253-2010"): ("mesmo-tema", "pessoal do Banco Central; não reedita o art. 251"),
    ("ADI 4480", "LCP-187-2021"): ("reedicao-corrigida", "a ADI 4480 exigiu lei complementar para os requisitos da imunidade; a LC 187/2021 os regulou por LC"),
    ("ADI 6595", "LEI-14751-2023"): ("mesmo-tema", "Lei Orgânica das PMs; não traz a vedação de prisão disciplinar (procurado no texto, não achado)"),
    ("ADI 2348 MC", "LCP-134-2010"): ("mesmo-tema", "Zona Franca de Manaus"),
    ("ADI 1417", "LEI-10676-2003"): ("mesmo-tema", "PIS/Pasep"),
    ("ADI 875", "LCP-143-2013"): ("adequacao", "novos critérios do FPE, pedidos pelo STF ao declarar a LC 62/1989 inconstitucional sem nulidade"),
    ("ADI 3273", "LEI-13586-2017"): ("mesmo-tema", "petróleo; tributação"),
    ("ADI 5278", "LEI-14836-2024"): ("sem-relacao", "resultado de julgamento de habeas corpus"),
    ("ADI 6387 MC-Ref", "EMC-115-2022"): ("adequacao", "proteção de dados vira direito fundamental, na linha da decisão"),
    ("ADI 492", "EMC-22-1999"): ("sem-relacao", "juizados especiais federais"),
    ("ADI 3964 MC", "LEI-11706-2008"): ("mesmo-tema", "Estatuto do Desarmamento; a prorrogação de prazo suspensa na MP 394 não foi achada no texto da lei"),
    ("ADI 1105", "LEI-13245-2016"): ("sem-relacao", "outro inciso do art. 7º"),
    ("ADC 49", "LCP-204-2023"): ("adequacao", "veda o ICMS no deslocamento entre estabelecimentos do mesmo titular, como decidiu a ADC 49"),
    ("ADI 2446", "EMC-132-2023"): ("sem-relacao", "reforma tributária"),
    ("ADI 600 MC", "LCP-102-2000"): ("mesmo-tema", "ICMS"),
    ("ADI 306", "LEI-9697-1998"): ("mesmo-tema", "juntas de conciliação"),
    ("ADI 4173", "LEI-14751-2023"): ("mesmo-tema", "polícias militares"),
    ("ADI 5157", "LEI-15373-2026"): ("sem-relacao", "reajuste do MPU"),
    ("ADPF 46", "LEI-12400-2011"): ("mesmo-tema", "franquia postal"),
    ("ADI 2588", "LEI-12832-2013"): ("sem-relacao", "PLR"),
    ("ADI 4151", "LEI-15095-2025"): ("sem-relacao", "cargos do CNJ"),
    ("ADI 526 MC", "LEI-8622-1993"): ("mesmo-tema", "revisão geral de remuneração"),
    ("ADI 5529", "LEI-14200-2021"): ("mesmo-tema", "patentes (licença compulsória); não restabelece a extensão de prazo anulada"),
    ("ADI 994", "LEI-10474-2002"): ("mesmo-tema", "remuneração da magistratura"),
    ("ADO 30", "LEI-14287-2021"): ("adequacao", "«estender o benefício para as pessoas com deficiência auditiva», a omissão declarada na ADO 30"),
    ("ADI 6603", "LEI-15222-2025"): ("mesmo-tema", "licença-maternidade"),
    ("ADI 5329", "EMC-122-2022"): ("sem-relacao", "idade para tribunais superiores"),
    ("ADI 1627", "LEI-14337-2022"): ("sem-relacao", "crédito orçamentário"),
    ("ADI 6347 MC-Ref", "LEI-14345-2022"): ("mesmo-tema", "Lei de Acesso à Informação"),
    ("ADI 722 MC", "LEI-8975-1995"): ("mesmo-tema", "transformação de cargos, outra carreira"),
    ("ADI 1758", "LEI-12469-2011"): ("sem-relacao", "tabela do IR"),
    ("ADI 5779", "LEI-15357-2026"): ("sem-relacao", "farmácias em supermercados; não reautoriza anorexígenos"),
}


def q1_sistematico(acc, decisoes, fed, inventario, ecs):
    A = candidatos_mesmo_dispositivo(decisoes)
    B = candidatos_ementa(fed, inventario, ecs)
    linhas = []
    contagem = {}
    for nome, cands, rot, chave in (("A: mesmo dispositivo (vides do Senado)", A, ROTULOS_A,
                                     lambda c: (c["processo"], c["posterior"], c["disp_post"])),
                                    ("B: ementa parecida (TF-IDF)", B, ROTULOS_B, lambda c: (c["processo"], c["posterior"]))):
        cont = Counter()
        for c in cands:
            classe, motivo = rot.get(chave(c), ("nao-rotulado", ""))
            cont[classe] += 1
            if "disp_post" in c:
                linhas.append([nome[0], c["processo"], c["data"], f"{c['norma']} {c['disp']} ({c['efeito']})",
                               c["posterior"], c["data_post"], f"{c['tipo']} {c['disp_post']}", "", classe, motivo])
            else:
                linhas.append([nome[0], c["processo"], c["data"], ", ".join(c["normas"]), c["posterior"],
                               c["ano_post"], c["ementa_post"][:160], round(c["similaridade"], 3), classe, motivo])
        contagem[nome] = cont
    gravar("superacao_candidatos.tsv", ["gerador", "processo", "data", "norma_derrubada", "norma_posterior",
                                        "data_ou_ano_posterior", "o_que_mudou", "similaridade", "rotulo", "motivo"], linhas)
    return {"A": A, "B": B, "contagem": contagem, "n_fed": len(fed),
            "n_dec": sum(1 for d in decisoes if d["efeito"] in ANULA and d["norma"] != "CESP")}


# =================================================================================================
# Questão 3 — projetos na Câmara
# =================================================================================================

# Busca por tema na API da Câmara (palavras soltas: a busca da API casa termos indexados, e frases
# costumam voltar vazias), filtro pela ementa, só projetos apresentados depois da decisão do STF.
TEMAS_PROJ = [
    {"tema": "vaquejada", "decisao": "ADI 4983", "data": "2016-10-06", "palavras": ["vaquejada", "rodeio"],
     "filtro": r"vaquejada|rodeio|praticas desportivas que utilizem animais"},
    {"tema": "marco temporal", "decisao": "RE 1.017.365 (data externa, não conferida: 2023-09-21)", "data": "2023-09-21",
     "palavras": ["indígenas", "indígena"],
     "filtro": r"marco temporal|5 de outubro de 1988|data da promulgacao da constituicao|demarca\w+.{0,40}terras? indigena|terras? (tradicionalmente )?ocupadas?.{0,60}indigena|art\. 231"},
    {"tema": "doação de pessoa jurídica a campanha", "decisao": "ADI 4650", "data": "2015-09-17",
     "palavras": ["eleitoral", "campanha", "partidos"],
     "filtro": r"(pessoas? juridicas?|empresas?).{0,120}(doac|contribu|financ)|(doac|contribu|financiamento).{0,120}(pessoas? juridicas?|empresas?)",
     "filtro2": r"campanha|eleitora|partid|candidat"},
    {"tema": "escola sem partido / gênero na escola", "decisao": "ADPF 457", "data": "2020-04-27",
     "palavras": ["gênero", "escola", "doutrinação", "partido"],
     "filtro": r"ideologia de genero|escola sem partido|doutrinac|neutralidade (politica|ideologica)|(escola|ensino|educac|curricul|didatic).{0,120}(genero|orientacao sexual|sexualidade)|(genero|orientacao sexual).{0,120}(escola|ensino|educac|curricul|didatic)"},
    {"tema": "linguagem neutra", "decisao": "ADI 7019", "data": "2023-02-13", "palavras": ["linguagem", "gênero"],
     "filtro": r"linguagem neutra|neolinguagem|linguagem (inclusiva|nao binaria)|flexao de genero|genero neutro|(norma culta|regras gramaticais).{0,80}(lingua portuguesa)"},
    {"tema": "prisão após segunda instância", "decisao": "ADC 43", "data": "2019-11-07", "palavras": ["instância", "julgado"],
     "filtro": r"segunda instancia|segundo grau.{0,80}(prisao|pena|execu)|(prisao|pena|execu).{0,80}segundo grau|execucao provisoria|orgao colegiado.{0,80}(prisao|execucao da pena)|transito em julgado.{0,120}(prisao|pena|execucao)"},
    {"tema": "união e casamento homoafetivos", "decisao": "ADI 4277", "data": "2011-05-05",
     "palavras": ["homoafetiva", "homoafetivo", "casamento", "sexo"],
     "filtro": r"mesmo sexo|homoafetiv|entre (o )?homem e (a )?mulher"},
    {"tema": "porte de drogas para consumo", "decisao": "RE 635.659 (fora da base; data externa, não conferida: 2024-06-26)",
     "data": "2024-06-26", "palavras": ["drogas", "maconha"],
     "filtro": r"(porte|posse|consumo|uso|aquisicao).{0,80}(drogas?|maconha|cannabis|entorpecente)|(drogas?|maconha|cannabis).{0,80}(consumo|uso pessoal|porte|posse)|11\.343"},
    {"tema": "amianto", "decisao": "ADI 3937", "data": "2017-08-24", "palavras": ["amianto"],
     "filtro": r"amianto|crisotila"},
]

# Projetos achados por outro caminho (número conhecido), conferidos pela ementa e pela indexação da Câmara.
EXTRAS_PROJ = [
    ("vaquejada", "PEC", 304, 2017), ("marco temporal", "PL", 490, 2007), ("marco temporal", "PEC", 48, 2023),
    ("porte de drogas para consumo", "PEC", 45, 2023), ("união e casamento homoafetivos", "PL", 5167, 2009),
    ("prisão após segunda instância", "PEC", 199, 2019),
]
# Leitura de cada projeto que passou no filtro: ementa e, quando ela não basta, a indexação (keywords) da
# Câmara. inverte: "sim" (propõe de novo o que o STF derrubou ou o contrário do que decidiu), "não" (mesmo
# assunto, sem inverter: regula, vai no sentido da decisão ou é posterior à mudança da Constituição),
# "incerto" (a ementa e a indexação não bastam; texto integral não lido), "outro" (o filtro pegou outro
# assunto). Projetos sem rótulo aparecem como "não rotulado".
ROTULOS_PROJ = {
    # vaquejada: depois da ADI 4983 e antes da EC 96 (6/6/2017), regular a vaquejada é reapresentar o que caiu
    "PEC 269/2016": ("sim", "preservar rodeios e vaquejadas, antes da EC 96"),
    "PEC 270/2016": ("sim", "idem"), "PEC 304/2017": ("sim", "virou a EC 96/2017"),
    "PL 6298/2016": ("sim", "vaquejada como atividade cultural, antes da EC 96"),
    "PL 6372/2016": ("sim", "regulamenta a vaquejada, antes da EC 96"), "PL 6373/2016": ("sim", "idem"),
    "PL 6418/2016": ("sim", "idem"), "PL 6505/2016": ("sim", "idem"),
    "PL 7370/2017": ("não", "trabalho avulso em rodeios e vaquejadas"), "PL 7624/2017": ("não", "rodeio"),
    "PL 7651/2017": ("não", "regras para o público"), "PL 7969/2017": ("não", "sanidade animal; depois da EC 96"),
    "PL 8330/2017": ("não", "depois da EC 96"), "PL 8585/2017": ("não", "depois da EC 96"),
    "PL 8647/2017": ("não", "depois da EC 96"), "PL 2973/2021": ("não", "depois da EC 96"),
    "PL 3324/2019": ("não", "depois da EC 96"), "PL 3579/2025": ("não", "depois da EC 96"),
    "PL 4039/2023": ("não", "depois da EC 96"), "PL 4067/2024": ("não", "depois da EC 96"),
    "PL 4300/2024": ("não", "depois da EC 96"), "PL 4803/2026": ("não", "despesas com festas"),
    "PL 688/2024": ("não", "depois da EC 96"), "PLP 115/2022": ("não", "MEI de locutor de rodeio"),
    "PL 1365/2023": ("não", "rodeio"), "PL 1535/2023": ("não", "proteção de animais em rodeio"),
    "PL 2139/2026": ("não", "premiação em rodeios"), "PL 3388/2025": ("não", "apostas"),
    "PL 4955/2025": ("não", "depois da EC 96"), "PL 6319/2019": ("não", "revoga dia do rodeio"),
    "PL 4079/2025": ("outro", "Rodeio Bonito, nome de município"),
    # marco temporal
    "PEC 48/2023": ("sim", "indexação da Câmara: «Marco temporal da ocupação»"),
    "PL 490/2007": ("incerto", "origem da Lei 14.701; a ementa e a indexação não citam a data de 1988; votado antes do RE"),
    "PL 1750/2025": ("não", "improbidade em demarcação sem formalidades"), "PL 1786/2026": ("não", "mineração"),
    "PL 2546/2025": ("não", "registros imobiliários na faixa de fronteira"),
    "PL 4039/2024": ("incerto", "altera a Lei 14.701 (indenização ao possuidor); texto não lido"),
    "PL 425/2026": ("não", "desestatização"), "PL 433/2025": ("incerto", "altera a Lei 14.701 (esbulho, poder de polícia); texto não lido"),
    "PL 5029/2026": ("não", "mineração"), "PL 5205/2025": ("não", "mineração"),
    "PL 5245/2025": ("incerto", "altera o art. 9º da Lei 14.701, cujos §§ 1º e 2º a ADC 87 derrubou; texto não lido"),
    "PL 5964/2026": ("não", "consulta prévia"), "PL 6093/2023": ("incerto", "procedimento de demarcação; indexação não cita marco temporal"),
    # doação de pessoa jurídica
    "PL 207/2020": ("sim", "«autorizar a doação eleitoral de pessoas jurídicas»"),
    "PL 3529/2020": ("sim", "«permitir doações e contribuições de pessoas jurídicas a campanhas eleitorais»"),
    "PL 6528/2019": ("sim", "«autorizar a doação eleitoral de pessoas jurídicas»"),
    "PL 3760/2020": ("outro", "doação de bens à Justiça Eleitoral"),
    # escola sem partido / gênero
    "PL 1176/2022": ("sim", "«proibição do ensino sobre orientação sexual identidade de gênero nas escolas»"),
    "PL 4520/2021": ("sim", "criminaliza conteúdo de «ideologia de gênero» nas escolas"),
    "PL 4546/2023": ("sim", "«Proíbe o ensino de determinados conteúdos relacionados a questões de gênero»"),
    "PL 4893/2020": ("sim", "tipifica como crime política de ensino sobre gênero"),
    "PL 772/2024": ("sim", "«Proíbe a divulgação da ideologia de gênero em estabelecimentos ... de ensino»"),
    "PL 1158/2024": ("não", "veto dos pais à participação do filho, não proibição do conteúdo"),
    "PL 2131/2026": ("não", "veto dos pais"), "PL 2209/2026": ("não", "veto dos pais"),
    "PL 2957/2022": ("não", "neutralidade ideológica na administração, não na escola"),
    "PL 4259/2023": ("não", "dia de conscientização"), "PL 2415/2022": ("não", "inclui gênero no currículo"),
    "PL 4940/2026": ("não", "igualdade de gênero no ensino superior"), "PL 654/2024": ("não", "direitos humanos na escola"),
    "PL 80/2021": ("não", "respeito ao gênero do aluno"), "PL 112/2021": ("outro", "gêneros alimentícios"),
    "PL 1706/2026": ("outro", "violência de gênero"), "PL 2378/2024": ("outro", "violência de gênero"),
    "PL 2594/2021": ("outro", "publicidade infantil"), "PL 2866/2021": ("outro", "linguagem neutra (antes da ADI 7019)"),
    "PL 3133/2023": ("outro", "violência de gênero"), "PL 3914/2024": ("outro", "vagas para pessoas trans"),
    "PL 4166/2021": ("outro", "alimentação escolar"), "PL 4218/2026": ("outro", "Lei Maria da Penha"),
    "PL 5198/2020": ("outro", "linguagem (antes da ADI 7019)"),
    # linguagem neutra: a ADI 7019 derrubou lei estadual só por competência da União (art. 22, XXIV); o projeto
    # federal propõe a mesma ideia na esfera competente e não contraria a decisão ("federal", não "sim")
    "PL 1204/2023": ("federal", "proíbe linguagem neutra na educação básica (União)"), "PL 1859/2025": ("federal", "idem"),
    "PL 1944/2025": ("federal", "veda formas dissociadas da norma culta"), "PL 2080/2024": ("federal", "idem"),
    "PL 2158/2025": ("federal", "proíbe em canais oficiais"), "PL 2220/2026": ("federal", "indexação: «proibição, utilização, gênero gramatical neutro»"),
    "PL 2369/2024": ("federal", "proíbe recursos públicos para linguagem neutra"), "PL 3334/2024": ("federal", "veda linguagem neutra no hino"),
    "PL 466/2023": ("federal", "proíbe na educação básica"), "PL 601/2023": ("federal", "idem"), "PL 603/2023": ("federal", "idem"),
    "PL 2363/2024": ("não", "não obrigatoriedade"), "PL 568/2023": ("não", "o contrário: adota linguagem inclusiva"),
    # prisão após segunda instância (ADC 43: art. 283 do CPP é constitucional)
    "PL 5932/2019": ("sim", "execução provisória após segundo grau"), "PL 5936/2019": ("sim", "idem"),
    "PL 5940/2019": ("sim", "idem"), "PL 5972/2019": ("sim", "idem"), "PL 5973/2019": ("sim", "idem"),
    "PL 4828/2026": ("sim", "hediondos: execução após acórdão de segundo grau"),
    "PL 6061/2019": ("sim", "indexação: trânsito em julgado para execução, «segunda instância»"),
    "PEC 199/2019": ("incerto", "transforma RE e REsp em ações revisionais; a ementa não fala em prisão"),
    "PL 4080/2023": ("não", "prescrição"), "PL 279/2023": ("outro", "CARF"), "PL 4602/2025": ("outro", "INSS"),
    # união homoafetiva (ADI 4277)
    "PL 620/2015": ("sim", "«vedar a adoção conjunta por casal homoafetivo»"),
    "PL 5167/2009": ("sim", "indexação: nenhuma relação entre pessoas do mesmo sexo equipara-se a casamento; anterior à ADI 4277"),
    "PL 1947/2021": ("não", "inclui casais homoafetivos"), "PL 2153/2011": ("não", "adoção por casais homoafetivos"),
    "PL 2327/2023": ("não", "inclui"), "PL 2503/2023": ("não", "inclui"), "PL 2760/2021": ("não", "inclui"),
    "PL 2859/2021": ("não", "inclui"), "PL 2927/2019": ("não", "inclui"), "PL 335/2015": ("não", "inclui"),
    "PL 3435/2020": ("não", "inclui"), "PL 3781/2024": ("não", "inclui"), "PL 4224/2023": ("não", "inclui"),
    "PL 5120/2013": ("não", "reconhece o casamento"), "PL 5423/2020": ("não", "inclui"),
    "PL 4948/2019": ("outro", "candidaturas por sexo"), "PL 704/2024": ("outro", "necropsia"),
    # drogas (RE 635.659)
    "PEC 45/2023": ("sim", "criminaliza posse e porte para consumo; chegou à Câmara antes do fim do julgamento do RE"),
    "PL 2647/2024": ("incerto", "altera o art. 28 (consumo próprio de maconha); texto não lido"),
    "PL 2622/2024": ("não", "anistia, no sentido da decisão"), "PL 5545/2026": ("não", "multa administrativa por consumo ostensivo"),
    "PL 3696/2024": ("outro", "conselhos"), "PL 3951/2024": ("outro", "cannabis medicinal"),
    "PL 40/2026": ("outro", "campanhas"), "PL 466/2026": ("outro", "bens apreendidos"), "PL 5288/2026": ("outro", "bens"),
    "PL 542/2025": ("outro", "PROERD"), "PL 546/2025": ("outro", "currículo"),
    # amianto (ADI 3937)
    "PL 3684/2023": ("não", "manejo e remoção de amianto"), "PL 3693/2024": ("não", "remoção"),
    "PL 9405/2017": ("não", "proíbe o amianto, como a decisão"),
}


def legislatura(d):
    return 51 + (d.year - 1999 - (1 if d < date(d.year, 2, 1) else 0)) // 4


def partido_autor(dep_id, d, mandatos):
    m = mandatos.get(dep_id)
    if not m:
        return None, "sem mandato"
    leg = legislatura(d)
    ps = next((x["parties"] for x in m["mandates"] if x["legislature"] == leg), None)
    if not ps:
        return None, f"sem partido na legislatura {leg}"
    if len(ps) == 1:
        return ps[0], "único na legislatura"
    # Trocou de partido na legislatura: vale o último registro do histórico da Câmara até a apresentação
    hist = get_json(f"{CAMARA}deputados/{dep_id}/historico").get("dados", [])
    antes = [h for h in hist if h.get("siglaPartido") and (h.get("dataHora") or "")[:10] <= d.isoformat()]
    if antes:
        return max(antes, key=lambda h: h["dataHora"])["siglaPartido"], "histórico da Câmara na data"
    return ps[-1], f"{len(ps)} partidos na legislatura; usado o último"


def q3_busca(mandatos):
    achados = {}
    for t in TEMAS_PROJ:
        f1 = re.compile(t["filtro"])
        f2 = re.compile(t["filtro2"]) if t.get("filtro2") else None
        for palavra in t["palavras"]:
            for x in camara_lista("proposicoes", {"keywords": palavra, "siglaTipo": "PL,PEC,PLP",
                                                  "dataApresentacaoInicio": t["data"], "ordem": "ASC", "ordenarPor": "id"}):
                em = fold(x.get("ementa"))
                if not f1.search(em) or (f2 and not f2.search(em)):
                    continue
                rot = f"{x['siglaTipo']} {x['numero']}/{x['ano']}"
                achados.setdefault((t["tema"], rot), {"tema": t["tema"], "decisao": t["decisao"], "data_decisao": t["data"],
                                                     "rotulo": rot, "id": x["id"], "ementa": limpo(x["ementa"]),
                                                     "apresentacao": (x.get("dataApresentacao") or "")[:10]})
    for tema, sig, num, ano in EXTRAS_PROJ:
        d = get_json(f"{CAMARA}proposicoes?siglaTipo={sig}&numero={num}&ano={ano}").get("dados", [])
        if d:
            t = next(t for t in TEMAS_PROJ if t["tema"] == tema)
            x = d[0]
            achados.setdefault((tema, f"{sig} {num}/{ano}"), {
                "tema": tema, "decisao": t["decisao"], "data_decisao": t["data"], "rotulo": f"{sig} {num}/{ano}",
                "id": x["id"], "ementa": limpo(x["ementa"]), "apresentacao": ""})
    out = []
    for (tema, rot), a in sorted(achados.items()):
        det = get_json(f"{CAMARA}proposicoes/{a['id']}").get("dados", {})
        a["apresentacao"] = a["apresentacao"] or (det.get("dataApresentacao") or "")[:10]
        a["indexacao"] = limpo(det.get("keywords"))
        a["situacao"] = limpo((det.get("statusProposicao") or {}).get("descricaoSituacao"))
        aut = get_json(f"{CAMARA}proposicoes/{a['id']}/autores").get("dados", [])
        primeiro = next((x for x in sorted(aut, key=lambda x: x.get("ordemAssinatura") or 99)), None)
        partido, obs = None, "autor não é deputado"
        tipo_autor = primeiro.get("tipo") if primeiro else ""
        nome = primeiro.get("nome") if primeiro else ""
        if primeiro and primeiro.get("tipo") == "Deputado(a)":
            dep = int(primeiro["uri"].rstrip("/").split("/")[-1])
            d = date.fromisoformat(a["apresentacao"]) if a["apresentacao"] else HOJE
            partido, obs = partido_autor(dep, d, mandatos)
        out.append({**a, "autor": nome, "tipo_autor": tipo_autor, "partido_na_data": partido,
                    "partido": SUCESSOR.get(partido, partido) if partido else None, "obs_partido": obs,
                    "n_autores": len(aut)})
    return out


def toques_site():
    """(projeto, ação, norma, dispositivo) para cada projeto do site estruturado em lean/projetos."""
    out = []
    for arq in sorted((RAIZ / "lean" / "projetos").glob("*.tsv")):
        fatos = [l.split("\t") for l in arq.read_text(encoding="utf-8").splitlines() if l.strip()]
        sigla = next((f[2] for f in fatos if f[0] == "P" and f[1] == "sigla"), arq.stem)
        toques = set()
        for f in fatos:
            if f[0] == "M" and len(f) > 4 and f[4] == "1":
                toques.add(("altera" if f[5] == "0" else "acrescenta", f[1], f[2]))
            elif f[0] == "X":
                toques.add(("revoga", f[1], f[2]))
            elif f[0] == "R" and len(f) > 3:
                toques.add(("cita", f[2], f[3]))
        out += [(sigla, *t) for t in sorted(toques)]
    return out


def q3_site(decisoes, toques):
    """Projetos do site que alteram, revogam ou citam dispositivo com decisão do STF (qualquer efeito)."""
    por_norma = defaultdict(list)
    for d in decisoes:
        por_norma[d["norma"]].append(d)
    out = []
    for sigla, acao, norma, end in toques:
        for d in por_norma.get(norma, []):
            if acao == "acrescenta" or not end:
                continue
            if end == d["disp"] or end.startswith(d["disp"] + "/") or d["disp"].startswith(end + "/"):
                out.append([sigla, acao, norma, end, d["processo"], d["data"], d["efeito"], d["trecho"][:200]])
    gravar("projetos_site_stf.tsv", ["projeto", "acao", "norma", "dispositivo", "processo", "data", "efeito", "decisao"], out)
    return out


# =================================================================================================
# Questão 4 — votações e partido dos autores
# =================================================================================================

PRINCIPAL = re.compile(r"^(Aprovad|Rejeitad)\w*,?\s+(em \w+ turno,?\s+)?(a|o|as|os)\s+(Proposta|Projeto|Subemenda|Substitutivo|Parecer|Reda|PEC)", re.I)
# Partidos fundidos ou renomeados contam pelo sucessor atual (só para o partido do autor).
SUCESSOR = {"PMDB": "MDB", "PR": "PL", "PPS": "CIDADANIA", "PRB": "REPUBLICANOS", "DEM": "UNIÃO", "PSL": "UNIÃO",
            "PATRIOTA": "PRD", "PTB": "PRD", "PEN": "PRD", "PRP": "PRD", "PODEMOS": "PODE", "PTN": "PODE", "PSC": "PODE",
            "PHS": "PODE", "PROS": "SOLIDARIEDADE", "SD": "SOLIDARIEDADE", "PPL": "PCdoB", "PTC": "AGIR"}


def q4(projetos, site_ids):
    votacoes = []
    for p in projetos:
        if p["inverte"] not in ("sim", "incerto"):
            continue
        for v in get_json(f"{CAMARA}proposicoes/{p['id']}/votacoes").get("dados", []):
            votos = get_json(f"{CAMARA}votacoes/{v['id']}/votos").get("dados", [])
            if len(votos) < 20:
                continue
            por = defaultdict(Counter)
            for x in votos:
                dep = x.get("deputado_") or {}
                por[dep.get("siglaPartido") or "?"][x.get("tipoVoto")] += 1
            votacoes.append({"projeto": p["rotulo"], "tema": p["tema"], "id": v["id"], "data": (v.get("dataHoraRegistro") or v.get("data") or "")[:10],
                             "orgao": v.get("siglaOrgao"), "descricao": limpo(v.get("descricao")), "por": por,
                             "n": len(votos), "no_site": p["id"] in site_ids})
    # Linhas por partido
    linhas = []
    for v in votacoes:
        for partido, c in sorted(v["por"].items(), key=lambda kv: (-sum(kv[1].values()), kv[0])):
            n = c["Sim"] + c["Não"]
            lo, hi = wilson(c["Sim"], n)
            linhas.append([v["projeto"], v["id"], v["data"], v["orgao"], v["descricao"][:120], partido, c["Sim"], c["Não"],
                           sum(c.values()) - n, c["Sim"] / n if n else float("nan"), lo, hi])
    gravar("votos_partido.tsv", ["projeto", "votacao", "data", "orgao", "descricao", "partido", "sim", "nao", "outros",
                                 "fracao_sim", "ic95_inf", "ic95_sup"], linhas)
    # Testes: uma votação principal por projeto (a de mais votos entre as que aprovam/rejeitam a matéria)
    principais = {}
    for v in votacoes:
        if PRINCIPAL.search(v["descricao"]) and (v["projeto"] not in principais or v["n"] > principais[v["projeto"]]["n"]):
            principais[v["projeto"]] = v
    testes_v = []
    for proj, v in sorted(principais.items()):
        partidos = [p for p, c in v["por"].items() if c["Sim"] + c["Não"] >= 5]
        tab = [[v["por"][p]["Sim"], v["por"][p]["Não"]] for p in sorted(partidos)]
        tab = [r for r in tab if sum(r)]
        if len(tab) < 2 or min(sum(c) for c in zip(*tab)) == 0:
            testes_v.append((proj, v, None, None, len(tab)))
            continue
        x2, p = chi2_perm(tab, semente=13)
        registrar("4", f"{proj} ({v['id']}): partido × voto (Sim/Não), partidos com ≥5 votos", sum(map(sum, tab)), f"X²={x2:.1f}", p)
        testes_v.append((proj, v, x2, p, len(tab)))
    # Partido do autor × inverter a decisão (só projetos de deputado com rótulo sim/não)
    # Linguagem neutra fica fora: a ADI 7019 é só de competência, e o projeto federal é da esfera certa.
    base = [p for p in projetos if p["partido"] and p["inverte"] in ("sim", "não") and p["tema"] != "linguagem neutra"]
    cont = Counter(p["partido"] for p in base)
    grupo = {p: (p if k >= 4 else "outros (<4 projetos)") for p, k in cont.items()}
    por_grupo = defaultdict(lambda: [0, 0])
    for p in base:
        por_grupo[grupo[p["partido"]]][0 if p["inverte"] == "sim" else 1] += 1
    tab = [por_grupo[g] for g in sorted(por_grupo)]
    x2, p_aut = chi2_perm(tab, semente=17)
    registrar("4", f"partido do 1º autor × projeto inverte decisão do STF ({len(tab)} grupos)", len(base), f"X²={x2:.1f}", p_aut)
    gravar("autores_partido.tsv", ["grupo", "projetos_inverte", "projetos_nao_inverte", "fracao_inverte", "ic95_inf", "ic95_sup"],
           [[g, a, b, a / (a + b), *wilson(a, a + b)] for g, (a, b) in sorted(por_grupo.items(), key=lambda kv: -sum(kv[1]))])
    return {"votacoes": votacoes, "principais": testes_v, "por_grupo": dict(por_grupo), "n_base": len(base),
            "x2_aut": x2}


# =================================================================================================
# Questão 5 — tempo desde a decisão e projetos que corrigiriam
# =================================================================================================

# Assunto de cada norma para a busca na Câmara (a API não busca por número de lei).
ASSUNTO_Q5 = {
    "LEI-8197-1991": ["precatórios"], "LEI-8177-1991": ["desindexação", "TR"], "LEI-8432-1992": ["Junta"],
    "LEI-8625-1993": ["Ministério Público"], "LEI-9649-1998": ["conselhos", "fiscalização profissional"],
    "LEI-8870-1994": ["previdência"], "LEI-12875-2013": ["partidos"], "LEI-13194-2015": ["marítimo", "aquaviário"],
    "LEI-7573-1986": ["marítimo", "aquaviário"], "LEI-14230-2021": ["improbidade"], "LEI-13109-2015": ["adotante", "militares"],
    "LCP-156-2016": ["dívida"], "LCP-175-2020": ["ISS"], "CF": ["precatórios"], "ADCT": ["precatórios"],
    "LEI-12844-2013": ["ouro"], "LE": ["candidatos"], "LEI-9656-1998": ["planos de saúde"], "LEI-9055-1995": ["amianto"],
    "LEI-10233-2001": ["ANTT", "transportes"], "CLT": ["súmulas", "Tribunal Superior do Trabalho"],
}
NUM_LEI = {"CF": r"constituicao federal|art\. 100", "ADCT": r"disposicoes constitucionais transitorias|art\. 97",
           "LE": r"9\.?504", "CLT": r"consolidacao das leis do trabalho|clt"}


def q5(acc, decisoes, site_toques):
    linhas = [r for r in tsv(RAIZ / "resultados" / "norma.tsv") if r["tipo"].startswith("vigente-sem-nota") or r["tipo"] == "remissao-a-anulado"]
    data_proc = {d["processo"]: d["data"] for d in decisoes}
    out = []
    busca_cache = {}
    for r in linhas:
        # Na remissão, "processo" é a origem anotada: "não recepcionada (ADPF 130)", "Res. SF 28/2005".
        m = re.search(r"Res\. SF \d+/\d+|(?:ADI|ADC|ADO|ADPF) \d+(?: MC)?", r["processo"])
        proc = m.group(0) if m else r["processo"]
        d = r["data"] or data_proc.get(proc) or (acc.get(proc) or {}).get("julgamento_data")
        if not d:
            continue
        dd = date.fromisoformat(d)
        anos = anos_entre(dd)
        norma = r["norma"]
        if r["tipo"] == "remissao-a-anulado":
            alvo = r["detalhe"].split(" «")[0]
        else:
            alvo = f"{norma} {r['dispositivo']}"
        # Projetos na Câmara depois da decisão cuja ementa cita a norma
        if (norma, d) not in busca_cache:
            if norma in NUM_LEI:
                rx = re.compile(NUM_LEI[norma])
            else:
                _, num, ano = norma.split("-")
                rx = re.compile(r"\b" + num[:-3] + r"\.?" + num[-3:] + r"\b" if len(num) > 3 else r"\bn[ºo.]*\s*" + num + r"\b")
            achados = {}
            for palavra in ASSUNTO_Q5.get(norma, []):
                for x in camara_lista("proposicoes", {"keywords": palavra, "siglaTipo": "PL,PEC,PLP", "dataApresentacaoInicio": d,
                                                      "ordem": "ASC", "ordenarPor": "id"}):
                    if rx.search(fold(x.get("ementa"))):
                        achados[f"{x['siglaTipo']} {x['numero']}/{x['ano']}"] = limpo(x["ementa"])
            busca_cache[(norma, d)] = achados
        achados = busca_cache[(norma, d)]
        art = r["dispositivo"].split("/")[0].replace("art.", "")
        cita_art = {k: v for k, v in achados.items() if re.search(r"art(igo)?s?\.?\s*" + re.escape(art) + r"\b", fold(v))}
        site = [t for t in site_toques if t[2] == norma]
        out.append([r["tipo"], norma, r["dispositivo"], alvo if r["tipo"] == "remissao-a-anulado" else "", r["processo"], d,
                    f"{anos:.1f}", len(achados), "; ".join(f"{k}: {v[:140]}" for k, v in sorted(cita_art.items())) or "",
                    "; ".join(sorted(achados))[:400], "; ".join(sorted({t[0] for t in site}))])
    gravar("tempo_para_corrigir.tsv", ["tipo", "norma", "dispositivo", "cita_anulado", "processo", "data_decisao", "anos_ate_2026-12-09",
                                       "projetos_camara_que_citam_a_lei", "projetos_que_citam_o_artigo", "lista_projetos",
                                       "projetos_do_site"], out)
    return out


# =================================================================================================
# Principal
# =================================================================================================

def main():
    acc = carregar_acordaos()
    inventario = {f"{x['sigla']}-{x['numero']}-{x['ano']}": x for x in json.loads((RAIZ / "inventario.json").read_text(encoding="utf-8"))}
    subnac = {r["processo"] for r in tsv(RAIZ / "resultados" / "stf-estados-municipios.tsv")}
    decisoes = []
    for l in (RAIZ / "lean" / "dados" / "stf" / "decisoes.tsv").read_text(encoding="utf-8").splitlines():
        c = l.split("\t"); (_, proc, data, ef, norma, disp), trecho = c[:6], c[-1]
        decisoes.append({"processo": proc, "data": data, "efeito": ef, "norma": norma, "disp": disp, "trecho": trecho})
    ecs = emendas()
    mandatos = {d["id"]: d for d in json.loads((REPO / "static" / "deputados-mandatos.json").read_text(encoding="utf-8"))["deputies"]}
    site = json.loads((REPO / "static" / "dados.json").read_text(encoding="utf-8"))
    leg = json.loads((REPO / "static" / "legislativo.json").read_text(encoding="utf-8"))
    site_ids = {p["id"] for p in site["propositions"]}
    site_votos = sum(1 for v in leg["votings"] if v.get("ballots"))

    r2 = q2(acc)
    casos = q1_casos(acc, ecs)
    fed = federais_derrubadas(acc, inventario, subnac, ecs)
    r1 = q1_sistematico(acc, decisoes, fed, inventario, ecs)
    projetos = q3_busca(mandatos)
    for p in projetos:
        p["inverte"], p["leitura"] = ROTULOS_PROJ.get(p["rotulo"], ("não rotulado", ""))
        p["no_site"] = p["id"] in site_ids
    gravar("projetos_camara.tsv", ["tema", "decisao_stf", "data_decisao", "projeto", "apresentacao", "autor", "partido_na_data",
                                   "partido_sucessor", "como_partido", "situacao", "inverte_ou_reapresenta", "leitura", "no_site",
                                   "ementa", "indexacao"],
           [[p["tema"], p["decisao"], p["data_decisao"], p["rotulo"], p["apresentacao"], p["autor"], p["partido_na_data"] or "",
             p["partido"] or "", p["obs_partido"], p["situacao"], p["inverte"], p["leitura"], "sim" if p["no_site"] else "não", p["ementa"],
             p["indexacao"][:300]] for p in projetos])
    toques = toques_site()
    r3s = q3_site(decisoes, toques)
    r4 = q4(projetos, site_ids)
    r5 = q5(acc, decisoes, toques)

    ps = [t[4] for t in TESTES]
    hs = holm(ps)
    gravar("testes.tsv", ["questao", "teste", "n", "estatistica", "p", "p_holm"], [t + [h] for t, h in zip(TESTES, hs)])
    resumo(r2, casos, r1, projetos, r3s, r4, r5, hs, site_ids, site_votos, len(site["propositions"]))


def resumo(r2, casos, r1, projetos, r3s, r4, r5, hs, site_ids, site_votos, n_site):
    L = []
    w = L.append
    nt = len(TESTES)
    ph = {t[1]: h for t, h in zip(TESTES, hs)}

    def pp(desc):
        t = next(t for t in TESTES if t[1] == desc)
        return f"p = {fmt_p(t[4])}, p corrigido (Holm, {nt} testes) = {fmt_p(ph[desc])}"

    w("# Controvérsias: superação legislativa, leis copiadas e projetos\n")
    w("Gerado por `direito/scripts/controversias.py`. Tabelas completas nesta pasta. Toda afirmação de caso vem com o "
      "trecho lido em `superacao_evidencias.tsv` (o script tira o trecho do texto na hora e marca o caso como não "
      f"verificado se não acha). Foram feitos **{nt} testes de hipótese** (`testes.tsv`, p corrigido por Holm). "
      "Nada aqui é causal: são associações em dados observacionais, e a base do STF só tem controle concentrado "
      "(ADI, ADC, ADO, ADPF); recursos extraordinários e inquéritos ficam fora e são marcados quando citados.\n")

    # ---- Q1
    w("## 1. Superação legislativa\n")
    ok = [c for c in casos if c["ok"]]
    w(f"**1.1 Casos conhecidos.** {len(casos)} casos conferidos; em {len(ok)} todos os trechos foram achados nos textos. "
      "Classe: *superação* reverte ou reedita o que o STF derrubou; *reedição corrigida* volta depois de sanar o vício "
      "apontado; *adequação* cumpre a decisão; *tentativa* não virou norma; *não é superação* quando o STF validou a lei.\n")
    w("| Caso | Classe | Decisão | Norma depois | STF depois | Verificado |")
    w("|---|---|---|---|---|---|")
    for c in casos:
        w(f"| {c['caso']} | {c['classe']} | {c['decisao']} {('(' + c['data0'] + ')') if c['data0'] else ''} | "
          f"{'; '.join(c['posts'])} | {'; '.join(c['depois']) or '—'} | {'sim' if c['ok'] else 'não'} |")
    w("")
    for c in casos:
        w(f"- **{c['caso']}.** {c['nota']}")
        for rot, fonte, chave, trecho in c["evs"]:
            if trecho:
                w(f"  - {rot} ({'EC ' + str(chave) if isinstance(chave, int) else chave}): {trecho[:330]}{'…»' if len(trecho) > 330 else ''}")
    sup = [c for c in casos if c["classe"] == "superacao"]
    por_ec = [c for c in sup if any(p.startswith("EMC") for p in c["posteriores"])]
    por_lei = [c for c in sup if c not in por_ec]

    def res(cs):
        return ", ".join(f"{c['caso'].lower()}: {RESULTADO_STF.get(c['caso'], 'sem julgamento na base')}" for c in cs)
    w(f"\nDos {len(sup)} casos de superação, {len(por_lei)} foram por lei ({res(por_lei)}) e {len(por_ec)} por emenda "
      f"constitucional ({res(por_ec)}). Nesta lista, a reação por lei ordinária caiu sempre que foi julgada; a por emenda que "
      "mudou o parâmetro foi mantida quando julgada, e a que só reeditou o texto anulado (precatórios) caiu de novo.\n")
    cA, cB = r1["contagem"]["A: mesmo dispositivo (vides do Senado)"], r1["contagem"]["B: ementa parecida (TF-IDF)"]

    def prec(c):
        lidos = sum(v for k, v in c.items() if k not in ("nao-lido", "nao-verificavel", "nao-rotulado"))
        pos = c["superacao"] + c["reedicao-corrigida"]
        return pos, lidos, wilson(pos, lidos)
    pa, la, ia = prec(cA)
    pb, lb, ib = prec(cB)
    w(f"**1.2 Busca sistemática.** Universo: {r1['n_dec']} decisões que anularam dispositivo federal em `decisoes.tsv` "
      f"(gerador A) e {r1['n_fed']} acórdãos que derrubaram ou suspenderam norma federal, lidos da ata (gerador B).\n")
    w(f"- **A — mesmo dispositivo alterado depois** (ficha do Senado, `vides`): {sum(cA.values())} candidatos. Rótulos: "
      + ", ".join(f"{k} {v}" for k, v in cA.most_common()) + f". Superação ou reedição entre os lidos: {pa} de {la} "
      f"(precisão {pa / la:.0%}, IC {ia[0]:.0%}–{ia[1]:.0%}). O que mais aparece é o legislador revogando o que o STF anulou "
      "(adequação) ou mexendo em outra parte do mesmo artigo.")
    w(f"- **B — ementa mais parecida** (TF-IDF, cosseno ≥ 0,20, até 15 anos depois, lei, LC ou EC): {sum(cB.values())} candidatos. "
      "Rótulos: " + ", ".join(f"{k} {v}" for k, v in cB.most_common()) + f". Superação ou reedição: {pb} de {lb} "
      f"(precisão {pb / lb:.0%}, IC {ib[0]:.0%}–{ib[1]:.0%}). A ementa do acórdão e a da lei falam línguas diferentes; "
      "o gerador acha o mesmo assunto, quase nunca a reação.")
    w("- Nenhum dos dois geradores achou os casos conhecidos que passaram por emenda constitucional sem tocar o mesmo dispositivo "
      "(vaquejada, inativos, cláusula de barreira, municípios): a superação quase sempre muda o parâmetro ou cria outro "
      "dispositivo. Por isso a lista de 1.1 foi montada por conhecimento prévio e conferida, e a busca automática serve para "
      "medir o quanto ela falha, não para substituí-la. Lista completa em `superacao_candidatos.tsv`.\n")

    # ---- Q2
    w("## 2. A mesma lei em vários estados e municípios\n")
    regs = r2["regs"]
    am = r2["amostra"]
    lidos = [g for g in am if MANUAL_TEMA.get(g["processo"], "?") != "?"]
    certos = sum(1 for g in lidos if MANUAL_TEMA[g["processo"]] == g["tema"])
    ic = wilson(certos, len(lidos))
    esp = [x for x in r2["tabela"] if x["especifico"]]
    w(f"As {len(regs)} decisões sobre normas estaduais, distritais e municipais foram agrupadas por palavras-chave na ementa e na "
      f"decisão ({len(TEMAS)} temas, em ordem do mais específico ao mais amplo; o primeiro que casa vale). TF-IDF dá os termos que "
      "explicam cada grupo e uma checagem de coerência (o centróide mais próximo de cada decisão é o do próprio tema?). "
      f"Conferência manual: numa amostra de 60 decisões (semente fixa), {len(lidos)} legíveis, o tema atribuído bate com a leitura em "
      f"{certos} ({certos / len(lidos):.0%}, IC {ic[0]:.0%}–{ic[1]:.0%}); os erros ficam nos temas amplos (tributos, magistratura, "
      "remuneração). Nos temas de ideia específica, todas as decisões que derrubaram lei foram lidas; "
      f"{len(FORA_DO_TEMA)} não eram a ideia e saíram do tema. Contamos só as decisões que derrubaram, suspenderam ou não "
      "recepcionaram a norma (interpretação conforme fica fora).\n")
    w("**Ideias específicas copiadas** (\"leis depois\": leis editadas depois da primeira derrubada do mesmo tema, pela data "
      "completa quando a decisão a traz, senão pelo ano; leis do mesmo ano sem data completa ficam à parte):\n")
    w("| Tema | Leis derrubadas | UFs | Municípios | Anos das leis | Decisões | Primeira derrubada | Leis depois | Parâmetro CF mais citado |")
    w("|---|---:|---:|---|---|---|---|---:|---|")
    for x in esp:
        mun = x["cidades"].count("/")
        extra = f" (+{x['mesmo_ano']} no mesmo ano, sem data)" if x["mesmo_ano"] else ""
        w(f"| {x['nome']} | {x['leis']} | {x['ufs']} | {mun or '—'} | {x['ano_lei_min']}–{x['ano_lei_max']} | {x['anos_decisao']} | "
          f"{x['primeira']} | {x['leis_depois']} de {x['leis_com_ano']}{extra} | {x['params'].split(', ')[0] if x['params'] else ''} |")
    w("\n**Áreas amplas** (competência da União, regras de servidores):\n")
    w("| Tema | Leis derrubadas | UFs | Anos das decisões | Leis depois da 1ª derrubada | Parâmetros CF | Coerência TF-IDF |")
    w("|---|---:|---:|---|---:|---|---|")
    for x in r2["tabela"]:
        if not x["especifico"]:
            w(f"| {x['nome']} | {x['leis']} | {x['ufs']} | {x['anos_decisao']} | {x['leis_depois']} de {x['leis_com_ano']} | {x['params']} | {x['coerencia']} |")
    w("\nLeitura: armas é o caso mais claro de insistência — leis estaduais dando porte de arma a categorias (procuradores, "
      "agentes socioeducativos, vigilantes, atiradores) continuaram sendo aprovadas depois de 2005 e caíram em série em 2022–2024. "
      "Crimes de responsabilidade e convocação de autoridades nas constituições estaduais caíram desde 1989, mas a maioria das "
      "normas é o texto de 1989, derrubado décadas depois (o \"depois\" baixo mostra isso). Linguagem neutra e gênero nas escolas "
      "são ondas curtas: as leis são de 2014–2023 e caíram de 2020 em diante, quase todas aprovadas antes da primeira decisão. "
      "Pensões a ex-governadores e uso de depósitos judiciais também são leis antigas derrubadas em lote. Os anos das leis vêm do "
      "número citado na decisão (constituições estaduais sem emenda contam como 1989); quando não há ano a lei fica fora da conta.\n")

    # ---- Q3
    w("## 3. Projetos na Câmara\n")
    from collections import Counter as C
    por_tema = defaultdict(C)
    for p in projetos:
        por_tema[p["tema"]][p["inverte"]] += 1
    w("Busca na API da Câmara por palavras de cada tema, só PL, PLP e PEC apresentados depois da decisão (mais alguns projetos "
      "conhecidos, marcados), filtro pela ementa e leitura da ementa e da indexação. O texto integral não foi lido; onde a ementa "
      "e a indexação não bastam o projeto fica \"incerto\".\n")
    w("| Tema | Decisão | Projetos achados | Invertem ou reapresentam | Mesma ideia, na esfera da União | Não | Incertos | Outro assunto |")
    w("|---|---|---:|---:|---:|---:|---:|---:|")
    for t in TEMAS_PROJ:
        c = por_tema[t["tema"]]
        w(f"| {t['tema']} | {t['decisao']} | {sum(c.values())} | {c['sim']} | {c['federal']} | {c['não']} | {c['incerto']} | {c['outro']} |")
    w("\nOs que invertem ou reapresentam:\n")
    for p in projetos:
        if p["inverte"] == "sim":
            w(f"- {p['rotulo']} ({p['apresentacao']}, {p['autor']}{', ' + p['partido'] if p['partido'] else ''}) — {p['tema']}, {p['decisao']}: "
              f"«{p['ementa'][:200]}». {p['leitura']}. Situação: {p['situacao'] or '?'}.")
    nsite = sum(1 for p in projetos if p["no_site"])
    w(f"\nOs projetos de linguagem neutra não contrariam a ADI 7019, que derrubou lei estadual só por competência da União: "
      "são federais e ficam na coluna \"mesma ideia, na esfera da União\". Podem esbarrar no fundamento material (liberdade de "
      "expressão) que o STF invocou em ADPFs posteriores contra leis municipais (1150, 1151, 1155, 1161, 1165), se for razão de "
      "decidir da maioria. Já os de gênero nas escolas batem também no fundamento material das ADPFs 457 e 461 (pluralismo, "
      "liberdade de ensinar).\n")
    w(f"**Projetos do site.** Dos {n_site} projetos de `static/dados.json`, {nsite} {'está' if nsite == 1 else 'estão'} entre os achados acima. Cruzando os "
      f"dispositivos que os projetos do site alteram, revogam ou citam com as decisões do STF (`decisoes.tsv`, qualquer efeito): "
      f"{len(r3s)} toques (`projetos_site_stf.tsv`):\n")
    for l in r3s:
        w(f"- {l[0]} {l[1]} {l[2]} {l[3]} — {l[4]} ({l[5]}, {l[6]}): «{l[7][:160]}»")
    w("")

    # ---- Q4
    w("## 4. Votos e partidos\n")
    w(f"No site há votos nominais em {site_votos} votações, e nenhuma delas é de projeto ligado a estes temas. Os votos abaixo vêm "
      "da API da Câmara, para os projetos que invertem ou são incertos.\n")
    if r4["votacoes"]:
        w("| Projeto | Votação | Data | Órgão | Descrição | Votos |")
        w("|---|---|---|---|---|---:|")
        for v in r4["votacoes"]:
            w(f"| {v['projeto']} | {v['id']} | {v['data']} | {v['orgao']} | {v['descricao'][:90]} | {v['n']} |")
    for proj, v, x2, p, k in r4["principais"]:
        fr = ", ".join(f"{pa} {c['Sim'] / (c['Sim'] + c['Não']):.0%} (n={c['Sim'] + c['Não']})" for pa, c in
                       sorted(v["por"].items(), key=lambda kv: -(kv[1]['Sim'] + kv[1]['Não'])) if c["Sim"] + c["Não"] >= 5)
        teste = (f"; {pp(next(t[1] for t in TESTES if t[1].startswith(proj + ' (')))}" if x2 is not None else "; sem teste (só um lado votou)")
        w(f"\n**{proj}, votação {v['id']} ({v['data']}, {v['orgao']}, {v['descricao'][:70]}).** Fração de Sim por partido (≥5 votos): {fr}{teste}.")
    w(f"\n**Partido do autor.** Entre os {r4['n_base']} projetos de deputado rotulados (inverte sim ou não, fora linguagem neutra), a fração que inverte por partido "
      "está em `autores_partido.tsv`:\n")
    w("| Partido do 1º autor | Invertem | Não invertem | Fração (IC 95%) |")
    w("|---|---:|---:|---|")
    for g, (a, b) in sorted(r4["por_grupo"].items(), key=lambda kv: -sum(kv[1])):
        lo, hi = wilson(a, a + b)
        w(f"| {g} | {a} | {b} | {a / (a + b):.0%} ({lo:.0%}–{hi:.0%}) |")
    d1 = next(t[1] for t in TESTES if t[1].startswith("partido do 1º autor"))
    w(f"\nQui-quadrado por permutação, sem o tema linguagem neutra: {pp(d1)}. A amostra é pequena e "
      "escolhida por tema; a diferença diz quem apresenta esses projetos, não que um partido \"desrespeita\" o STF, e a base de "
      "projetos não é uma amostra de todos os projetos de cada partido.\n")

    # ---- Q5
    w("## 5. Tempo desde a decisão\n")
    vs = [l for l in r5 if l[0].startswith("vigente")]
    rm = [l for l in r5 if l[0] == "remissao-a-anulado"]
    anos_v = sorted(float(l[6]) for l in vs)
    anos_r = sorted(float(l[6]) for l in rm)
    w(f"Até {HOJE.isoformat()}: os {len(vs)} dispositivos anulados que o Senado mostra vigentes sem nota têm decisão de "
      f"{anos_v[0]:.1f} a {anos_v[-1]:.1f} anos atrás (mediana {anos_v[len(anos_v) // 2]:.1f}); as {len(rm)} remissões a dispositivo "
      f"anulado, de {anos_r[0]:.1f} a {anos_r[-1]:.1f} anos (mediana {anos_r[len(anos_r) // 2]:.1f}).\n")
    w("| Tipo | Norma | Dispositivo | Decisão | Anos | Projetos na Câmara que citam a lei | Que citam o artigo |")
    w("|---|---|---|---|---:|---:|---|")
    for l in r5:
        w(f"| {l[0]} | {l[1]} | {l[2]} | {l[4]} ({l[5]}) | {l[6]} | {l[7]} | {l[8][:120] or '—'} |")
    com = sum(1 for l in r5 if l[8])
    w(f"\nBusca: projetos (PL, PLP, PEC) apresentados depois da decisão, achados por palavras do assunto da lei e cuja ementa cita o "
      f"número da lei. Em {com} das {len(r5)} linhas algum projeto cita o artigo na ementa; ler o texto para saber se corrige o "
      "problema ficou fora. A maioria das ementas cita só a lei. Corrigir o texto compilado (pôr a nota da decisão) é trabalho do "
      "Senado, não exige lei; revogar o dispositivo anulado é que exigiria. Nenhum projeto do site toca esses dispositivos.\n")

    w("## Limites\n")
    w("- Base do STF: só controle concentrado. RE 1.017.365 (marco temporal), RE 635.659 (drogas), RE 197.917 (vereadores) e "
      "Inq 687 (foro) ficam fora; as datas desses julgamentos não foram conferidas aqui.")
    w("- Projetos: busca por palavras na API da Câmara (que casa termos indexados, não frases), leitura da ementa e da indexação, "
      "não do texto integral. Projetos do Senado só entram quando tramitam na Câmara.")
    w("- Leis copiadas: o ano da lei vem do número citado na decisão; temas amplos misturam ideias diferentes; só leis que chegaram "
      "ao STF (a maioria das leis municipais é julgada nos Tribunais de Justiça).")
    w("- Vetos: o texto vetado não está no corpus (Lei 13.165/2015, arts. 24-A e 24-B; Lei 14.365/2022, art. 7º, IX-A); esses "
      "casos ficam como não verificados.")
    w("- Partido do autor: pela legislatura (`deputados-mandatos.json`) e, quando o deputado trocou de partido, pelo histórico da "
      "Câmara na data da apresentação.")
    (SAIDA / "resumo.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
