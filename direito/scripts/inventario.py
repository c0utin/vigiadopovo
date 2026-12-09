"""Lista todas as leis ordinárias, leis complementares e decretos-lei federais que o Senado publica,
de 1824 até hoje, e grava direito/inventario.json: código no Senado, sigla, número, ano e ementa.

Uso: python3 -I direito/scripts/inventario.py
"""

import concurrent.futures
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import baixar  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
TIPOS = ["LEI", "LCP", "DEL"]


def ano(tipo: str, a: int) -> list[dict]:
    d = json.loads(baixar.get(f"{baixar.API}lista?tipo={tipo}&ano={a}", "application/json"))
    docs = (d["ListaDocumento"].get("documentos") or {}).get("documento", [])
    docs = docs if isinstance(docs, list) else [docs]
    return [
        {"senado": int(x["id"]), "sigla": tipo, "numero": x.get("numero", ""), "ano": a,
         "nome": x.get("normaNome", ""), "ementa": x.get("ementa", "")}
        for x in docs
    ]


def main() -> None:
    hoje = datetime.date.today().year
    pedidos = [(t, a) for t in TIPOS for a in range(1824, hoje + 1)]
    normas: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        for lista in ex.map(lambda p: ano(*p), pedidos):
            normas += lista
    normas.sort(key=lambda n: (n["sigla"], n["ano"], n["senado"]))
    (RAIZ / "inventario.json").write_text(json.dumps(normas, ensure_ascii=False, indent=0) + "\n")
    for t in TIPOS:
        print(t, sum(n["sigla"] == t for n in normas))
    print("total", len(normas))


if __name__ == "__main__":
    main()
