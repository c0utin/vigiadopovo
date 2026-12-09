"""Votações nominais do Plenário da Câmara (2019 em diante) para o modelo de sentido em Lean.

Baixa os arquivos de dados abertos da Câmara para direito/.fontes/camara/ (retoma o que já
baixou), decide qual regra de aprovação vale para cada votação e o que o registro declara, e grava:

- lean/dados/sentido/votacoes.tsv: uma linha por votação, com a regra que decidiu cada campo;
- lean/Direito/Sentido/Dados.lean: os mesmos fatos em números, para o kernel.

As decisões de leitura que dependem do texto (qual regra vale, o que "Sim" quis dizer) ficam aqui
e vão nomeadas na coluna `regra_*`; as que dependem só dos números ficam no Lean (Sentido.lean).

Uso: python3 -I direito/scripts/sentido.py
"""

import collections
import http.client
import json
import pathlib
import re
import time
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FONTES = RAIZ / ".fontes" / "camara"
ARQUIVOS = "https://dadosabertos.camara.leg.br/arquivos"
API = "https://dadosabertos.camara.leg.br/api/v2/proposicoes/"
ANOS = range(2019, 2027)
NOMES = ["votacoes", "votacoesVotos", "votacoesProposicoes"]
TSV = RAIZ / "lean" / "dados" / "sentido" / "votacoes.tsv"
LEAN = RAIZ / "lean" / "Direito" / "Sentido" / "Dados.lean"


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "vigiadopovo"})
    for tentativa in range(7):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except (http.client.IncompleteRead, OSError):
            if tentativa == 6:
                raise
            time.sleep(2**tentativa * 3)  # a Câmara responde 429 a rajadas
    raise AssertionError


def arquivo(nome: str, ano: int) -> list:
    caminho = FONTES / f"{nome}-{ano}.json"
    if not caminho.exists():
        caminho.write_bytes(get(f"{ARQUIVOS}/{nome}/json/{nome}-{ano}.json"))
    return json.loads(caminho.read_bytes())["dados"]


# O que vai a voto antes ou em torno da matéria: decide-se por maioria simples (CF, art. 47),
# mesmo dentro de PEC ou PLP. A urgência do art. 155 do RICD é a exceção: maioria absoluta.
PROCEDIMENTO = re.compile(
    r"[Rr]equerimento|[Pp]refer[êe]ncia|admissibilidade|[Rr]ecurso|apreciação preliminar"
    r"|[Vv]otação preliminar"
)
# Matérias que a Constituição manda decidir "pela maioria de seus membros" (absoluta).
ABSOLUTA = {
    "PLP": "lei-complementar",  # CF, art. 69; RICD, art. 183, § 1º
    "SAP": "sustacao-acao-penal",  # CF, art. 53, § 3º
    "REP": "perda-de-mandato",  # CF, art. 55, § 2º
    "CMC": "medida-cautelar",  # CF, art. 53, § 2º; STF, ADI 5526; Câmara, votação 2236326-12
}


def materia(tipo: str, texto: str, ementa: str) -> tuple[str, str]:
    if PROCEDIMENTO.search(texto):
        # "relevância e urgência" é pressuposto de medida provisória (CF, art. 62), não o regime.
        pedido = re.sub(r"relevância e urgência", "", texto + " " + ementa)
        if re.search(r"urg[êe]ncia", pedido, re.I) and "154" not in pedido:
            return "absoluta", "urgencia-155"  # RICD, art. 155
        return "comum", "procedimento"
    if tipo == "PEC":
        return "constitucional", "emenda-constitucional"  # CF, art. 60, § 2º; RICD, art. 202, § 7º
    if tipo in ABSOLUTA:
        return "absoluta", ABSOLUTA[tipo]
    return "comum", "maioria-simples"  # CF, art. 47; RICD, art. 183


def declarado(desc: str, abertura: str, aprovacao) -> tuple[bool | None, str]:
    """O lado "Sim" venceu, segundo o registro? E a regra de leitura usada."""
    d = desc.strip()
    if re.match(r"(Aprovad|Acatad|Restabelecid|Fica estabelecida)", d):
        return True, "verbo-aprovado"
    if re.match(r"(Rejeitad|Suprimid)", d):
        return False, "verbo-rejeitado"
    if d.startswith("Mantid"):
        # "Mantido o texto aprovado pela Câmara. Rejeitada a Emenda": caiu a emenda do Senado.
        if "aprovado pela Câmara" in d.split(".")[0]:
            return False, "mantido-texto-da-camara"
        # Destaque que traz texto de fora para substituir o aprovado (art. 161, IV, ou "para fins
        # de substituição"): o "Sim" é a troca, e "mantido" é o texto que já estava.
        if re.search(r"substituição|161, IV\b|inclusão no Substitutivo", abertura):
            return False, "mantido-destaque-de-mudanca"
        return True, "mantido-destaque-de-texto"  # RICD, art. 162, VI: Sim mantém o destacado
    if aprovacao is not None:
        return bool(aprovacao), "campo-aprovacao"
    return None, "sem-resultado"


def contagem_proclamada(desc: str):
    def n(padrao: str):
        m = re.search(padrao, desc)
        return int(m.group(1)) if m else None

    s, nao = n(r"\bSim:?\s*(\d+)"), n(r"\b[Nn]ão:?\s*(\d+)")
    if s is None or nao is None:
        return None
    return s, nao, n(r"[Aa]bsten\w*:?\s*(\d+)") or 0


def main() -> None:
    FONTES.mkdir(parents=True, exist_ok=True)
    tipos: dict[int, tuple[str, str]] = {}
    votacoes = {}
    votos: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for ano in ANOS:
        for x in arquivo("votacoesProposicoes", ano):
            p = x["proposicao_"]
            tipos[p["id"]] = (p.get("siglaTipo") or "", p.get("ementa") or "")
        for v in arquivo("votacoes", ano):
            if v.get("siglaOrgao") == "PLEN":
                votacoes[v["id"]] = v
        for x in arquivo("votacoesVotos", ano):
            if x["idVotacao"] in votacoes:
                votos[x["idVotacao"]][x["voto"]] += 1

    # Votações cujo número não está nos arquivos (em geral requerimentos): pela API.
    cache_api = FONTES / "proposicoes-api.json"
    api = json.loads(cache_api.read_text()) if cache_api.exists() else {}
    for vid in votos:
        pid = vid.rsplit("-", 1)[0]
        if int(pid) not in tipos and pid not in api:
            d = json.loads(get(API + pid))["dados"]
            api[pid] = {"siglaTipo": d["siglaTipo"], "ementa": d["ementa"]}
            time.sleep(0.3)
    cache_api.write_text(json.dumps(api, ensure_ascii=False))
    for pid, d in api.items():
        tipos.setdefault(int(pid), (d["siglaTipo"], d["ementa"] or ""))

    linhas = []
    fora = collections.Counter()
    for vid in sorted(votos, key=lambda i: (votacoes[i]["dataHoraRegistro"] or "", i)):
        v, c = votacoes[vid], votos[vid]
        if "" in c:  # eleição de pessoa, com voto em nome: fora do modelo
            fora["eleicao"] += 1
            continue
        desc = re.sub(r"\s+", " ", v.get("descricao") or "")
        abertura = (v.get("ultimaAberturaVotacao") or {}).get("descricao") or ""
        tipo, ementa = tipos[int(vid.rsplit("-", 1)[0])]
        dec, regra_dec = declarado(desc, abertura, v.get("aprovacao"))
        if dec is None:
            fora["sem-resultado"] += 1
            continue
        mat, regra_mat = materia(tipo, desc + " " + abertura, ementa if tipo == "REQ" else "")
        painel = (c["Sim"], c["Não"], c["Abstenção"], c["Obstrução"], c["Artigo 17"])
        linhas.append(
            {
                "id": vid,
                "data": v["data"],
                "tipo": tipo,
                "materia": mat,
                "regra_materia": regra_mat,
                "declarado": dec,
                "regra_declarado": regra_dec,
                "painel": painel,
                "proclamado": contagem_proclamada(desc),
                "descricao": desc[:300],
            }
        )

    TSV.parent.mkdir(parents=True, exist_ok=True)
    with TSV.open("w") as f:
        f.write(
            "id\tdata\ttipo\tmateria\tregra_materia\tdeclarado\tregra_declarado"
            "\tsim\tnao\tabst\tobst\tart17\tp_sim\tp_nao\tp_abst\tdescricao\n"
        )
        for x in linhas:
            p = x["proclamado"] or ("", "", "")
            f.write(
                "\t".join(
                    map(
                        str,
                        [x["id"], x["data"], x["tipo"], x["materia"], x["regra_materia"],
                         int(x["declarado"]), x["regra_declarado"], *x["painel"], *p,
                         x["descricao"]],
                    )
                )
                + "\n"
            )

    def cont(t) -> str:
        return "⟨" + ", ".join(map(str, t)) + "⟩"

    lotes = collections.defaultdict(list)
    for x in linhas:
        p = x["proclamado"]
        proc = "none" if p is None else f"some {cont(p)}"
        lotes[x["data"][:4]].append(
            f"  ⟨.{x['materia']}, {cont(x['painel'])}, {proc}, {str(x['declarado']).lower()}⟩"
        )
    LEAN.parent.mkdir(parents=True, exist_ok=True)
    with LEAN.open("w") as f:
        f.write(
            "-- Gerado por direito/scripts/sentido.py a partir dos dados abertos da Câmara. Não edite.\n"
            "import Direito.Sentido\n\nnamespace Direito.Sentido\n\n"
        )
        for ano, regs in lotes.items():
            f.write(f"def votacoes{ano} : List Votacao := [\n" + ",\n".join(regs) + "\n]\n\n")
        f.write(
            "def votacoes : List Votacao :=\n  "
            + " ++ ".join(f"votacoes{a}" for a in lotes)
            + "\n\n/-- O identificador da Câmara de cada votação, na mesma ordem. -/\n"
            "def ids : Array String := #[\n"
            + ",\n".join(f'  "{x["id"]}"' for x in linhas)
            + "\n]\n\nend Direito.Sentido\n"
        )
    print(len(linhas), "votações;", dict(fora), "fora do modelo")
    print(collections.Counter(x["regra_materia"] for x in linhas))
    print(collections.Counter(x["regra_declarado"] for x in linhas))


if __name__ == "__main__":
    main()
