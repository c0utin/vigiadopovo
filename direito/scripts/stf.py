"""Baixa do STF os acórdãos de controle concentrado (ADI, ADC, ADO, ADPF), com a ata do julgamento e
o índice de legislação citada que a própria Corte mantém, para `.fontes/stf/acordaos.jsonl`.

É o que separa o texto da norma: a compilação do Senado mostra o texto publicado; o STF diz se ele vale,
se vale só com uma leitura (interpretação conforme), se está suspenso por cautelar, ou a partir de quando.
"""

import json
import pathlib
import time
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DESTINO = RAIZ / ".fontes" / "stf" / "acordaos.jsonl"
API = "https://jurisprudencia.stf.jus.br/api/search/search"
CLASSES = ["ADI", "ADC", "ADO", "ADPF"]
CAMPOS = [
    "id", "titulo", "processo_classe_processual_unificada_classe_sigla",
    "processo_classe_processual_unificada_incidente_sigla", "processo_numero", "julgamento_data",
    "publicacao_data", "acordao_ata", "ementa_texto", "documental_legislacao_citada_texto",
    "documental_tese_texto", "procedencia_geografica_uf_sigla", "inteiro_teor_url",
]
PAGINA = 250


def buscar(corpo: dict) -> dict:
    for tentativa in range(6):
        try:
            req = urllib.request.Request(API, data=json.dumps(corpo).encode(), method="POST", headers={
                "Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (vigiadopovo/direito)",
                "Origin": "https://jurisprudencia.stf.jus.br"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)["result"]
        except Exception as e:  # noqa: BLE001 - rede instável: tenta de novo
            print(f"  erro ({e}); tentativa {tentativa + 1}")
            time.sleep(2 ** tentativa)
    raise SystemExit("STF fora do ar")


def main() -> None:
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with open(DESTINO, "w", encoding="utf-8") as f:
        for classe in CLASSES:
            filtro = {"bool": {"filter": [
                {"query_string": {"fields": ["base"], "query": "acordaos"}},
                {"query_string": {"fields": ["processo_classe_processual_unificada_classe_sigla"], "query": classe}},
            ]}}
            inicio = 0
            while True:
                r = buscar({"query": filtro, "from": inicio, "size": PAGINA, "_source": CAMPOS,
                            "sort": [{"julgamento_data": "asc"}, {"id": "asc"}], "track_total_hits": True})
                hits = r["hits"]["hits"]
                for h in hits:
                    f.write(json.dumps(h["_source"], ensure_ascii=False) + "\n")
                total += len(hits)
                inicio += len(hits)
                print(f"{classe}: {inicio}/{r['hits']['total']['value']}")
                if len(hits) < PAGINA:
                    break
                time.sleep(0.5)
    print(f"{total} acórdãos")


if __name__ == "__main__":
    main()
