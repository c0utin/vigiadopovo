"""Baixa o texto oficial de cada norma de fontes.json para direito/.fontes/
e grava o SHA-256 de cada arquivo em direito/fontes.lock.json.

Uso: python3 -I direito/scripts/baixar.py
"""

import hashlib
import http.client
import json
import pathlib
import time
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FONTES = RAIZ / ".fontes"
API = "https://legis.senado.leg.br/dadosabertos/legislacao/"
# Compilação vigente, na ordem de preferência; sem compilação, o texto publicado.
TIPOS = ["ATMVA", "ATMVACD", "PUB"]


def get(url: str, accept: str = "*/*") -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "vigiadopovo", "Accept": accept})
    for tentativa in range(6):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except (http.client.IncompleteRead, OSError):
            if tentativa == 5:
                raise
            time.sleep(2 ** tentativa * 3)  # o Senado limita a taxa: espera 3, 6, 12, 24, 48 s
    raise AssertionError


def url_senado(codigo: int) -> str:
    d = json.loads(get(f"{API}{codigo}", "application/json"))
    doc = d["DetalheDocumento"]["documentos"]["documento"]
    doc = doc[0] if isinstance(doc, list) else doc
    pubs = doc["publicacoes"]["publicacao"]
    pubs = pubs if isinstance(pubs, list) else [pubs]
    for tipo in TIPOS:
        for p in pubs:
            if p["tipo"] == tipo and p.get("idBinario"):
                return f"https://legis.senado.leg.br/norma/{codigo}/publicacao/{p['idBinario']}"
    raise SystemExit(f"norma {codigo}: sem texto")


def main() -> None:
    FONTES.mkdir(exist_ok=True)
    normas = json.loads((RAIZ / "fontes.json").read_text())["normas"]
    lock = {}
    for n in normas:
        url = n.get("url") or url_senado(n["senado"])
        corpo = get(url)
        (FONTES / f"{n['id']}.html").write_bytes(corpo)
        lock[n["id"]] = {"url": url, "sha256": hashlib.sha256(corpo).hexdigest()}
        print(n["id"], len(corpo), url)
    (RAIZ / "fontes.lock.json").write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
