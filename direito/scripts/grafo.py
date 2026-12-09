"""O grafo das normas brasileiras entre os níveis: a Constituição Federal e o ADCT (por artigo), as
emendas constitucionais, as leis, leis complementares e decretos-leis federais, as normas estaduais,
distritais e municipais que o STF julgou, as decisões do STF e os Tribunais de Justiça (por estado).
Grava em direito/resultados/grafo/:

  nodes.tsv            id, esfera, uf, especie, label, ano, situacao
  edges.tsv            origem, destino, tipo, peso, fonte (cada aresta diz de onde vem)
  cf_artigos.tsv       (a) por artigo da CF e do ADCT: citado, regulamentado, emendado, parâmetro do STF
  cf_parametro_uf.tsv  (a) por UF e artigo: decisões que derrubaram norma estadual/distrital/municipal
  federalismo_uf.tsv   (b) por UF: normas impugnadas e derrubadas no STF, taxa, parâmetros, TJ
  sem_lei.tsv          (c) dispositivos da CF que pedem lei e que nenhuma lei do corpus cita ou regulamenta
  sem_lei_amostra.tsv  (c) a amostra de 15 conferida à mão
  ado.tsv              (c) as ADOs julgadas: o dispositivo que pedia lei e se o método o acha
  centralidade.tsv     (d) leis federais por grau de entrada e PageRank
  componentes.tsv      (d) componentes fortemente conexos (leis que se citam em ciclo)
  revogacao.tsv        (d) remissões vigentes que quebrariam se a lei fosse revogada hoje
  correlacoes.tsv      (e) correlações de postos com p de permutação e correção de Holm
  amostra_arestas.tsv  conferência de arestas sorteadas de cada tipo, com a evidência e o veredito
  site.json            resumo pequeno para o site desenhar
  resumo.md            o que os números dizem, em português

Tipos de aresta: cita (remissão no texto), altera e revoga (ficha do Senado), regulamenta (lei ->
artigo da CF, pela ementa ou pela ficha), impugna (decisão -> norma no índice de legislação do
acórdão), anula, suspende, conforme, nao-recepciona (efeito extraído por stf_normas.py), parametro
(decisão -> artigo da CF no índice do acórdão) e, para os TJs, impugna e anula agregados por estado.

Precisa de .fontes/CF.json e .fontes/ADCT.json (fichas do Senado da CF e do ADCT); baixa se faltarem.

Uso: python3 -I direito/scripts/grafo.py
"""

import collections
import json
import math
import pathlib
import random
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import estruturar as e  # noqa: E402
import estruturar_todas as t  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DADOS = RAIZ / "lean" / "dados"
FONTES = RAIZ / ".fontes"
RES = RAIZ / "resultados"
SAIDA = RES / "grafo"
UFS = "AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split()
UF_RE = re.compile(r"\b(" + "|".join(UFS) + r")\b")

FONTES_JSON = json.loads((RAIZ / "fontes.json").read_text())["normas"]
NUCLEO = [n["id"] for n in FONTES_JSON]
NOME_NUCLEO = {n["id"]: n["nome"] for n in FONTES_JSON}
ID_NUCLEO = {n["senado"]: n["id"] for n in FONTES_JSON if "senado" in n}
INVENTARIO = json.loads((RAIZ / "inventario.json").read_text())
LOCK = json.loads((RAIZ / "todas.lock.json").read_text())
SIGLA_ROTULO = {"LEI": "Lei", "LCP": "LC", "DEL": "DL"}
CONSTITUCIONAIS = ("CF", "ADCT")
# Artigos que entram no índice do acórdão por serem do processo (competência e legitimidade), não parâmetro.
PROCESSUAIS = {"CF:art.102", "CF:art.103"}
DERRUBA = {"anula", "suspende", "nao-recepciona"}
EFEITO_TIPO = {"nula": "anula", "expressao": "anula", "sem-nulidade": "anula", "suspensa": "suspende",
               "conforme": "conforme", "nao-recepcionada": "nao-recepciona"}


def milhar(n: str) -> str:
    return f"{int(n):,}".replace(",", ".") if n.isdigit() else n


def rel(p: pathlib.Path) -> str:
    return str(p.relative_to(RAIZ))


# ---------------------------------------------------------------- o grafo


class Grafo:
    def __init__(self):
        self.nos: dict[str, dict] = {}
        self.arestas: dict[tuple[str, str, str], list] = {}  # -> [peso, fontes, exemplo]

    def no(self, i, esfera, uf, especie, label, ano, situacao=""):
        if i not in self.nos:
            self.nos[i] = dict(esfera=esfera, uf=uf, especie=especie, label=label, ano=ano, situacao=situacao)
        return i

    def aresta(self, o, d, tipo, peso, fonte, exemplo=""):
        a = self.arestas.setdefault((o, d, tipo), [0, set(), exemplo])
        a[0] += peso
        a[1].add(fonte)
        if not a[2]:
            a[2] = exemplo


G = Grafo()


# ---------------------------------------------------------------- normas federais e a Constituição


def nos_federais() -> tuple[dict[str, str], dict[str, int]]:
    """Um nó por lei do inventário. Devolve arquivo da ficha -> nó, e nó -> ano."""
    ficha_no, anos = {}, {}
    for n in INVENTARIO:
        arq = f"{n['sigla']}-{n['numero'] or n['senado']}-{n['ano']}"
        i = ID_NUCLEO.get(n["senado"], arq)
        ficha_no[arq] = i
        sit = "R" if LOCK.get(arq, {}).get("situacao") == "R" else "V"
        label = f"{SIGLA_ROTULO[n['sigla']]} {milhar(n['numero'] or '')}/{n['ano']}"
        if i in NOME_NUCLEO:
            label = f"{i} ({label})"
        G.no(i, "federal", "", n["sigla"], label, n["ano"], sit)
        anos[i] = n["ano"]
    G.no("CESP", "estadual", "SP", "CES", "Constituição do Estado de São Paulo", 1989, "V")
    return ficha_no, anos


def artigo(norma: str, end: str) -> str:
    return f"{norma}:{end.split('/')[0]}"


def ler_tsv(p: pathlib.Path):
    for linha in p.read_text(encoding="utf-8").splitlines():
        yield linha.split("\t")


def nos_constitucionais() -> dict[str, dict[str, tuple[str, str]]]:
    """Um nó por artigo da CF e do ADCT. Devolve, para a análise (c), norma -> endereço -> (situação, texto)."""
    textos = {}
    for norma in CONSTITUCIONAIS:
        sit = {c[1]: c[2] for c in ler_tsv(DADOS / f"{norma}.tsv") if c[0] == "D"}
        for end, s in sit.items():
            if "/" not in end:
                G.no(artigo(norma, end), "constitucional", "", norma, f"{norma} {end.replace('art.', 'art. ')}", 1988, s)
        textos[norma] = {d[0]: (d[1], d[3]) for d in e.estruturar(norma).disp}
    return textos


def no_de(norma: str, end: str) -> str | None:
    if norma in CONSTITUCIONAIS:
        return artigo(norma, end) if end else None
    return norma


FINO = re.compile(r"\s*[º°o]?\s*,\s*(?:(?:o\s+)?inciso\s+|caput,\s*(?:inciso\s+)?)?([IVXLC]+)\b(?!\s*-\s*[a-z])|\s*[º°o]?\s*,\s*§\s*(\d+)")


def refinar(end: str, depois: str) -> str:
    """O extrator guarda \"art. 7º, inciso XI, da Constituição\" como art.7: devolve art.7/inc.XI."""
    if "/" in end:
        return end
    m = FINO.match(depois)
    if not m:
        return end
    return f"{end}/inc.{m[1]}" if m[1] else f"{end}/par.{m[2]}"


class Remissoes:
    """As remissões do texto (linhas R) de todas as normas: arestas `cita` e contagens."""

    def __init__(self):
        self.por_lei = collections.Counter()  # remissões que a lei faz (inclusive internas)
        self.recebidas = collections.Counter()  # remissões recebidas de outras normas
        self.citantes = collections.defaultdict(set)  # alvo -> normas que o citam
        self.cf_disp = collections.defaultdict(set)  # (CF, endereço) -> leis que citam
        self.cf_rem = collections.Counter()  # nó de artigo -> remissões recebidas
        self.a_cf = collections.defaultdict(list)  # lei -> remissões dela à CF e ao ADCT
        self.refinadas = 0  # remissões a artigo que o texto mostra ser a um inciso ou parágrafo
        self.cf_reg = collections.defaultdict(set)  # (CF, endereço) -> leis que o regulamentam no texto

    def regulamenta(self):
        """regulamenta pelo texto: a cláusula de objeto ("Esta Lei regulamenta o inciso XXI do art. 37
        da Constituição", LC 95/1998, art. 7º) ou um dispositivo que diz regulamentar o artigo citado."""
        for lei in sorted(self.a_cf):
            caminho = None if lei in NUCLEO else FONTES / "todas" / f"{lei}.html"
            try:
                textos = {d[0]: e.NOTA.sub(" ", d[3]) for d in e.estruturar(lei, caminho).disp}  # como em remissoes()
            except (FileNotFoundError, KeyError):
                continue
            for p, origem, alvo, end, trecho in self.a_cf[lei]:
                texto = textos.get(origem, "")
                pos = texto.find(trecho)
                if pos >= 0 and (fino := refinar(end, texto[pos + len(trecho):])) != end:
                    self.cf_disp[(alvo, fino)].add(lei)
                    self.refinadas += 1
                    end = fino
                antes = re.split(r"[;:]|\.\s", texto[:max(pos, 0)])[-1]
                objeto = re.match(r"(?:Esta|A presente)\s+(?:Lei|Lei Complementar|Decreto-Lei)\b", texto)
                verbo = re.search(r"\bregulament\w*|\bdisciplin\w*|\bdisp[õo]e sobre|\bregula\b|\binstitu\w*|\bestabelece\b|"
                                  r"\bnos termos d|\bprevist[oa]s? n|\bde que trata|\ba que se refere|\breferid[oa]s? n", antes, re.I)
                if pos < 0 or not verbo or not (objeto or re.match(r"regulament", verbo[0], re.I)) or INDIRETA.search(antes) \
                        or re.search(r"\bprojeto", antes, re.I):
                    continue
                d = artigo(alvo, end)
                G.aresta(lei, d, "regulamenta", 1, f"{rel(p)}+{rel(caminho) if caminho else '.fontes/' + lei + '.html'}",
                         f"{origem}: {texto[:300]}")
                self.cf_reg[(alvo, end)].add(lei)

    def ler(self, fonte: str, p: pathlib.Path):
        for c in ler_tsv(p):
            if c[0] != "R":
                continue
            _, origem, alvo, end, trecho = c[:5]
            self.por_lei[fonte] += 1
            if alvo == fonte:
                continue
            o = no_de(fonte, origem) if fonte in CONSTITUCIONAIS else fonte
            d = no_de(alvo, end)
            if o is None or d is None or d not in G.nos:
                continue
            G.aresta(o, d, "cita", 1, rel(p), f"{origem}: «{trecho}»")
            if alvo in CONSTITUCIONAIS:
                if fonte not in CONSTITUCIONAIS and fonte != "CESP":
                    self.cf_disp[(alvo, end)].add(fonte)
                    self.cf_rem[d] += 1
                    self.a_cf[fonte].append((p, origem, alvo, end, trecho))
            else:
                self.recebidas[alvo] += 1
                self.citantes[alvo].add(fonte)


def remissoes() -> Remissoes:
    r = Remissoes()
    for norma in NUCLEO:
        r.ler(norma, DADOS / f"{norma}.tsv")
        if (DADOS / "nucleo" / f"{norma}.tsv").exists():
            r.ler(norma, DADOS / "nucleo" / f"{norma}.tsv")
    for p in sorted((DADOS / "todas").glob("*.tsv")):
        r.ler(p.stem, p)
    return r


# ---------------------------------------------------------------- fichas do Senado: altera, revoga, regulamenta

FICHA_NOME = re.compile(r"^(.*?) n[º°o]?\s*([\d.]+)(?:-[A-Z\d]+)?(?:/\d+)?\s+de\s+(\d\d)/(\d\d)/(\d{4})")
NOME_FICHA = {"lei": "LEI", "lei complementar": "LCP", "decreto-lei": "DEL", "emenda constitucional": "EMC",
              "emenda constitucional de revisao": "ECR"}
ITEM_TIPO = {"Alteração": "altera", "Acréscimo": "altera", "Renumeração": "altera", "Supressão": "altera",
             "Alteração Implícita de Texto": "altera", "Revigoração": "altera", "Revogação": "revoga",
             "Revogação de Parte do Texto": "revoga"}
# Regulamentação entre leis (decreto-lei que regulamenta lei) fica de fora: `regulamenta` é lei -> Constituição.
VIDE_TIPO = {"Declaração de Alteração Permanente": "altera", "Declaração de Revogação Permanente da Norma no Todo": "revoga"}
ITEM_ART = re.compile(r"^Art\.\s*(\d+)(?:-([A-Z]))?")
ITEM_PARTE = re.compile(r",\s*(?:§\s*(\d+)|(Parágrafo Único)|caput|Inciso\s+(\d+)|Alínea\s+([a-z]))", re.I)


def endereco_ficha(disp: str) -> str:
    """\"Art. 202, § 6\" -> art.202/par.6; \"Art. 159, caput, Inciso 2\" -> art.159/inc.II."""
    m = ITEM_ART.match(disp.strip())
    out = [f"art.{m[1]}" + (f"-{m[2]}" if m[2] else "")]
    for par, unico, inc, ali in ITEM_PARTE.findall(disp):
        if par:
            out.append(f"par.{par}")
        elif unico:
            out.append("par.unico")
        elif inc:
            out.append(f"inc.{romano(int(inc))}")
        elif ali:
            out.append(f"ali.{ali}")
    return "/".join(out)


def posterior(nome: str) -> str | None:
    """"Lei nº 14.133 de 01/04/2021" -> nó; emendas viram nós próprios; MPs, decretos e outras ficam de fora."""
    m = FICHA_NOME.match(nome or "")
    if not m:
        return None
    sigla = NOME_FICHA.get(e.sem_acento(m[1]).strip())
    num, ano = m[2].replace(".", ""), int(m[5])
    if sigla in ("EMC", "ECR"):
        i = f"{sigla}-{num}-{ano}"
        G.no(i, "constitucional", "", sigla, f"{'EC' if sigla == 'EMC' else 'ECR'} {num}/{ano}", ano, "V")
        return i
    return t.POR_ANO.get((sigla, num, ano)) if sigla else None


def lista(x):
    return x if isinstance(x, list) else ([x] if x else [])


def doc_ficha(p: pathlib.Path) -> dict:
    return lista(json.loads(p.read_text())["DetalheDocumento"]["documentos"]["documento"])[0]


def fichas(ficha_no: dict[str, str]) -> collections.Counter:
    """altera/revoga/regulamenta pelas fichas das leis; devolve fora: normas posteriores sem nó."""
    fora = collections.Counter()
    for p in sorted((FONTES / "todas").glob("*.json")):
        alvo = ficha_no.get(p.stem)
        if alvo is None:
            continue
        try:
            doc = doc_ficha(p)
        except ValueError:  # duas fichas gravadas com lixo depois do JSON
            fora["ficha ilegível"] += 1
            continue
        for v in lista((doc.get("vides") or {}).get("vide")):
            tipo_vide = VIDE_TIPO.get(v["comentario"])
            if tipo_vide is None:
                continue
            o = posterior(v["nomeNormaPosterior"])
            if o is None or o == alvo:
                fora[v["nomeNormaPosterior"].split(" n")[0]] += o is None
                continue
            itens = lista((v.get("itens") or {}).get("item"))
            conta = collections.Counter(ITEM_TIPO[i["comentario"]] for i in itens if i["comentario"] in ITEM_TIPO)
            if not itens:
                conta[tipo_vide] += 1
            for tipo, k in sorted(conta.items()):
                ex = "; ".join(f"{i['dispositivo'].strip()} {i['comentario']}" for i in itens[:4]) or v["comentario"]
                G.aresta(o, alvo, tipo, k, f"{rel(p)}:vides", f"{v['nomeNormaPosterior']}: {ex}")
    return fora


def ficha_constituicao(norma: str) -> pathlib.Path:
    p = FONTES / f"{norma}.json"
    if not p.exists():
        import baixar
        cod = {"CF": 579494, "ADCT": 604119}[norma]
        dados = baixar.get(f"{baixar.API}{cod}?v=3", "application/json")
        json.loads(dados)
        p.write_bytes(dados)
    return p


def fichas_constituicao() -> collections.defaultdict:
    """Emendas -> artigo (altera/revoga). Leis e LCs que a ficha da CF registra como alteração,
    acréscimo, ressalva ou correlata a um artigo são regulamentação: lei não muda a Constituição.
    Devolve artigo -> emendas que o mudaram."""
    emendas = collections.defaultdict(set)
    regula = collections.defaultdict(set)  # (norma, endereço) -> leis que a ficha diz regulamentarem
    for norma in CONSTITUCIONAIS:
        p = ficha_constituicao(norma)
        for v in lista((doc_ficha(p).get("vides") or {}).get("vide")):
            o = posterior(v["nomeNormaPosterior"])
            if o is None:
                continue
            emenda = o.startswith(("EMC-", "ECR-"))
            for i in lista((v.get("itens") or {}).get("item")):
                m = ITEM_ART.match(i["dispositivo"].strip())
                if not m:
                    continue
                d = f"{norma}:art.{m[1]}" + (f"-{m[2]}" if m[2] else "")
                if d not in G.nos:
                    continue
                if emenda:
                    tipo = "revoga" if i["comentario"].startswith("Revoga") else "altera"
                    emendas[d].add(o)
                elif i["comentario"] == "Dispositivo Declarado Constitucional":
                    continue
                else:  # correlata é só remissão; alteração, acréscimo e ressalva por lei são regulamentação
                    tipo = "cita" if i["comentario"] == "Dispositivo Correlato" else "regulamenta"
                    regula[(norma, endereco_ficha(i["dispositivo"]))].add(o)
                G.aresta(o, d, tipo, 1, f"{rel(p)}:vides", f"{v['nomeNormaPosterior']}: {i['dispositivo'].strip()} {i['comentario']}")
    return emendas, regula


# ---------------------------------------------------------------- ementas: regulamenta

# "Altera a Lei nº 8.666, de 1993, que regulamenta o art. 37": quem regulamenta é a outra lei.
INDIRETA = re.compile(r"(?:Lei|Decreto-Lei|Lei Complementar|Medida Provis[óo]ria|C[óo]digo)\b[^;]*?,\s*(?:que|a qual|o qual|os quais|as quais)\b[^;]*$", re.I)


def ementas(anos: dict[str, int]) -> collections.defaultdict:
    """regulamenta (ou cita, quando a menção é de outra lei) da ementa ao artigo da CF ou do ADCT.
    Devolve (norma, endereço) -> leis que o regulamentam pela ementa."""
    reg = collections.defaultdict(set)
    for n in INVENTARIO:
        i = ID_NUCLEO.get(n["senado"], f"{n['sigla']}-{n['numero'] or n['senado']}-{n['ano']}")
        # O extrator ignora dispositivos que revogam ("...; revoga a Lei nº"): na ementa, o verbo sai.
        # O extrator não lê \"art. 5°\" (símbolo de grau) nem \"inciso XII, parte final, do art. 5º\".
        ementa = re.sub(r"\s+", " ", n.get("ementa") or "").replace("°", "º")
        ementa = re.sub(r",\s*(?:parte final|in fine|primeira parte|segunda parte)\s*,", "", ementa)
        ementa = e.OPERATIVA.sub("[…]", ementa)
        if n["ano"] < 1989 or not re.search(r"Constitui|Transit[óo]ri|ADCT", ementa):
            continue
        x = e.Norma("@EMENTA")
        x.disp = [["x", "V", 1, ementa, ""]]
        for _, alvo, end, trecho in e.remissoes(x, t.resolver, ano=n["ano"]):
            pos = ementa.find(trecho)
            if alvo == "@EMENTA":  # sem norma logo depois: vale a próxima nomeada na mesma oração
                m = re.search(r"Constitui[çc][ãa]o|Ato das Disposi|\bADCT\b|\bLei\b|Decreto|C[óo]digo|Medida|Emenda|;",
                              ementa[pos + len(trecho):])
                m0 = m[0] if m else ""
                alvo = "CF" if m0.startswith("Constitui") else "ADCT" if m0 in ("Ato das Disposi", "ADCT") else None
            if alvo not in CONSTITUCIONAIS or not end:
                continue
            d = artigo(alvo, end)
            if d not in G.nos:
                continue
            if pos >= 0:
                end = refinar(end, ementa[pos + len(trecho):])
            tipo = "cita" if INDIRETA.search(ementa[:max(pos, 0)]) else "regulamenta"
            G.aresta(i, d, tipo, 1, "inventario.json:ementa", ementa[:300])
            if tipo == "regulamenta":
                reg[(alvo, end)].add(i)
    return reg


# ---------------------------------------------------------------- STF

ACORDAOS = FONTES / "stf" / "acordaos.jsonl"
INCIDENTES = {None, "MC", "MC-Ref", "Ref", "TPI-Ref", "MC-Ref-segundo", "MC-Ref-terceiro", "Refsegundo"}  # stf_normas.py
PREFIXO = {"estadual": "EST", "distrital": "DIS", "municipal": "MUN"}
ESFERA = {v: k for k, v in PREFIXO.items()}
NAO_NORMA = {"PJL", "PJLCP", "MSG", "EDT", "EXM", "PEC", "ANT", "ASR", "ADT", "CNV"}
LEIS_DO_PROCESSO = {"LEI-9868-1999", "LEI-9882-1999"}  # ADI/ADC e ADPF: citadas em todo acórdão
ROTULO_SUB = {"LEI": "Lei", "LCP": "LC", "DEC": "Decreto", "CES": "Constituição Estadual", "EMC": "Emenda Constitucional",
              "RES": "Resolução", "ADCT": "ADCT estadual", "LOM": "Lei Orgânica", "DEL": "Decreto-Lei", "RGI": "Regimento"}
INDICE = re.compile(r"LEG-(FED|EST|DIS|MUN)\s+([A-Z]+)-?(\d*)[A-Z]?(?:\s+ANO-(\d{4}))?")


def indice(a: dict) -> list[dict]:
    """O índice de legislação do acórdão: uma entrada por norma, com os artigos citados e a UF."""
    out = []
    for ent in a.get("documental_legislacao_citada_texto") or []:
        s = " ".join(ent.split())
        m = INDICE.match(s)
        if not m:
            continue
        resto = re.sub(r"\b(?:ART|PAR|INC|LET|ITEM)-\S+", " ", s[m.end():])
        ufs = UF_RE.findall(resto)
        arts = [f"art.{int(n)}" + (f"-{x}" if x else "") for n, x in re.findall(r"\bART-(\d+)([A-Z]?)\b", s)]
        out.append(dict(esf=m[1], tipo=m[2], num=m[3], ano=m[4], arts=arts, uf=ufs[-1] if ufs else "", texto=s))
    return out


def no_sub(ent: dict, uf_padrao: str) -> str:
    esfera = ESFERA[ent["esf"]]
    uf = ent["uf"] or uf_padrao
    if esfera == "estadual" and uf == "SP" and ent["tipo"] == "CES":
        return "CESP"
    i = f"{ent['esf']}:{uf}:{ent['tipo']}" + (f"-{int(ent['num'])}" if ent["num"] else "") + (f"-{ent['ano']}" if ent["ano"] else "")
    label = f"{ROTULO_SUB.get(ent['tipo'], ent['tipo'])}" + (f" {milhar(str(int(ent['num'])))}" if ent["num"] else "") + \
        (f"/{ent['ano']}" if ent["ano"] else "") + f" ({uf})"
    return G.no(i, esfera, uf, ent["tipo"], label, int(ent["ano"]) if ent["ano"] else "", "")


def no_stf(a: dict) -> str:
    inc = a.get("processo_classe_processual_unificada_incidente_sigla") or ""
    return G.no(f"STF:{a['titulo'].strip()}", "judicial", a.get("procedencia_geografica_uf_sigla") or "",
                a["processo_classe_processual_unificada_classe_sigla"], a["titulo"].strip(),
                int((a.get("julgamento_data") or "0")[:4]), inc)


def texto_acordao(a: dict) -> str:
    return re.sub(r"\s+", " ", (a.get("ementa_texto") or "") + " " + (a.get("acordao_ata") or ""))


def numero_no_texto(num: str, texto: str) -> bool:
    """O número da norma aparece no texto depois do nome de uma espécie (\"Lei nº 10.058\", \"EC 28/2003\",
    \"LEI ESTADUAL 10.058/2013\"), não solto, como num número de página ou data."""
    n = re.escape(milhar(str(int(num)))).replace(r"\.", r"\.?")
    return re.search(r"(?:\bn\s*[º°o]s?\.?|\bLeis?|\bLC|\bEC|\bDL|Complementar(?:es)?|Decretos?(?:-Lei)?|Constitucional|"
                     r"Resolu[çc][ãa]o(?:\s+Legislativa)?|Emendas?|\best\.|Estadua(?:l|is)|Municipa(?:l|is)|Distrita(?:l|is)|"
                     r"Portaria|Provimento|Ato)\s*(?:n\s*[º°o]s?\.?\s*)?" + n + r"(?![\d])", texto, re.I) is not None


CE_TEXTO = re.compile(r"Constitui[çc][ãa]o\s+(?:do\s+Estado|[Ee]stadual|d[eoa]s?\s+(?!Rep)[A-ZÁÉÍÓÚ])|Carta\s+(?:[Ee]stadual|"
                      r"[Pp]ol[íi]tica\s+d[eo]\s+[A-Z]|[A-Z][a-zé]+(?:ense|ista|ana|eira|ucha))|Constitui[çc][ãa]o\s+(?:paulista|"
                      r"mineira|fluminense|baiana|ga[úu]cha|catarinense|paranaense|goiana|cearense|pernambucana|potiguar|"
                      r"paraibana|alagoana|sergipana|maranhense|piauiense|paraense|amazonense|acreana|rondoniense|roraimense|"
                      r"amapaense|tocantinense|capixaba|mato-grossense|sul-mato-grossense)|CONSTITUI[ÇC][ÃA]O (?:DO ESTADO|ESTADUAL)", re.I)
SEM_NUMERO = {"CES": CE_TEXTO, "ADCT": re.compile(r"Transit[óo]ri|\bADCT\b", re.I), "LOM": re.compile(r"Lei Org[âa]nica", re.I),
              "RGI": re.compile(r"Regimento", re.I)}


def citada(ent: dict, texto: str) -> bool:
    """A norma do índice é nomeada na ementa ou na decisão (o índice também lista normas só mencionadas)."""
    if ent["num"]:
        return numero_no_texto(ent["num"], texto)
    r = SEM_NUMERO.get(ent["tipo"])
    return bool(r and r.search(texto))


NORMA_SUB = re.compile(r"\b(Leis? Complementar(?:es)?|Leis?|Decretos?|Emendas?(?: Constituciona(?:l|is))?|Resolu[çc](?:ão|ões)|"
                       r"Portarias?|Provimentos?)(?:\s+(?:Estadua(?:l|is)|Distrita(?:l|is)|Municipa(?:l|is)))?\s*"
                       r"(?:n[º°o.]*s?\.?\s*)?(\d[\d.]*\d|\d)", re.I)
TIPO_SUB = [("lei complementar", "LCP"), ("leis complementar", "LCP"), ("lei", "LEI"), ("decreto", "DEC"), ("emenda", "EMC"),
            ("resolu", "RES"), ("portaria", "PRT"), ("provimento", "PRV")]


def mencoes(trecho: str) -> set[tuple[str, int]]:
    out = set()
    for nome, num in NORMA_SUB.findall(trecho):
        tipo = next(v for k, v in TIPO_SUB if e.sem_acento(nome).startswith(k))
        out.add((tipo, int(num.replace(".", ""))))
    return out


def tipo_efeito(ef: str, a: dict, trecho: str = "", ent: dict | None = None) -> str:
    """O efeito de stf_normas.py como tipo de aresta. Uma parte derrubada em cautelar é suspensão; na mesma
    frase, \"não recepção da Lei 1.746/1984, e a inconstitucionalidade das Leis 786/2004\": cada norma leva o seu."""
    tipo = EFEITO_TIPO[ef]
    convertida = re.search(r"convert\w*\s+(?:o\s+)?(?:julgamento|exame|referendo)\s.{0,60}?(?:definitivo|m[ée]rito)", decisao_ata(a), re.I)
    if tipo == "suspende" and convertida and re.match(r"\s*declar", trecho):
        return "anula"  # cautelar convertida em mérito: \"converteu o referendo ... em julgamento definitivo de mérito\"
    if tipo == "anula" and a.get("processo_classe_processual_unificada_incidente_sigla") and not convertida:
        return "suspende"
    if tipo == "nao-recepciona" and ent and ent["num"]:
        n = re.escape(milhar(str(int(ent["num"])))).replace(r"\.", r"\.?")
        m = re.search(r"(?<![\d.])" + n + r"(?!\d)", trecho)
        inc = re.search(r"inconstitucionalidade", trecho, re.I)
        if m and inc and inc.start() < m.start():
            return "anula"
    return tipo


ART_TEXTO = re.compile(r"\b(?:arts?\.?|artigos?)\s*(\d+)", re.I)
LISTA_ART = re.compile(r"(?:,\s*(?:e\s+)?|\s+e\s+)(\d+)(?:\s*[º°o])?(?:-([A-Z]))?\b")


def artigos_no_texto(texto: str) -> set[str]:
    """Artigos nomeados na ementa ou na ata: \"arts. 22, I, e 24, § 1º\" -> art.22, art.24 (não o § 1º)."""
    out = set()
    for m in ART_TEXTO.finditer(texto):
        out.add(f"art.{int(m[1])}")
        janela = texto[m.end():m.end() + 80]
        janela = re.split(r"\b(?:d[ao]s?|para|que|por)\b|[;:()]", janela)[0]
        for n, suf in LISTA_ART.findall(janela):
            out.add(f"art.{int(n)}" + (f"-{suf}" if suf else ""))
        sufixo = re.match(r"\s*[º°o]?\s*-\s*([A-Z])\b", texto[m.end():])
        if sufixo:
            out.add(f"art.{int(m[1])}-{sufixo[1]}")
    return out


ESTADO_UF = {"acre": "AC", "alagoas": "AL", "amapa": "AP", "amazonas": "AM", "bahia": "BA", "ceara": "CE",
             "espirito santo": "ES", "goias": "GO", "maranhao": "MA", "mato grosso do sul": "MS", "mato grosso": "MT",
             "minas gerais": "MG", "para": "PA", "paraiba": "PB", "parana": "PR", "pernambuco": "PE", "piaui": "PI",
             "rio de janeiro": "RJ", "rio grande do norte": "RN", "rio grande do sul": "RS", "rondonia": "RO",
             "roraima": "RR", "santa catarina": "SC", "sao paulo": "SP", "sergipe": "SE", "tocantins": "TO"}
ESTADO_RE = re.compile(r"\b(?:Estado|Constitui[çc][ãa]o)\s+d[eoa]\s+(Mato Grosso do Sul|Rio Grande do (?:Norte|Sul)|Rio de Janeiro|"
                       r"Esp[íi]rito Santo|Minas Gerais|Santa Catarina|S[ãa]o Paulo|Mato Grosso|Acre|Alagoas|Amap[áa]|Amazonas|"
                       r"Bahia|Cear[áa]|Goi[áa]s|Maranh[ãa]o|Para[íi]ba|Paran[áa]|Par[áa]|Pernambuco|Piau[íi]|Rond[ôo]nia|"
                       r"Roraima|Sergipe|Tocantins)\b")


class STF:
    def __init__(self):
        self.acordaos = [json.loads(l) for l in open(ACORDAOS, encoding="utf-8")]
        self.por_titulo = {a["titulo"].strip(): a for a in self.acordaos}
        self.derrubadas = []  # (nó STF, nó da norma, esfera, uf, tipo) de normas estaduais/distritais/municipais
        self.impugnadas = collections.defaultdict(set)  # uf -> processos (classe, número) com norma da UF no índice
        self.resolvidas = collections.Counter()
        self.parametro_fora = collections.Counter()
        self.param_ementa: set[tuple[str, str]] = set()  # (decisão, artigo) também nomeado na ementa ou na decisão
        self.param_disp: dict[str, list[str]] = {}  # decisão -> dispositivos de primeiro nível do índice

    def impugna(self):
        for a in self.acordaos:
            classe = a["processo_classe_processual_unificada_classe_sigla"]
            if classe not in ("ADI", "ADPF", "ADC") or a.get("processo_classe_processual_unificada_incidente_sigla") not in INCIDENTES:
                continue
            texto, s = texto_acordao(a), None
            uf = a.get("procedencia_geografica_uf_sigla") or ""
            for ent in indice(a):
                if ent["esf"] == "FED":
                    if ent["tipo"] not in SIGLA_ROTULO or not ent["num"] or not ent["ano"]:
                        continue
                    d = t.POR_ANO.get((ent["tipo"], str(int(ent["num"])), int(ent["ano"])))
                    if d is None or d in LEIS_DO_PROCESSO or not numero_no_texto(ent["num"], texto):
                        continue
                elif ent["tipo"] in NAO_NORMA or not citada(ent, texto):
                    continue
                else:
                    d = no_sub(ent, uf)
                    self.impugnadas[G.nos[d]["uf"]].add((classe, a["processo_numero"]))
                s = s or no_stf(a)
                G.aresta(s, d, "impugna", 1, f"{rel(ACORDAOS)}:{a['id']}:indice", ent["texto"][:200])

    def efeitos_federais(self):
        p = DADOS / "stf" / "decisoes.tsv"
        for c in ler_tsv(p):
            (_, proc, data, ef, norma, end, anotado), trecho = c[:7], c[-1]
            d = no_de(norma, end) if norma in CONSTITUCIONAIS else norma
            if d is None or d not in G.nos or proc not in self.por_titulo:
                continue  # resoluções do Senado (art. 52, X) não são acórdãos do STF
            s = no_stf(self.por_titulo[proc])
            tipo = tipo_efeito(ef, self.por_titulo[proc])
            G.aresta(s, d, tipo, 1, rel(p), f"{end} [{ef}] {trecho[:240]}")
            if d == "CESP" and tipo in DERRUBA:
                self.derrubadas.append((s, d, "estadual", "SP", tipo))

    def efeitos_subnacionais(self):
        p = RES / "stf-estados-municipios.tsv"
        linhas = list(ler_tsv(p))[1:]
        for proc, data, ef, esfera, uf, trecho in linhas:
            a = self.por_titulo[proc]
            s = no_stf(a)
            # A UF da tabela é a de procedência da ação; a do texto (\"do Estado do Rio Grande do Sul\") manda.
            m_uf = ESTADO_RE.search(trecho)
            if m_uf and esfera != "distrital":
                uf = ESTADO_UF[e.sem_acento(m_uf[1])]
            ents = [x for x in indice(a) if x["esf"] != "FED" and x["tipo"] not in NAO_NORMA]
            mesma = [x for x in ents if x["esf"] == PREFIXO[esfera] and (x["uf"] or uf) == uf]
            ditas = mencoes(trecho)
            alvos = [x for x in mesma if x["num"] and (x["tipo"], int(x["num"])) in ditas]
            como = "numero"
            if CE_TEXTO.search(trecho):  # \"art. 74 da Constituição do Estado, com a redação da EC 26\": a Constituição também
                ces = [x for x in mesma if x["tipo"] == "CES"]
                if ces and (not alvos or all(x["tipo"] == "EMC" for x in alvos)):
                    alvos, como = alvos + ces, "constituicao"
            if not alvos and len(mesma) == 1:
                alvos, como = mesma, "unica-no-indice"
            sem_cf = re.sub(r"Constitui[çc][ãa]o (?:Federal|da Rep[úu]blica)|conforme (?:[àa] |a )?Constitui[çc][ãa]o", "", trecho)
            if alvos:
                nos = [(no_sub(x, uf), x) for x in alvos]
            elif re.search(r"\b(?:Lei|Decreto|Resolu|Emenda|Constitui|Regimento|Portaria|Provimento|Ato|Instru|Delibera|Edital)", sem_cf, re.I):
                como = "nao-resolvida"
                nos = [(G.no(f"{PREFIXO[esfera]}:{uf}:NI:{proc}", esfera, uf, "?", f"norma não identificada ({proc}, {uf})", "", ""), None)]
            else:  # decisões judiciais, atos concretos: não é norma
                self.resolvidas["nao-e-norma"] += 1
                continue
            self.resolvidas[como] += 1
            for d, x in sorted(nos, key=lambda n: n[0]):
                tipo = tipo_efeito(ef, a, trecho, x)
                G.aresta(s, d, tipo, 1, f"{rel(p)}:{proc}", f"[{ef}] {trecho[:240]} (alvo por {como})")
                if tipo in DERRUBA:
                    self.derrubadas.append((s, d, esfera, G.nos[d]["uf"], tipo))

    def parametros(self) -> dict[str, list[str]]:  # noqa: C901
        """Arestas `parametro` de cada decisão do grafo aos artigos da CF e do ADCT do índice."""
        out = {}
        for a in self.acordaos:
            s = f"STF:{a['titulo'].strip()}"
            if s in G.nos:
                self.param_disp[s] = sorted({f"{ent['tipo']}:{x}" for ent in indice(a) if ent["esf"] == "FED"
                                             and ent["tipo"] in CONSTITUCIONAIS and ent["ano"] == "1988"
                                             for x in primeiro_nivel(ent["texto"])})
            if s not in G.nos:
                continue
            arts = []
            nomeados = artigos_no_texto(texto_acordao(a))
            for ent in indice(a):
                if ent["esf"] == "FED" and ent["tipo"] in CONSTITUCIONAIS and ent["ano"] == "1988":
                    for art in ent["arts"]:
                        d = f"{ent['tipo']}:{art}"
                        if d not in G.nos:
                            self.parametro_fora[d] += 1
                            continue
                        if d not in arts:
                            arts.append(d)
                            if art in nomeados:
                                self.param_ementa.add((s, d))
                            G.aresta(s, d, "parametro", 1, f"{rel(ACORDAOS)}:{a['id']}:indice", ent["texto"][:200])
            out[s] = arts
        return out


def tribunais_de_justica() -> list[dict]:
    p = RES / "tj-adi.tsv"
    linhas = list(ler_tsv(p))
    cab = linhas[0]
    out = []
    for c in linhas[1:]:
        r = dict(zip(cab, c))
        uf = r["uf"]
        G.no(f"UF:{uf}", "agregado", uf, "UF", f"{uf}: normas estaduais e municipais", "", "")
        tj = G.no(f"TJ:{r['tribunal']}", "judicial", uf, "TJ", r["tribunal"], "", "")
        if r["adis"]:
            G.aresta(tj, f"UF:{uf}", "impugna", int(r["adis"]), f"{rel(p)}:{r['tribunal']}", f"adis={r['adis']}")
            G.aresta(tj, f"UF:{uf}", "anula", int(r["procedentes"]) + int(r["parcialmente"]), f"{rel(p)}:{r['tribunal']}",
                     f"procedentes={r['procedentes']} parcialmente={r['parcialmente']}")
        out.append(r)
    return out


# ---------------------------------------------------------------- falhas (resultados/todas.tsv)

FALHAS_REMISSAO = {"lei-revogada", "revogado", "inexistente", "vetado", "inconstitucional"}


def falhas() -> tuple[collections.Counter, collections.Counter]:
    """Falhas de remissão por norma que cita, e por artigo da CF/ADCT citado (só as que vêm de fora da CF)."""
    por_lei, por_artigo = collections.Counter(), collections.Counter()
    for c in list(ler_tsv(RES / "todas.tsv"))[1:]:
        if c[0] not in FALHAS_REMISSAO:
            continue
        por_lei[c[1]] += 1
        alvo, _, end = c[3].partition(" ")
        if alvo in CONSTITUCIONAIS and c[1] not in CONSTITUCIONAIS:
            end = end.split(" ")[0]
            if end.startswith("art."):
                por_artigo[artigo(alvo, end)] += 1
    return por_lei, por_artigo


# ---------------------------------------------------------------- estatística


def postos(xs: list[float]) -> list[float]:
    ordem = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(ordem):
        j = i
        while j + 1 < len(ordem) and xs[ordem[j + 1]] == xs[ordem[i]]:
            j += 1
        for k in range(i, j + 1):
            r[ordem[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman_perm(x: list[float], y: list[float], semente: int, n_perm: int = 1999) -> tuple[float, float]:
    rx, ry = postos(x), postos(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cx = [a - mx for a in rx]
    cy = [b - my for b in ry]
    den = math.sqrt(sum(a * a for a in cx) * sum(b * b for b in cy))
    if den == 0:
        return float("nan"), 1.0
    obs = sum(a * b for a, b in zip(cx, cy))
    rnd = random.Random(semente)
    acima = 0
    perm = cy[:]
    for _ in range(n_perm):
        rnd.shuffle(perm)
        if abs(sum(a * b for a, b in zip(cx, perm))) >= abs(obs) - 1e-9:
            acima += 1
    return obs / den, (acima + 1) / (n_perm + 1)


def holm(ps: list[float]) -> list[float]:
    m = len(ps)
    ordem = sorted(range(m), key=lambda i: ps[i])
    out, maior = [0.0] * m, 0.0
    for k, i in enumerate(ordem):
        maior = max(maior, min(1.0, (m - k) * ps[i]))
        out[i] = maior
    return out


# ---------------------------------------------------------------- grafo das leis federais


def pagerank(nos: list[str], saida: dict[str, list[str]], d: float = 0.85) -> dict[str, float]:
    n = len(nos)
    pr = {v: 1 / n for v in nos}
    for _ in range(200):
        pendente = sum(pr[v] for v in nos if not saida.get(v))
        novo = {v: (1 - d) / n + d * pendente / n for v in nos}
        for v in nos:
            if saida.get(v):
                parte = d * pr[v] / len(saida[v])
                for w in saida[v]:
                    novo[w] += parte
        delta = sum(abs(novo[v] - pr[v]) for v in nos)
        pr = novo
        if delta < 1e-12:
            break
    return pr


def tarjan(nos: list[str], saida: dict[str, list[str]]) -> list[list[str]]:
    """Componentes fortemente conexos, sem recursão."""
    indice, baixo, na_pilha, pilha, comps, cont = {}, {}, set(), [], [], 0
    for raiz in nos:
        if raiz in indice:
            continue
        trabalho = [(raiz, 0)]
        while trabalho:
            v, i = trabalho.pop()
            if i == 0:
                indice[v] = baixo[v] = cont
                cont += 1
                pilha.append(v)
                na_pilha.add(v)
            viz = saida.get(v, [])
            recursou = False
            while i < len(viz):
                w = viz[i]
                i += 1
                if w not in indice:
                    trabalho.append((v, i))
                    trabalho.append((w, 0))
                    recursou = True
                    break
                if w in na_pilha:
                    baixo[v] = min(baixo[v], indice[w])
            if recursou:
                continue
            if baixo[v] == indice[v]:
                comp = []
                while True:
                    w = pilha.pop()
                    na_pilha.discard(w)
                    comp.append(w)
                    if w == v:
                        break
                comps.append(sorted(comp))
            if trabalho:
                u = trabalho[-1][0]
                baixo[u] = min(baixo[u], baixo[v])
    return comps


# ---------------------------------------------------------------- (c) dispositivos que pedem lei

RESERVA = re.compile(
    r"\bna forma d[aeo]s?\s+(?:lei|lei complementar)\b|\bnos termos d[ae]s?\s+(?:lei|lei complementar)\b|"
    r"\b(?:a\s+)?lei(?:\s+complementar|\s+federal|\s+ordin[áa]ria)?\s+(?:dispor[áa]|estabelecer[áa]|regular[áa]|definir[áa]|"
    r"fixar[áa]|criar[áa]|disciplinar[áa]|assegurar[áa]|organizar[áa]|instituir[áa]|regulamentar[áa])\b|"
    r"\b(?:definid|previst|estabelecid|fixad|regulad|disciplinad|regulamentad|especificad)[oa]s?\s+em\s+lei\b|"
    r"\bconforme\s+(?:dispuser|definido em|estabelecido em)\s+(?:a\s+)?lei\b|\bna forma que a lei\b|"
    r"\bem lei complementar\b|\bmediante lei\b|\bpor (?:meio de )?lei complementar\b|\bnos casos (?:e na forma )?previstos em lei\b",
    re.I)
NAO_FEDERAL = re.compile(r"\blei (?:complementar )?(?:estadual|municipal|distrital|org[âa]nica|respectiva)|\bConstitui[çc](?:ão|ões) (?:Estadua|do Estado)|"
                         r"\bC[âa]mara Municipal|\bAssembleias? Legislativas?\b|\blei do Estado|\blei do Munic|\bleis? d[oe]s? Estados?\b", re.I)


def cobertura(end: str, ends: set[str]) -> tuple[bool, bool]:
    """(algum endereço cobre este dispositivo, só o artigo inteiro é citado)."""
    art = end.split("/")[0]
    exato = any(x == end or x.startswith(end + "/") or (end.startswith(x + "/") and x != art) for x in ends)
    return exato, art in ends


def decisao_ata(a: dict) -> str:
    d = re.split(r"Decis[ãa]o\s*:", re.sub(r"\s+", " ", a.get("acordao_ata") or ""))[-1]
    return d


def refs_cf(texto: str) -> list[str]:
    """Dispositivos da CF e do ADCT que a decisão de uma ADO nomeia (\"art. 7º, XXIII, CF/88\",
    \"incisos XLI e XLII do art. 5º da Constituição\", \"art. 153, inciso VII, da Constituição\")."""
    texto = re.sub(r"(?:,\s*|\s+)(?:d[ao]\s+)?CF(?:\s*/\s*(?:19)?88|-1988)?\b", " da Constituição Federal", texto)
    texto = re.sub(r"(?:segunda|primeira) parte d[oa]\s+", "", texto)
    texto = re.sub(r",\s*inciso\s+([IVXLC]+)\b", r", \1", texto)
    x = e.Norma("@ADO")
    x.disp = [["x", "V", 1, e.OPERATIVA.sub("[…]", texto), ""]]
    out = {f"{r[1]}:{r[2]}" for r in e.remissoes(x, t.resolver) if r[1] in CONSTITUCIONAIS and r[2]}
    for m in re.finditer(r"incisos?\s+([IVXLC]+)(?:\s+e\s+([IVXLC]+))?\s+do\s+art\.\s*(\d+)[º°o]?\s+da\s+Constitui", texto):
        out |= {f"CF:art.{m[3]}/inc.{i}" for i in (m[1], m[2]) if i}
    # um dispositivo mais fino torna redundante o artigo inteiro
    return sorted(r for r in out if not any(o.startswith(r + "/") for o in out))


def ados(stf: STF) -> list[dict]:
    out = []
    for a in sorted(stf.acordaos, key=lambda a: (a.get("julgamento_data") or "", a["titulo"])):
        if a["processo_classe_processual_unificada_classe_sigla"] != "ADO":
            continue
        d = decisao_ata(a)
        positivo = re.search(r"julg\w*(?:-[oa])? (?:parcialmente )?procedente|declar\w+ (?:a |haver |estar )?(?:\w+ )?(?:mora|omiss)|"
                             r"reconhec\w+ (?:a )?(?:mora|exist[êe]ncia de omiss|omiss)|omisso", d, re.I)
        negativo = re.search(r"julg\w*(?:-[oa])? improcedente|prejudicad|perda (?:total )?d[eo] objeto|negou provimento|"
                             r"rejeitou os embargos|n[ãa]o conheceu|negar a exist", d, re.I)
        resultado = "procedente" if positivo and not (negativo and negativo.start() < positivo.start()) else "outro"
        arts = [x for ent in indice(a) if ent["esf"] == "FED" and ent["tipo"] in CONSTITUCIONAIS and ent["ano"] == "1988"
                for x in (f"{ent['tipo']}:{y}" for y in ent["arts"])]
        out.append(dict(processo=a["titulo"].strip(), data=a.get("julgamento_data") or "", resultado=resultado,
                        decisao=refs_cf(d), indice=sorted(set(arts) - PROCESSUAIS), trecho=d[:400]))
    return out


# Amostra de 15 linhas de sem_lei.tsv conferida à mão (random.Random(15)). omissao: não há lei federal
# que regulamente o dispositivo; regulada: há (a lei não cita o dispositivo, ou o cita de um jeito que
# o extrator não lê); nao-se-aplica: o dispositivo não pede lei federal nova.
AMOSTRA_C: dict[str, tuple[str, str]] = {
    "CF:art.8/inc.IV": ("nao-se-aplica", "'contribuição prevista em lei' é a sindical, que já existe (CLT); não pede lei nova"),
    "ADCT:art.19/par.1": ("nao-se-aplica", "efetivação de servidores estáveis: lei de cada ente, não lei federal"),
    "CF:art.144/par.5": ("regulada", "Lei 14.751/2023 (Lei Orgânica Nacional das PMs e CBMs) e leis estaduais; não cita o § 5º"),
    "CF:art.201/par.15": ("omissao", "nenhuma LC sobre acumulação de benefícios; vale a regra transitória do art. 24 da EC 103/2019"),
    "ADCT:art.72/inc.VI": ("nao-se-aplica", "Fundo Social de Emergência (1994-1999), exaurido"),
    "CF:art.5/inc.XLVI": ("regulada", "Código Penal e Lei 7.210/1984 (LEP), anteriores a 1988: não citam a CF de 1988"),
    "CF:art.17/par.6": ("regulada", "justa causa no art. 22-A da Lei 9.096/1995 (Lei 13.165/2015), anterior à EC 111/2021"),
    "ADCT:art.31": ("nao-se-aplica", "serventias do foro judicial: leis de organização judiciária estaduais"),
    "ADCT:art.79/par.unico": ("regulada", "LC 111/2001 cria o Conselho Consultivo e cita o art. 79 do ADCT, não o parágrafo"),
    "CF:art.225/par.2": ("regulada", "Lei 6.938/1981 (PNMA) e normas de recuperação de área degradada; anteriores ou sem citação"),
    "CF:art.195/par.10": ("regulada", "LC 141/2012 (saúde) e Lei 8.742/1993 (LOAS) definem os critérios de transferência"),
    "CF:art.5/inc.LXXX": ("omissao", "inciso recente sobre direitos das vítimas; não há estatuto da vítima em lei federal"),
    "CF:art.195/par.18": ("regulada", "LC 214/2025 regula a devolução da CBS a pessoas físicas (cashback)"),
    "CF:art.84/inc.XXII": ("regulada", "LC 90/1997 determina os casos de trânsito de forças estrangeiras"),
    "ADCT:art.131/par.2": ("regulada", "provável: a LC 214/2025 disciplina a transição do ICMS ao IBS; não conferido artigo a artigo"),
}

# Arestas sorteadas e conferidas na fonte (texto da lei, ficha do Senado, ementa, acórdão).
# Chave "tipo|origem|destino" -> (ok, nota).
FICHA_OK = "a ficha do Senado registra e o texto da norma posterior nomeia a norma alvo"
ATA_OK = "a ata nomeia a norma com este efeito"
CONFERIDAS: dict[str, tuple[bool | None, str]] = {
    "cita|LEI-11007-2004|LEI-10707-2003": (True, "art. 2º, II: 'nos termos do art. 62 da Lei no 10.707, de 2003'"),
    "cita|LCP-200-2023|LEI-14535-2023": (True, "art. 3º, § 1º, I cita a Lei 14.535/2023 (LOA 2023)"),
    "cita|LEI-12651-2012|LEI-4771-1965": (True, "art. 44, § 3º: 'art. 44-B da Lei nº 4.771, de 1965'"),
    "cita|LEI-9249-1995|LCP-167-2019": (False, "é a nota '(Inciso acrescido pela Lei Complementar nº 167, de 24/4/2019)', "
                                               "não remissão (erro do extrator, estruturar.py)"),
    "cita|LEI-9293-1996|LEI-6404-1976": (True, "art. 31, § 1º cita a Lei 6.404/1976"),
    "cita|LEI-11865-2008|CF:art.195": (True, "art. 2º, VII: '§ 7º do art. 195 da Constituição Federal'"),
    "cita|LEI-9323-1996|LEI-8685-1993": (True, "art. 1º: '§ 2º do art. 1º da Lei nº 8.685'"),
    "cita|LEI-11100-2005|CF:art.239": (True, "art. 5º, III: 'art. 239, § 1º, da Constituição'"),
    "cita|DEL-242-1967|LEI-4024-1961": (True, "art. 1º: 'artigo 92 da Lei nº 4.024'"),
    "cita|LEI-11493-2007|CF:art.169": (True, "art. 4º: 'observará o art. 169 da Constituição Federal'"),
    "altera|LEI-13097-2015|LEI-5764-1971": (True, FICHA_OK),
    "altera|LEI-8561-1992|LEI-8438-1992": (True, FICHA_OK),
    "altera|LEI-10196-2001|LEI-9279-1996": (True, FICHA_OK),
    "altera|DEL-6501-1944|DEL-3770-1941": (True, FICHA_OK),
    "altera|LEI-14430-2022|LEI-9718-1998": (True, FICHA_OK),
    "altera|DEL-6076-1943|DEL-5361-1943": (True, FICHA_OK),
    "altera|LEI-4269-1963|LEI-4154-1962": (True, FICHA_OK),
    "altera|EMC-54-2007|CF:art.12": (True, "EC 54/2007 deu nova redação ao art. 12, I, c (registro de nascidos no estrangeiro)"),
    "altera|LEI-11501-2007|L8112": (True, FICHA_OK),
    "altera|LEI-13670-2018|LEI-10865-2004": (True, FICHA_OK),
    "revoga|LEI-9394-1996|LEI-5692-1971": (True, FICHA_OK),
    "revoga|LEI-13813-2019|LEI-11483-2007": (True, FICHA_OK),
    "revoga|LEI-9478-1997|LEI-2004-1953": (True, FICHA_OK),
    "revoga|LEI-4242-1963|LEI-3783-1960": (True, FICHA_OK),
    "revoga|LEI-14967-2024|LEI-9017-1995": (True, FICHA_OK),
    "revoga|LEI-12016-2009|LEI-6014-1973": (True, FICHA_OK),
    "revoga|DEL-471-1969|DEL-386-1968": (True, FICHA_OK),
    "revoga|LEI-13974-2020|LEI-9613-1998": (True, FICHA_OK),
    "revoga|LCP-130-2009|LEI-4595-1964": (True, FICHA_OK),
    "revoga|LEI-4069-1962|DEL-9832-1946": (None, "a página do Senado da Lei 4.069/1962 não traz o texto; só a ficha registra"),
    "regulamenta|LEI-12037-2009|CF:art.5": (True, "ementa: 'regulamentando o art. 5º, inciso LVIII'"),
    "regulamenta|LEI-15471-2026|CF:art.218": (True, "amplo: art. 1º 'nos termos dos arts. 218 e 219'; fundamento, não regulamentação estrita"),
    "regulamenta|LEI-11451-2007|CF:art.165": (True, "amplo: LOA 2007 'nos termos do art. 165, § 5º'; é a lei que o artigo exige"),
    "regulamenta|LEI-10837-2004|CF:art.165": (True, "amplo: LOA 2004, idem"),
    "regulamenta|LCP-129-2009|CF:art.43": (True, "ementa: 'Institui, na forma do art. 43 da Constituição Federal, a SUDECO'"),
    "regulamenta|LEI-13300-2016|CF:art.5": (True, "art. 1º: disciplina o mandado de injunção 'nos termos do inciso LXXI do art. 5º'"),
    "regulamenta|LEI-14701-2023|CF:art.231": (True, "art. 1º: 'Esta Lei regulamenta o art. 231 da Constituição Federal'"),
    "regulamenta|LEI-11350-2006|CF:art.198": (True, "ementa: 'Regulamenta o § 5º do art. 198'"),
    "regulamenta|LEI-9718-1998|CF:art.239": (True, "art. 1º: aplica-se ao PIS/PASEP de que trata o art. 239"),
    "regulamenta|LCP-96-1999|CF:art.169": (True, "ementa: 'Disciplina os limites das despesas com pessoal, na forma do art. 169'"),
    "impugna|STF:ADI 2160 MC|LEI-9957-2000": (True, "ata: 'indeferiu a medida liminar no que toca ao artigo 1º da Lei nº 9.957'"),
    "impugna|STF:ADI 6160|EST:AP:LCP-104-2017": (True, "ata: interpretação conforme à LC 89/2015 'com alterações da LC nº 104/2017'"),
    "impugna|STF:ADI 5747|EST:SP:DEC-61460-2015": (True, "a ementa trata dos Decretos estaduais 61.460/2015 e 62.411/2017"),
    "impugna|STF:ADI 6637|EST:RJ:CES-1989": (True, "arts. 100 e 101 da Constituição do RJ"),
    "impugna|STF:ADI 4532|LE": (True, "art. 30-A da Lei 9.504/1997 (julgado constitucional)"),
    "impugna|STF:ADI 3261|EST:AL:LEI-6564-2005": (False, "a Lei 6.564/2005 revogou o dispositivo impugnado; não é o objeto"),
    "impugna|STF:ADI 5237|EST:MS:LEI-4572-2014": (True, "ementa: 'Lei 4.572/2014, do Estado de Mato Grosso do Sul' (não conhecida)"),
    "impugna|STF:ADI 1879 MC|EST:RO:LEI-657-1996": (True, "Lei 657/1996 de RO, crimes de responsabilidade"),
    "impugna|STF:ADI 916 MC|EST:MT:LEI-6209-1993": (True, "Lei 6.209/1993 de MT"),
    "impugna|STF:ADI 2535 MC|EST:MT:LEI-7478-2001": (True, "§ 2º do art. 37 da Lei 7.478/2001 de MT"),
    "anula|STF:ADI 1893|EST:RJ:LEI-2702-1997": (True, ATA_OK),
    "anula|STF:ADI 4396|EST:RO:EMC-67-2009": (True, ATA_OK),
    "anula|STF:ADI 3576|EST:RS:LEI-12223-2005": (True, ATA_OK),
    "anula|STF:ADI 7229|EST:AC:EMC-53-2019": (True, ATA_OK),
    "anula|STF:ADI 1193|EST:AM:LCP-6-1991": (True, ATA_OK),
    "anula|STF:ADI 2966|EST:RO:EMC-29-2002": (True, ATA_OK),
    "anula|STF:ADI 7278|EST:GO:LCP-25-1998": (True, ATA_OK),
    "anula|STF:ADI 7010|EST:RJ:LEI-9078": (True, ATA_OK),
    "anula|STF:ADI 6911|EST:AL:LCP-50-2019": (True, "inconstitucional sem pronúncia de nulidade (arts. 8º e 14), contado como anula"),
    "anula|STF:ADI 624|EST:PI:LEI-4256-1988": (True, ATA_OK),
    "suspende|STF:ADI 7694 MC-Ref|EST:RO:LEI-5621-2023": (True, ATA_OK),
    "suspende|STF:ADI 2381 MC|EST:RS:LEI-11375-1999": (True, ATA_OK),
    "suspende|STF:ADI 4075 MC|EST:SC:LCP-399-2007": (True, ATA_OK),
    "suspende|STF:ADI 2322 MC|EST:AL:LEI-6145-2000": (True, ATA_OK),
    "suspende|STF:ADI 2400 MC|EST:SC:LEI-11619-2000": (True, ATA_OK),
    "suspende|STF:ADI 330 MC|EST:RS:NI:ADI 330 MC": (True, "art. 257 da Constituição do RS; o índice não traz a norma e o nó ficou sem identificação"),
    "suspende|STF:ADI 893 MC|EST:PR:LEI-10331-1991": (True, "Lei 10.331 do PR; o índice dá o ano 1991, a ata diz 09.06.1993"),
    "suspende|STF:ADI 7937 MC-Ref|EST:PE:NI:ADI 7937 MC-Ref": (True, "EC estadual 68/2025 de PE; nó sem identificação"),
    "suspende|STF:ADI 3211 MC|EST:RN:LCP-174-2000": (True, ATA_OK),
    "suspende|STF:ADI 2379 MC|EST:MG:LEI-13724-2000": (True, ATA_OK),
    "conforme|STF:ADPF 597|EST:AM:LEI-2350-1995": (True, ATA_OK),
    "conforme|STF:ADI 7042|LEI-8429-1992": (True, ATA_OK),
    "conforme|STF:ADI 7820|EST:AM:LEI-3510-2010": (True, ATA_OK),
    "conforme|STF:ADI 6053|LEI-13327-2016": (True, ATA_OK),
    "conforme|STF:ADI 5977|EST:SP:LEI-16784-2018": (True, ATA_OK),
    "conforme|STF:ADI 5583|LEI-9250-1995": (True, ATA_OK),
    "conforme|STF:ADI 6331|EST:PE:CES-1989": (True, ATA_OK),
    "conforme|STF:ADI 4233|EST:BA:LEI-8210-2002": (False, "a interpretação conforme é dada à Lei 11.470/2009; a 8.210/2002 é só marco temporal"),
    "conforme|STF:ADI 5451|EST:CE:LEI-15911-2015": (True, ATA_OK),
    "conforme|STF:ADI 7192|LEI-14344-2022": (True, ATA_OK),
    "nao-recepciona|STF:ADPF 926|EST:MG:LEI-9547-1987": (True, ATA_OK),
    "nao-recepciona|STF:ADPF 912|EST:PA:LEI-5387-1987": (True, ATA_OK),
    "nao-recepciona|STF:ADPF 836|EST:RR:RES-11-1992": (True, "Regimento Interno da ALE-RR (Resolução 11/1992, única norma estadual do índice)"),
    "nao-recepciona|STF:ADPF 819|EST:MT:LCP-43-1996": (True, ATA_OK),
    "nao-recepciona|STF:ADPF 590|EST:PA:LEI-5360-1986": (True, ATA_OK),
    "nao-recepciona|STF:ADPF 975|MUN:CE:LEI-405-1984": (True, ATA_OK),
    "nao-recepciona|STF:ADPF 962|EST:PA:LEI-4655-1976": (True, ATA_OK),
    "nao-recepciona|STF:ADPF 819|EST:MT:LCP-23-1992": (True, ATA_OK),
    "nao-recepciona|STF:ADPF 281|EST:PR:LEI-7784-1983": (True, ATA_OK),
    "nao-recepciona|STF:ADPF 368|MUN:CE:LEI-27-1985": (True, ATA_OK),
    "parametro|STF:ADI 5628|CF:art.159": (True, "ementa: 'inconstitucional por afronta ao art. 159, III, da CF'"),
    "parametro|STF:ADI 189|CF:art.107": (None, "o índice cita; ementa e ata não nomeiam o art. 107 (só o inteiro teor diria)"),
    "parametro|STF:ADI 686 MC|CF:art.163": (None, "o índice cita; ementa e ata não nomeiam"),
    "parametro|STF:ADI 6303|CF:art.150": (None, "o índice cita; ementa e ata não nomeiam"),
    "parametro|STF:ADI 1901 MC|CF:art.22": (True, "ementa: 'competência privativa da União (art. 22, I)'"),
    "parametro|STF:ADI 1864|CF:art.48": (None, "o índice cita; ementa e ata não nomeiam"),
    "parametro|STF:ADI 4545|CF:art.201": (None, "o índice cita; ementa e ata não nomeiam"),
    "parametro|STF:ADI 301|CF:art.39": (True, "ementa: 'alegação de ofensa aos artigos 37, XIII, e 39, § 1º' (prejudicado quanto ao 39)"),
    "parametro|STF:ADI 4156|CF:art.103": (False, "art. 103, IX é a legitimidade para propor a ação, não parâmetro (marcado processual)"),
    "parametro|STF:ADI 6123|CF:art.136": (False, "o art. 136 da ementa é da Lei estadual 16.559/2019; o índice o lista na CF"),
}


# ---------------------------------------------------------------- saída

ROMANOS = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"),
           (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def romano(n: int) -> str:
    out = ""
    for v, s in ROMANOS:
        while n >= v:
            out += s
            n -= v
    return out


def primeiro_nivel(texto: str) -> list[str]:
    """Do índice ("ART-00061 PAR-00001 INC-00002 LET-A ART-00022 INC-00001") os dispositivos de primeiro
    nível sob cada artigo: art.61/par.1, art.22/inc.I. O inciso que vem depois de um parágrafo é dele."""
    out, art, sob_par = [], None, False
    for tok in texto.split():
        if (m := re.fullmatch(r"ART-(\d+)([A-Z]?)", tok)):
            art, sob_par = f"art.{int(m[1])}" + (f"-{m[2]}" if m[2] else ""), False
        elif art and (m := re.fullmatch(r"PAR-(\d+|[ÚU]NICO)", tok)):
            out.append(f"{art}/par." + (str(int(m[1])) if m[1].isdigit() else "unico"))
            sob_par = True
        elif art and not sob_par and (m := re.fullmatch(r"INC-(\d+)", tok)):
            out.append(f"{art}/inc.{romano(int(m[1]))}")
    return out


def escrever(nome: str, cab: list[str], linhas) -> int:
    n = 0
    with open(SAIDA / nome, "w", encoding="utf-8") as f:
        f.write("\t".join(cab) + "\n")
        for l in linhas:
            f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in l) + "\n")
            n += 1
    return n


def fmt(x: float, k: int = 4) -> str:
    return "" if x != x else f"{x:.{k}f}"


def escrever_grafo() -> None:
    for (o, d, _) in G.arestas:
        assert o in G.nos and d in G.nos, (o, d)
    escrever("nodes.tsv", ["id", "esfera", "uf", "especie", "label", "ano", "situacao"],
             ([i, n["esfera"], n["uf"], n["especie"], n["label"], n["ano"], n["situacao"]] for i, n in sorted(G.nos.items())))
    escrever("edges.tsv", ["origem", "destino", "tipo", "peso", "fonte", "evidencia"],
             ([o, d, tp, v[0], ";".join(sorted(v[1])), v[2][:160]] for (o, d, tp), v in sorted(G.arestas.items())))


def por_tipo(tipo: str) -> list[tuple[str, str, int]]:
    return [(o, d, v[0]) for (o, d, tp), v in G.arestas.items() if tp == tipo]


def eh_lei(i: str) -> bool:
    return G.nos.get(i, {}).get("esfera") == "federal"


def analise_a(rem: Remissoes, stf: STF, params: dict, emendas: dict, falhas_art: collections.Counter):
    """Artigos da CF/ADCT: citados, regulamentados, emendados, parâmetro para derrubar normas."""
    leis_citam = collections.defaultdict(set)
    for (alvo, end), leis in rem.cf_disp.items():
        leis_citam[artigo(alvo, end)] |= leis
    regulam = collections.defaultdict(set)
    for o, d, _ in por_tipo("regulamenta"):
        if eh_lei(o):
            regulam[d].add(o)
    derruba_sub = collections.defaultdict(set)  # artigo -> {(decisão, esfera, uf)}
    na_ementa = collections.defaultdict(set)
    derruba_fed = collections.defaultdict(set)
    decisoes_sub = {}
    for s, d, esfera, uf, _ in stf.derrubadas:
        decisoes_sub.setdefault(s, set()).add((esfera, uf))
    for o, d, _ in por_tipo("anula") + por_tipo("suspende") + por_tipo("nao-recepciona"):
        if eh_lei(d):
            for art in params.get(o, []):
                derruba_fed[art].add(o)
    for s, alvos in decisoes_sub.items():
        for art in params.get(s, []):
            for esfera, uf in alvos:
                derruba_sub[art].add((s, esfera, uf))
            if (s, art) in stf.param_ementa:
                na_ementa[art].add(s)
    todos_param = collections.Counter(art for arts in params.values() for art in arts)
    linhas = []
    for i, n in G.nos.items():
        if n["esfera"] != "constitucional" or ":" not in i:
            continue
        sub = derruba_sub.get(i, set())
        decs = {s for s, _, _ in sub}
        por_esf = collections.Counter(esf for s, esf in {(s, esf) for s, esf, _ in sub})
        ufs = collections.Counter(uf for _, uf in {(s, uf) for s, _, uf in sub})
        linhas.append([i, n["situacao"], rem.cf_rem.get(i, 0), len(leis_citam.get(i, ())), len(regulam.get(i, ())),
                       len(emendas.get(i, ())), todos_param.get(i, 0), len(decs), len(na_ementa.get(i, ())), por_esf["estadual"], por_esf["distrital"],
                       por_esf["municipal"], len(derruba_fed.get(i, ())), falhas_art.get(i, 0),
                       " ".join(f"{u}:{k}" for u, k in sorted(ufs.items(), key=lambda x: (-x[1], x[0]))[:6]),
                       "processual" if i in PROCESSUAIS else ""])
    linhas.sort(key=lambda l: (-l[7], -l[2], l[0]))
    escrever("cf_artigos.tsv", ["artigo", "situacao", "remissoes_de_leis", "leis_que_citam", "leis_que_regulamentam",
                                "emendas", "decisoes_stf_parametro", "decisoes_derrubam_subnacional",
                                "derrubam_subnacional_nomeado_na_ementa", "estadual", "distrital",
                                "municipal", "decisoes_derrubam_federal", "falhas_de_remissao", "ufs", "nota"], linhas)
    # por UF e artigo; e por dispositivo de primeiro nível (art. 61, § 1º; art. 22, I)
    por_uf = collections.Counter()
    por_disp = collections.Counter()
    for s, alvos in decisoes_sub.items():
        ufs = {uf for _, uf in alvos}
        for art in params.get(s, []):
            if art in PROCESSUAIS:
                continue
            for uf in ufs - {""}:
                por_uf[(uf, art)] += 1
        for x in stf.param_disp.get(s, []):
            por_disp[x] += 1
    tot_uf = collections.Counter()
    for s, alvos in decisoes_sub.items():
        for uf in {uf for _, uf in alvos}:
            tot_uf[uf] += 1
    escrever("cf_parametro_uf.tsv", ["uf", "artigo", "decisoes", "decisoes_da_uf", "parcela"],
             ([uf, art, k, tot_uf[uf], fmt(k / tot_uf[uf], 3)] for (uf, art), k in
              sorted(por_uf.items(), key=lambda x: (x[0][0], -x[1], x[0][1]))))
    escrever("cf_parametro_dispositivo.tsv", ["dispositivo", "decisoes_derrubam_subnacional", "parcela"],
             ([x, k, fmt(k / len(decisoes_sub), 3)] for x, k in sorted(por_disp.items(), key=lambda x: (-x[1], x[0]))))
    return linhas, por_uf, por_disp, decisoes_sub, tot_uf, leis_citam, regulam


def analise_b(stf: STF, params: dict, decisoes_sub: dict, tjs: list[dict]):
    impugnadas = collections.defaultdict(set)
    for o, d, _ in por_tipo("impugna"):
        n = G.nos[d]
        if n["esfera"] in ("estadual", "distrital", "municipal") and o.startswith("STF:"):
            impugnadas[n["uf"]].add(d)
    derrub = collections.defaultdict(lambda: collections.defaultdict(set))
    for s, d, esfera, uf, _ in stf.derrubadas:
        derrub[uf][esfera].add(d)
        derrub[uf]["decisoes"].add(s)
        derrub[uf]["processos"].add(" ".join(G.nos[s]["label"].split()[:2]))
    total = sum(len(v["decisoes"]) for v in derrub.values())
    tj = {r["uf"]: r for r in tjs}
    linhas = []
    for uf in UFS:
        v = derrub.get(uf, {})
        params_uf = collections.Counter(a for s in v.get("decisoes", ()) for a in params.get(s, []) if a not in PROCESSUAIS)
        procs = len(stf.impugnadas.get(uf, ()))
        r = tj.get(uf, {})
        linhas.append([uf, procs, len(impugnadas.get(uf, ())), len(v.get("decisoes", ())), len(v.get("processos", ())),
                       len(v.get("estadual", ())), len(v.get("distrital", ())), len(v.get("municipal", ())),
                       fmt(len(v.get("decisoes", ())) / total, 3) if total else "",
                       fmt(len(v.get("processos", ())) / procs, 3) if procs else "",
                       " ".join(f"{a.replace('CF:', '')}:{k}" for a, k in sorted(params_uf.items(), key=lambda x: (-x[1], x[0]))[:5]),
                       r.get("adis", ""), r.get("procedentes", ""), r.get("parcialmente", "")])
    linhas.sort(key=lambda l: (-l[3], l[0]))
    escrever("federalismo_uf.tsv", ["uf", "processos_stf_com_norma_da_uf", "normas_da_uf_no_indice", "decisoes_que_derrubam",
                                    "processos_que_derrubam", "normas_estaduais_derrubadas", "normas_distritais_derrubadas",
                                    "normas_municipais_derrubadas", "parcela_nacional", "taxa_processos_que_derrubam",
                                    "parametros_principais", "tj_adis", "tj_procedentes", "tj_parcialmente"], linhas)
    return linhas


def cobre(a: str, b: str) -> bool:
    """Um endereço alcança o outro (igual, ancestral abaixo do artigo, ou descendente)."""
    art = a.split("/")[0]
    return a == b or b.startswith(a + "/") or (a.startswith(b + "/") and b != art)


def analise_c(textos: dict, rem: Remissoes, reg_ementa: dict, regula_ficha: dict, stf: STF):
    citados = collections.defaultdict(lambda: collections.defaultdict(set))  # norma -> end -> leis
    for (alvo, end), leis in rem.cf_disp.items():
        citados[alvo][end] |= leis
    for fonte in (reg_ementa, rem.cf_reg, regula_ficha):
        for (alvo, end), leis in fonte.items():
            citados[alvo][end] |= leis
    regulam_art = collections.defaultdict(set)
    for o, d, _ in por_tipo("regulamenta"):
        if eh_lei(o):
            regulam_art[d].add(o)
    lista_ado = ados(stf)
    ado_disp = collections.defaultdict(list)  # (norma, end) -> ADOs procedentes cuja decisão o nomeia
    for x in lista_ado:
        if x["resultado"] == "procedente":
            for r in x["decisao"]:
                norma, end = r.split(":", 1)
                ado_disp[(norma, end)].append(x["processo"])
    linhas, reserva = [], []
    for norma in CONSTITUCIONAIS:
        for end, (sit, texto) in textos[norma].items():
            limpo = e.NOTA.sub(" ", texto)
            m = RESERVA.search(limpo)
            if sit != "V" or not m or NAO_FEDERAL.search(limpo):
                continue
            reserva.append((norma, end))
            leis = sorted({l for x, ls in citados[norma].items() if cobre(end, x) for l in ls})
            art = artigo(norma, end)
            art_citam = len({l for x, ls in citados[norma].items() if x.split("/")[0] == end.split("/")[0] for l in ls})
            ado = sorted({p for (n2, e2), ps in ado_disp.items() if n2 == norma and cobre(end, e2) for p in ps})
            if leis:
                continue
            linhas.append([f"{norma}:{end}", m[0], len(regulam_art.get(art, ())), art_citam,
                           "sem-lei-no-artigo" if not art_citam and not regulam_art.get(art) else "artigo-citado",
                           " ".join(ado), limpo[:260]])
    linhas.sort(key=lambda l: (l[0].split(":")[0], [int(x) if x.isdigit() else x for x in re.findall(r"\d+|\D+", l[0])]))
    escrever("sem_lei.tsv", ["dispositivo", "expressao", "leis_regulam_artigo", "leis_citam_artigo", "classe", "ado_procedente",
                             "texto"], linhas)
    # ADOs: o dispositivo que a decisão diz faltar regulamentar, e o que o método acha dele
    sem = {l[0] for l in linhas}
    ado_linhas = []
    for x in lista_ado:
        disp = x["decisao"]
        estado = []
        for r in disp:
            norma, end = r.split(":", 1)
            leis = sorted({l for y, ls in citados[norma].items() if cobre(end, y) for l in ls})
            na_reserva = any(n2 == norma and cobre(end, e2) for n2, e2 in reserva)
            no_sem = any(x.split(":")[0] == norma and cobre(end, x.split(":", 1)[1]) and ("/" in end or x == r) for x in sem)
            estado.append(f"{r}[reserva={'S' if na_reserva else 'N'},sem_lei={'S' if no_sem else 'N'},leis={len(leis)}"
                          + (f":{','.join(leis[:3])}" if leis else "") + "]")
        ado_linhas.append([x["processo"], x["data"], x["resultado"], " ".join(estado),
                           " ".join(a.replace("CF:", "") for a in x["indice"][:12]), x["trecho"][:300]])
    escrever("ado.tsv", ["processo", "data", "resultado", "dispositivos_na_decisao", "indice_cf", "decisao"], ado_linhas)
    amostra = random.Random(15).sample(linhas, 15)
    am = []
    for l in amostra:
        veredito, nota = AMOSTRA_C.get(l[0], ("", ""))
        am.append([l[0], l[4], veredito, nota, l[6][:200]])
    escrever("sem_lei_amostra.tsv", ["dispositivo", "classe", "veredito", "nota", "texto"], am)
    return linhas, reserva, ado_linhas, am


def grafo_leis():
    saida = collections.defaultdict(set)
    for o, d, _ in por_tipo("cita"):
        if eh_lei(o) and eh_lei(d):
            saida[o].add(d)
    nos = sorted(i for i, n in G.nos.items() if n["esfera"] == "federal")
    return nos, {k: sorted(v) for k, v in saida.items()}


def analise_d(rem: Remissoes, falhas_lei: collections.Counter):
    nos, saida = grafo_leis()
    pr = pagerank(nos, saida)
    entrada = collections.Counter(d for ds in saida.values() for d in ds)
    linhas = [[i, G.nos[i]["label"], G.nos[i]["situacao"], entrada[i], rem.recebidas.get(i, 0), f"{pr[i] * len(nos):.3f}",
               len(saida.get(i, ()))] for i in nos]
    linhas.sort(key=lambda l: (-float(l[5]), l[0]))
    escrever("centralidade.tsv", ["norma", "label", "situacao", "leis_que_citam", "remissoes_recebidas",
                                  "pagerank_x_n", "leis_citadas"], linhas[:500])
    comps = sorted((c for c in tarjan(nos, saida) if len(c) > 1), key=lambda c: (-len(c), c))
    cl = []
    for k, c in enumerate(comps, 1):
        dentro = sum(1 for o in c for d in saida.get(o, ()) if d in set(c))
        cl.append([k, len(c), dentro, " ".join(sorted(c, key=lambda x: -pr[x])[:40]) + (" …" if len(c) > 40 else "")])
    escrever("componentes.tsv", ["componente", "leis", "arestas_internas", "membros_por_pagerank"], cl)
    rv = []
    for i in nos:
        if G.nos[i]["situacao"] != "V" or not rem.recebidas.get(i):
            continue
        citantes = sorted(rem.citantes[i])
        rv.append([i, G.nos[i]["label"], rem.recebidas[i], len(citantes), " ".join(citantes[:8])])
    rv.sort(key=lambda l: (-l[2], l[0]))
    escrever("revogacao.tsv", ["norma", "label", "remissoes_que_quebrariam", "normas_que_citam", "exemplos"], rv[:500])
    return linhas, comps, rv, pr, saida


def analise_e(rem: Remissoes, falhas_lei, falhas_art, emendas, params, cf_linhas):
    derrubados = collections.Counter()
    decididos = collections.Counter()
    for tipo in ("anula", "suspende", "nao-recepciona", "conforme"):
        for o, d, w in por_tipo(tipo):
            if eh_lei(d) and o.startswith("STF:"):
                decididos[d] += w
                if tipo != "conforme":
                    derrubados[d] += w
    leis = sorted(i for i in rem.por_lei if eh_lei(i) and G.nos[i]["situacao"] == "V" and rem.por_lei[i] >= 10)
    taxa = [falhas_lei.get(i, 0) / rem.por_lei[i] for i in leis]
    arts = sorted(l[0] for l in cf_linhas if l[0].startswith("CF:") and l[0] not in PROCESSUAIS)
    linha = {l[0]: l for l in cf_linhas}
    ecs = [len(emendas.get(a, ())) for a in arts]
    citados = [a for a in arts if linha[a][2] >= 5]
    testes = [
        ("leis: dispositivos derrubados pelo STF x falhas de remissão por remissão", f"{len(leis)} leis vigentes com 10+ remissões",
         [derrubados.get(i, 0) for i in leis], taxa),
        ("leis: decisões do STF (inclui interpretação conforme) x falhas por remissão", f"{len(leis)} leis vigentes com 10+ remissões",
         [decididos.get(i, 0) for i in leis], taxa),
        ("leis: tem dispositivo derrubado (0/1) x falhas por remissão", f"{len(leis)} leis vigentes com 10+ remissões",
         [1 if derrubados.get(i) else 0 for i in leis], taxa),
        ("artigos da CF: emendas x remissões quebradas que recebem", f"{len(arts)} artigos", ecs, [falhas_art.get(a, 0) for a in arts]),
        ("artigos da CF: emendas x remissões quebradas por remissão recebida", f"{len(citados)} artigos com 5+ remissões",
         [len(emendas.get(a, ())) for a in citados], [falhas_art.get(a, 0) / linha[a][2] for a in citados]),
        ("artigos da CF: emendas x remissões recebidas (controle)", f"{len(arts)} artigos", ecs, [linha[a][2] for a in arts]),
        ("artigos da CF: emendas x decisões que derrubam norma estadual/municipal", f"{len(arts)} artigos", ecs,
         [linha[a][7] for a in arts]),
    ]
    out = []
    for k, (nome, n, x, y) in enumerate(testes):
        rho, p = spearman_perm(x, y, semente=k + 1)
        out.append([nome, n, fmt(rho, 3), fmt(p, 4)])
    ph = holm([float(l[3]) for l in out])
    for l, h in zip(out, ph):
        l.append(fmt(h, 4))
    escrever("correlacoes.tsv", ["teste", "amostra", "spearman_rho", "p_permutacao_1999", "p_holm"], out)
    medias = {}
    com = [falhas_lei.get(i, 0) / rem.por_lei[i] for i in leis if derrubados.get(i)]
    sem = [falhas_lei.get(i, 0) / rem.por_lei[i] for i in leis if not derrubados.get(i)]
    medias["leis_com_derrubado"] = (len(com), sum(com) / len(com) if com else float("nan"))
    medias["leis_sem_derrubado"] = (len(sem), sum(sem) / len(sem) if sem else float("nan"))
    return out, medias


TIPOS_AMOSTRA = ["cita", "altera", "revoga", "regulamenta", "impugna", "anula", "suspende", "conforme", "nao-recepciona",
                 "parametro"]


def html_texto(i: str) -> str:
    p = FONTES / f"{i}.html" if i in NUCLEO else FONTES / "todas" / f"{i}.html"
    return " ".join(e.linhas(p)) if p.exists() else ""


def t_ficha(i: str) -> str:
    """CC -> LEI-10406-2002."""
    if i not in NOME_NUCLEO:
        return i
    return next(f"{n['sigla']}-{n['numero']}-{n['ano']}" for n in INVENTARIO if ID_NUCLEO.get(n["senado"]) == i)


def checagem(tipo: str, o: str, d: str, ev: str, stf: STF) -> str:
    """Conferência automática, que ajuda a manual: a evidência aparece na fonte primária?"""
    if tipo in ("altera", "revoga") and eh_lei(o) and eh_lei(d):
        m = re.match(r"\w+-(\d+)-\d+", t_ficha(d))
        txt = html_texto(o)
        return "texto da norma posterior cita o alvo: " + ("S" if m and re.search(r"(?<![\d.])" + re.escape(milhar(m[1])) + r"(?!\d)", txt) else "N")
    if o.startswith("STF:") and tipo in ("impugna", "parametro"):
        a = stf.por_titulo[o[4:]]
        txt = texto_acordao(a)
        if tipo == "parametro":
            n = re.match(r"\w+:art\.(\d+)", d)[1]
            achou = re.search(rf"\bart(?:igo)?s?\.?\s*{n}\b", txt, re.I) is not None
            return "artigo na ementa/ata: " + ("S" if achou else "N")
        m = re.search(r"-(\d+)(?:-\d{4})?$", d)
        return "número na ementa/ata: " + ("S" if m and numero_no_texto(m[1], txt) else "N")
    return ""


def amostra_arestas(stf: STF) -> list[list]:
    out = []
    for tipo in TIPOS_AMOSTRA:
        todas = sorted((o, d) for (o, d, tp) in G.arestas if tp == tipo and not o.startswith("TJ:"))
        for o, d in random.Random(tipo).sample(todas, min(10, len(todas))):
            v = G.arestas[(o, d, tipo)]
            ok, nota = CONFERIDAS.get(f"{tipo}|{o}|{d}", ("", ""))
            out.append([tipo, o, d, v[0], ";".join(sorted(v[1]))[:120], checagem(tipo, o, d, v[2], stf),
                        {"": "", None: "nao-verificavel", True: "certa", False: "errada"}[ok], nota, v[2][:240]])
    escrever("amostra_arestas.tsv", ["tipo", "origem", "destino", "peso", "fonte", "checagem_automatica", "veredito",
                                     "nota", "evidencia"], out)
    return out


def site(cf_linhas, por_uf, fed_linhas, cent, pr, saida, rem, tjs, resumo_num) -> None:
    arts = [l[0] for l in sorted(cf_linhas, key=lambda l: (-l[7], l[0])) if l[0] not in PROCESSUAIS][:8]
    arts += [l[0] for l in sorted(cf_linhas, key=lambda l: (-l[3], l[0])) if l[0] not in arts and l[0] not in PROCESSUAIS][:4]
    leis = [l[0] for l in cent if l[0] not in CONSTITUCIONAIS][:10]
    linha_cf = {l[0]: l for l in cf_linhas}
    fed = {l[0]: l for l in fed_linhas}
    tj = {r["uf"]: r for r in tjs}
    nos = []
    for a in arts:
        l = linha_cf[a]
        nos.append(dict(id=a, tipo="cf", label=G.nos[a]["label"].replace("CF ", "CF, ").replace("ADCT ", "ADCT, "),
                        leis_citam=l[3], regulam=l[4], emendas=l[5], derrubam=l[7]))
    for i in leis:
        nos.append(dict(id=i, tipo="lei", label=G.nos[i]["label"], citada_por=len([1 for o in saida if i in saida[o]]),
                        pagerank=round(pr[i] * len(pr), 1)))
    for uf in UFS:
        f = fed[uf]
        nos.append(dict(id=f"UF:{uf}", tipo="uf", label=uf, stf_derrubam=f[3], normas_estaduais=f[5], normas_distritais=f[6],
                        normas_municipais=f[7], tj_adis=int(tj[uf]["adis"]) if tj.get(uf, {}).get("adis") else None))
    arestas = []
    for (uf, a), k in sorted(por_uf.items()):
        if a in arts:
            arestas.append(dict(de=f"UF:{uf}", para=a, tipo="derrubada-com-parametro", n=k))
    pesos = collections.Counter()
    for (o, d, tp), v in G.arestas.items():
        if o in leis and (d in arts or d in leis) and tp in ("cita", "regulamenta"):
            pesos[(o, d, tp)] += v[0]
    for (o, d, tp), k in sorted(pesos.items()):
        arestas.append(dict(de=o, para=d, tipo=tp, n=k))
    dados = dict(fonte="direito/resultados/grafo (scripts/grafo.py)", numeros=resumo_num, nos=nos, arestas=arestas)
    txt = json.dumps(dados, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    assert len(txt.encode()) < 40_000, len(txt.encode())
    (SAIDA / "site.json").write_text(txt + "\n", encoding="utf-8")


def main() -> None:
    t0 = time.time()
    SAIDA.mkdir(parents=True, exist_ok=True)
    ficha_no, anos = nos_federais()
    textos = nos_constitucionais()
    rem = remissoes()
    rem.regulamenta()
    fora = fichas(ficha_no)
    emendas, regula_ficha = fichas_constituicao()
    reg_ementa = ementas(anos)
    stf = STF()
    stf.impugna()
    stf.efeitos_federais()
    stf.efeitos_subnacionais()
    params = stf.parametros()
    tjs = tribunais_de_justica()
    falhas_lei, falhas_art = falhas()
    escrever_grafo()
    cf_linhas, por_uf, por_disp, decisoes_sub, tot_uf, leis_citam, regulam = analise_a(rem, stf, params, emendas, falhas_art)
    fed_linhas = analise_b(stf, params, decisoes_sub, tjs)
    sem_linhas, reserva, ado_linhas, am = analise_c(textos, rem, reg_ementa, regula_ficha, stf)
    cent, comps, rv, pr, saida = analise_d(rem, falhas_lei)
    corr, medias = analise_e(rem, falhas_lei, falhas_art, emendas, params, cf_linhas)
    amostra = amostra_arestas(stf)
    tipos = collections.Counter(tp for (_, _, tp) in G.arestas)
    esferas = collections.Counter(n["esfera"] for n in G.nos.values())
    num = dict(nos=len(G.nos), arestas=len(G.arestas), por_tipo=dict(sorted(tipos.items())), por_esfera=dict(sorted(esferas.items())),
               decisoes_stf_derrubam_subnacional=len(decisoes_sub), dispositivos_com_reserva=len(reserva),
               sem_lei=len(sem_linhas))
    site(cf_linhas, por_uf, fed_linhas, cent, pr, saida, rem, tjs, num)
    ctx = dict(num=num, cf=cf_linhas, por_uf=por_uf, por_disp=por_disp, tot_uf=tot_uf, fed=fed_linhas, sem=sem_linhas,
               reserva=reserva, ado=ado_linhas, am=am, cent=cent, comps=comps, rv=rv, corr=corr, medias=medias,
               amostra=amostra, stf=stf, fora=fora, tjs=tjs, decisoes_sub=decisoes_sub, tempo=time.time() - t0)
    resumo(ctx)
    print(json.dumps(num, ensure_ascii=False))
    print(f"{time.time() - t0:.1f} s")


def resumo(ctx: dict) -> None:  # noqa: C901
    n, cf, fed = ctx["num"], ctx["cf"], ctx["fed"]
    cfs = [l for l in cf if l[0] not in PROCESSUAIS]
    top = lambda k, m=8: ", ".join(f"{l[0]} ({l[k]})" for l in sorted(cfs, key=lambda l: (-l[k], l[0]))[:m])  # noqa: E731
    disp = ", ".join(f"{d} ({k})" for d, k in sorted(ctx["por_disp"].items(), key=lambda x: (-x[1], x[0]))
                     if not d.startswith(("CF:art.102/", "CF:art.103/")))
    disp = ", ".join(disp.split(", ")[:8])
    ver = collections.defaultdict(collections.Counter)
    for l in ctx["amostra"]:
        ver[l[0]][l[6]] += 1
    am = collections.Counter(l[2] for l in ctx["am"])
    ado_ok = [l for l in ctx["sem"] if l[5]]
    proc = [l for l in ctx["ado"] if l[2] == "procedente"]
    r = ctx["stf"].resolvidas
    linhas = [
        "# O grafo das normas", "",
        "Gerado por `scripts/grafo.py` (Python, só biblioteca padrão, determinístico). Liga a Constituição e o ADCT "
        "(por artigo), as emendas, as leis federais (LEI, LCP, DEL), as normas estaduais, distritais e municipais "
        "que o STF julgou, as decisões do STF e os Tribunais de Justiça (agregados por estado).", "",
        f"**{milhar(str(n['nos']))} nós e {milhar(str(n['arestas']))} arestas.** Por tipo: "
        + ", ".join(f"{k} {milhar(str(v))}" for k, v in n["por_tipo"].items()) + ". Por esfera: "
        + ", ".join(f"{k} {milhar(str(v))}" for k, v in n["por_esfera"].items()) + ".", "",
        "## Fontes de cada aresta", "",
        "| tipo | de onde vem |", "|---|---|",
        "| cita | linhas `R` de `lean/dados/*.tsv`, `dados/nucleo/` e `dados/todas/` (remissões extraídas do texto) |",
        "| altera, revoga | `vides` da ficha do Senado (`.fontes/todas/<ID>.json`; da CF e do ADCT, `.fontes/CF.json` e `ADCT.json`) |",
        "| regulamenta | ementa (`inventario.json`), cláusula de objeto do texto ('Esta Lei regulamenta...') ou ficha da CF |",
        "| impugna | índice de legislação do acórdão (`.fontes/stf/acordaos.jsonl`), só se a norma é nomeada na ementa ou na ata |",
        "| anula, suspende, conforme, nao-recepciona | `lean/dados/stf/decisoes.tsv` e `resultados/stf-estados-municipios.tsv` |",
        "| parametro | artigos da CF/ADCT de 1988 no índice do acórdão |",
        "| impugna, anula (TJ → UF) | `resultados/tj-adi.tsv` (7 de 27 tribunais) |", "",
        "## (a) Artigos da Constituição", "",
        f"- Mais citados por leis federais (remissões): {top(2)}. São os artigos do orçamento: as leis de diretrizes "
        "orçamentárias citam os arts. 165 a 169 centenas de vezes.",
        f"- Mais regulamentados (leis distintas): {top(4)}.",
        f"- Mais usados como parâmetro em decisões que derrubaram norma estadual, distrital ou municipal: {top(7)}. "
        f"Só com o artigo também nomeado na ementa ou na ata: {top(8)}.",
        f"- Por dispositivo: {disp}.",
        "- O art. 22 (competência privativa da União) é o parâmetro mais usado para derrubar norma local e quase não é "
        "citado por lei federal (4 leis): o artigo vive no controle de constitucionalidade, não na legislação. Os arts. "
        "102 e 103 aparecem no índice por serem do processo (cabimento, legitimidade) e ficam marcados `processual`.",
        "- Detalhe por UF em `cf_parametro_uf.tsv`; por dispositivo de primeiro nível em `cf_parametro_dispositivo.tsv`.", "",
        "## (b) Federalismo por UF", "",
        f"{milhar(str(n['decisoes_stf_derrubam_subnacional']))} decisões do STF derrubaram (anularam, suspenderam ou não recepcionaram) "
        "norma estadual, distrital ou municipal. Normalizamos pelo número de processos do STF com norma da UF no índice "
        "(`taxa_processos_que_derrubam`), não pela população: não há fonte de população no repositório.", "",
        "| UF | decisões que derrubam | processos com norma da UF | taxa | parâmetros principais |", "|---|--:|--:|--:|---|",
    ] + [f"| {l[0]} | {l[3]} | {l[1]} | {l[9]} | {l[10]} |" for l in fed] + [
        "", "Os TJs só respondem para 7 estados (AC, AL, AM, AP, BA, CE, DF): 1.059 ADIs. Nos sete, o TJ julga mais "
        "ADIs que o STF derruba normas da UF (BA: 428 contra 48), mas o DataJud não diz qual lei foi impugnada.", "",
        "## (c) Dispositivos constitucionais sem lei", "",
        f"{n['dispositivos_com_reserva']} dispositivos vigentes da CF e do ADCT pedem lei federal ('na forma da lei', "
        f"'lei complementar disporá' etc.). {n['sem_lei']} não têm lei no corpus que os cite ou regulamente (no próprio "
        "dispositivo, num filho ou num pai abaixo do artigo), pela ementa, pelo texto ou pela ficha da CF. "
        f"{sum(1 for l in ctx['sem'] if l[4] == 'sem-lei-no-artigo')} deles estão em artigos que nenhuma lei cita.", "",
        f"**Precisão da amostra de 15 (`sem_lei_amostra.tsv`): {am['omissao']} de 15** são omissão de fato; "
        f"{am['regulada']} têm lei que o extrator não liga ao dispositivo (lei anterior a 1988, lei que cita só o artigo, "
        f"lei que não cita a CF); {am['nao-se-aplica']} não pedem lei federal nova. A lista é um ponto de partida, não um "
        "rol de omissões.", "",
        f"Confirmados por ADO procedente ({len(proc)} ADOs procedentes em `ado.tsv`): "
        + ", ".join(f"{l[0]} ({l[5]})" for l in ado_ok) + ". As outras ADOs procedentes ou citam dispositivo "
        "sem expressão de reserva (ADCT art. 91, CF art. 144, § 9º), ou o dispositivo tem lei no corpus que regula outra "
        "parte dele (art. 7º, XI: a Lei 10.101/2000 regula a participação nos lucros, não na gestão, que a ADO 85 julgou "
        "omissa; art. 153, VII: o imposto sobre grandes fortunas, ADO 55, aparece citado pela LC 111/2001).", "",
        "## (d) Estrutura do grafo das leis federais", "",
        "- Mais centrais (PageRank × n; grau de entrada): " + ", ".join(f"{l[1]} ({l[5]}; {l[3]})" for l in ctx["cent"][:8]) + ".",
        f"- {len(ctx['comps'])} componentes fortemente conexos com 2+ leis. O maior tem {len(ctx['comps'][0])} leis "
        "(LRF, Lei 4.320/1964, CLT, CP, Lei 8.112/1990...): o núcleo do direito federal se cita em ciclo. Os demais têm 2 ou 3.",
        "- Revogar hoje estas leis vigentes quebraria mais remissões: " + ", ".join(f"{l[1]} ({l[2]} em {l[3]} normas)" for l in ctx["rv"][:6]) + ".",
        "- Leis já revogadas seguem centrais (Lei 1.711/1952, CPC de 1973, Lei 8.666/1993): é a origem das falhas `lei-revogada`.", "",
        "## (e) Falhas e decisões", "",
        f"{len(ctx['corr'])} testes de Spearman com p de permutação (1.999 permutações, semente fixa) e correção de Holm sobre os {len(ctx['corr'])}:", "",
        "| teste | n | rho | p | p Holm |", "|---|---|--:|--:|--:|",
    ] + [f"| {l[0]} | {l[1]} | {l[2]} | {l[3]} | {l[4]} |" for l in ctx["corr"]] + [
        "", "Leis com dispositivo derrubado pelo STF não têm mais falhas de remissão (rho ≈ 0). Artigos mais emendados "
        "recebem mais remissões quebradas, mas também mais remissões no total (rho 0,55); por remissão recebida, a "
        "associação some (p Holm 0,58). É exposição, não fragilidade. Os artigos mais emendados também são mais usados "
        "para derrubar normas locais.", "",
        "## Conferência das arestas", "",
        "10 arestas sorteadas de cada tipo, conferidas na fonte (`amostra_arestas.tsv`):", "",
        "| tipo | certas | erradas | não verificáveis na ementa/ata |", "|---|--:|--:|--:|",
    ] + [f"| {k} | {v['certa']} | {v['errada']} | {v['nao-verificavel']} |" for k, v in ver.items()] + [
        "", "Erros achados: a nota de redação lida como remissão (Lei 9.249/1995 → LC 167/2019); a lei revogadora "
        "tomada pelo objeto (ADI 3261); a lei citada como marco temporal tomada pelo objeto (ADI 4233); o índice do "
        "STF que põe na CF um artigo da lei impugnada (ADI 6123, art. 136); o art. 103 como parâmetro (legitimidade). "
        "Metade dos `parametro` só se confirma no inteiro teor; a coluna `derrubam_subnacional_nomeado_na_ementa` de "
        "`cf_artigos.tsv` dá o piso conservador.", "",
        f"Alvo das decisões sobre normas locais: pelo número {r['numero']}, pela Constituição estadual {r['constituicao']}, "
        f"única no índice {r['unica-no-indice']}, não identificado {r['nao-resolvida']} (nó `NI`), não é norma "
        f"{r['nao-e-norma']} (decisões judiciais, atos concretos; sem aresta).", "",
        "## Limites", "",
        "- O texto das normas estaduais, distritais e municipais não está no corpus: esses nós vêm só dos acórdãos do "
        "STF (controle concentrado). Leis municipais chegam ao STF quase só por ADPF; a maioria é julgada nos TJs, que "
        "aqui são contagens por estado de 7 tribunais.",
        "- `parametro` é o índice de legislação do acórdão: inclui artigos citados nos votos, não só o fundamento.",
        "- `regulamenta` por texto exige 'Esta Lei' ou o verbo regulamentar; leis anteriores a 1988 e leis que "
        "regulam sem citar a CF ficam de fora, e por isso (c) superestima omissões.",
        "- Altera e revoga entre leis vêm da ficha do Senado; medidas provisórias, decretos e acórdãos que a ficha "
        "registra não viram nó.",
        f"- Tempo de execução: {ctx['tempo']:.0f} s.", "",
    ]
    (SAIDA / "resumo.md").write_text("\n".join(linhas), encoding="utf-8")


if __name__ == "__main__":
    main()
