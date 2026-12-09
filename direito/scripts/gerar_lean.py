#!/usr/bin/env python3
"""Gera os módulos Lean que o kernel verifica por `decide`, dos mesmos TSV que `Norma.ler` lê.

  python3 -I direito/scripts/gerar_lean.py nucleo            # lean/Direito/Kernel/Nucleo/ (no Git)
  python3 -I direito/scripts/gerar_lean.py todas             # lean/dados/kernel/ (fora do Git)
  python3 -I direito/scripts/gerar_lean.py todas --conferir  # conferir-todas; teoremas = resultados/todas.tsv

O kernel não reduz `String.splitOn`, `String.toNat?` nem `List.mergeSort`, e compara textos devagar.
Por isso este script faz o que eles fariam: dá a cada endereço de cada norma um número (em ordem
de texto, por norma), lê o rótulo de cada endereço (`Rotulo.ler`) e numera os grupos de irmãos
(`pai|nível`). O kernel verifica tudo o mais. As falhas que este script escreve nos teoremas são
uma previsão: se estiverem erradas, `lake build` falha.

Confiança: a transcrição TSV → Lean. No núcleo, `lake exe conferir` lê os TSV com `Norma.ler` e confere,
em tempo de execução, que os números e textos gerados dão as mesmas normas (`corpusDe C T = corpus`)
e que os fatos de `transcrito` valem. Em todas as leis, `lake exe conferir-todas` (chamado por
`--conferir`) confere `conferirLote` em cada lote: as leis que `todas` lê são as dos números.
"""

import argparse
import collections
import hashlib
import pathlib
import re
import shutil
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
LEAN = RAIZ / "lean"
DADOS = LEAN / "dados"
NUCLEO = LEAN / "Direito" / "Kernel" / "Nucleo"
KTODAS = LEAN / "dados" / "kernel"
BLOCO = 250
LOTE = 200
SIT = {"V": "vigente", "R": "revogado", "X": "vetado", "I": "inconstitucional"}
NIVEIS = {"art": 0, "par": 1, "inc": 2, "ali": 3, "item": 4, "grp": 5}
NOME_TIPO = {"inexistente": "inexistente", "revogado": "revogado", "vetado": "vetado",
             "inconstitucional": "inconstitucional", "leiRevogada": "lei-revogada",
             "lacuna": "lacuna", "repeticao": "repeticao", "foraDeOrdem": "fora-de-ordem",
             "unicoComOutros": "unico-com-outros"}


# --- Leitura, como `Norma.ler` e `lerLei` -------------------------------------------------------

def ler_norma(texto):
    ds, rs, inv = [], [], []
    for linha in texto.split("\n"):
        if linha == "":
            continue
        f = linha.split("\t")
        if len(f) == 5 and f[0] == "D" and f[2] in SIT and re.fullmatch(r"[0-9]+", f[3]):
            ds.append((f[1], SIT[f[2]], int(f[3]), f[4]))
        elif len(f) == 5 and f[0] == "R":
            rs.append((f[1], f[2], f[3], f[4]))
        else:
            inv.append(linha)
    return ds, rs, inv


def ler_lei(texto):
    linhas = texto.split("\n")
    if linhas[0].startswith("N\t"):
        cab, resto = linhas[0].split("\t"), "\n".join(linhas[1:])
    else:
        cab, resto = [], texto
    ds, rs, _ = ler_norma(resto)
    vig = (cab[1] if len(cab) > 1 else "V") == "V"
    comp = (cab[2] if len(cab) > 2 else "C") == "C"
    return ds, rs, vig, comp


# --- Rótulos, como `Rotulo.ler` -------------------------------------------------------------------

def romano(s):
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    if not s or any(c not in v for c in s):
        return None
    xs = [v[c] for c in s]
    t = xs[-1]
    for i in range(len(xs) - 2, -1, -1):
        a, b = xs[i], xs[i + 1]
        t = max(t - a, 0) if a < b else t + a
    return t


def letra(s):
    if len(s) != 1:
        return None
    o = ord(s)
    if 97 <= o <= 122:
        return o - 96
    if 65 <= o <= 90:
        return o - 64
    return None


def rotulo(e):
    """(nível, base, sufixos, único), ou None."""
    partes = e.split("/")[-1].split(".")
    if len(partes) != 2:
        return None
    nivel, r = partes
    if nivel not in NIVEIS:
        raise SystemExit(f"nível desconhecido: {e!r}")
    if r == "unico":
        return (NIVEIS[nivel], 0, (), True)
    b, *sufs = r.split("-")
    if nivel == "inc":
        base = romano(b)
    elif nivel == "ali":
        base = letra(b)
    else:
        if "_" in b:
            raise SystemExit(f"rótulo com _: {e!r}")
        base = int(b) if re.fullmatch(r"[0-9]+", b) else None
    sufixos = [letra(x) for x in sufs]
    if base is None or None in sufixos:
        return None
    return (NIVEIS[nivel], base, tuple(sufixos), False)


def pai(e):
    return "/".join(e.split("/")[:-1])


def consultas(e):
    """Os endereços que `causaEm` pode consultar para achar a causa de `e`, como `consultas`."""
    r, n, x = [e, pai(e) + "/par.1"], len(e.split("/")), pai(e)
    while n > 0:
        r.append(x)
        if x == "":
            break
        n, x = n - 1, pai(x)
    return r


NOME_NIVEL = {v: k for k, v in NIVEIS.items()}


# --- Numeração, como `falhasNumeracao` -----------------------------------------------------------

def letra_segue(x, y):
    return y == x + 1 or (y == x + 2 and x in (10, 22, 24))


def segue(a, b):
    an, ab, asuf, _ = a
    bn, bb, bsuf, _ = b
    if bb == ab and (list(bsuf) == list(asuf) + [1] or any(
            len(bsuf) == i + 1 and bsuf[:i] == asuf[:i] and letra_segue(asuf[i], bsuf[i])
            for i in range(len(asuf)))):
        return True
    passo = letra_segue(ab, bb) if an == 3 else bb == ab + 1
    return not bsuf and passo


def chave(r):
    return (r[1],) + tuple(r[2])


def mostrar_chave(c):
    return "[" + ", ".join(map(str, c)) + "]"


def falhas_irmaos(irmaos):
    """irmaos: [(rot, e, origem)] em ordem de texto. Devolve [(tipo, e, origem, detalhe)]."""
    def nv(x):
        return NOME_NIVEL[x[0][0]]
    numerados = [x for x in irmaos if not x[0][3]]
    crescentes = sorted(numerados, key=lambda x: chave(x[0]))
    fora = [("foraDeOrdem", b[1], b[2], f"{nv(a)} {mostrar_chave(chave(a[0]))} antes de {mostrar_chave(chave(b[0]))}")
            for a, b in zip(numerados, numerados[1:]) if chave(b[0]) < chave(a[0])]
    lac = []
    for a, b in zip(crescentes, crescentes[1:]):
        if chave(a[0]) == chave(b[0]):
            lac.append(("repeticao", b[1], b[2], f"{nv(a)} {mostrar_chave(chave(b[0]))} duas vezes"))
        elif not segue(a[0], b[0]):
            lac.append(("lacuna", b[1], b[2], f"{nv(a)} {mostrar_chave(chave(a[0]))} → {mostrar_chave(chave(b[0]))}"))
    unicos = [x for x in irmaos if x[0][3]]
    repetidos = [("repeticao", x[1], x[2], nv(x) + ".unico duas vezes") for x in unicos[1:]]
    if unicos and numerados:
        return repetidos + [("unicoComOutros", unicos[0][1], unicos[0][2], "parágrafo único e parágrafos numerados")] + fora + lac
    inicio = []
    if crescentes and chave(crescentes[0][0]) != (1,):
        c = crescentes[0]
        inicio = [("lacuna", c[1], c[2], f"{nv(c)} começa em {mostrar_chave(chave(c[0]))}")]
    return repetidos + inicio + fora + lac


# --- Lean -----------------------------------------------------------------------------------------

def s(x):
    out = []
    for c in x:
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\t":
            out.append("\\t")
        elif ord(c) < 32 or ord(c) == 127:
            out.append(f"\\x{ord(c):02x}")
        else:
            out.append(c)
    return '"' + "".join(out) + '"'


def comentario(x):
    return x.replace("\n", " ").replace("-/", "- /")


def blocos(nome, tipo, itens):
    """Definições de no máximo BLOCO itens; devolve (linhas, nomes)."""
    linhas, nomes = [], []
    for k in range(0, len(itens), BLOCO):
        n = f"{nome}{k // BLOCO}"
        linhas.append(f"def {n} : {tipo} := [{', '.join(itens[k:k + BLOCO])}]")
        nomes.append(n)
    return linhas, nomes


def concat(nomes):
    return " ++ ".join(nomes) if nomes else "[]"


def lista_comentada(itens):
    """Itens Lean, um por linha, com comentário."""
    if not itens:
        return "[]"
    linhas = []
    for k, (x, c) in enumerate(itens):
        linhas.append(f"  {x}{',' if k + 1 < len(itens) else ''} -- {comentario(c)}")
    return "[\n" + "\n".join(linhas) + "\n  ]"


def mascara(ds, num):
    """Bits de cada situação do primeiro dispositivo com cada endereço."""
    vista = vig = rev = vet = inc = 0
    for e, st, _, _ in ds:
        b = 1 << num[e]
        if vista & b:
            continue
        vista |= b
        if st == "vigente":
            vig |= b
        elif st == "revogado":
            rev |= b
        elif st == "vetado":
            vet |= b
        else:
            inc |= b
    return f"⟨{vista}, {vig}, {rev}, {vet}, {inc}⟩"


def primeiro(ds):
    r = {}
    for d in ds:
        r.setdefault(d[0], d)
    return r


def escrever(caminho, texto):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    if not caminho.exists() or caminho.read_text(encoding="utf-8") != texto:
        caminho.write_text(texto, encoding="utf-8")


CAB = "/-! Gerado por `scripts/gerar_lean.py`; não edite. -/\n"


# --- Núcleo ---------------------------------------------------------------------------------------

def nucleo():
    corpus = (LEAN / "Direito" / "Corpus.lean").read_text(encoding="utf-8")
    ids = [x.strip() for x in re.search(r"def corpus : List Norma :=\s*\[([^\]]*)\]", corpus).group(1).split(",")]
    idx = {i: k for k, i in enumerate(ids)}
    leis, sha = {}, {}
    for i in ids:
        bruto = (DADOS / f"{i}.tsv").read_bytes()
        sha[i] = hashlib.sha256(bruto).hexdigest()
        ds, rs, inv = ler_norma(bruto.decode("utf-8"))
        if inv:
            raise SystemExit(f"{i}: linhas inválidas: {inv[:3]}")
        leis[i] = (ds, rs)
    ends = {i: set() for i in ids}
    existe = {i: {d[0] for d in leis[i][0]} for i in ids}
    for i in ids:
        ds, rs = leis[i]
        ends[i].update(d[0] for d in ds)
        ends[i].update(r[0] for r in rs)
        for r in rs:
            if r[1] not in idx:
                raise SystemExit(f"{i}: remissão a norma fora do núcleo: {r}")
            ends[r[1]].add(r[2])
            if r[2] not in existe[r[1]]:
                # As consultas de `causaEm` entram na tabela, para as pistas.
                ends[r[1]].update(consultas(r[2]))
    tab = {i: sorted(ends[i]) for i in ids}
    num = {i: {e: k for k, e in enumerate(tab[i])} for i in ids}

    shutil.rmtree(NUCLEO, ignore_errors=True)
    total_rem, total_num, todas_rem = 0, 0, []
    textos = ["import Direito.Kernel.Basico", "", CAB, "namespace Direito.Kernel.Nucleo", ""]
    for i in ids:
        ds, rs = leis[i]
        origens, trechos = [""], []
        o_idx, t_idx = {"": 0}, {}
        for d in ds:
            if d[3] not in o_idx:
                o_idx[d[3]] = len(origens)
                origens.append(d[3])
        for r in rs:
            if r[3] not in t_idx:
                t_idx[r[3]] = len(trechos)
                trechos.append(r[3])
        rots = {}
        for d in ds:
            rot = rotulo(d[0])
            if rot is None:
                raise SystemExit(f"{i}: rótulo ilegível {d[0]!r}")
            rots[d[0]] = rot
        chaves = sorted({pai(d[0]) + "|" + NOME_NIVEL[rots[d[0]][0]] for d in ds})
        g_idx = {c: k for k, c in enumerate(chaves)}

        def g(e):
            return g_idx[pai(e) + "|" + NOME_NIVEL[rots[e][0]]]

        # Dados
        itens = []
        for e, st, ln, o in ds:
            nv, b, sf, u = rots[e]
            itens.append(f"⟨{num[i][e]}, .{st}, {ln}, {o_idx[o]}, {g(e)}, ⟨{nv}, {b}, [{', '.join(map(str, sf))}], {str(u).lower()}⟩⟩")
        ld, nd = blocos(f"{i}_d", "List Disp", itens)
        def pistas(n, b):
            return "[]" if b in existe[n] else "[" + ", ".join(str(num[n][q]) for q in consultas(b)) + "]"

        lr, nr = blocos(f"{i}_r", "List Rem",
                        [f"⟨{num[i][a]}, {idx[n]}, {num[n][b]}, {t_idx[t]}, {pistas(n, b)}⟩" for a, n, b, t in rs])
        corpo = ["import Direito.Kernel.Basico", "", CAB.rstrip(),
                 f"/-! `dados/{i}.tsv`, SHA-256 `{sha[i]}`: {len(ds)} dispositivos, {len(rs)} remissões. -/", "",
                 "set_option maxRecDepth 8192", "", "namespace Direito.Kernel.Nucleo", ""]
        corpo += ld + lr
        corpo += [f"def lei_{i} : Lei := ⟨[{', '.join(nd)}], {concat(nr)},", f"  {mascara(ds, num[i])}⟩", "",
                  f"theorem mascara_{i} : lei_{i}.m = maskC lei_{i}.disp := by decide +kernel", "",
                  "end Direito.Kernel.Nucleo", ""]
        escrever(NUCLEO / "Dados" / f"{i}.lean", "\n".join(corpo))

        # Textos
        for nome, xs in (("e", tab[i]), ("o", origens), ("t", trechos), ("c", chaves)):
            l, n = blocos(f"{i}_{nome}", "List String", [s(x) for x in xs])
            textos += l
            textos.append(f"def {i}_{nome} : List String := {concat(n)}")
        textos += [f"def txt_{i} : Textos := ⟨{s(i)}, {i}_e, {i}_o, {i}_t, {i}_c⟩", ""]

        # Falhas previstas
        prim = {j: primeiro(leis[j][0]) for j in ids}
        frem = []
        for a, n, b, t in rs:
            sd = prim[i].get(a)
            if sd is None or sd[1] != "vigente":
                continue
            td = prim[n].get(b)
            tipo = "inexistente" if td is None else (None if td[1] == "vigente" else td[1])
            if tipo:
                frem.append((tipo, a, n, b, t_idx[t]))
        grupos = collections.defaultdict(list)
        for e, _, _, o in ds:
            grupos[g(e)].append((rots[e], e, o_idx[o]))
        fnum = [f for k in sorted(grupos) for f in falhas_irmaos(grupos[k])]
        total_rem += len(frem)
        total_num += len(fnum)
        todas_rem += [(t, i, a, n, b) for t, a, n, b, _ in frem]
        corpo = ["import Direito.Kernel.Nucleo.Leis", "", CAB, "set_option maxRecDepth 8192", "",
                 "namespace Direito.Kernel.Nucleo", "",
                 f"/-- As remissões do texto vigente de `{i}` que falham (dispositivo → norma e endereço citados). -/",
                 f"theorem rem_{i} : falhasRemK C lei_{i} = " + lista_comentada(
                     [(f"⟨.{t}, {num[i][a]}, {idx[n]}, {num[n][b]}, {tr}, {pistas(n, b)}⟩", f"{a} → {n} {b}")
                      for t, a, n, b, tr in frem])
                 + " := by decide +kernel", "",
                 f"/-- As falhas de numeração de `{i}`. -/",
                 f"theorem num_{i} : falhasNumK lei_{i} = " + lista_comentada(
                     [(f"⟨.{t}, {num[i][e]}, {o}, {s(dt)}⟩", f"{e} ({NOME_TIPO[t]})") for t, e, o, dt in fnum])
                 + " := by decide +kernel", "", "end Direito.Kernel.Nucleo", ""]
        escrever(NUCLEO / "Falhas" / f"{i}.lean", "\n".join(corpo))

    textos += [f"def T : List Textos := [{', '.join('txt_' + i for i in ids)}]", "", "end Direito.Kernel.Nucleo", ""]
    escrever(NUCLEO / "Textos.lean", "\n".join(textos))

    leis_lean = [f"import Direito.Kernel.Nucleo.Dados.{i}" for i in ids] + ["", CAB, "namespace Direito.Kernel.Nucleo", "",
                 "/-- O núcleo em números, na ordem de `Direito.corpus`. -/",
                 f"def C : List Lei := [{', '.join('lei_' + i for i in ids)}]", "",
                 "theorem mascaras : Mascaras C := by", "  intro L hL",
                 "  simp only [C, List.mem_cons, List.not_mem_nil, or_false] at hL",
                 "  rcases hL with " + " | ".join(["rfl"] * len(ids))] + \
        [f"  · exact mascara_{i}" for i in ids] + ["", "end Direito.Kernel.Nucleo", ""]
    escrever(NUCLEO / "Leis.lean", "\n".join(leis_lean))

    simps = ", ".join(f"rem_{i}, num_{i}" for i in ids)
    principal = ["import Direito.Kernel.Ponte", "import Direito.Kernel.Nucleo.Textos", "import Direito.Resultados"] + \
        [f"import Direito.Kernel.Nucleo.Falhas.{i}" for i in ids] + ["", CAB, "namespace Direito.Kernel.Nucleo", "",
        "theorem zip_CT : C.zip T = [" + ", ".join(f"(lei_{i}, txt_{i})" for i in ids) + "] := rfl", "",
        "/-- Os números dos dados caem dentro das tabelas, e os identificadores são distintos. -/",
        "theorem indices_CT : indices C T = true := by decide +kernel", "",
        "/-- As pistas de cada remissão a endereço inexistente são as consultas de `causaEm`. -/",
        "theorem pistas_CT : pistasOk C T = true := by decide +kernel", "",
        "/-- As falhas do núcleo, inteiras (tipo, norma, dispositivo, detalhe, redação e causa), com o\n"
        "texto de volta: exatamente `falhasConhecidas` (`Resultados.lean`). -/",
        "theorem falhas_nucleo : (C.zip T).flatMap (fun p =>",
        "    (falhasRemK C p.1).map (FalhaR.dec C T p.1 p.2) ++ (falhasNumK p.1).map (FalhaN.dec p.2)) =",
        "    falhasConhecidas := by",
        "  rw [zip_CT]", f"  simp only [List.flatMap_cons, List.flatMap_nil, List.append_nil, {simps}]",
        "  decide +kernel", "",
        "/-- As remissões que falham, com o texto de volta: (tipo, norma, dispositivo, norma citada, endereço citado). -/",
        "def remissoesNucleo : List (Tipo × String × String × String × String) := " +
        lista_comentada([(f"(.{t}, {s(i)}, {s(a)}, {s(n)}, {s(b)})", NOME_TIPO[t]) for t, i, a, n, b in todas_rem]), "",
        "theorem remissoes_nucleo : (C.zip T).flatMap (fun p => (falhasRemK C p.1).map (decR T p.2)) = remissoesNucleo := by",
        "  rw [zip_CT]", "  simp only [List.flatMap_cons, List.flatMap_nil, List.append_nil, "
        + ", ".join(f"rem_{i}" for i in ids) + "]",
        "  decide +kernel", "", "end Direito.Kernel.Nucleo", ""]
    escrever(NUCLEO.parent / "Nucleo.lean", "\n".join(principal))
    print(f"núcleo: {len(ids)} normas, {sum(len(t) for t in tab.values())} endereços, "
          f"{total_rem} falhas de remissão, {total_num} de numeração", file=sys.stderr)


# --- Todas as leis --------------------------------------------------------------------------------

def carregar_todas():
    """Como `carregar` em Todas.lean: id → (ds, rs, vigente, compilada)."""
    leis = {}
    for d in (DADOS, DADOS / "todas"):
        for p in sorted(d.glob("*.tsv")):
            leis[p.stem] = ler_lei(p.read_text(encoding="utf-8"))
    for p in sorted((DADOS / "nucleo").iterdir()):
        if p.stem in leis:
            ds, rs, vig, comp = leis[p.stem]
            leis[p.stem] = (ds, rs + ler_norma(p.read_text(encoding="utf-8"))[1], vig, comp)
    return leis


def preparar_todas():
    leis = carregar_todas()
    ids = sorted(leis)
    gid = {i: k for k, i in enumerate(ids)}
    ends = {i: set() for i in ids}
    for i in ids:
        ds, rs, vig, comp = leis[i]
        if not vig:
            continue
        ends[i].update(d[0] for d in ds)
        ends[i].update(r[0] for r in rs)
        for r in rs:
            if r[1] in leis and r[2] != "":
                ends[r[1]].add(r[2])
    num = {i: {e: k for k, e in enumerate(sorted(ends[i]))} for i in ids}
    return leis, ids, gid, num


def todas(conferir):
    leis, ids, gid, num = preparar_todas()
    prim = {}

    def p(i):
        if i not in prim:
            prim[i] = primeiro(leis[i][0])
        return prim[i]

    lotes = [ids[k:k + LOTE] for k in range(0, len(ids), LOTE)]
    previstas = []
    if not conferir:
        shutil.rmtree(KTODAS, ignore_errors=True)
    modulos = []
    for nl, lote in enumerate(lotes):
        # Dados: as leis do lote, em números (`l<k>`), e a tabela dos endereços de cada uma (`t<k>`).
        corpo = ["import Direito.Kernel.Todas", "", CAB, "set_option maxRecDepth 8192", "", "namespace KTodas", "", "open Direito Direito.Kernel", ""]
        for i in lote:
            ds, rs, vig, comp = leis[i]
            k = gid[i]
            if vig:
                ld, nd = blocos(f"l{k}_d", "List DispT", [f"⟨{num[i][e]}, .{st}⟩" for e, st, _, _ in ds])
                corpo += ld
                m = mascara(ds, num[i])
            else:
                nd, m = [], "⟨0, 0, 0, 0, 0⟩"
            le, ne = blocos(f"t{k}_e", "List String", [s(e) for e in sorted(num[i], key=num[i].get)])
            corpo += le
            corpo += [f"/-- `{i}` -/",
                      f"def l{k} : LeiT := ⟨[{', '.join(nd)}], {m}, by decide +kernel, {str(vig).lower()}, {str(comp).lower()}⟩",
                      f"def t{k} : Textos := ⟨{s(i)}, {concat(ne)}, [], [], []⟩", ""]
        corpo += ["end KTodas", ""]
        if not conferir:
            escrever(KTODAS / "KTodas" / "Dados" / f"D{nl:03}.lean", "\n".join(corpo))
        # Lote: as remissões das leis vigentes do lote, as leis citadas e os teoremas.
        proprias = [i for i in lote if leis[i][2]]
        citadas = sorted({r[1] for i in proprias for r in leis[i][1] if r[1] in leis}, key=lambda x: gid[x])
        a_idx = {c: k for k, c in enumerate(citadas)}
        corpo, S, falhas = [], [], []
        for pos, i in enumerate(proprias):
            ds, rs, _, _ = leis[i]
            rs = [r for r in rs if r[1] in leis]
            itens = [f"⟨{num[i][a]}, {a_idx[n]}, {'none' if b == '' else f'some {num[n][b]}'}⟩" for a, n, b, _ in rs]
            lr, nr = blocos(f"r{gid[i]}_", "List RemT", itens)
            corpo += lr
            S.append(f"(l{gid[i]}, {concat(nr)})")
            for a, n, b, _ in rs:
                sd = p(i).get(a)
                if sd is None or sd[1] != "vigente":
                    continue
                dn, dr, vn, cn = leis[n]
                if not vn:
                    tipo = "leiRevogada"
                elif b == "" or not cn or not dn:
                    continue
                else:
                    td = p(n).get(b)
                    tipo = "inexistente" if td is None else (None if td[1] == "vigente" else td[1])
                if tipo:
                    falhas.append((pos, tipo, a, n, b))
        previstas += [(NOME_TIPO[t], proprias[pos], a, n, b) for pos, t, a, n, b in falhas]
        dados = sorted({gid[x] // LOTE for x in citadas} | {nl})
        cab = [f"import KTodas.Dados.D{d:03}" for d in dados] + ["", CAB, "set_option maxRecDepth 8192", "",
               "namespace KTodas", "", "open Direito Direito.Kernel", ""]
        x = f"{nl:03}"
        corpo = cab + corpo + [
            f"def A{x} : List LeiT := [{', '.join(f'l{gid[c]}' for c in citadas)}]",
            f"def TA{x} : List Textos := [{', '.join(f't{gid[c]}' for c in citadas)}]",
            f"/-- As {len(proprias)} leis vigentes do lote, com as suas remissões. -/",
            f"def S{x} : List (LeiT × List RemT) := [{', '.join(S)}]",
            f"def TS{x} : List Textos := [{', '.join(f't{gid[i]}' for i in proprias)}]",
            f"def X{x} : LoteT := ⟨A{x}, TA{x}, S{x}, TS{x}⟩", "",
            f"/-- As falhas de remissão de `{lote[0]}` a `{lote[-1]}`, em números. -/",
            f"def F{x} : List FalhaT := " + lista_comentada(
                [(f"⟨{pos}, .{t}, {num[proprias[pos]][a]}, {a_idx[n]}, {'none' if b == '' else f'some {num[n][b]}'}⟩",
                  f"{proprias[pos]} {a} → {n} {b}") for pos, t, a, n, b in falhas]), "",
            f"theorem falhas_{x} : falhasLote A{x} 0 S{x} = F{x} := by decide +kernel", "",
            f"/-- As falhas de remissão que `verificarRemissaoTodas` dá nas leis vigentes de `{lote[0]}` a",
            f"`{lote[-1]}`, se as leis que `b` dá são as dos números (`conferirLote`, que `lake exe",
            "conferir-todas` confere). -/",
            f"theorem todas_{x} {{b : String → Option LeiFederal}} (h : conferirLote b X{x} = true) :",
            f"    falhasTodasLote b TS{x} = F{x}.map (FalhaT.dec TA{x} TS{x}) :=",
            f"  (lote_ponte h).trans (congrArg _ falhas_{x})", "", "end KTodas", ""]
        if not conferir:
            escrever(KTODAS / "KTodas" / "Lote" / f"S{x}.lean", "\n".join(corpo))
        modulos.append(f"KTodas.Lote.S{x}")
    if not conferir:
        escrever(KTODAS / "KTodas.lean", "\n".join(f"import {m}" for m in modulos) + "\n\n" + CAB +
                 "\nnamespace KTodas\n\nopen Direito.Kernel\n\n/-- Os lotes, para `lake exe conferir-todas`. -/\n"
                 f"def lotes : List LoteT := [{', '.join(f'X{nl:03}' for nl in range(len(lotes)))}]\n\nend KTodas\n")
        print(f"todas: {len(ids)} leis, {len(lotes)} lotes, {len(previstas)} falhas previstas", file=sys.stderr)
        return
    conferir_todas(leis, ids, gid, num, lotes)


def conferir_todas(leis, ids, gid, num, lotes):
    """Confere a hipótese dos teoremas dos lotes (`lake exe conferir-todas`: `conferirLote` em cada lote,
    sobre as leis que `todas` lê) e depois lê as listas dos teoremas gerados (o que o kernel aceitou),
    volta ao texto e compara com as linhas de remissão de resultados/todas.tsv."""
    for cmd in (["lake", "build", "conferir-todas"], ["./.lake/build/bin/conferir-todas"]):
        if subprocess.run(cmd, cwd=LEAN).returncode != 0:
            sys.exit(1)
    tipos = {"lei-revogada", "revogado", "inexistente", "vetado", "inconstitucional"}
    ref = collections.Counter()
    for linha in (RAIZ / "resultados" / "todas.tsv").read_text(encoding="utf-8").split("\n")[1:]:
        f = linha.split("\t")
        if len(f) >= 4 and f[0] in tipos:
            ref[(f[0], f[1], f[2], f[3].split(" «")[0])] += 1
    inv = {i: {k: e for e, k in num[i].items()} for i in ids}
    ent = re.compile(r"⟨(\d+), \.(\w+), (\d+), (\d+), (none|some \d+)⟩")
    teo = collections.Counter()
    for nl, lote in enumerate(lotes):
        texto = (KTODAS / "KTodas" / "Lote" / f"S{nl:03}.lean").read_text(encoding="utf-8")
        proprias = [i for i in lote if leis[i][2]]
        citadas = sorted({r[1] for i in proprias for r in leis[i][1] if r[1] in leis}, key=lambda x: gid[x])
        rhs = texto.split(f"def F{nl:03} : List FalhaT := ")[1].split(f"theorem falhas_{nl:03}")[0]
        for pos, t, onde, n, alvo in ent.findall(rhs):
            i, c = proprias[int(pos)], citadas[int(n)]
            b = "" if alvo == "none" else inv[c][int(alvo.split()[1])]
            teo[(NOME_TIPO[t], i, inv[i][int(onde)], f"{c} {b}")] += 1
    so_ref, so_teo = ref - teo, teo - ref
    print(f"todas.tsv: {sum(ref.values())} falhas de remissão; teoremas: {sum(teo.values())}; "
          f"só na tabela: {sum(so_ref.values())}; só nos teoremas: {sum(so_teo.values())}")
    for x in list(so_ref)[:10]:
        print("só na tabela:", x)
    for x in list(so_teo)[:10]:
        print("só nos teoremas:", x)
    porTipo = collections.Counter(k[0] for k in teo.elements())
    print("por tipo:", ", ".join(f"{k} {v}" for k, v in sorted(porTipo.items())))
    sys.exit(1 if so_ref or so_teo else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("alvo", choices=["nucleo", "todas"])
    ap.add_argument("--conferir", action="store_true", help="todas: confere a hipótese dos lotes e compara os teoremas com resultados/todas.tsv")
    a = ap.parse_args()
    if a.alvo == "nucleo":
        nucleo()
    else:
        todas(a.conferir)


if __name__ == "__main__":
    main()
