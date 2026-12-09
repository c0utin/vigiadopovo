"""Baixa o texto de cada norma de direito/inventario.json para direito/.fontes/todas/<ID>.html,
com a ficha do Senado em <ID>.json, e grava direito/todas.lock.json (URL, SHA-256 e situação de
cada uma). Retoma de onde parou: o que já está em disco não é baixado de novo.

ID: SIGLA-NÚMERO-ANO, como LEI-8078-1990 ou DEL-2848-1940.

Uso: python3 -I direito/scripts/baixar_todas.py [--limite N]
"""

import concurrent.futures
import hashlib
import json
import pathlib
import sys
import threading
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import baixar  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DESTINO = RAIZ / ".fontes" / "todas"
TIPOS = ["ATMVA", "ATMVACD", "PUB", "REP"]  # compilação vigente; sem ela, o texto publicado


def ident(n: dict) -> str:
    return f"{n['sigla']}-{n['numero'] or n['senado']}-{n['ano']}"


def lista(x):
    return x if isinstance(x, list) else ([x] if x else [])


def baixar_norma(n: dict) -> dict:
    i = ident(n)
    ficha_p, texto_p = DESTINO / f"{i}.json", DESTINO / f"{i}.html"
    if not ficha_p.exists():
        # Sob carga, o Senado às vezes responde sem "documentos": espera e tenta de novo, sem gravar.
        for tentativa in range(5):
            # O cache do Senado guarda respostas vazias de quando estava sob carga; um parâmetro novo
            # a cada tentativa chega à API.
            d = json.loads(baixar.get(f"{baixar.API}{n['senado']}?v=3&t={tentativa}", "application/json"))
            if "documentos" in d.get("DetalheDocumento", {}):
                break
            time.sleep(2 ** tentativa * 2)
        else:
            raise RuntimeError("ficha sem documentos")
        ficha_p.write_text(json.dumps(d, ensure_ascii=False))
    doc = lista(json.loads(ficha_p.read_text())["DetalheDocumento"]["documentos"]["documento"])[0]
    pubs = lista((doc.get("publicacoes") or {}).get("publicacao"))
    url = next(
        (f"https://legis.senado.leg.br/norma/{n['senado']}/publicacao/{p['idBinario']}"
         for t in TIPOS for p in pubs if p["tipo"] == t and p.get("idBinario")),
        None,
    )
    info = {"senado": n["senado"], "situacao": doc["identificacao"].get("situacao", ""), "url": url}
    if url is None:
        return {**info, "sha256": None}
    if not texto_p.exists():
        corpo = baixar.get(url)
        tmp = texto_p.with_suffix(".tmp")
        tmp.write_bytes(corpo)
        tmp.rename(texto_p)
    return {**info, "sha256": hashlib.sha256(texto_p.read_bytes()).hexdigest()}


def main() -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    normas = json.loads((RAIZ / "inventario.json").read_text())
    if "--limite" in sys.argv:
        normas = normas[: int(sys.argv[sys.argv.index("--limite") + 1])]
    lock, erros, feitos = {}, {}, [0]
    trava = threading.Lock()

    def um(n: dict) -> None:
        try:
            r = baixar_norma(n)
            with trava:
                lock[ident(n)] = r
        except Exception as e:  # noqa: BLE001 - registra e segue; rodar de novo tenta outra vez
            with trava:
                erros[ident(n)] = repr(e)[:200]
        with trava:
            feitos[0] += 1
            if feitos[0] % 500 == 0:
                print(f"{feitos[0]}/{len(normas)} ({len(erros)} erros)", flush=True)

    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        list(ex.map(um, normas))
    (RAIZ / "todas.lock.json").write_text(json.dumps(dict(sorted(lock.items())), ensure_ascii=False, indent=0) + "\n")
    (DESTINO / "erros.json").write_text(json.dumps(erros, ensure_ascii=False, indent=1))
    sem_texto = sum(1 for r in lock.values() if r["sha256"] is None)
    print(f"{len(lock)} normas, {sem_texto} sem texto no Senado, {len(erros)} erros")


if __name__ == "__main__":
    main()
