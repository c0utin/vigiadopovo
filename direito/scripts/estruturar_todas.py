"""Estrutura todas as normas baixadas por baixar_todas.py em direito/lean/dados/todas/<ID>.tsv,
no formato de estruturar.py, com uma linha de cabeçalho:

  N <tab> situação da norma inteira (V vigente, R revogada) <tab> texto (C compilação, O original)

As remissões resolvem qualquer lei, lei complementar ou decreto-lei do inventário pelo tipo, número
e ano (\"Lei nº 8.078, de 11 de setembro de 1990\", \"Lei nº 8.078/90\"); sem ano, só quando o número
é único. As 15 normas do núcleo (fontes.json) mantêm o identificador curto (CF, CDC, ...) e os seus
dados em dados/; as remissões delas a outras leis vão para dados/nucleo/. Normas revogadas por inteiro entram só como alvo: o texto delas não responde
pelas suas remissões.

Uso: python3 -I direito/scripts/estruturar_todas.py
"""

import collections
import concurrent.futures
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import estruturar as e  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FONTES = RAIZ / ".fontes" / "todas"
SAIDA = RAIZ / "lean" / "dados" / "todas"
SIGLA = {"lei complementar": "LCP", "decreto-lei": "DEL", "lei": "LEI"}


def indices():
    inventario = json.loads((RAIZ / "inventario.json").read_text())
    nucleo = {n["senado"]: n["id"] for n in json.loads((RAIZ / "fontes.json").read_text())["normas"] if "senado" in n}
    por_ano, por_num = {}, collections.defaultdict(set)
    for n in inventario:
        i = nucleo.get(n["senado"]) or f"{n['sigla']}-{n['numero'] or n['senado']}-{n['ano']}"
        por_ano[(n["sigla"], n["numero"], n["ano"])] = i
        por_num[(n["sigla"], n["numero"])].add(i)
    return por_ano, por_num, set(nucleo.values())


POR_ANO, POR_NUM, NUCLEO = indices()


def resolver(texto: str) -> str | None:
    m = e.LEI_CITADA.match(texto)
    if not m:
        return None
    sigla = SIGLA[e.sem_acento(re.match(r"Lei Complementar|Decreto-Lei|Lei", m["nome"]).group(0))]
    num = m["num"].replace(".", "")
    ano = m["ano"] or m["ano2"]
    if ano:
        a = int(ano)
        if a < 100:
            a += 1900 if a > 26 else 2000
        return POR_ANO.get((sigla, num, a))
    candidatos = POR_NUM.get((sigla, num), set())
    return next(iter(candidatos)) if len(candidatos) == 1 else None


def compilada(ficha: dict, url: str | None) -> bool:
    doc = ficha["DetalheDocumento"]["documentos"]["documento"]
    doc = doc[0] if isinstance(doc, list) else doc
    pubs = doc["publicacoes"]["publicacao"]
    pubs = pubs if isinstance(pubs, list) else [pubs]
    return any(p["tipo"].startswith("ATMVA") and url and url.endswith(f"/{p.get('idBinario')}") for p in pubs)


def uma(item: tuple[str, dict]) -> tuple[str, int, int]:
    ident, info = item
    if info["sha256"] is None:
        return ident, 0, 0
    norma = e.estruturar(ident, FONTES / f"{ident}.html")
    vigente = info["situacao"] != "R"
    refs = e.remissoes(norma, resolver, leis=True, ano=int(ident.rsplit("-", 1)[1])) if vigente else []
    texto = "C" if compilada(json.loads((FONTES / f"{ident}.json").read_text()), info["url"]) else "O"
    with open(SAIDA / f"{ident}.tsv", "w", encoding="utf-8") as f:
        f.write(f"N\t{'V' if vigente else 'R'}\t{texto}\n")
        for end, sit, n, _, orig in norma.disp:
            f.write(f"D\t{end}\t{sit}\t{n}\t{orig}\n")
        for origem, alvo, a, trecho in refs:
            f.write(f"R\t{origem}\t{alvo}\t{a}\t{trecho.replace(chr(9), ' ')}\n")
    return ident, len(norma.disp), len(refs)


def nucleo_externas() -> int:
    """Remissões das normas do núcleo a leis de fora do núcleo, em dados/nucleo/<ID>.tsv. O núcleo
    só resolve remissões entre as suas 15 normas; `lake exe todas` junta estas às dele."""
    pasta = RAIZ / "lean" / "dados" / "nucleo"
    pasta.mkdir(parents=True, exist_ok=True)
    total = 0
    for n in json.loads((RAIZ / "fontes.json").read_text())["normas"]:
        norma = e.estruturar(n["id"])
        refs = [r for r in e.remissoes(norma, resolver, leis=True) if r[1] not in NUCLEO]
        with open(pasta / f"{n['id']}.tsv", "w", encoding="utf-8") as f:
            for origem, alvo, a, trecho in refs:
                f.write(f"R\t{origem}\t{alvo}\t{a}\t{trecho.replace(chr(9), ' ')}\n")
        total += len(refs)
    return total


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    print(f"núcleo: {nucleo_externas()} remissões a outras leis")
    lock = json.loads((RAIZ / "todas.lock.json").read_text())
    itens = [(i, v) for i, v in lock.items() if i not in NUCLEO and v["senado"] not in POR_NUCLEO]
    total_d = total_r = vazias = 0
    with concurrent.futures.ProcessPoolExecutor() as ex:
        for ident, d, r in ex.map(uma, itens, chunksize=50):
            total_d += d
            total_r += r
            vazias += d == 0
    print(f"{len(itens)} normas, {total_d} dispositivos, {total_r} remissões, {vazias} sem dispositivos reconhecidos")


POR_NUCLEO = {n["senado"] for n in json.loads((RAIZ / "fontes.json").read_text())["normas"] if "senado" in n}

if __name__ == "__main__":
    main()
