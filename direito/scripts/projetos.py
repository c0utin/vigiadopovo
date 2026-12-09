"""Prepara a verificação dos projetos que o site acompanha (static/dados.json).

Para cada projeto de lei, de lei complementar, PEC ou medida provisória, baixa o inteiro teor
oficial (PDF da Câmara), extrai o texto normativo e grava direito/lean/projetos/<id>.tsv com os
fatos que o Lean verifica (`lake exe lint`):

  P  chave  valor                        metadados: sigla, url, vigencia (0/1), revogacao_generica (0/1)
  A  rótulo como escrito  endereço       artigos do próprio projeto, na ordem
  M  norma  endereço  nr  completo  acrescimo
                                         dispositivo citado entre aspas numa alteração de outra norma:
                                           nr = 1 se o artigo leva "(NR)"; completo = 1 se traz texto,
                                           0 se é só linha pontilhada; acrescimo = 1 se o artigo do
                                           projeto só acrescenta ("acrescida do seguinte art. 11-A")
  X  norma  endereço                     dispositivo que o projeto revoga
  U  norma  artigo                       o projeto renumera o parágrafo único do artigo como § 1º
  R  dispositivo  norma  alvo  trecho    remissão no texto do projeto (no texto novo entre aspas,
                                           as remissões sem norma nomeada são à norma alterada)

As normas alteradas que não estão no corpus são baixadas do Senado e estruturadas como as do corpus,
em direito/lean/alvos/<id>.tsv.

Uso: python3 -I direito/scripts/projetos.py
"""

import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import baixar  # noqa: E402
import estruturar as e  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
REPO = RAIZ.parent
CACHE = RAIZ / ".fontes" / "projetos"
SAIDA = RAIZ / "lean" / "projetos"
ALVOS = RAIZ / "lean" / "alvos"
TIPOS = {"Projeto de Lei", "Projeto de Lei Complementar", "Proposta de Emenda à Constituição", "Medida Provisória"}
CORPUS = {n["id"] for n in json.loads((RAIZ / "fontes.json").read_text())["normas"]}

LIXO = re.compile(
    r"^(Apresenta[çc][ãa]o: |\*[A-Z0-9]+\*$|Para verificar a assinatura|Assinado eletronicamente|"
    r"(PL|PLP|PEC|MPV|PDL) n\.\d+/\d{4}$|\d{1,3}$|Câmara dos Deputados|CÂMARA DOS DEPUTADOS|"
    r"Gabinete d|Anexo|Pra[çc]a dos Tr[êe]s Poderes|Bras[íi]lia - DF|Brasília/DF|Tel\.|Fone|E-?mail|"
    r"Documento eletr[ôo]nico assinado|Mesa$|https?://|Inteiro teor|LexEdit)",
    re.I,
)
INICIO = re.compile(r"(decreta|promulgam?|adota a seguinte Medida Provis[óo]ria[^:]*):\s*$", re.I)
FIM = re.compile(r"^(JUSTIFICA[ÇC][ÃA]O|JUSTIFICATIVA|EXPOSI[ÇC][ÃA]O DE MOTIVOS|Sala das Sess[õo]es|Bras[íi]lia,)", re.I)
ROTULO = re.compile(r"^[\"“”]?\s*(Art(?:igo)?\.?\s*\d|§\s*\d|Par[áa]grafo [úu]nico|[IVXLCDM]+(?:-[A-Z])?\s*[–—\-]\s|[a-z]\)\s|\d+\)\s|\.{5,}|…)")


def baixar_texto(prop: dict) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    pdf = CACHE / f"{prop['id']}.pdf"
    if not pdf.exists():
        pdf.write_bytes(baixar.get(prop["documentUrl"]))
    return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), "-"], capture_output=True, text=True, check=True).stdout


def paragrafos(texto: str) -> list[str]:
    """Texto normativo do projeto, um dispositivo por item."""
    # Rodapé de gabinete colado à linha ("(61) 3215-5840 | dep.fulano@camara.leg.br").
    texto = re.sub(r"\(61\)\s*3215-\d{4}.*", "", texto)
    linhas = [re.sub(r"\s+", " ", l.replace("\xa0", " ")).strip() for l in texto.splitlines()]
    linhas = [l for l in linhas if l and not LIXO.match(l) and not re.match(r"^(PL|PLP|PEC|MPV) [\dªº]", l)]
    i = next((k for k, l in enumerate(linhas) if INICIO.search(l)), None)
    if i is None:
        return []
    out: list[str] = []
    for l in linhas[i + 1:]:
        if FIM.match(l):
            break
        if ROTULO.match(l) or not out or re.search(r"[:;.]\s*(\(NR\))?[\"”]?\s*$", out[-1]) and re.match(r"^[\"“A-ZÁÉÍÓÚ]", l):
            out.append(l)
        else:
            out[-1] += " " + l
    return out


# --- Normas citadas ----------------------------------------------------------

NORMA = re.compile(
    r"(?P<tipo>Lei Complementar|Decreto-Lei|Lei)\s+n[ºo°]?\.?\s*(?P<num>[\d.]+)\s*,?\s*de\s+\d{1,2}[º°]?\s+de\s+\w+\s+de\s+(?P<ano>\d{4})"
    r"|(?P<cf>Constitui[çc][ãa]o Federal|Constitui[çc][ãa]o da Rep[úu]blica)"
    r"|(?P<adct>Ato das Disposi[çc][õo]es Constitucionais Transit[óo]rias)",
    re.I,
)
SIGLA_SENADO = {"lei complementar": "LCP", "decreto-lei": "DEL", "lei": "LEI"}


def norma_id(m: re.Match) -> str:
    if m["cf"]:
        return "CF"
    if m["adct"]:
        return "ADCT"
    tipo = e.sem_acento(m["tipo"])
    num = m["num"].replace(".", "")
    chave = {"lei complementar": "lei complementar", "decreto-lei": "decreto-lei", "lei": "lei"}[tipo] + f" {num}"
    return e.NOMES.get(chave) or f"{SIGLA_SENADO[tipo]}-{num}-{m['ano']}"


def garantir_alvo(ident: str) -> bool:
    """Estrutura a norma alterada que não está no corpus. Devolve False se o Senado não a tem."""
    if ident in CORPUS or (ALVOS / f"{ident}.tsv").exists():
        return True
    sigla, num, ano = ident.split("-")
    try:
        d = json.loads(baixar.get(f"{baixar.API}{sigla}/{num}/{ano}", "application/json"))
        doc = d["DetalheDocumento"]["documentos"]["documento"]
        codigo = int((doc[0] if isinstance(doc, list) else doc)["id"])
        corpo = baixar.get(baixar.url_senado(codigo))
    except Exception as erro:  # norma sem texto no Senado, ou fora do ar
        print(f"  {ident}: sem texto ({erro})", file=sys.stderr)
        return False
    (e.FONTES / f"{ident}.html").write_bytes(corpo)
    norma = e.estruturar(ident)
    ALVOS.mkdir(parents=True, exist_ok=True)
    with open(ALVOS / f"{ident}.tsv", "w", encoding="utf-8") as f:
        for end, sit, n, _, orig in norma.disp:
            f.write(f"D\t{end}\t{sit}\t{n}\t{orig}\n")
    return True


# --- Projeto -----------------------------------------------------------------

ART_ROTULO = re.compile(r"^Art(?:igo)?\.?\s*(\d+)\s*([º°o]?)(?:-([A-Z])(?![A-Za-z])|\s*-\s+([A-Z])(?=\.))?\s*([.\-–—]?)")
# "O art. 5º da Lei ...", "O § 4º do art. 4º da Lei ...", "O inciso II do art. 3º ...": o dispositivo alterado.
CAPUT_BASE = re.compile(r"^(?:O|A|Os|As)\s+(?:caput\s+d[oa]\s+)?(?=(?:§|par[áa]grafo|inciso|al[íi]nea|art))", re.I)
ALTERA = re.compile(r"passa(m)? a vigorar|acrescid|com a seguinte reda|alterad[oa]s? (?:para|da seguinte)", re.I)


def fatos(prop: dict, pars: list[str]) -> list[str]:
    linhas = [f"P\tsigla\t{prop['label']}", f"P\turl\t{prop['documentUrl']}"]
    vigencia = generica = 0
    art = None  # artigo do projeto
    alvo = None  # norma alterada no bloco entre aspas
    base = None  # artigo alterado, quando o caput nomeia um só ("O art. 5º da Lei ... passa a vigorar acrescido")
    em_aspas = False
    so_acrescenta = False
    q = {"art": None, "par": None, "inc": None, "ali": None, "nr_art": None}
    citados: dict[str, list] = {}

    def marcar(end: str, completo: int) -> None:
        # O dispositivo que o caput nomeia ("O art. 7º ... acrescido do seguinte parágrafo") e os acima
        # dele só dão o contexto; o acréscimo é o que vem abaixo.
        contexto = bool(base) and (base == end or base.startswith(end + "/"))
        citados.setdefault(end, [alvo, 0, completo, int(so_acrescenta and not contexto)])
        citados[end][2] |= completo

    ultimo = 0  # número do último artigo do projeto
    alterando = False  # o último artigo do projeto anuncia uma alteração ("passa a vigorar ...:")
    for p in pars:
        aberto = p.lstrip().startswith(("“", '"'))
        # Texto alterado sem aspas: depois de "passa a vigorar ...:", um dispositivo que não é o próximo
        # artigo do projeto.
        if not em_aspas and not aberto and alterando:
            ma = ART_ROTULO.match(p)
            if (ma and (ma.group(3) or ma.group(4) or int(ma.group(1)) != ultimo + 1)) or (not ma and e.ROTULO_PAR.match(p) or e.ROTULO_PU.match(p) or e.ROTULO_INC.match(p)):
                aberto = True
        # Aspas que o projeto esqueceu de fechar: o artigo seguinte do projeto as fecha.
        if em_aspas and not aberto and (m := ART_ROTULO.match(p)) and int(m.group(1)) == ultimo + 1 and not (m.group(3) or m.group(4)) \
                and "(NR)" not in p and not re.match(r"^[.…\s]{5,}", p[m.end():]):
            em_aspas = False
        if not em_aspas and not aberto:
            m = ART_ROTULO.match(p)
            if m:
                suf = m.group(3) or m.group(4)
                art = f"art.{m.group(1)}" + (f"-{suf}" if suf else "")
                ultimo = int(m.group(1))
                rot = p[: m.end()].strip()
                linhas.append(f"A\t{rot}\t{art}")
            if art is None:
                continue
            texto = e.NOTA.sub(" ", p)
            if re.search(r"entra(r[áa])?\s+em\s+vigor|produzir[áa] efeitos", texto, re.I):
                vigencia = 1
            if re.search(r"revogam-se as disposi[çc][õo]es em contr[áa]rio", texto, re.I):
                generica = 1
            normas = list(NORMA.finditer(texto))
            alvo = norma_id(normas[0]) if normas else alvo
            caput = re.sub(r"^Art(?:igo)?\.?\s*\d+[º°]?\s*[.\-–—]?\s*", "", texto)
            base = None
            if (mb := CAPUT_BASE.match(caput)) and (mc := e.CADEIA.match(caput, mb.end())):
                base = e.enderecos(mc, "")[0]
            alterando = bool(ALTERA.search(texto)) and texto.rstrip().endswith(":")
            # "acrescida do seguinte art. 11-A:" só acrescenta; "com as seguintes alterações" pode alterar.
            so_acrescenta = bool(re.search(r"acrescid", texto, re.I)) and not re.search(r"altera[çc][õo]es|reda[çc][ãa]o", texto, re.I)
            # "renumerando-se o atual parágrafo único como § 1º"
            if base and alvo and re.search(r"(renumerad|renumerando|transformad|transformando)[^.;]{0,30}par[áa]grafo [úu]nico", texto, re.I):
                if garantir_alvo(alvo):
                    linhas.append(f"U\t{alvo}\t{base.split('/')[0]}")
            revogados = set()
            if re.search(r"\bficam? revogad|\brevoga(m-se)?\b", texto, re.I) and normas:
                # "Fica revogada a Lei 12.318, que [...] altera o art. 236 da Lei 8.069": o que vem depois de
                # ", que" é a ementa da lei revogada, não dispositivo revogado.
                for mm in e.CADEIA.finditer(re.split(r",\s*que\s", texto, maxsplit=1)[0]):
                    for a in e.enderecos(mm, art):
                        if garantir_alvo(alvo):
                            linhas.append(f"X\t{alvo}\t{a}")
                            revogados.add((alvo, a))
            # Remissões no texto do próprio projeto. A cláusula que revoga um dispositivo não o cita.
            for origem, norma_r, a, trecho in remissoes_texto(texto, art, prop["label"], normas):
                if (norma_r, a) not in revogados:
                    linhas.append(f"R\t{origem}\t{norma_r}\t{a}\t{trecho}")
            continue
        # Dentro de um bloco entre aspas: texto da norma alterada.
        if aberto and not em_aspas:
            em_aspas = True
            partes = (base or "").split("/")
            q = {"art": partes[0] or None, "par": None, "inc": None, "ali": None, "nr_art": partes[0] or None}
            for seg in partes[1:]:
                q[seg.split(".")[0]] = "/".join(partes[: partes.index(seg) + 1])
        corpo = p.lstrip("“\" ").rstrip()
        fecha = bool(re.search(r"[”\"]\s*(\(NR\))?\s*[;.,]?\s*$", corpo))
        nr = "(NR)" in corpo[-12:]
        rot = next((r.match(corpo) for r in (e.ROTULO_ART, e.ROTULO_PU, e.ROTULO_PAR, e.ROTULO_INC, e.ROTULO_ALI) if r.match(corpo)), None)
        resto = corpo[rot.end():] if rot else corpo
        # Só pontos depois do rótulo: o dispositivo fica como está.
        completo = 0 if re.fullmatch(r"[\s.…_\-–]*(?:\(\.\.\.\)|\[\.\.\.\])?[\s.…_\-–]*[\"”]?\s*(\(NR\))?\s*[.;,]?\s*", resto) else 1
        if (m := e.ROTULO_ART.match(corpo)):
            q.update(art=f"art.{e.rotulo(m.group(1), m.group(2))}", par=None, inc=None, ali=None)
            q["nr_art"] = q["art"]
            marcar(q["art"], completo)
        elif q["art"] is None:
            pass
        elif (m := e.ROTULO_PU.match(corpo)):
            q.update(par=f"{q['art']}/par.unico", inc=None, ali=None)
            marcar(q["par"], completo)
        elif (m := e.ROTULO_PAR.match(corpo)):
            q.update(par=f"{q['art']}/par.{e.rotulo(m.group(1), m.group(2))}", inc=None, ali=None)
            marcar(q["par"], completo)
        elif (m := e.ROTULO_INC.match(corpo)):
            q.update(inc=f"{q['par'] or q['art']}/inc.{e.rotulo(m.group(1), m.group(2))}", ali=None)
            marcar(q["inc"], completo)
        elif (m := e.ROTULO_ALI.match(corpo)):
            q.update(ali=f"{q['inc'] or q['par'] or q['art']}/ali.{e.rotulo(m.group(1), m.group(2))}")
            marcar(q["ali"], completo)
        if q["art"] and alvo and completo:
            onde = q["ali"] or q["inc"] or q["par"] or q["art"]
            for origem, norma_r, a, trecho in remissoes_texto(e.NOTA.sub(" ", corpo), q["art"], alvo, [], interna=alvo):
                linhas.append(f"R\t{alvo}:{onde}\t{norma_r}\t{a}\t{trecho}")
        if nr and q["nr_art"]:
            citados.setdefault(q["nr_art"], [alvo, 0, 0, int(so_acrescenta)])[1] = 1
        if fecha:
            em_aspas = False
    for end, (norma, nr, completo, acrescimo) in citados.items():
        if norma and garantir_alvo(norma):
            linhas.append(f"M\t{norma}\t{end}\t{nr}\t{completo}\t{acrescimo}")
    linhas.insert(2, f"P\tvigencia\t{vigencia}")
    linhas.insert(3, f"P\trevogacao_generica\t{generica}")
    return linhas


def remissoes_texto(texto: str, art: str, proprio: str, normas: list, interna: str | None = None):
    """Remissões de um trecho: as que nomeiam uma norma do corpus ou já estruturada, e as internas."""
    for m in e.CADEIA.finditer(texto):
        if m.start() == 0:
            continue  # o rótulo do próprio artigo
        depois = texto[m.end():m.end() + 400]
        depois = depois[e.CAUDA.match(depois).end():]
        if e.INTERNA.match(depois):
            alvo = interna
        elif (n := NORMA.match(re.sub(r"^\s*,?\s*d[oa]s?\s+", "", depois))):
            alvo = norma_id(n)
            if not garantir_alvo(alvo):
                continue
        elif (x := e.EXTERNA.match(depois)):
            alvo = e.norma_citada(x["nome"], "")
        else:
            alvo = interna
        if not alvo:
            continue
        for a in e.enderecos(m, art):
            yield (art, alvo, a, texto[m.start():m.end()].strip())


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    props = [p for p in json.loads((REPO / "static" / "dados.json").read_text())["propositions"] if p["type"] in TIPOS]
    resumo = []
    for prop in props:
        pars = paragrafos(baixar_texto(prop))
        if not pars:
            resumo.append((prop["label"], "sem texto normativo reconhecido"))
            continue
        linhas = fatos(prop, pars)
        (SAIDA / f"{prop['id']}.tsv").write_text("\n".join(l.replace("\n", " ") for l in linhas) + "\n", encoding="utf-8")
        resumo.append((prop["label"], f"{sum(l.startswith('A') for l in linhas)} artigos, {sum(l.startswith('M') for l in linhas)} alterações"))
    for label, r in resumo:
        print(f"{label}: {r}")
    print(len(resumo), "projetos;", sum("sem texto" in r for _, r in resumo), "sem texto normativo reconhecido")


if __name__ == "__main__":
    main()
