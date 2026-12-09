"""Correlações entre os achados do direito/ e os dados do site (projetos, votações, deputados).

Lê, sem alterar nada:
  static/dados.json, static/legislativo.json, static/deputados.json
  direito/resultados/{projetos,todas,corpus,norma}.tsv, direito/inventario.json
  direito/lean/projetos/*.tsv, direito/lean/alvos/*.tsv, direito/lean/dados/*.tsv,
  direito/lean/dados/todas/*.tsv, direito/lean/dados/stf/decisoes.tsv

Escreve direito/resultados/correlacoes/*.tsv e resumo.md. Só a biblioteca padrão; sementes fixas,
então rodar de novo dá os mesmos números.

Uso: python3 -I direito/scripts/correlacoes.py
"""

import json
import math
import pathlib
import random
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date

RAIZ = pathlib.Path(__file__).resolve().parent.parent
REPO = RAIZ.parent
LEAN = RAIZ / "lean"
RES = RAIZ / "resultados"
SAIDA = RES / "correlacoes"
NUCLEO = {"CF", "ADCT", "CC", "CPC", "CP", "CPP", "CLT", "CTN", "CDC", "ECA", "L8112", "LE", "LRF", "LC95", "CESP"}
# Data de cada norma do núcleo (a CESP é estadual e fica fora das contas federais).
DATA_NUCLEO = {
    "CF": date(1988, 10, 5), "ADCT": date(1988, 10, 5), "CC": date(2002, 1, 10), "CPC": date(2015, 3, 16),
    "CP": date(1940, 12, 7), "CPP": date(1941, 10, 3), "CLT": date(1943, 5, 1), "CTN": date(1966, 10, 25),
    "CDC": date(1990, 9, 11), "ECA": date(1990, 7, 13), "L8112": date(1990, 12, 11), "LE": date(1997, 9, 30),
    "LRF": date(2000, 5, 4), "LC95": date(1998, 2, 26),
}
REMISSAO = {"lei-revogada", "revogado", "inexistente", "vetado", "inconstitucional"}
NUMERACAO = {"lacuna", "repeticao", "unico-com-outros", "fora-de-ordem"}
ANULA = {"nula", "suspensa", "nao-recepcionada", "expressao", "sem-nulidade"}
GOVERNOS = [  # (início, nome); vale até o início do seguinte
    (date(1800, 1, 1), "antes de 1930"), (date(1930, 11, 3), "Vargas 1930-45"), (date(1945, 10, 29), "Linhares/Dutra 1945-51"),
    (date(1951, 1, 31), "Vargas 1951-54"), (date(1954, 8, 24), "Café Filho e interinos 1954-56"), (date(1956, 1, 31), "JK 1956-61"),
    (date(1961, 1, 31), "Jânio/Jango 1961-64"), (date(1964, 4, 1), "Castelo Branco 1964-67"), (date(1967, 3, 15), "Costa e Silva 1967-69"),
    (date(1969, 8, 31), "Junta/Médici 1969-74"), (date(1974, 3, 15), "Geisel 1974-79"), (date(1979, 3, 15), "Figueiredo 1979-85"),
    (date(1985, 3, 15), "Sarney 1985-90"), (date(1990, 3, 15), "Collor 1990-92"), (date(1992, 10, 2), "Itamar 1992-94"),
    (date(1995, 1, 1), "FHC 1995-2002"), (date(2003, 1, 1), "Lula 2003-10"), (date(2011, 1, 1), "Dilma 2011-16"),
    (date(2016, 5, 12), "Temer 2016-18"), (date(2019, 1, 1), "Bolsonaro 2019-22"), (date(2023, 1, 1), "Lula 2023-26"),
]

# --- Estatística (só biblioteca padrão) ----------------------------------------

TESTES: list[list] = []  # [questão, descrição, n, estatística, p]


def registrar(questao, descricao, n, estat, p):
    TESTES.append([questao, descricao, n, estat, p])
    return p


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def lchoose(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher(a, b, c, d):
    """Fisher exato bilateral para [[a, b], [c, d]]. Devolve (p, odds ratio)."""
    r1, c1, n = a + b, a + c, a + b + c + d
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)

    def pmf(x):
        return math.exp(lchoose(r1, x) + lchoose(n - r1, c1 - x) - lchoose(n, c1))

    obs = pmf(a)
    p = sum(pmf(x) for x in range(lo, hi + 1) if pmf(x) <= obs * (1 + 1e-7))
    orr = (a * d) / (b * c) if b * c else float("inf")
    return min(1.0, p), orr


def gamma_q(a, x):
    """Gama incompleta superior regularizada Q(a, x)."""
    if x <= 0:
        return 1.0
    if x < a + 1:
        s = t = 1.0 / a
        ap = a
        for _ in range(1000):
            ap += 1
            t *= x / ap
            s += t
            if abs(t) < abs(s) * 1e-14:
                break
        return 1.0 - s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    b = x + 1 - a
    c = 1e300
    d = 1 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        h *= d * c
        if abs(d * c - 1) < 1e-14:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def qui2(tabela):
    """Qui-quadrado de independência numa tabela r×c. Devolve (X², gl, p)."""
    linhas = [sum(l) for l in tabela]
    cols = [sum(c) for c in zip(*tabela)]
    n = sum(linhas)
    x2 = sum((tabela[i][j] - linhas[i] * cols[j] / n) ** 2 / (linhas[i] * cols[j] / n)
             for i in range(len(linhas)) for j in range(len(cols)) if linhas[i] * cols[j])
    gl = (len([l for l in linhas if l]) - 1) * (len([c for c in cols if c]) - 1)
    return x2, gl, gamma_q(gl / 2, x2 / 2)


def qui2_monte_carlo(grupos, y, reps=20000, semente=1):
    """Qui-quadrado r×2 com p por permutação (amostras pequenas)."""
    niveis = sorted(set(grupos))

    def estat(yy):
        t = [[0, 0] for _ in niveis]
        for g, v in zip(grupos, yy):
            t[niveis.index(g)][v] += 1
        return qui2(t)[0]

    obs = estat(y)
    rnd = random.Random(semente)
    yy = list(y)
    ge = 0
    for _ in range(reps):
        rnd.shuffle(yy)
        ge += estat(yy) >= obs - 1e-12
    return obs, (ge + 1) / (reps + 1)


def postos(x):
    ordem = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[ordem[j + 1]] == x[ordem[i]]:
            j += 1
        for k in range(i, j + 1):
            r[ordem[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sxy / (sx * sy) if sx and sy else float("nan")


def spearman(x, y, permutar=0, semente=2):
    """rho de Spearman, IC 95% (Fisher z, se = 1,06/√(n−3)) e p (normal, ou permutação se permutar>0)."""
    rx, ry = postos(x), postos(y)
    rho = pearson(rx, ry)
    n = len(x)
    z = math.atanh(max(-0.999999, min(0.999999, rho)))
    se = 1.06 / math.sqrt(n - 3)
    ic = (math.tanh(z - 1.96 * se), math.tanh(z + 1.96 * se))
    if permutar:
        rnd = random.Random(semente)
        yy = list(ry)
        ge = 0
        for _ in range(permutar):
            rnd.shuffle(yy)
            ge += abs(pearson(rx, yy)) >= abs(rho) - 1e-12
        p = (ge + 1) / (permutar + 1)
    else:
        p = math.erfc(abs(rho) * math.sqrt(n - 1) / math.sqrt(2))
    return rho, ic, p


def bootstrap_media(v, reps=4000, semente=3):
    if not v:
        return (float("nan"), float("nan"))
    rnd = random.Random(semente)
    n = len(v)
    ms = sorted(sum(rnd.choice(v) for _ in range(n)) / n for _ in range(reps))
    return ms[int(0.025 * reps)], ms[int(0.975 * reps) - 1]


def bootstrap_mediana(v, reps=4000, semente=4):
    rnd = random.Random(semente)
    n = len(v)
    ms = sorted(mediana([rnd.choice(v) for _ in range(n)]) for _ in range(reps))
    return ms[int(0.025 * reps)], ms[int(0.975 * reps) - 1]


def mediana(v):
    s = sorted(v)
    n = len(s)
    return (s[n // 2] + s[(n - 1) // 2]) / 2


def quantil(v, q):
    s = sorted(v)
    pos = q * (len(s) - 1)
    i = int(pos)
    return s[i] + (s[min(i + 1, len(s) - 1)] - s[i]) * (pos - i)


def razao(f, c):
    """Taxa agregada Σf/Σc por norma, com erro-padrão do estimador de razão (cada norma é um conglomerado)."""
    n, sc = len(f), sum(c)
    if not sc:
        return float("nan"), float("nan")
    r = sum(f) / sc
    var = n / (n - 1) * sum((a - r * b) ** 2 for a, b in zip(f, c)) / sc ** 2 if n > 1 else float("nan")
    return r, math.sqrt(var)


def holm(ps):
    ordem = sorted(range(len(ps)), key=lambda i: ps[i])
    adj = [0.0] * len(ps)
    acc = 0.0
    for k, i in enumerate(ordem):
        acc = max(acc, min(1.0, (len(ps) - k) * ps[i]))
        adj[i] = acc
    return adj


def bh(ps):
    m = len(ps)
    ordem = sorted(range(m), key=lambda i: ps[i], reverse=True)
    adj = [0.0] * m
    acc = 1.0
    for k, i in enumerate(ordem):
        acc = min(acc, ps[i] * m / (m - k))
        adj[i] = acc
    return adj


# --- Utilidades ----------------------------------------------------------------

def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower().strip()


def tsv(caminho):
    with open(caminho, encoding="utf-8") as f:
        cab = f.readline().rstrip("\n").split("\t")
        return [dict(zip(cab, l.rstrip("\n").split("\t"))) for l in f if l.strip()]


def gravar(nome, cab, linhas):
    SAIDA.mkdir(parents=True, exist_ok=True)

    def fmt(x):
        if isinstance(x, float):
            return "" if math.isnan(x) else (f"{x:.4g}" if abs(x) < 1e-3 and x else f"{x:.4f}".rstrip("0").rstrip("."))
        return str(x).replace("\t", " ").replace("\n", " ")

    with open(SAIDA / nome, "w", encoding="utf-8") as f:
        f.write("\t".join(cab) + "\n")
        for l in linhas:
            f.write("\t".join(fmt(x) for x in l) + "\n")


def br(x, casas=1):
    return f"{x:.{casas}f}".replace(".", ",")


def pct(x, casas=0):
    return br(100 * x, casas) + "%"


def pfmt(p):
    return "< 0,0001" if p < 1e-4 else br(p, 4 if p < 0.01 else 3)


def governo(d):
    nome = GOVERNOS[0][1]
    for ini, g in GOVERNOS:
        if d >= ini:
            nome = g
    return nome


def ancestral(a, b):
    """a é b ou está acima de b no endereço (art.5 ⊇ art.5/par.1)."""
    return a == b or b.startswith(a + "/")


# --- Leitura dos dados das normas ----------------------------------------------

def ler_norma(caminho):
    """Devolve (cabeçalho N ou None, dispositivos {end: (sit, origem)}, remissões [(de, norma, alvo)])."""
    n = None
    disp = {}
    rem = []
    with open(caminho, encoding="utf-8") as f:
        for l in f:
            c = l.rstrip("\n").split("\t")
            if c[0] == "N":
                n = (c[1], c[2])
            elif c[0] == "D":
                disp[c[1]] = (c[2], c[4] if len(c) > 4 else "")
            elif c[0] == "R":
                rem.append((c[1], c[2], c[3] if len(c) > 3 else ""))
    return n, disp, rem


def carregar_inventario():
    datas = {}
    ementas = {}
    for x in json.loads((RAIZ / "inventario.json").read_text(encoding="utf-8")):
        ident = f"{x['sigla']}-{x['numero'].replace('.', '')}-{x['ano']}"
        m = re.search(r"(\d{2})/(\d{2})/(\d{4})", x["nome"])
        try:
            datas[ident] = date(int(m[3]), int(m[2]), int(m[1]))
        except (ValueError, TypeError):
            datas[ident] = date(x["ano"], 7, 1)
        ementas[ident] = x["ementa"]
    return datas, ementas


def data_norma(ident, datas):
    if ident in DATA_NUCLEO:
        return DATA_NUCLEO[ident]
    if ident in datas:
        return datas[ident]
    m = re.match(r"^[A-Z]+-\d+-(\d{4})$", ident)
    return date(int(m[1]), 7, 1) if m else None


# =================================================================================
# Questão 1 — qualidade de redação dos projetos
# =================================================================================

def projetos():
    props = {p["id"]: p for p in json.loads((REPO / "static" / "dados.json").read_text(encoding="utf-8"))["propositions"]}
    leg = json.loads((REPO / "static" / "legislativo.json").read_text(encoding="utf-8"))
    deps = json.loads((REPO / "static" / "deputados.json").read_text(encoding="utf-8"))["deputies"]
    por_nome = {sem_acento(d["name"]): d for d in deps}
    achados = tsv(RES / "projetos.tsv")
    por_rotulo = defaultdict(list)
    for a in achados:
        por_rotulo[a["projeto"]].append(a)
    votacoes = {v["id"]: v for v in leg["votings"]}
    vot_por_prop = {p["id"]: p["votingIds"] for p in leg["propositions"]}

    bills = []
    for arq in sorted((LEAN / "projetos").glob("*.tsv")):
        pid = int(arq.stem)
        p = props[pid]
        fatos = [l.rstrip("\n").split("\t") for l in arq.read_text(encoding="utf-8").splitlines() if l]
        a0 = p["authors"][0] if p["authors"] else {"name": "", "type": ""}
        partido = None
        if a0["type"] == "Deputado(a)":
            d = por_nome.get(sem_acento(a0["name"]))
            if d:
                dia = p["presentedAt"][:10]
                partido = next((h["party"] for h in d["parties"] if h["from"] <= dia <= (h.get("until") or "9999")), d["party"])
            if not partido:
                m = re.search(r"\(([A-Za-zÀ-ú ]+)/[A-Z]{2}\)", p["status"].get("despacho") or "")
                partido = m[1].strip() if m else "?"
        if a0["type"] == "Deputado(a)":
            autor = "Deputado(a)"
        elif "Senado" in a0["name"]:
            autor = "Senado"
        elif "Executivo" in a0["type"]:
            autor = "Executivo"
        elif "COMISS" in a0["type"].upper():
            autor = "Comissão da Câmara"
        else:
            autor = "Judiciário" if "Judici" in a0["type"] else a0["type"]
        vids = [v for v in vot_por_prop.get(pid, []) if v in votacoes]
        aprovado = any(votacoes[v]["approval"] == 1 and re.match(
            r"^Aprovad[ao]s?\s+(o Projeto|o Substitutivo|a Reda[çc][ãa]o Final|o Parecer|a Medida|a Subemenda|a Proposta|, em)", votacoes[v]["description"])
            for v in vids)
        ach = por_rotulo.get(p["label"], [])
        bills.append({
            "id": pid, "rotulo": p["label"], "sigla": p["label"].split()[0], "autor": autor, "partido": partido,
            "n_autores": len(p["authors"]), "temas": sorted({l["name"] for l in p["labels"]}),
            "ano": int(p["presentedAt"][:4]), "artigos": sum(f[0] == "A" for f in fatos),
            "alteracoes": sum(f[0] == "M" and f[4] == "1" for f in fatos), "remissoes": sum(f[0] == "R" for f in fatos),
            "achados": len(ach), "tipos": Counter(a["tipo"] for a in ach), "votacoes": vids, "aprovado": aprovado,
            "fatos": fatos,
        })
    return bills, votacoes


def q1(bills):
    linhas = []
    y = [int(b["achados"] > 0) for b in bills]

    def grupo(dim, nome, sel):
        g = [b for b in bills if sel(b)]
        resto = [b for b in bills if not sel(b)]
        k = sum(b["achados"] > 0 for b in g)
        kr = sum(b["achados"] > 0 for b in resto)
        lo, hi = wilson(k, len(g))
        v = [b["achados"] for b in g]
        blo, bhi = bootstrap_media(v)
        return [dim, nome, len(g), k, k / len(g) if g else float("nan"), lo, hi,
                sum(v) / len(v) if v else float("nan"), blo, bhi, len(resto), kr / len(resto) if resto else float("nan")], (k, len(g) - k, kr, len(resto) - kr)

    # Totais
    l, _ = grupo("total", "todos", lambda b: True)
    linhas.append(l + ["", "", ""])
    # Partido (1º autor deputado); partidos com < 5 projetos viram "outros"
    deps = [b for b in bills if b["autor"] == "Deputado(a)"]
    cont = Counter(b["partido"] for b in deps)
    agrup = {p: (p if c >= 5 else "outros (<5 projetos)") for p, c in cont.items()}
    for p in sorted(set(agrup.values()), key=lambda x: -sum(agrup[b["partido"]] == x for b in deps)):
        l, _ = grupo("partido do 1º autor", p, lambda b, p=p: b["autor"] == "Deputado(a)" and agrup[b["partido"]] == p)
        linhas.append(l + ["", "", ""])
    est, p = qui2_monte_carlo([agrup[b["partido"]] for b in deps], [int(b["achados"] > 0) for b in deps])
    registrar("Q1", "partido do 1º autor × ter achado (qui² por permutação, partidos ≥5 projetos + outros)", len(deps), f"X²={est:.2f}", p)
    q1_partido = (est, p, len(deps), len(set(agrup.values())))
    # Autor
    for a in sorted({b["autor"] for b in bills}, key=lambda x: -sum(b["autor"] == x for b in bills)):
        l, _ = grupo("tipo de autor", a, lambda b, a=a: b["autor"] == a)
        linhas.append(l + ["", "", ""])
    l, t = grupo("tipo de autor (teste)", "Deputado(a) × demais", lambda b: b["autor"] == "Deputado(a)")
    p, orr = fisher(*t)
    registrar("Q1", "autor deputado × demais (Fisher)", len(bills), f"OR={orr:.2f}", p)
    linhas.append(l + ["Fisher", orr, p])
    # Sigla
    for s in sorted({b["sigla"] for b in bills}):
        l, _ = grupo("tipo de proposição", s, lambda b, s=s: b["sigla"] == s)
        linhas.append(l + ["", "", ""])
    # Temas com ≥ 8 projetos, cada um contra o resto
    temas = Counter(t for b in bills for t in b["temas"])
    for tema, c in temas.most_common():
        if c < 8:
            continue
        l, t = grupo("tema (Câmara)", tema, lambda b, tema=tema: tema in b["temas"])
        p, orr = fisher(*t)
        registrar("Q1", f"tema «{tema}» × resto (Fisher)", len(bills), f"OR={orr:.2f}", p)
        linhas.append(l + ["Fisher", orr, p])
    # Penal, só entre os que alteram outra lei (o efeito do tema sobrevive ao fator estrutural?)
    alt = [b for b in bills if b["alteracoes"] > 0]
    pen = "Direito Penal e Processual Penal"
    a_ = sum(pen in b["temas"] and b["achados"] > 0 for b in alt)
    b_ = sum(pen in b["temas"] and b["achados"] == 0 for b in alt)
    c_ = sum(pen not in b["temas"] and b["achados"] > 0 for b in alt)
    d_ = sum(pen not in b["temas"] and b["achados"] == 0 for b in alt)
    p, orr = fisher(a_, b_, c_, d_)
    registrar("Q1", f"tema «{pen}» × resto, só projetos que alteram norma (Fisher)", len(alt), f"OR={orr:.2f}", p)
    q1_penal_alt = ((a_, b_, c_, d_), orr, p)
    # Altera outra lei
    l, t = grupo("estrutura", "altera alguma norma (≥1 dispositivo com texto novo)", lambda b: b["alteracoes"] > 0)
    p, orr = fisher(*t)
    registrar("Q1", "altera norma × não altera (Fisher)", len(bills), f"OR={orr:.2f}", p)
    linhas.append(l + ["Fisher", orr, p])
    q1_altera = (t, orr, p)
    # Tamanho
    for nome, lim in (("1–3 artigos", (1, 3)), ("4–6 artigos", (4, 6)), ("7+ artigos", (7, 10 ** 6)), ("0 artigos reconhecidos", (0, 0))):
        l, _ = grupo("tamanho", nome, lambda b, lim=lim: lim[0] <= b["artigos"] <= lim[1])
        linhas.append(l + ["", "", ""])
    # Andamento
    l, t = grupo("andamento", "teve votação registrada", lambda b: bool(b["votacoes"]))
    p, orr = fisher(*t)
    registrar("Q1/Q3", "teve votação × não teve (Fisher)", len(bills), f"OR={orr:.2f}", p)
    linhas.append(l + ["Fisher", orr, p])
    l, t = grupo("andamento", "aprovado em alguma votação (projeto, substitutivo, parecer ou redação final)", lambda b: b["aprovado"])
    p, orr = fisher(*t)
    registrar("Q1/Q3", "aprovado em votação × não (Fisher)", len(bills), f"OR={orr:.2f}", p)
    linhas.append(l + ["Fisher", orr, p])
    q1_aprov = (t, orr, p)
    l, t = grupo("andamento", "apresentado antes de 2026", lambda b: b["ano"] < 2026)
    p, orr = fisher(*t)
    registrar("Q1", "apresentado antes de 2026 × em 2026 (Fisher)", len(bills), f"OR={orr:.2f}", p)
    linhas.append(l + ["Fisher", orr, p])

    gravar("projetos_por_grupo.tsv",
           ["dimensao", "grupo", "projetos", "com_achado", "fracao_com_achado", "ic95_inf", "ic95_sup", "achados_por_projeto",
            "boot95_inf", "boot95_sup", "projetos_resto", "fracao_resto", "teste", "odds_ratio", "p"], linhas)

    # Correlações com o tamanho
    sp = {}
    for nome, chave in (("artigos", "artigos"), ("dispositivos alterados", "alteracoes"), ("remissões", "remissoes")):
        rho, ic, p = spearman([b[chave] for b in bills], [b["achados"] for b in bills], permutar=5000)
        registrar("Q1", f"Spearman achados × {nome} (permutação)", len(bills), f"rho={rho:.3f}", p)
        sp[nome] = (rho, ic, p)
    gravar("projetos_spearman.tsv", ["variavel", "n", "rho", "ic95_inf", "ic95_sup", "p_permutacao"],
           [[k, len(bills), r, ic[0], ic[1], p] for k, (r, ic, p) in sp.items()])
    gravar("projetos.tsv", ["projeto", "id", "autor", "partido_1o_autor", "ano", "artigos", "dispositivos_alterados", "remissoes",
                            "achados", "tipos", "votacoes", "aprovado"],
           [[b["rotulo"], b["id"], b["autor"], b["partido"] or "", b["ano"], b["artigos"], b["alteracoes"], b["remissoes"],
             b["achados"], ",".join(f"{k}:{v}" for k, v in sorted(b["tipos"].items())), len(b["votacoes"]), int(b["aprovado"])] for b in bills])
    return {"linhas": linhas, "partido": q1_partido, "altera": q1_altera, "aprov": q1_aprov, "sp": sp, "penal_alt": q1_penal_alt}


# =================================================================================
# Questão 2 — projetos que mexem em lei já quebrada ou anulada
# =================================================================================

def q2(bills, cache_norma):
    stf = defaultdict(list)
    for l in (LEAN / "dados" / "stf" / "decisoes.tsv").read_text(encoding="utf-8").splitlines():
        c = l.split("\t")
        stf[c[4]].append({"processo": c[1], "data": c[2], "efeito": c[3], "end": c[5], "anotado": c[6], "trecho": c[7]})
    falhas = defaultdict(list)
    for arq in ("todas.tsv", "corpus.tsv"):
        for f in tsv(RES / arq):
            if f["tipo"] in REMISSAO:
                falhas[f["norma"]].append(f)
    anulados_norma = defaultdict(list)  # norma.tsv: o que o STF anulou e o texto ainda mostra
    for f in tsv(RES / "norma.tsv"):
        anulados_norma[f["norma"]].append(f)

    def situacao(norma, end):
        info = cache_norma(norma)
        if not info:
            return None, None
        n, disp, _ = info
        return (n[0] if n else "V"), disp.get(end, (None, ""))[0]

    out = []
    vistos = set()

    def add(b, acao, norma, end, problema, detalhe):
        k = (b["rotulo"], acao, norma, end, problema, detalhe)
        if k not in vistos:
            vistos.add(k)
            out.append([b["rotulo"], b["id"], acao, norma, end, problema, detalhe])

    for b in bills:
        toques = []
        for f in b["fatos"]:
            if f[0] == "M" and f[4] == "1":
                toques.append(("altera" if f[5] == "0" else "acrescenta", f[1], f[2]))
            elif f[0] == "X":
                toques.append(("revoga", f[1], f[2]))
            elif f[0] == "R" and f[3]:
                toques.append(("cita", f[2], f[3]))
            elif f[0] == "R":
                toques.append(("cita a lei", f[2], ""))
        rem_proj = {(f[1], f[2], f[3]) for f in b["fatos"] if f[0] == "R"}
        for acao, norma, end in toques:
            sit_lei, sit = situacao(norma, end)
            if sit_lei == "R":
                add(b, acao, norma, end, "lei revogada por inteiro", "o Senado dá a norma inteira como revogada")
            if end and sit in ("R", "X", "I") and acao != "acrescenta":
                add(b, acao, norma, end, {"R": "dispositivo revogado", "X": "dispositivo vetado", "I": "dispositivo declarado inconstitucional no texto"}[sit],
                    "situação no texto compilado do Senado")
            for d in stf.get(norma, []):
                if not end:
                    continue
                if d["efeito"] not in ANULA and d["efeito"] != "conforme":
                    continue
                if ancestral(d["end"], end):
                    # A decisão ficou no artigo porque o extrator não localizou a parte; se o trecho nomeia
                    # incisos ou parágrafos, não dá para dizer que alcança este dispositivo.
                    if d["end"] != end and re.search(r"inciso|§|par[áa]grafo|al[íi]nea", d["trecho"], re.I):
                        continue
                    rel = "o próprio dispositivo" if d["end"] == end else f"dentro de {d['end']}"
                elif ancestral(end, d["end"]) and acao in ("altera", "revoga"):
                    rel = f"contém {d['end']}"
                else:
                    continue
                add(b, acao, norma, end, f"STF: {d['efeito']}", f"{d['processo']} ({d['data']}), {rel}; texto anota: {d['anotado']}. {d['trecho'][:160]}")
            if acao in ("altera", "revoga") and end:
                for f in falhas.get(norma, []):
                    if ancestral(end, f["dispositivo"]):
                        alvo = f["detalhe"].split("«")[0].split()
                        repete = any(o == f"{norma}:{f['dispositivo']}" and nn == alvo[0] and a == (alvo[1] if len(alvo) > 1 else "")
                                     for o, nn, a in rem_proj)
                        add(b, acao, norma, end, f"já tem remissão quebrada ({f['tipo']})",
                            f"{f['dispositivo']} cita {f['detalhe']}" + ("; o texto novo do projeto repete a remissão" if repete
                                                                          else ("; o projeto revoga o dispositivo" if acao == "revoga" else "; o projeto reescreve o dispositivo")))
                for f in anulados_norma.get(norma, []):
                    if f["tipo"].startswith("remissao-a-anulado") and ancestral(end, f["dispositivo"]):
                        add(b, acao, norma, end, "já cita dispositivo anulado pelo STF", f"{f['dispositivo']}: {f['detalhe'][:160]}")
    # O próprio lint já aponta remissões do projeto a dispositivo revogado ou inexistente (na lei como o projeto a deixaria).
    por_rot = {b["rotulo"]: b for b in bills}
    for f in tsv(RES / "projetos.tsv"):
        if f["tipo"] in ("remissao-revogado", "remissao-inexistente", "revoga-inexistente"):
            alvo = f["detalhe"].split("«")[0].split() if f["tipo"] != "revoga-inexistente" else f["onde"].split()
            add(por_rot[f["projeto"]], "cita" if f["tipo"] != "revoga-inexistente" else "revoga", alvo[0], alvo[1] if len(alvo) > 1 else "",
                f"lint do projeto: {f['tipo']}", f"em {f['onde']}: {f['detalhe']}")
    out.sort(key=lambda l: (l[0], l[3], l[4]))
    gravar("projetos_lei_quebrada.tsv", ["projeto", "id", "acao", "norma", "dispositivo", "problema", "detalhe"], out)
    return out


# =================================================================================
# Questão 3 — votos nas votações de projetos com achados
# =================================================================================

def q3(bills, votacoes):
    linhas = []
    resumo = []
    for b in bills:
        for vid in b["votacoes"]:
            v = votacoes[vid]
            if not v["ballots"]:
                continue
            por = defaultdict(Counter)
            for x in v["ballots"]:
                por[x["party"]][x["vote"]] += 1
            tot = Counter(x["vote"] for x in v["ballots"])
            resumo.append([b["rotulo"], b["achados"], vid, v["date"], v["organ"], v["approval"], v["description"][:110],
                           tot["Sim"], tot["Não"], tot["Abstenção"] + tot["Obstrução"]])
            for partido, c in sorted(por.items(), key=lambda kv: -sum(kv[1].values())):
                n = c["Sim"] + c["Não"] + c["Abstenção"] + c["Obstrução"]
                lo, hi = wilson(c["Sim"], n)
                linhas.append([b["rotulo"], b["achados"], vid, v["description"][:80], partido, n, c["Sim"], c["Não"],
                               c["Abstenção"] + c["Obstrução"], c["Sim"] / n if n else float("nan"), lo, hi])
    gravar("votacoes_projetos_com_achado.tsv", ["projeto", "achados", "votacao", "data", "orgao", "aprovada", "descricao", "sim", "nao", "abst_obstr"], resumo)
    gravar("votos_partido.tsv", ["projeto", "achados", "votacao", "descricao", "partido", "votos_validos", "sim", "nao", "abst_obstr",
                                 "fracao_sim", "ic95_inf", "ic95_sup"], linhas)
    return resumo, linhas


# =================================================================================
# Questão 4 e 5 — todas as leis federais
# =================================================================================

def leis(datas, ementas):
    arquivos = sorted((LEAN / "dados" / "todas").glob("*.tsv"))
    ids = {a.stem for a in arquivos} | NUCLEO
    falhas = defaultdict(Counter)
    for f in tsv(RES / "todas.tsv"):
        falhas[f["norma"]][f["tipo"]] += 1
    reg = []
    citadas = Counter()  # remissões de normas vigentes a cada norma
    citantes = defaultdict(set)
    revogada = {}
    lidas = {}
    for a in arquivos:
        lidas[a.stem] = ler_norma(a)
        revogada[a.stem] = lidas[a.stem][0][0] == "R"
    # Mesma regra de Todas.lean: a remissão é verificada se a norma citada está no conjunto e foi revogada por inteiro,
    # ou se a remissão é à lei inteira, ou se a norma citada tem compilação com dispositivos.
    verificavel_disp = {i: (n[1] == "C" and bool(d)) for i, (n, d, _) in lidas.items()} | {i: True for i in NUCLEO}
    for a in arquivos:
        n, disp, rem = lidas[a.stem]
        if n[0] != "V":
            continue
        verif = [r for r in rem if r[1] in ids and (revogada.get(r[1]) or not r[2] or verificavel_disp[r[1]])]
        for r in (r for r in rem if r[1] in ids):
            citadas[r[1]] += 1
            citantes[r[1]].add(a.stem)
        d = data_norma(a.stem, datas)
        reg.append({
            "id": a.stem, "sigla": a.stem.split("-")[0], "data": d, "texto": n[1], "disp": len(disp),
            "vigentes": sum(s == "V" for s, _ in disp.values()),
            "emendas": len({o for _, o in disp.values() if o}), "remissoes": len(verif),
            "f_rem": sum(falhas[a.stem][t] for t in REMISSAO), "f_num": sum(falhas[a.stem][t] for t in NUMERACAO),
            "f_tipos": falhas[a.stem],
        })
    return reg, citadas, citantes, revogada


def q4(reg):
    linhas = []
    com_rem = [r for r in reg if r["remissoes"] > 0]
    comp = [r for r in reg if r["texto"] == "C"]

    def bloco(dim, chave, ordem=None):
        grupos = defaultdict(list)
        for r in reg:
            grupos[chave(r)].append(r)
        ks = ordem or sorted(grupos)
        for k in ks:
            g = grupos.get(k, [])
            if not g:
                continue
            gr = [r for r in g if r["remissoes"]]
            taxa, se = razao([r["f_rem"] for r in gr], [r["remissoes"] for r in gr]) if gr else (float("nan"),) * 2
            gc = [r for r in g if r["texto"] == "C" and r["disp"]]
            tn, sen = razao([r["f_num"] for r in gc], [r["disp"] for r in gc]) if len(gc) > 1 else (float("nan"),) * 2
            kf = sum(r["f_rem"] > 0 for r in gr)
            linhas.append([dim, k, len(g), sum(r["disp"] for r in g), sum(r["remissoes"] for r in g), sum(r["f_rem"] for r in g),
                           100 * taxa, 100 * (taxa - 1.96 * se), 100 * (taxa + 1.96 * se), len(gr), kf, kf / len(gr) if gr else float("nan"),
                           len(gc), sum(r["f_num"] for r in gc), 100 * tn, 100 * (tn - 1.96 * sen), 100 * (tn + 1.96 * sen)])
        return grupos

    gdec = bloco("década", lambda r: f"{r['data'].year // 10 * 10}s")
    ggov = bloco("governo", lambda r: governo(r["data"]), [g for _, g in GOVERNOS])
    bloco("espécie", lambda r: r["sigla"])
    bloco("texto", lambda r: "compilado (C)" if r["texto"] == "C" else "só original (O)")
    faixa_em = lambda e: "0" if e == 0 else "1–2" if e <= 2 else "3–9" if e <= 9 else "10–29" if e <= 29 else "30+"
    bloco("emendas (normas distintas que deram redação; só compiladas)", lambda r: faixa_em(r["emendas"]) if r["texto"] == "C" else "sem compilação",
          ["0", "1–2", "3–9", "10–29", "30+", "sem compilação"])
    faixa_t = lambda d: "1–9" if d < 10 else "10–49" if d < 50 else "50–199" if d < 200 else "200+"
    bloco("tamanho (dispositivos)", lambda r: faixa_t(r["disp"]), ["1–9", "10–49", "50–199", "200+"])
    gravar("leis_por_grupo.tsv",
           ["dimensao", "grupo", "normas_vigentes", "dispositivos", "remissoes_verificaveis", "falhas_remissao", "falhas_por_100_remissoes",
            "ic95_inf", "ic95_sup", "normas_com_remissao", "normas_com_falha", "fracao_normas_com_falha", "normas_compiladas",
            "falhas_numeracao", "falhas_numeracao_por_100_disp", "ic95_inf_num", "ic95_sup_num"], linhas)

    # Testes: qui² normas com falha (entre as que têm remissão) por década e por governo
    res = {}
    for nome, grupos in (("década", gdec), ("governo", ggov)):
        tab = [[sum(r["f_rem"] > 0 for r in g if r["remissoes"]), sum(r["f_rem"] == 0 for r in g if r["remissoes"])] for g in grupos.values()]
        tab = [t for t in tab if sum(t) >= 5]
        x2, gl, p = qui2(tab)
        registrar("Q4", f"norma com falha de remissão × {nome} (qui², normas com ≥1 remissão)", sum(map(sum, tab)), f"X²={x2:.1f}, gl={gl}", p)
        res[nome] = (x2, gl, p)
    # Razões de taxa por espécie e por texto
    def rr(a, b, descr):
        ta, sa = razao([r["f_rem"] for r in a], [r["remissoes"] for r in a])
        tb, sb = razao([r["f_rem"] for r in b], [r["remissoes"] for r in b])
        lr = math.log(ta / tb)
        se = math.sqrt((sa / ta) ** 2 + (sb / tb) ** 2)
        p = math.erfc(abs(lr / se) / math.sqrt(2))
        registrar("Q4", descr, len(a) + len(b), f"RR={math.exp(lr):.2f}", p)
        return math.exp(lr), math.exp(lr - 1.96 * se), math.exp(lr + 1.96 * se), p, ta, tb
    res["DEL/LEI"] = rr([r for r in com_rem if r["sigla"] == "DEL"], [r for r in com_rem if r["sigla"] == "LEI"], "taxa de falhas por remissão DEL ÷ LEI")
    res["LCP/LEI"] = rr([r for r in com_rem if r["sigla"] == "LCP"], [r for r in com_rem if r["sigla"] == "LEI"], "taxa de falhas por remissão LCP ÷ LEI")
    res["C/O"] = rr([r for r in com_rem if r["texto"] == "C"], [r for r in com_rem if r["texto"] == "O"], "taxa de falhas por remissão compiladas ÷ só original")
    # Spearman
    sp = []
    for descr, pop, x, y in (
        ("ano × falhas/100 remissões (normas com ≥1 remissão)", com_rem, lambda r: r["data"].toordinal(), lambda r: r["f_rem"] / r["remissoes"]),
        ("dispositivos × falhas/100 remissões (normas com ≥1 remissão)", com_rem, lambda r: r["disp"], lambda r: r["f_rem"] / r["remissoes"]),
        ("remissões × falhas de remissão (contagem; normas com ≥1 remissão)", com_rem, lambda r: r["remissoes"], lambda r: r["f_rem"]),
        ("emendas × falhas/100 remissões (compiladas com ≥1 remissão)", [r for r in com_rem if r["texto"] == "C"], lambda r: r["emendas"], lambda r: r["f_rem"] / r["remissoes"]),
        ("emendas × falhas de numeração/100 dispositivos (compiladas)", [r for r in comp if r["disp"]], lambda r: r["emendas"], lambda r: r["f_num"] / r["disp"]),
        ("dispositivos × falhas de numeração/100 dispositivos (compiladas)", [r for r in comp if r["disp"]], lambda r: r["disp"], lambda r: r["f_num"] / r["disp"]),
        ("ano × falhas de numeração/100 dispositivos (compiladas)", [r for r in comp if r["disp"]], lambda r: r["data"].toordinal(), lambda r: r["f_num"] / r["disp"]),
    ):
        rho, ic, p = spearman([x(r) for r in pop], [y(r) for r in pop])
        registrar("Q4", "Spearman " + descr, len(pop), f"rho={rho:.3f}", p)
        sp.append([descr, len(pop), rho, ic[0], ic[1], p])
    gravar("leis_spearman.tsv", ["correlacao", "n", "rho", "ic95_inf", "ic95_sup", "p_normal"], sp)
    res["sp"] = sp
    res["linhas"] = linhas
    return res


def q4_stf(reg, datas, cache_norma):
    decis = [l.split("\t") for l in (LEAN / "dados" / "stf" / "decisoes.tsv").read_text(encoding="utf-8").splitlines() if l]
    origem_ano = {}
    linhas = []
    por_dec = defaultdict(set)
    for c in decis:
        _, proc, dia, efeito, norma, end, anot, trecho = c[:8]
        if norma == "CESP":
            continue
        dn = data_norma(norma, datas)
        dd = date.fromisoformat(dia)
        info = cache_norma(norma)
        orig = info[1].get(end, ("", ""))[1] if info else ""
        m = re.search(r"/(\d{4})$", orig)
        anos_texto = None
        if m and int(m[1]) <= dd.year:
            anos_texto = dd.year + (dd.timetuple().tm_yday / 365) - (int(m[1]) + 0.5)
        anos = (dd - dn).days / 365.25 if dn else None
        linhas.append([proc, dia, efeito, norma, end, anot, dn.isoformat() if dn else "", f"{dn.year // 10 * 10}s" if dn else "",
                       governo(dn) if dn else "", anos, orig, anos_texto if anos_texto is not None else float("nan")])
        if efeito in ANULA and dn:
            por_dec[f"{dn.year // 10 * 10}s"].add((norma, end))
    gravar("stf_decisoes_federais.tsv", ["processo", "data", "efeito", "norma", "dispositivo", "anotado", "data_norma", "decada_norma",
                                         "governo_norma", "anos_ate_decisao", "redacao_dada_por", "anos_desde_redacao"], linhas)
    # Densidade por década: dispositivos atingidos ÷ dispositivos das normas vigentes daquela década (todas + núcleo)
    disp_dec = Counter()
    for r in reg:
        disp_dec[f"{r['data'].year // 10 * 10}s"] += r["disp"]
    for ident, d in DATA_NUCLEO.items():
        info = cache_norma(ident)
        if info:
            disp_dec[f"{d.year // 10 * 10}s"] += len(info[1])
    tab = []
    for dec in sorted(disp_dec):
        k = len(por_dec.get(dec, ()))
        lo, hi = wilson(k, disp_dec[dec])
        tab.append([dec, disp_dec[dec], k, 1e4 * k / disp_dec[dec], 1e4 * lo, 1e4 * hi])
    gravar("stf_por_decada.tsv", ["decada_norma", "dispositivos_normas_vigentes", "dispositivos_atingidos_stf", "por_10mil", "ic95_inf", "ic95_sup"], tab)
    antes = sum(t[2] for t in tab if int(t[0][:4]) < 1980) + sum(1 for n, e in por_dec.get("1980s", ()) if (data_norma(n, datas) or date(1, 1, 1)) < date(1988, 10, 5))
    n_antes = sum(r["disp"] for r in reg if r["data"] < date(1988, 10, 5)) + sum(len(cache_norma(i)[1]) for i, d in DATA_NUCLEO.items() if d < date(1988, 10, 5) and cache_norma(i))
    todos = sum(t[2] for t in tab)
    n_todos = sum(t[1] for t in tab)
    depois, n_depois = todos - antes, n_todos - n_antes
    p, orr = fisher(antes, n_antes - antes, depois, n_depois - depois)
    registrar("Q4", "dispositivo atingido pelo STF: norma anterior × posterior a 5/10/1988 (Fisher)", n_todos, f"OR={orr:.2f}", p)
    anos = [l[9] for l in linhas if l[2] in ANULA and l[9] is not None]
    anos_t = [l[11] for l in linhas if l[2] in ANULA and not math.isnan(l[11])]
    return {"linhas": linhas, "tab": tab, "antes": (antes, n_antes), "depois": (depois, n_depois), "fisher": (p, orr),
            "anos": anos, "anos_t": anos_t}


def q5(reg, citadas, citantes, revogada, ementas, datas):
    falhas = tsv(RES / "todas.tsv")
    # Normas revogadas mais citadas por normas vigentes
    rev = sorted(((citadas[i], len(citantes[i]), i) for i in citadas if revogada.get(i)), reverse=True)[:40]
    gravar("leis_revogadas_mais_citadas.tsv", ["norma", "remissoes_de_normas_vigentes", "normas_vigentes_que_citam", "ementa"],
           [[i, c, n, ementas.get(i, "")[:150]] for c, n, i in rev])
    # Normas que, ao revogar ou mudar, deixaram mais remissões quebradas (coluna causa)
    causa = defaultdict(lambda: [0, set(), Counter()])
    for f in falhas:
        if f["causa"]:
            causa[f["causa"]][0] += 1
            causa[f["causa"]][1].add(f["norma"])
            causa[f["causa"]][2][f["tipo"]] += 1
    top = sorted(causa.items(), key=lambda kv: -kv[1][0])[:40]
    gravar("causas_mais_quebras.tsv", ["norma_que_mudou_o_alvo", "remissoes_quebradas", "normas_afetadas", "tipos"],
           [[k, v[0], len(v[1]), ",".join(f"{t}:{c}" for t, c in v[2].most_common())] for k, v in top])
    sem_causa = sum(1 for f in falhas if f["tipo"] in ("revogado", "inexistente", "vetado") and not f["causa"])
    # Normas vigentes com mais falhas
    pior = sorted(reg, key=lambda r: -(r["f_rem"] + r["f_num"]))[:30]
    gravar("leis_mais_falhas.tsv", ["norma", "data", "dispositivos", "remissoes", "falhas_remissao", "falhas_numeracao", "emendas", "ementa"],
           [[r["id"], r["data"].isoformat(), r["disp"], r["remissoes"], r["f_rem"], r["f_num"], r["emendas"], ementas.get(r["id"], "")[:120]] for r in pior])
    # Cadeia: falhas lei-revogada cujo alvo revogado era, ele próprio, citado como alvo de outras falhas
    alvos_rev = Counter(f["detalhe"].split()[0] for f in falhas if f["tipo"] == "lei-revogada")
    return {"rev": rev, "causa": top, "sem_causa": sem_causa, "pior": pior, "alvos_rev": alvos_rev}


# =================================================================================

def main():
    random.seed(0)
    datas, ementas = carregar_inventario()
    cache = {}

    def cache_norma(ident):
        if ident not in cache:
            for c in (LEAN / "dados" / f"{ident}.tsv", LEAN / "alvos" / f"{ident}.tsv", LEAN / "dados" / "todas" / f"{ident}.tsv"):
                if c.exists():
                    cache[ident] = ler_norma(c)
                    break
            else:
                cache[ident] = None
        return cache[ident]

    bills, votacoes = projetos()
    r1 = q1(bills)
    r2 = q2(bills, cache_norma)
    r3v, r3p = q3(bills, votacoes)
    reg, citadas, citantes, revogada = leis(datas, ementas)
    r4 = q4(reg)
    r4s = q4_stf(reg, datas, cache_norma)
    r5 = q5(reg, citadas, citantes, revogada, ementas, datas)

    ps = [t[4] for t in TESTES]
    hol, fdr = holm(ps), bh(ps)
    gravar("testes.tsv", ["questao", "teste", "n", "estatistica", "p", "p_holm", "q_bh"],
           [t + [h, q] for t, h, q in zip(TESTES, hol, fdr)])
    resumo(bills, r1, r2, r3v, r3p, reg, r4, r4s, r5, hol, fdr)
    print(f"{len(bills)} projetos, {len(reg)} normas vigentes, {len(TESTES)} testes; saída em {SAIDA}")


def resumo(bills, r1, r2, r3v, r3p, reg, r4, r4s, r5, hol, fdr):
    T = {t[1]: (t, h, q) for t, h, q in zip(TESTES, hol, fdr)}

    def teste(descr):
        t, h, q = T[descr]
        return f"{t[3]}, p = {pfmt(t[4])}, p corrigido (Holm, {len(TESTES)} testes) = {pfmt(h)}"

    nb = len(bills)
    kb = sum(b["achados"] > 0 for b in bills)
    tot = sum(b["achados"] for b in bills)
    lo, hi = wilson(kb, nb)
    L = []
    w = L.append
    w("# Correlações: projetos, votações e leis federais\n")
    w("Gerado por `direito/scripts/correlacoes.py` a partir dos dados do site e dos resultados do `direito/`. "
      "Números exatos e intervalos em cada TSV desta pasta. Intervalos são de 95%. "
      f"Ao todo foram feitos **{len(TESTES)} testes de hipótese** (lista em `testes.tsv`, com p corrigido por Holm e por Benjamini-Hochberg). "
      "Nada aqui é causal: são associações em dados observacionais, e os achados dos projetos vêm de extração automática de PDFs (o README avisa que é menos confiável).\n")

    w("## 1. Qualidade de redação dos projetos\n")
    w(f"**1.1** {kb} de {nb} projetos analisados ({pct(kb/nb)}, IC {pct(lo)}–{pct(hi)}) têm ao menos um achado; são {tot} achados, "
      f"{br(tot/nb,2)} por projeto. Os achados se concentram em poucos projetos (o PL 504/2021 sozinho tem 7).\n")
    (a, b_, c, d), orr, p = r1["altera"]
    w(f"**1.2 O fator mais forte é estrutural: alterar outra lei.** Dos projetos que reescrevem ou acrescentam dispositivos em outra norma, "
      f"{a} de {a+b_} ({pct(a/(a+b_))}) têm achado; dos que não alteram nenhuma, {c} de {c+d} ({pct(c/(c+d)) if c+d else '-'}). "
      f"Fisher: {teste('altera norma × não altera (Fisher)')}. Isso é em boa parte mecânico: a maioria das regras (sem \"(NR)\", "
      "acréscimo que já existe, lacuna na numeração da lei alterada) só pode disparar quando o projeto altera outra lei. "
      "Qualquer comparação entre grupos de autores precisa ser lida com isso em mente.\n")
    sp = r1["sp"]
    w(f"**1.3 Tamanho.** Spearman entre número de achados e: dispositivos alterados rho = {br(sp['dispositivos alterados'][0],2)} "
      f"(IC {br(sp['dispositivos alterados'][1][0],2)} a {br(sp['dispositivos alterados'][1][1],2)}; {teste('Spearman achados × dispositivos alterados (permutação)')}); "
      f"artigos rho = {br(sp['artigos'][0],2)} ({teste('Spearman achados × artigos (permutação)')}); "
      f"remissões rho = {br(sp['remissões'][0],2)} ({teste('Spearman achados × remissões (permutação)')}). "
      "Projetos maiores têm mais oportunidades de errar; isso não diz que são \"piores\" por dispositivo.\n")
    x2, p, nd, ng = r1["partido"]
    w(f"**1.4 Partido do primeiro autor: sem diferença detectável.** Entre {nd} projetos de deputados, agrupando partidos com menos de 5 projetos, "
      f"{ng} grupos: qui² por permutação {teste('partido do 1º autor × ter achado (qui² por permutação, partidos ≥5 projetos + outros)')}. "
      "A tabela `projetos_por_grupo.tsv` dá, por partido, a fração com achado e os achados por projeto com IC por bootstrap; os intervalos são largos "
      "(5 a 20 projetos por partido) e se sobrepõem. Não dá para dizer que um partido redige pior.\n")
    w("| Partido (1º autor) | Projetos | Com achado | Fração (IC 95%) | Achados/projeto (IC bootstrap) |\n|---|---:|---:|---|---|")
    for l in r1["linhas"]:
        if l[0] == "partido do 1º autor":
            w(f"| {l[1]} | {l[2]} | {l[3]} | {pct(l[4])} ({pct(l[5])}–{pct(l[6])}) | {br(l[7],2)} ({br(l[8],2)}–{br(l[9],2)}) |")
    w("")
    w("| Tipo de autor | Projetos | Com achado | Fração (IC 95%) |\n|---|---:|---:|---|")
    for l in r1["linhas"]:
        if l[0] == "tipo de autor":
            w(f"| {l[1]} | {l[2]} | {l[3]} | {pct(l[4])} ({pct(l[5])}–{pct(l[6])}) |")
    w(f"\n**1.5 Tipo de autor, tema, tipo de proposição, idade.** Deputado × demais: {teste('autor deputado × demais (Fisher)')}. "
      f"Antes de 2026 × 2026: {teste('apresentado antes de 2026 × em 2026 (Fisher)')}. "
      "Temas com ao menos 8 projetos, cada um contra o resto (Fisher):")
    for l in r1["linhas"]:
        if l[0] == "tema (Câmara)":
            w(f"- {l[1]}: {l[3]}/{l[2]} com achado ({pct(l[4])}) contra {pct(l[11])} no resto; {teste(f'tema «{l[1]}» × resto (Fisher)')}.")
    (a, b_, c, d), orr, p = r1["penal_alt"]
    w(f"\nO tema penal é o único que passa na correção, mas boa parte é o fator estrutural: projetos penais quase sempre alteram o CP, o CPP ou a LEP. "
      f"Só entre os projetos que alteram outra norma: penal {a} de {a+b_} ({pct(a/(a+b_))}) contra {c} de {c+d} ({pct(c/(c+d))}); "
      f"{teste(f'tema «Direito Penal e Processual Penal» × resto, só projetos que alteram norma (Fisher)')}.")
    w("Só há 1 PLP, 3 MPVs e nenhuma PEC entre os projetos analisados: o tipo de proposição não pode ser testado. "
      "Executivo (5), Senado (8), comissões (2) e Judiciário (2) também são poucos demais para comparar entre si.\n")
    (a, b_, c, d), orr, p = r1["aprov"]
    w(f"**1.6 Andamento.** Projetos aprovados em alguma votação (projeto, substitutivo, parecer ou redação final): {a} de {a+b_} com achado "
      f"({pct(a/(a+b_))}), contra {c} de {c+d} ({pct(c/(c+d))}) dos demais; {teste('aprovado em votação × não (Fisher)')}. "
      "Cuidado: o lint lê o texto original do PDF; o que é votado costuma ser um substitutivo, que pode ter corrigido o erro.\n")

    w("## 2. Projetos que mexem em lei já quebrada ou anulada\n")
    w(f"**2.1** {len({l[0] for l in r2})} projetos, {len(r2)} casos (lista completa em `projetos_lei_quebrada.tsv`). Para cada dispositivo "
      "que o projeto altera, revoga ou cita, o script procura: decisão do STF sobre ele (ou sobre o artigo que o contém), situação revogada/vetada no texto "
      "do Senado, lei revogada por inteiro, e falha de remissão já existente (`todas.tsv`, `corpus.tsv`, `norma.tsv`). "
      "\"Acrescenta\" (dispositivo novo) não é comparado com a situação do endereço. Cada caso abaixo é ponto de partida para leitura, não conclusão.\n")
    w("| Projeto | Ação | Norma | Dispositivo | Problema | Detalhe |\n|---|---|---|---|---|---|")
    for l in r2:
        w(f"| {l[0]} | {l[2]} | {l[3]} | {l[4]} | {l[5]} | {l[6][:200].replace('|', '/')} |")
    w("")

    w("## 3. Votações\n")
    proj_v = sorted({(l[0], l[1]) for l in r3v})
    w(f"**3.1** Só há votos individuais (nominais) em {len(r3v)} votações de {len(proj_v)} projetos analisados: "
      + ", ".join(f"{p} ({a} achado{'s' if a != 1 else ''})" for p, a in proj_v) + ". "
      "Todos os projetos analisados com voto nominal têm achado, então não há grupo de comparação: não dá para dizer se um partido ou deputado "
      "vota \"mais\" em projetos com erro de redação. Além disso, os erros apontados são formais (ordinal, \"(NR)\", revogar dispositivo inexistente) e "
      "o texto votado é em geral um substitutivo. Abaixo, só a descrição.\n")
    w("| Projeto | Votação | Data | Órgão | Resultado | Sim | Não | Abst./Obstr. |\n|---|---|---|---|---|---:|---:|---:|")
    for l in r3v:
        w(f"| {l[0]} | {l[2]} — {l[6][:70]} | {l[3]} | {l[4]} | {({1: 'aprovada', 0: 'rejeitada'}).get(l[5], 'outro')} | {l[7]} | {l[8]} | {l[9]} |")
    princ = {}
    for l in r3p:
        if re.match(r"^Aprovad[ao] (o Substitutivo|o Projeto de Lei Complementar|o Parecer)", l[3]):
            princ.setdefault((l[0], l[2]), []).append(l)
    for (proj, vid), ls in princ.items():
        w(f"\nVotação principal {vid} ({proj}), fração de Sim por partido (só partidos com ≥10 votos):")
        w(", ".join(f"{l[4]} {pct(l[9])} (n={l[5]})" for l in ls if l[5] >= 10) + ".")
    w(f"\n**3.2** Aprovação: ver 1.6. O teste \"teve votação × não teve\" dá {teste('teve votação × não teve (Fisher)')}.\n")

    w("## 4. Leis federais: onde a lei se quebra\n")
    w(f"Base: {len(reg)} normas federais vigentes (LEI, LCP, DEL; o núcleo — CF, códigos — fica fora destas contas), "
      f"{sum(r['disp'] for r in reg)} dispositivos, {sum(r['remissoes'] for r in reg)} remissões a normas do conjunto, "
      f"{sum(r['f_rem'] for r in reg)} falhas de remissão e {sum(r['f_num'] for r in reg)} de numeração. "
      "Taxa = falhas ÷ remissões verificáveis × 100, somadas no grupo; o IC trata cada norma como um conglomerado (estimador de razão). "
      "Numeração só é verificada nas normas com texto compilado.\n")
    w("**Aviso geral:** a falha mais comum (`lei-revogada`, citar lei revogada depois) depende do tempo de exposição: uma lei de 1950 teve 75 anos para "
      "que as leis que cita fossem revogadas. E só se detecta dispositivo revogado quando a norma citada tem texto compilado no Senado. "
      "As diferenças por época medem sobretudo isso, não a qualidade de quem redigiu.\n")
    w("| Década | Normas | Remissões | Falhas | Falhas/100 remissões (IC) | Normas com falha / com remissão |\n|---|---:|---:|---:|---|---|")
    for l in r4["linhas"]:
        if l[0] == "década" and l[4]:
            w(f"| {l[1]} | {l[2]} | {l[4]} | {l[5]} | {br(l[6])} ({br(l[7])}–{br(l[8])}) | {l[10]}/{l[9]} |")
    x2, gl, p = r4["década"]
    w(f"\n**4.1** Década × norma ter falha (qui²): {teste('norma com falha de remissão × década (qui², normas com ≥1 remissão)')}.")
    w("\n| Governo (data da norma) | Normas | Remissões | Falhas | Falhas/100 remissões (IC) |\n|---|---:|---:|---:|---|")
    for l in r4["linhas"]:
        if l[0] == "governo" and l[4]:
            w(f"| {l[1]} | {l[2]} | {l[4]} | {l[5]} | {br(l[6])} ({br(l[7])}–{br(l[8])}) |")
    w(f"\n**4.2** Governo × norma ter falha (qui²): {teste('norma com falha de remissão × governo (qui², normas com ≥1 remissão)')}. "
      "Os governos se confundem com a espécie (decretos-leis no Estado Novo e na ditadura) e com o tempo de exposição; não é um ranking de governos.\n")
    for k, descr in (("DEL/LEI", "taxa de falhas por remissão DEL ÷ LEI"), ("LCP/LEI", "taxa de falhas por remissão LCP ÷ LEI"),
                     ("C/O", "taxa de falhas por remissão compiladas ÷ só original")):
        rr, lo_, hi_, p, ta, tb = r4[k]
        w(f"**4.3 {k}:** {br(100*ta)} contra {br(100*tb)} falhas por 100 remissões, razão {br(rr,2)} (IC {br(lo_,2)}–{br(hi_,2)}); {teste(descr)}.")
    w("\n**4.4 Correlações de Spearman (por norma):**")
    for l in r4["sp"]:
        w(f"- {l[0]}: rho = {br(l[2],3)} (IC {br(l[3],3)} a {br(l[4],3)}, n = {l[1]}); {teste('Spearman ' + l[0])}.")
    w("Com milhares de normas, até rho de 0,05 é \"significativo\"; olhe o tamanho do rho. A maioria das normas tem zero falha, o que achata os postos.\n")
    s = r4s
    a, na = s["antes"]
    d, nd2 = s["depois"]
    w(f"**4.5 STF.** Das {len(s['linhas'])} decisões sobre dispositivos federais (sem a Constituição de SP), "
      f"{sum(1 for l in s['linhas'] if l[2] in ANULA)} anulam ou suspendem algo (inclui \"expressão\"). Dispositivos atingidos por 10 mil, por data da norma: "
      f"anteriores a 5/10/1988 {a} em {na} ({br(1e4*a/na,2)}), posteriores {d} em {nd2} ({br(1e4*d/nd2,2)}); {teste('dispositivo atingido pelo STF: norma anterior × posterior a 5/10/1988 (Fisher)')}. "
      "Esperado: o controle concentrado começa a valer de verdade com a Constituição de 1988, e leis anteriores só caem por não recepção (ADPF). "
      "Por década em `stf_por_decada.tsv`.\n")
    an = s["anos"]
    lo_, hi_ = bootstrap_mediana(an)
    w(f"**4.6 Tempo até a decisão** (data da norma → data do acórdão, decisões que anulam/suspendem, n = {len(an)}): mediana {br(mediana(an))} anos "
      f"(IC bootstrap {br(lo_)}–{br(hi_)}), quartis {br(quantil(an,.25))} e {br(quantil(an,.75))}, mínimo {br(min(an))}, máximo {br(max(an))}. "
      f"Para {len(s['anos_t'])} dispositivos cuja redação foi dada por norma posterior, contando do ano dessa redação: mediana {br(mediana(s['anos_t']))} anos. "
      "A data da norma superestima o tempo quando o dispositivo foi inserido depois; a base só tem acórdãos, não liminares monocráticas.\n")

    w("## 5. Achados que chamam atenção\n")
    c, n, i = r5["rev"][0]
    w(f"**5.1 Leis revogadas ainda muito citadas.** A mais citada é {i} ({c} remissões em {n} normas vigentes). Top 10:")
    for c, n, i in r5["rev"][:10]:
        w(f"- {i}: {c} remissões, {n} normas vigentes.")
    w("Lista em `leis_revogadas_mais_citadas.tsv`. Muitas são leis antigas substituídas por consolidações; parte das remissões pode estar em "
      "dispositivos já sem efeito prático.\n")
    w(f"**5.2 Normas que, ao revogar ou mudar outra, deixaram mais remissões quebradas** (coluna `causa` de `todas.tsv`, só quando o Senado anota quem revogou; "
      f"{r5['sem_causa']} falhas de dispositivo revogado/inexistente/vetado não têm a anotação):")
    for k, v in r5["causa"][:8]:
        w(f"- {k}: {v[0]} remissões quebradas em {len(v[1])} normas.")
    w("")
    w("**5.3 Normas vigentes com mais falhas** (`leis_mais_falhas.tsv`):")
    for r in r5["pior"][:6]:
        w(f"- {r['id']} ({r['data'].year}): {r['f_rem']} de remissão e {r['f_num']} de numeração, {r['remissoes']} remissões, {r['emendas']} normas de emenda.")
    w("\n**5.4 Cadeias de revogação.** Não dá para seguir cadeias (A cita B revogada, que citava C revogada...) com confiança: os dados guardam "
      "quem revogou só quando o Senado anota, e as remissões de normas revogadas não são verificadas. Fica fora.\n")

    w("## O que ficou de fora e por quê\n")
    w("- Votos por deputado em projetos com erro: só 3 projetos analisados têm votação nominal, todos com achado; sem controle (ver 3.1).\n"
      "- PL × PLP × PEC: 1 PLP, 0 PEC entre os projetos analisados.\n"
      "- Comprimento do texto em caracteres: os PDFs não estão no repositório; usei artigos, dispositivos alterados e remissões.\n"
      "- Achados com mais de um autor: só o primeiro autor foi usado para partido.\n")
    w("## Testes\n")
    w(f"{len(TESTES)} testes. Depois da correção de Holm, ficam abaixo de 0,05:")
    for t, h, q in zip(TESTES, hol, fdr):
        if h < 0.05:
            w(f"- {t[0]} {t[1]}: {t[3]}, p corrigido {pfmt(h)}.")
    w("\nOs demais (lista em `testes.tsv`) não são significativos depois da correção.")
    (SAIDA / "resumo.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
