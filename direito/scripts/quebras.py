"""Data cada remissão quebrada de resultados/todas.tsv: quando o texto que cita foi escrito e quando o
alvo mudou, e qual norma o mudou. Grava:

  resultados/quebras.tsv      uma linha por falha de remissão, com os anos, a norma que quebrou e a classe
  resultados/quebradores.tsv  as normas que mais quebraram remissões de outras normas
  resultados/correcoes.tsv    a remissão que um `inexistente` provavelmente quer dizer, quando há prova

Classes:
  nasceu-quebrada  o texto que cita foi escrito depois que o alvo já tinha mudado (citou o que não havia),
                   ou o alvo nunca existiu
  quebrou-depois   o alvo mudou depois que o texto que cita foi escrito
  mesmo-ano        as duas coisas no mesmo ano (quase sempre a cláusula que revoga o próprio alvo)
  indeterminado    falta um dos anos (a Constituição e o ADCT não trazem notas de redação), o texto do
                   alvo não é a compilação, ou a ficha mostra que o alvo existe e os dados não o têm

Ano da escrita: o da norma que deu a redação atual ao dispositivo que cita (coluna `redacao`), senão o
da própria norma. Se a nota só renumerou o dispositivo, as palavras são de antes: de quem o acrescentou,
se a nota diz, ou da própria norma. Redação anterior à própria norma é texto do corpo lido como nota, e
vale a norma. Ano da mudança, nesta ordem:
  lei-revogada   a revogação da norma inteira na ficha do Senado (.fontes/todas/<ID>.json, `vides`)
  revogado etc.  a coluna `causa` (a nota do texto oficial); senão a ficha, no dispositivo exato
  vetado         "VETADO na Lei nº ..." (veto ao ser acrescido); senão a sanção da própria norma alvo
  inexistente    a ficha, no dispositivo exato (renumeração, revogação, alteração); senão `causa`
                 (norma que deu a redação ao § 1º ou ao ancestral mais próximo); sem nenhuma das duas,
                 o alvo nunca existiu no texto e a data é a da própria norma alvo
Quando a nota dá efeito adiado ("Revogada em 30/12/2023 pela Lei nº 14.133, de 2021", "em vigor um ano
após a publicação"), a classe compara com o ano do efeito (coluna `ano_efeito`).
Normas citadas sem ano ("MP 2229") têm o ano achado na ficha ou no texto da norma em que a nota está.

O ranking de quebradores conta só `quebrou-depois` e deixa de fora as cláusulas de revogação, que citam
o alvo para revogá-lo.

Uso: python3 -I direito/scripts/quebras.py [--amostra]
  --amostra  imprime, para conferir à mão, 10 linhas sorteadas de cada classe e 10 correções, com o
             texto oficial do dispositivo que cita e do alvo
"""

import collections
import csv
import datetime
import functools
import json
import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import estruturar as e  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
RESULTADOS = RAIZ / "resultados"
DADOS = RAIZ / "lean" / "dados"
FONTES = RAIZ / ".fontes"
REMISSOES = {"lei-revogada", "revogado", "inexistente", "vetado", "inconstitucional"}

FONTES_JSON = json.loads((RAIZ / "fontes.json").read_text())["normas"]
NUCLEO = {n["id"] for n in FONTES_JSON}
INVENTARIO = json.loads((RAIZ / "inventario.json").read_text())
POR_SENADO = {n["senado"]: n for n in INVENTARIO}
# Identificador de cada norma do inventário, como em estruturar_todas.py; o núcleo fica com o curto.
ID_NUCLEO = {n["senado"]: n["id"] for n in FONTES_JSON if "senado" in n}
FICHA_NUCLEO = {}  # CF -> LEI-... (identificador da ficha do Senado)
POR_ID: dict[str, dict] = {}
POR_NUMERO: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
for _n in INVENTARIO:
    _i = f"{_n['sigla']}-{_n['numero'] or _n['senado']}-{_n['ano']}"
    POR_ID[_i] = _n
    POR_NUMERO[(_n["sigla"], _n["numero"])].append(_n)
    if _n["senado"] in ID_NUCLEO:
        FICHA_NUCLEO[ID_NUCLEO[_n["senado"]]] = _i
        POR_ID[ID_NUCLEO[_n["senado"]]] = _n
ANO_NUCLEO = {"CF": 1988, "ADCT": 1988, "CESP": 1989}
# Textos sem as notas de redação (a compilação da Constituição no Senado não as traz), nem ficha: sem
# `redacao`, o dispositivo pode ser original ou de emenda; sem `causa`, não há como datar a mudança.
SEM_NOTAS = {"CF", "ADCT"}

SIGLA_INV = {"Lei": "LEI", "LC": "LCP", "Decreto-Lei": "DEL"}
NOME_FICHA = {"lei": "Lei", "lei complementar": "LC", "decreto-lei": "Decreto-Lei", "medida provisoria": "MP",
              "emenda constitucional": "EC", "emenda constitucional de revisao": "ECR"}
NORMA = re.compile(r"^(Lei|LC|Decreto-Lei|EC|ECR|MP) ([\d.]+)(?:/(\d{4}))?$")
DETALHE = re.compile(r"^(\S+) (\S*) «(.*)»$")


def ano_da_norma(ident: str) -> int:
    if ident in ANO_NUCLEO:
        return ANO_NUCLEO[ident]
    if ident in NUCLEO:
        return POR_ID[ident]["ano"]
    return int(ident.rsplit("-", 1)[1])


def numero(s: str) -> str:
    return s.replace(".", "")


def rotulo_norma(sigla: str, num: str, ano: int | None) -> str:
    """"Lei 9.430/1996", no formato das notas (origem em estruturar.py)."""
    n = numero(num)
    n = f"{int(n):,}".replace(",", ".") if n.isdigit() else n
    return f"{sigla} {n}" + (f"/{ano}" if ano else "")


def id_inventario(sigla: str, num: str, ano: int | None) -> str | None:
    if sigla not in SIGLA_INV or not ano:
        return None
    i = f"{SIGLA_INV[sigla]}-{numero(num)}-{ano}"
    return i if i in POR_ID else None


# ---------------------------------------------------------------- dados de cada norma


@functools.cache
def dados(ident: str) -> tuple[str, dict[str, tuple[str, int, str]]]:
    """Texto (C compilação, O original; o núcleo é compilação) e dispositivos: endereço -> (situação,
    linha, origem)."""
    caminho = DADOS / f"{ident}.tsv" if ident in NUCLEO else DADOS / "todas" / f"{ident}.tsv"
    texto, disp = "C", {}
    if not caminho.exists():
        return "", disp
    for l in caminho.read_text(encoding="utf-8").splitlines():
        c = l.split("\t")
        if c[0] == "N":
            texto = c[2]
        elif c[0] == "D":
            disp.setdefault(c[1], (c[2], int(c[3]), c[4] if len(c) > 4 else ""))
    return texto, disp


def html(ident: str) -> pathlib.Path:
    return FONTES / f"{ident}.html" if ident in NUCLEO else FONTES / "todas" / f"{ident}.html"


@functools.cache
def linhas(ident: str) -> list[str]:
    p = html(ident)
    return e.linhas(p) if p.exists() else []


@functools.cache
def ficha(ident: str) -> dict:
    p = FONTES / "todas" / f"{FICHA_NUCLEO.get(ident, ident)}.json"
    if not p.exists():
        return {}
    doc = json.loads(p.read_text())["DetalheDocumento"]["documentos"]["documento"]
    return doc[0] if isinstance(doc, list) else doc


FICHA_NOME = re.compile(r"^(.*?) n[º°o]?\s*([\d.]+)(?:-[A-Z\d]+)?(?:/\d+)?\s+de\s+(\d\d)/(\d\d)/(\d{4})")


def norma_da_ficha(nome: str) -> tuple[str, str, int] | None:
    m = FICHA_NOME.match(nome)
    if not m or e.sem_acento(m.group(1)).strip() not in NOME_FICHA:
        return None
    return NOME_FICHA[e.sem_acento(m.group(1)).strip()], numero(m.group(2)), int(m.group(5))


@functools.cache
def vides(ident: str) -> list[tuple[str, str, int, str, list[tuple[str, str]]]]:
    """Normas posteriores que a ficha diz terem mexido nesta: (sigla, número, ano, comentário, itens)."""
    out = []
    for v in (ficha(ident).get("vides") or {}).get("vide") or []:
        n = norma_da_ficha(v["nomeNormaPosterior"] or "")
        if n:
            itens = [(i["dispositivo"], i["comentario"]) for i in ((v.get("itens") or {}).get("item") or [])]
            out.append((*n, v["comentario"], itens))
    return out


NOTA_ANO = {
    "MP": r"Medida\s+Provis[óo]ria\s+n?[º°o]?\.?\s*{n}(?:-\d+)?,?\s*(?:de\s+)?(?:\d{{1,2}}[./]\d{{1,2}}[./]|\d{{1,2}}\s+de\s+\w+\s+de\s+)?(\d{{4}})",
    "EC": r"Emenda\s+Constitucional\s+n?[º°o]?\.?\s*{n},?\s*(?:de\s+)?(?:\d{{1,2}}[./]\d{{1,2}}[./]|\d{{1,2}}\s+de\s+\w+\s+de\s+)?(\d{{4}})",
}


@functools.cache
def ano_em_nota(sigla: str, num: str, ident: str) -> int | None:
    """Ano de uma MP ou emenda citada sem ano, pela nota completa no texto da norma."""
    if sigla not in NOTA_ANO:
        return None
    n = re.escape(f"{int(num):,}".replace(",", ".")) if num.isdigit() else re.escape(num)
    padrao = re.compile(NOTA_ANO[sigla].format(n=n + r"(?!\d)"))
    for l in linhas(ident):
        if (m := padrao.search(l)):
            return int(m.group(1))
    return None


def resolver(norma: str, contexto: list[str]) -> tuple[str, int | None]:
    """Norma de uma nota ("Lei 9.430/1996", "MP 2229") -> (rótulo com ano, ano). O contexto são as
    normas em que a nota aparece, onde se procura o ano que falta."""
    m = NORMA.match(norma.strip())
    if not m:
        return norma, None
    sigla, num, ano = m.group(1), numero(m.group(2)), m.group(3)
    if ano:
        return rotulo_norma(sigla, num, int(ano)), int(ano)
    for ident in contexto:
        anos = sorted(a for s, n, a, _, _ in vides(ident) if s == sigla and n == num)
        if anos:
            return rotulo_norma(sigla, num, anos[0]), anos[0]
    for ident in contexto:
        if (a := ano_em_nota(sigla, num, ident)):
            return rotulo_norma(sigla, num, a), a
    if sigla in SIGLA_INV:
        minimo = min(ano_da_norma(i) for i in contexto)
        cands = [n["ano"] for n in POR_NUMERO[(SIGLA_INV[sigla], num)] if n["ano"] >= minimo]
        if len(cands) == 1:
            return rotulo_norma(sigla, num, cands[0]), cands[0]
    return rotulo_norma(sigla, num, None), None


# ---------------------------------------------------------------- endereços da ficha

ROMANO = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
          (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def romano(n: int) -> str:
    s = ""
    for v, r in ROMANO:
        while n >= v:
            s, n = s + r, n - v
    return s


def endereco_da_ficha(rot: str) -> str | None:
    """"Art. 3, caput, Inciso 2, Alínea a" -> art.3/inc.II/ali.a."""
    partes = []
    for p in [x.strip() for x in rot.split(",")]:
        if (m := re.fullmatch(r"Art\.\s*(\d+)(?:º)?((?:-[A-Z]+)*)", p)):
            partes.append(f"art.{m.group(1)}{m.group(2)}")
        elif p.lower() in ("caput", "apenas o caput", ""):
            continue
        elif (m := re.fullmatch(r"§\s*(\d+)((?:-[A-Z]+)*)", p)):
            partes.append(f"par.{m.group(1)}{m.group(2)}")
        elif re.fullmatch(r"Par[áa]grafo [ÚúUu]nico", p):
            partes.append("par.unico")
        elif (m := re.fullmatch(r"Inciso (\d+)((?:-[A-Z]+)*)", p)):
            partes.append(f"inc.{romano(int(m.group(1)))}{m.group(2)}")
        elif (m := re.fullmatch(r"Al[íi]nea ([a-z])((?:-[A-Z]+)*)", p)):
            partes.append(f"ali.{m.group(1)}{m.group(2)}")
        elif (m := re.fullmatch(r"Item (\d+)((?:-[A-Z]+)*)", p)):
            partes.append(f"item.{m.group(1)}{m.group(2)}")
        else:
            return None
    return "/".join(partes) or None


MUDA = {"Revogação", "Renumeração", "Supressão", "Alteração", "Veto", "Revogação de Parte do Texto",
        "Declaração de Inconstitucionalidade", "Suspensão de Execução por Inconstitucionalidade",
        "Encerramento de Vigência", "Com Novo Tratamento da Matéria"}


def mudanca_na_ficha(alvo: str, end: str, quais: set[str]) -> tuple[str, int] | None:
    """A última norma que a ficha do alvo registra mexendo exatamente nesse dispositivo."""
    achados = []
    for sigla, num, ano, _, itens in vides(alvo):
        for rot, com in itens:
            if com in quais and endereco_da_ficha(rot) == end:
                achados.append((ano, rotulo_norma(sigla, num, ano)))
    return (max(achados)[1], max(achados)[0]) if achados else None


VETADO_NA = re.compile(r"VETAD[OA]S?\s+n[ao]\s+(Lei Complementar|Lei|Medida Provis[óo]ria)\s+n[º°o]?\s*([\d.]+)[^()]*?(\d{4})\)", re.I)
SIGLAS_NOTA = {"lei": "Lei", "lei complementar": "LC", "medida provisoria": "MP", "decreto-lei": "Decreto-Lei"}
# Efeito adiado: "(Revogada em 30/12/2023 pela Lei nº 14.133, de 1º/4/2021 ...)", "(Revogado pela Lei nº
# 13.105 ..., em vigor a partir de 18/3/2016)". O que vale para saber se o alvo já tinha saído é o efeito.
EFEITO = re.compile(r"Revogad[oa]s?\s+em\s+\d{1,2}[º°]?/\d{1,2}/(\d{4})|em\s+vigor\s+(?:a\s+partir\s+de|em)\s+\d{1,2}[º°]?/\d{1,2}/(\d{4})", re.I)


# "publicada no DOU de 17/3/2015, em vigor após decorrido 1 ano de sua publicação", "... 180 dias após ..."
PRAZO = re.compile(r"(?:publicad[oa]\s+no\s+DOU\s+de|de)\s+(\d{1,2})[º°]?/(\d{1,2})/(\d{4})[^()]*?em\s+vigor\s+(?:a\s+partir\s+de\s+)?"
                   r"(?:após\s+)?(?:decorrid[oa]s?\s+)?(\d+|um|dois|tr[êe]s)\s*(?:\([^()]*\)\s*)?(dias|m[êe]s|meses|anos?)", re.I)
EXTENSO = {"um": 1, "dois": 2, "tres": 3}


def efeito(texto: str) -> int | None:
    m = EFEITO.search(texto)
    if m:
        return int(m.group(1) or m.group(2))
    if not (m := PRAZO.search(texto)):
        return None
    d, mes, ano = int(m.group(1)), int(m.group(2)), int(m.group(3))
    n = int(m.group(4)) if m.group(4).isdigit() else EXTENSO[e.sem_acento(m.group(4))]
    unidade = e.sem_acento(m.group(5))
    if unidade.startswith("ano"):
        return ano + n
    meses = mes + (n if unidade.startswith("mes") else 0)
    try:
        inicio = datetime.date(ano + (meses - 1) // 12, (meses - 1) % 12 + 1, min(d, 28))
    except ValueError:
        return None
    return (inicio + datetime.timedelta(days=n if unidade == "dias" else 0)).year


@functools.cache
def efeito_da_revogacao(alvo: str) -> int | None:
    """Ano em que a revogação da norma inteira passou a valer, pela nota do cabeçalho do texto."""
    for l in linhas(alvo)[:300]:
        if re.match(r"^Art(?:igo)?\.?\s*1", l):
            break
        if l.startswith("(") and re.search(r"revogad", l, re.I):
            nota = l if ")" in l else l + " " + linhas(alvo)[linhas(alvo).index(l) + 1]  # nota em duas linhas
            return efeito(nota)
    return None


SAI = {"Revogação", "Renumeração", "Supressão", "Revogação de Parte do Texto", "Encerramento de Vigência"}


def acrescido_na_ficha(alvo: str, end: str) -> tuple[str, int] | None:
    """A última norma que, pela ficha, acrescentou ou alterou o dispositivo citado (ou o ancestral que
    falta nos dados), se nenhuma outra o tirou depois: ele existe e os dados é que não o têm."""
    _, disp = dados(alvo)
    partes = end.split("/")
    faltam = ["/".join(partes[:k]) for k in range(1, len(partes) + 1) if "/".join(partes[:k]) not in disp]
    acr, sai = [], []
    for sigla, num, ano, _, itens in vides(alvo):
        for rot, com in itens:
            if endereco_da_ficha(rot) in faltam:
                (acr if com in ("Acréscimo", "Alteração") else sai if com in SAI else []).append((ano, rotulo_norma(sigla, num, ano)))
    if acr and not (sai and max(sai)[0] >= max(acr)[0]):
        return max(acr)[1], max(acr)[0]
    return None


def revogacao_da_norma(alvo: str) -> tuple[str, int] | None:
    """Primeira revogação da norma inteira na ficha: a permanente; senão a provisória (de MP)."""
    for tipo in ("Revogação Permanente da Norma no Todo", "Revogação Permanente com Ressalva da Norma no Todo",
                 "Revogação Provisória da Norma no Todo", "Novo Tratamento Permanente da Matéria"):
        achados = sorted((a, rotulo_norma(s, n, a)) for s, n, a, com, _ in vides(alvo) if tipo.lower() in com.lower())
        if achados:
            return achados[0][1], achados[0][0]
    return None


# ---------------------------------------------------------------- datação de cada falha


def datar(f: dict) -> dict:
    m = DETALHE.match(f["detalhe"])
    alvo, end, trecho = m.group(1), m.group(2), m.group(3)
    norma, tipo = f["norma"], f["tipo"]
    escrita, ano_e = resolver(f["redacao"], [norma]) if f["redacao"] else ("", None)
    if f["redacao"] and ano_e and so_renumerado(norma, f["dispositivo"]):
        # "(Parágrafo único transformado em § 1º pela Lei nº 15.438, de 2026)": a lei mudou o número, não
        # as palavras. Elas são de quem acrescentou o dispositivo, se a nota diz, ou da própria norma.
        acrescido = re.search(r"(?:acrescid|inclu[íi]d)\w*\s+pel[oa]\s+(Lei Complementar|Decreto-Lei|Lei|Medida Provis[óo]ria)"
                              r"\s+n[º°o]?\s*([\d.]+)[^()]*?(\d{4})", so_renumerado(norma, f["dispositivo"]), re.I)
        if acrescido:
            escrita = rotulo_norma(SIGLAS_NOTA.get(e.sem_acento(acrescido.group(1)), "Decreto-Lei"), acrescido.group(2), int(acrescido.group(3)))
            ano_e, fonte_e = int(acrescido.group(3)), "renumerado-acrescido"
        else:
            escrita, ano_e, fonte_e = rotulo_da_propria(norma), ano_da_norma(norma), "renumerado-norma"
    elif f["redacao"] and ano_e and (norma in SEM_NOTAS or ano_e >= ano_da_norma(norma)):
        fonte_e = "redacao"
    elif norma in SEM_NOTAS:
        escrita, ano_e, fonte_e = "", None, "sem-notas"
    else:
        escrita, ano_e, fonte_e = rotulo_da_propria(norma), ano_da_norma(norma), "norma"
    texto_alvo, disp = dados(alvo)
    quebra, ano_q, fonte_q = "", None, ""
    if tipo == "lei-revogada":
        if (r := revogacao_da_norma(alvo)):
            (quebra, ano_q), fonte_q = r, "ficha-revogacao-da-norma"
    elif alvo in SEM_NOTAS and not f["causa"]:
        fonte_q = "alvo-sem-notas"
    elif tipo == "inexistente":
        if texto_alvo != "C":
            fonte_q = "alvo-sem-compilacao"
        elif (r := acrescido_na_ficha(alvo, end)):
            # A ficha diz que o dispositivo foi acrescido ou alterado, e não que saiu: o texto baixado não
            # o mostra (compilação desatualizada ou leitura falha). A falha provavelmente não existe.
            (quebra, ano_q), fonte_q = r, "ficha-dispositivo-existe"
        elif (r := mudanca_na_ficha(alvo, end, MUDA)):
            (quebra, ano_q), fonte_q = r, "ficha-dispositivo"
        elif f["causa"]:
            (quebra, ano_q), fonte_q = resolver(f["causa"], [alvo]), "causa"
        else:
            # Nem nota nem ficha: o ancestral que existe está na redação original. O alvo nunca existiu.
            quebra, ano_q, fonte_q = "", ano_da_norma(alvo), "nunca-existiu"
    else:
        if f["causa"]:
            (quebra, ano_q), fonte_q = resolver(f["causa"], [alvo]), "causa"
        elif (r := mudanca_na_ficha(alvo, end, MUDA)):
            (quebra, ano_q), fonte_q = r, "ficha-dispositivo"
        elif tipo == "vetado" and (m := VETADO_NA.search(notas(alvo, end))):
            # "§ 5º (VETADO na Lei nº 9.528, de 10/12/1997)": vetado ao ser acrescido por lei posterior.
            quebra, ano_q = rotulo_norma(SIGLAS_NOTA[e.sem_acento(m.group(1))], m.group(2), int(m.group(3))), int(m.group(3))
            fonte_q = "nota-veto"
        elif tipo == "vetado":
            # Sem nota de inclusão, o veto foi na sanção da própria norma alvo.
            quebra, ano_q, fonte_q = rotulo_da_propria(alvo), ano_da_norma(alvo), "veto-na-sancao"
    ano_ef = None
    if ano_q is not None and tipo == "lei-revogada":
        ano_ef = efeito_da_revogacao(alvo)
    elif ano_q is not None and fonte_q in ("causa", "ficha-dispositivo") and end:
        ano_ef = efeito(" ".join(re.findall(r"\([^()]*\)", notas(alvo, end))))
    if ano_ef is not None and ano_ef <= ano_q:
        ano_ef = None
    ano_c = ano_ef or ano_q  # o ano que a classe compara
    if ano_e is None or ano_q is None or fonte_q == "ficha-dispositivo-existe":
        classe = "indeterminado"
    elif fonte_q == "nunca-existiu" and ano_e < ano_c:
        classe = "indeterminado"  # cita, antes de ela existir, uma norma que não tem o dispositivo: remissão mal resolvida
    elif ano_e > ano_c or fonte_q == "nunca-existiu":
        classe = "nasceu-quebrada"  # o alvo nunca existiu: já nasceu quebrada, mesmo escrita no mesmo ano
    elif ano_e < ano_c:
        classe = "quebrou-depois"
    else:
        classe = "mesmo-ano"
    return {"tipo": tipo, "norma": norma, "dispositivo": f["dispositivo"], "alvo": alvo, "endereco_alvo": end,
            "trecho": trecho, "escrita_por": escrita, "ano_escrita": ano_e or "", "fonte_escrita": fonte_e,
            "quebrada_por": quebra, "ano_quebra": ano_q or "", "ano_efeito": ano_ef or "", "fonte_quebra": fonte_q,
            "mesma_norma": "sim" if quebra and quebra == escrita else "",
            "revogatoria": "sim" if revogatoria(norma, f["dispositivo"]) else "", "classe": classe}


def so_renumerado(ident: str, end: str) -> str:
    """A nota do dispositivo, se a última mudança que ela registra é só de número (renumerado,
    transformado), sem nova redação."""
    ns = re.findall(r"\([^()]*\)", notas(ident, end))
    if ns and re.search(r"renumerad|transformad", ns[-1], re.I) and not re.search(r"reda[çc][ãa]o", ns[-1], re.I):
        return ns[-1]
    return ""


def revogatoria(ident: str, end: str) -> bool:
    """O dispositivo que cita, ou um ancestral dele, é cláusula de revogação ("Revogam-se: ... VIII - o
    art. 9º do Decreto-Lei 1.633"): cita o alvo para revogá-lo."""
    _, disp = dados(ident)
    ls = linhas(ident)
    partes = end.split("/")
    for k in range(len(partes), 0, -1):
        a = "/".join(partes[:k])
        if a in disp and ls and re.search(r"revog", e.NOTA.sub("", ls[disp[a][1] - 1]), re.I):
            return True
    return False


@functools.cache
def rotulo_da_propria(ident: str) -> str:
    n = POR_ID.get(ident)
    if not n:
        return ident  # CF, ADCT, CESP
    return rotulo_norma({"LEI": "Lei", "LCP": "LC", "DEL": "Decreto-Lei"}[n["sigla"]], n["numero"], n["ano"])


# ---------------------------------------------------------------- correções de `inexistente`


def notas(ident: str, end: str) -> str:
    """Texto do dispositivo e das notas em linha própria que vêm logo depois dele."""
    _, disp = dados(ident)
    ls = linhas(ident)
    if end not in disp or not ls:
        return ""
    n = disp[end][1]
    out = [ls[n - 1]]
    for l in ls[n:n + 6]:
        if not l.startswith("("):
            break
        out.append(l)
    return " ".join(out)


ROTULO_PRIMITIVO = re.compile(
    r"Primitiv[oa]\s+(§\s*(\d+)\s*[º°o]?|par[áa]grafo\s+[úu]nico|inciso\s+([IVXLC]+)|al[íi]nea\s+[\"“]?([a-z])[\"”]?|art(?:igo)?\.?\s*(\d+)\s*[º°o]?)"
    r"\s+(?:renumerad|transformad)", re.I)


def primitivo(nota: str) -> str | None:
    """"(Primitivo § 2º renumerado ...)" -> par.2: o último segmento de endereço que o dispositivo tinha."""
    m = ROTULO_PRIMITIVO.search(nota)
    if not m:
        return None
    if m.group(2):
        return f"par.{m.group(2)}"
    if m.group(3):
        return f"inc.{m.group(3).upper()}"
    if m.group(4):
        return f"ali.{m.group(4)}"
    if m.group(5):
        return f"art.{m.group(5)}"
    return "par.unico"


UNICO_PARA_1 = re.compile(r"par[áa]grafo\s+[úu]nico[^()]{0,120}?(?:renumerad|transformad)", re.I)
UM_PARA_UNICO = re.compile(r"§\s*1\s*[º°o]?\s+transformad|transformad\w*\s+em\s+par[áa]grafo\s+[úu]nico|"
                           r"renumerad\w*\s+para\s+par[áa]grafo\s+[úu]nico", re.I)


def corrigir(q: dict) -> dict | None:
    alvo, end = q["alvo"], q["endereco_alvo"]
    texto, disp = dados(alvo)
    if texto != "C" or not end:
        return None
    vigente = lambda a: a in disp and disp[a][0] == "V"  # noqa: E731
    partes = end.split("/")
    citante = notas(q["norma"], q["dispositivo"])
    if q["revogatoria"] or re.search(r"passa(?:m)? a (?:ser|vigorar|constituir|figurar|§)|renumer|transforma", e.NOTA.sub("", citante), re.I):
        return None  # cláusula que revoga ou altera o próprio alvo: já cumprida, não há o que corrigir
    if q["alvo"] == q["norma"] and (i := citante.find(q["trecho"])) >= 0 and (m := re.match(
            r"[^;]{0,150}?\b(desta|deste|da|do|das|dos)\s+(Lei|Decreto|Constitui|C[óo]digo|Consolida|Medida)",
            citante[i + len(q["trecho"]):])) and not m.group(1).startswith("dest"):
        return None  # o trecho é seguido do nome de outra norma: a remissão foi mal resolvida
    # 1. Um dispositivo que a nota diz ter sido, antes, o citado ("Primitivo § 2º renumerado").
    for k in range(len(partes)):
        pai, seg = "/".join(partes[:k]), partes[k]
        if ("/".join(partes[:k + 1])) in disp:
            continue
        irmaos = [a for a in disp if a.rpartition("/")[0] == pai and a.count("/") == k]
        achados = [a for a in irmaos if primitivo(notas(alvo, a)) == seg]
        if len(achados) == 1:
            novo = "/".join([achados[0]] + partes[k + 1:])
            if vigente(novo):
                return reescrito(q, novo, achados[0], f"a nota de {achados[0]} diz que ele é o antigo {seg}")
        break
    # 2. Parágrafo único que virou § 1º, e § 1º que virou parágrafo único.
    for k, seg in enumerate(partes):
        pai = "/".join(partes[:k])
        if seg == "par.unico" and f"{pai}/par.unico" not in disp and vigente(f"{pai}/par.1"):
            novo = "/".join(partes[:k] + ["par.1"] + partes[k + 1:])
            if not vigente(novo):
                return None
            prova = UNICO_PARA_1.search(notas(alvo, f"{pai}/par.1")) or mudanca_na_ficha(alvo, f"{pai}/par.unico", {"Renumeração"})
            if prova:
                return reescrito(q, novo, f"{pai}/par.1", "o parágrafo único virou § 1º (nota do texto ou ficha do Senado)")
            # Sem nota: só quando os §§ 2º em diante têm nota de inclusão (o artigo tinha um parágrafo só)
            # e o § 1º é, entre os parágrafos, o que mais se parece com o texto que cita.
            irmaos = [a for a in disp if a.rpartition("/")[0] == pai and a.count("/") == k and a.split("/")[-1].startswith("par.")]
            outros = [a for a in irmaos if a != f"{pai}/par.1"]
            if alvo in SEM_NOTAS or not outros or any(not disp[a][2] for a in outros) or disp[f"{pai}/par.1"][2]:
                return None
            if any(parecenca(citante, notas(alvo, a)) > parecenca(citante, notas(alvo, f"{pai}/par.1")) for a in outros):
                return None
            return proposta(q, novo, "o parágrafo único virou § 1º (os §§ seguintes foram acrescidos depois; o § 1º "
                            "não tem nota)", "media")
        if seg == "par.1" and f"{pai}/par.1" not in disp and vigente(f"{pai}/par.unico"):
            numerados = [a for a in disp if a.startswith(f"{pai}/par.") and a.count("/") == k and a != f"{pai}/par.unico"]
            if numerados:
                return None
            novo = "/".join(partes[:k] + ["par.unico"] + partes[k + 1:])
            if not vigente(novo):
                return None
            prova = UM_PARA_UNICO.search(notas(alvo, f"{pai}/par.unico")) or primitivo(notas(alvo, f"{pai}/par.unico")) == "par.1"
            motivo = ("o § 1º virou parágrafo único " + ("(nota do texto)" if prova else
                      "(o artigo só tem parágrafo único)"))
            return reescrito(q, novo, f"{pai}/par.unico", motivo) if prova else proposta(q, novo, motivo, "media")
    return None


def reescrito(q: dict, novo: str, renumerado: str, motivo: str) -> dict:
    """Renumeração provada: alta, salvo se o dispositivo renumerado também ganhou nova redação (o
    endereço é o certo, mas a regra citada pode não estar mais lá: CTB, art. 284)."""
    if re.search(r"reda[çc][ãa]o", " ".join(re.findall(r"\([^()]*\)", notas(q["alvo"], renumerado))), re.I):
        return proposta(q, novo, motivo + "; ele também ganhou nova redação: conferir se a regra citada continua lá", "media")
    return proposta(q, novo, motivo, "alta")


def parecenca(a: str, b: str) -> int:
    """Palavras de 5 letras ou mais em comum, sem as notas."""
    pal = lambda s: set(re.findall(r"[a-z]{5,}", e.sem_acento(e.NOTA.sub("", s))))  # noqa: E731
    return len(pal(a) & pal(b))


def proposta(q: dict, novo: str, motivo: str, confianca: str) -> dict:
    return {"norma": q["norma"], "dispositivo": q["dispositivo"], "cita": f"{q['alvo']} {q['endereco_alvo']} «{q['trecho']}»",
            "provavelmente_quer_dizer": f"{q['alvo']} {novo}", "motivo": motivo, "confianca": confianca}


# ---------------------------------------------------------------- saída


def gravar(caminho: pathlib.Path, linhas_: list[dict], campos: list[str]) -> None:
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, campos, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar="\\")
        w.writeheader()
        w.writerows(linhas_)


# Normas que alteram outras: a ementa começa por um destes verbos ("Altera a Lei nº ...").
ALTERA = re.compile(r"^\s*(Altera|Dá nova redação|Acrescenta|Modifica|Introduz altera|Revoga)", re.I)


def ementa(rotulo: str) -> str:
    m = NORMA.match(rotulo)
    i = m and id_inventario(m.group(1), m.group(2), int(m.group(3)) if m.group(3) else None)
    return re.sub(r"\s+", " ", POR_ID[i]["ementa"]).strip() if i else ""


def main() -> None:
    falhas = list(csv.DictReader(open(RESULTADOS / "todas.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    quebras = [datar(f) for f in falhas if f["tipo"] in REMISSOES]
    gravar(RESULTADOS / "quebras.tsv", quebras, list(quebras[0]))

    # Quem quebrou remissões de outras normas: só as que já estavam escritas (quebrou-depois).
    por = collections.defaultdict(list)
    for q in quebras:
        if q["classe"] == "quebrou-depois" and q["quebrada_por"] and not q["revogatoria"]:
            por[q["quebrada_por"]].append(q)
    ranking = []
    for lei, qs in sorted(por.items(), key=lambda x: (-len(x[1]), x[0])):
        ex = qs[0]
        em = ementa(lei)
        ranking.append({"lei": lei, "citacoes_quebradas": len(qs), "normas_afetadas": len({q["norma"] for q in qs}),
                        "alteradora": (m.group(1).lower() if (m := ALTERA.match(em)) else "") if em else "?", "ementa": em[:200],
                        "exemplo": f"{ex['norma']} {ex['dispositivo']} cita {ex['alvo']} {ex['endereco_alvo']} «{ex['trecho']}» ({ex['ano_escrita']})"})
    gravar(RESULTADOS / "quebradores.tsv", ranking, list(ranking[0]))

    correcoes = [c for q in quebras if q["tipo"] == "inexistente" and (c := corrigir(q))]
    gravar(RESULTADOS / "correcoes.tsv", correcoes, ["norma", "dispositivo", "cita", "provavelmente_quer_dizer", "motivo", "confianca"])

    resumo(quebras, ranking, correcoes)
    if "--amostra" in sys.argv:
        amostra(quebras, correcoes)


def resumo(quebras: list[dict], ranking: list[dict], correcoes: list[dict]) -> None:
    classes = ["nasceu-quebrada", "quebrou-depois", "mesmo-ano", "indeterminado"]
    for nome, qs in (("todas", quebras), ("núcleo", [q for q in quebras if q["norma"] in NUCLEO])):
        c = collections.Counter(q["classe"] for q in qs)
        print(f"{nome}: {len(qs)} remissões quebradas; " + ", ".join(f"{k} {c[k]}" for k in classes))
    t = collections.Counter((q["tipo"], q["classe"]) for q in quebras)
    for tipo in sorted(REMISSOES):
        print(f"  {tipo}: " + ", ".join(f"{k} {t[(tipo, k)]}" for k in classes))
    print("fontes da mudança:", dict(collections.Counter(q["fonte_quebra"] for q in quebras)))
    total = sum(r["citacoes_quebradas"] for r in ranking)
    top = sum(r["citacoes_quebradas"] for r in ranking[:10])
    print(f"{len(ranking)} normas quebraram {total} remissões já escritas; as 10 primeiras, {top} ({100 * top / total:.1f}%)")
    com_ementa = sum(r["alteradora"] != "?" for r in ranking)
    for nome, alt in (("'Altera...'", [r for r in ranking if r["alteradora"] == "altera"]),
                      ("'Altera/Revoga/Acrescenta/Dá nova redação...'", [r for r in ranking if r["alteradora"] not in ("", "?")])):
        print(f"  ementa {nome}: {len(alt)} de {com_ementa} normas com ementa, {sum(r['citacoes_quebradas'] for r in alt)} remissões")
    for r in ranking[:10]:
        print(f"  {r['citacoes_quebradas']:5} {r['normas_afetadas']:4} {r['lei']:22} {r['alteradora']:3} {r['ementa'][:70]}")
    print(f"{len(correcoes)} correções:", dict(collections.Counter(c["confianca"] for c in correcoes)))


def trecho_fonte(ident: str, end: str) -> str:
    return re.sub(r"\s+", " ", notas(ident, end))[:400] if end else "(norma inteira)"


def amostra(quebras: list[dict], correcoes: list[dict]) -> None:
    rnd = random.Random(2026)
    for classe in ["nasceu-quebrada", "quebrou-depois", "mesmo-ano", "indeterminado"]:
        qs = [q for q in quebras if q["classe"] == classe]
        print(f"\n===== {classe}")
        for q in rnd.sample(qs, min(10, len(qs))):
            print(f"\n- {q['tipo']} {q['norma']} {q['dispositivo']} -> {q['alvo']} {q['endereco_alvo']} «{q['trecho']}»")
            print(f"  escrita {q['ano_escrita']} ({q['fonte_escrita']}: {q['escrita_por']}); "
                  f"mudança {q['ano_quebra']} ({q['fonte_quebra']}: {q['quebrada_por']})")
            print(f"  CITA: {trecho_fonte(q['norma'], q['dispositivo'])}")
            if q["endereco_alvo"]:
                print(f"  ALVO: {trecho_fonte(q['alvo'], q['endereco_alvo'])}")
    print("\n===== correções")
    for c in rnd.sample(correcoes, min(10, len(correcoes))):
        alvo, novo = c["provavelmente_quer_dizer"].split(" ", 1)
        print(f"\n- {c['norma']} {c['dispositivo']}: {c['cita']} -> {novo} [{c['confianca']}] {c['motivo']}")
        print(f"  CITA: {trecho_fonte(c['norma'], c['dispositivo'])}")
        print(f"  NOVO: {trecho_fonte(alvo, novo)}")


if __name__ == "__main__":
    main()
