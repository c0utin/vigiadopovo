"""Conta, nos 27 Tribunais de Justiça, as ações diretas de inconstitucionalidade estaduais (classe 95 da
TPU do CNJ) e o desfecho de cada uma, pela API pública do DataJud, para `resultados/tj-adi.tsv`.

O STF julga leis contra a Constituição Federal; o TJ julga leis estaduais e municipais contra a
Constituição do Estado. É o controle que mais derruba lei municipal, e quase ninguém o acompanha.

Uso: `python3 -I scripts/tj.py [pasta-de-cache]`. Com a pasta, cada tribunal é baixado uma vez só.

O desfecho vem dos códigos de movimento da TPU (Tabela Processual Unificada do CNJ), conferidos um a um
na árvore da TPU (gateway.cloud.pje.jus.br/tpu) sobre os movimentos que de fato aparecem nas ADIs:

- procedentes: 219 Procedência (Julgamento > Com Resolução do Mérito > Procedência).
- parcialmente: 221 Procedência em Parte; 12329 Pedido conhecido em parte e procedente.
- improcedentes: 220 Improcedência.
  Se o processo tem mais de um desses (embargos, retificação), vale o último pela data do movimento.
- extintas_ou_outros: sem nenhum dos códigos de mérito acima, mas com
  - extinção sem mérito: 218 Sem Resolução de Mérito, 236 Negação de Seguimento, 12459 Prejudicado e os
    filhos de 456 Extinção (454 Indeferimento da inicial, 458 Abandono, 459 Ausência de pressupostos,
    460 Perempção/litispendência/coisa julgada, 461 Ausência das condições da ação, 463 Desistência,
    12325 Perda do objeto);
  - julgamento registrado sem o sinal: 385 Com Resolução do Mérito (sem filho), 12200 Deliberado em
    Sessão > Julgado > Mérito;
  - ou processo encerrado sem decisão codificada: 22 Baixa Definitiva, 246 Arquivamento Definitivo,
    12430 Determinação de Arquivamento, 848 Trânsito em julgado (é aí que caem as declinadas por
    941 Incompetência e as arquivadas sem decisão lançada).
- sem_julgamento: nada disso, ou seja, ainda em curso.

Não contam como desfecho: liminar (339 Concessão > Liminar, 892 Concessão em parte > Liminar,
792 Não-Concessão > Liminar, 348 Revogação > Liminar, 12201 Julgado > Liminar), pois a cautelar só
suspende a lei; nem 237/238/239 Provimento/Não-Provimento, 198/200/871 Embargos, 230 Recurso prejudicado,
235 Não conhecimento de recurso, que são de agravos e embargos dentro da ADI, não da ação.
"""

import collections
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "resultados" / "tj-adi.tsv"
API = "https://api-publica.datajud.cnj.jus.br/api_publica_{}/_search"
CHAVE = "cDZHYzlZa0JadVREZDJCendQbXY6SkJlTzNjLV9TRENyQk1RdnFKZGRQdw=="  # chave pública divulgada pelo CNJ
TRIBUNAIS = {
    "tjac": "AC", "tjal": "AL", "tjam": "AM", "tjap": "AP", "tjba": "BA", "tjce": "CE", "tjdft": "DF",
    "tjes": "ES", "tjgo": "GO", "tjma": "MA", "tjmg": "MG", "tjms": "MS", "tjmt": "MT", "tjpa": "PA",
    "tjpb": "PB", "tjpe": "PE", "tjpi": "PI", "tjpr": "PR", "tjrj": "RJ", "tjrn": "RN", "tjro": "RO",
    "tjrr": "RR", "tjrs": "RS", "tjsc": "SC", "tjse": "SE", "tjsp": "SP", "tjto": "TO",
}
CLASSE_ADI = 95
CAMPOS = ["numeroProcesso", "dataAjuizamento", "grau", "orgaoJulgador.nome",
          "movimentos.codigo", "movimentos.nome", "movimentos.dataHora"]
PAGINA = 100  # o balanceador corta em ~60 s (HTTP 504); páginas maiores estouram esse prazo

# Códigos da TPU (Tabela Processual Unificada do CNJ); ver o mapeamento no começo do arquivo.
MERITO = {219: "procedentes", 221: "parcialmente", 12329: "parcialmente", 220: "improcedentes"}
EXTINCAO = {218, 236, 12459, 456, 454, 458, 459, 460, 461, 463, 12325}
JULGADO_SEM_SINAL = {385, 12200}
ENCERRAMENTO = {22, 246, 848, 12430}


def buscar(tj: str, corpo: dict) -> dict:
    """O DataJud vive sobrecarregado: rejeita a consulta inteira ou responde só com parte dos shards.
    Resposta parcial conta como erro, senão o total sai menor do que é."""
    for tentativa in range(6):
        try:
            req = urllib.request.Request(API.format(tj), data=json.dumps(corpo).encode(), method="POST", headers={
                "Content-Type": "application/json", "Authorization": f"APIKey {CHAVE}",
                "User-Agent": "vigiadopovo/direito"})
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)
            if d["_shards"]["failed"]:
                raise RuntimeError(f"{d['_shards']['failed']} de {d['_shards']['total']} shards falharam")
            return d
        except urllib.error.HTTPError as e:
            print(f"  {tj}: HTTP {e.code}; tentativa {tentativa + 1}")
        except Exception as e:  # noqa: BLE001 - rede instável: tenta de novo
            print(f"  {tj}: erro ({e}); tentativa {tentativa + 1}")
        time.sleep(min(5 * 2 ** tentativa, 300))
    raise ConnectionError(f"DataJud fora do ar ({tj})")


def baixar(tj: str, parcial: pathlib.Path | None) -> list[dict]:
    """Todos os registros da classe 95, de página em página (search_after), do mais antigo ao mais novo.
    Com `parcial`, cada página vai para o disco assim que chega e a próxima execução continua dali:
    num dia ruim do DataJud, um tribunal grande leva várias tentativas."""
    docs, depois = [], None
    if parcial and parcial.exists():
        for linha in parcial.open(encoding="utf-8"):
            h = json.loads(linha)
            docs.append(h["doc"])
            depois = h["sort"]
        print(f"{tj}: retomando depois de {len(docs)} registros")
    while True:
        corpo = {"size": PAGINA, "_source": CAMPOS, "track_total_hits": True,
                 "query": {"match": {"classe.codigo": CLASSE_ADI}},
                 "sort": [{"@timestamp": "asc"}, {"id.keyword": "asc"}]}
        if depois:
            corpo["search_after"] = depois
        r = buscar(tj, corpo)
        hits = r["hits"]["hits"]
        docs += [h["_source"] for h in hits]
        if parcial:
            with parcial.open("a", encoding="utf-8") as f:
                f.writelines(json.dumps({"sort": h["sort"], "doc": h["_source"]}, ensure_ascii=False) + "\n"
                             for h in hits)
        print(f"{tj}: {len(docs)}/{r['hits']['total']['value']}")
        if len(hits) < PAGINA:
            return docs
        depois = hits[-1]["sort"]
        time.sleep(1)


def carregar(tj: str, cache: pathlib.Path | None) -> list[dict]:
    """Com uma pasta de cache, baixa cada tribunal uma vez só (útil para recalcular sem martelar o CNJ)."""
    arquivo = cache / f"{tj}.jsonl" if cache else None
    if arquivo and arquivo.exists():
        return [json.loads(linha) for linha in arquivo.open(encoding="utf-8")]
    if not arquivo:
        return baixar(tj, None)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    parcial = cache / f"{tj}.parcial.jsonl"
    docs = baixar(tj, parcial)
    arquivo.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in docs), encoding="utf-8")
    parcial.unlink(missing_ok=True)
    return docs


def processos(docs: list[dict]) -> dict[str, dict]:
    """O DataJud guarda um registro por processo e grau (G2, às vezes também TR ou SUP): junta pelo número,
    com os movimentos sem repetição e a data de ajuizamento mais antiga."""
    por_numero: dict[str, dict] = {}
    for d in docs:
        p = por_numero.setdefault(d["numeroProcesso"], {"ano": None, "movimentos": {}})
        ano = str(d.get("dataAjuizamento") or "")[:4]
        if ano.isdigit() and 1988 <= int(ano) <= time.gmtime().tm_year and (not p["ano"] or ano < p["ano"]):
            p["ano"] = ano
        for m in d.get("movimentos") or []:
            if m.get("codigo"):
                p["movimentos"][(m["codigo"], m.get("dataHora") or "")] = m
    return por_numero


def desfecho(movimentos: dict) -> str:
    codigos = {c for c, _ in movimentos}
    merito = sorted((data, MERITO[c]) for c, data in movimentos if c in MERITO)
    if merito:
        return merito[-1][1]
    if codigos & (EXTINCAO | JULGADO_SEM_SINAL | ENCERRAMENTO):
        return "extintas_ou_outros"
    return "sem_julgamento"


def main() -> None:
    cache = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
    colunas = ["procedentes", "parcialmente", "improcedentes", "extintas_ou_outros", "sem_julgamento"]
    linhas, por_ano, total, faltam = [], collections.Counter(), collections.Counter(), []
    for tj, uf in TRIBUNAIS.items():
        try:
            ps = processos(carregar(tj, cache))
        except ConnectionError as e:
            # Linha em branco em vez de zero: zero diria que o tribunal não tem ADI. Com cache, rodar
            # de novo baixa só os que faltaram.
            print(e)
            faltam.append(tj.upper())
            linhas.append([tj.upper(), uf, *[""] * (len(colunas) + 3)])
            continue
        cont = collections.Counter(desfecho(p["movimentos"]) for p in ps.values())
        anos = sorted(p["ano"] for p in ps.values() if p["ano"])
        por_ano.update(anos)
        total.update(cont)
        total["adis"] += len(ps)
        linhas.append([tj.upper(), uf, len(ps), *(cont[c] for c in colunas),
                       anos[0] if anos else "", anos[-1] if anos else ""])
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    with open(DESTINO, "w", encoding="utf-8") as f:
        f.write("\t".join(["tribunal", "uf", "adis", *colunas, "primeiro_ano", "ultimo_ano"]) + "\n")
        for linha in linhas:
            f.write("\t".join(map(str, linha)) + "\n")
    print(f"\n{total['adis']} ADIs estaduais em {len(linhas) - len(faltam)} tribunais")
    if faltam:
        print("sem dados (DataJud não respondeu):", ", ".join(faltam))
    for c in colunas:
        print(f"  {c}: {total[c]}")
    print("por ano de ajuizamento:", ", ".join(f"{a}: {n}" for a, n in sorted(por_ano.items())))


if __name__ == "__main__":
    main()
