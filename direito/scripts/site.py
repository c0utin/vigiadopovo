"""Resume os resultados de direito/resultados/ para a página /leis/ do site, em
src/lib/data/leis.json. Só contagens e os exemplos conferidos no texto oficial; as listas completas
ficam nos TSV do repositório.

Uso: python3 -I direito/scripts/site.py
"""

import collections
import csv
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
RES = RAIZ / "resultados"
LEAN = RAIZ / "lean"
ACORDAOS = RAIZ / ".fontes" / "stf" / "acordaos.jsonl"
SAIDA = RAIZ.parent / "src" / "lib" / "data" / "leis.json"
STF = "https://portal.stf.jus.br/processos/listarProcessos.asp?classe={}&numeroProcesso={}"


# Falhas de remissão: as que o kernel fixa em todas as leis (gerar_lean.py todas).
REMISSOES = {"lei-revogada", "revogado", "inexistente", "vetado", "inconstitucional"}

def tsv(nome: str) -> list[dict]:
    p = RES / nome
    return list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")) if p.exists() else []


def senado(ident: str) -> str | None:
    for lock in ("fontes.lock.json", "todas.lock.json"):
        d = json.loads((RAIZ / lock).read_text())
        if ident in d and d[ident].get("url"):
            return d[ident]["url"]
    return None


def stf(processo: str) -> str:
    classe, numero = processo.split()[:2]
    return STF.format(classe, numero)


# Exemplos conferidos um a um no texto do Senado e na ata do STF.
TEXTO_SEM_AVISO = [
    ("LEI-9649-1998", "Lei 9.649/1998, art. 58", "Conselhos profissionais como entidades privadas.", "ADI 1717", 2002),
    ("LEI-8870-1994", "Lei 8.870/1994, art. 19", "Depósito prévio para discutir débito com o INSS na Justiça.", "ADI 1074", 2007),
    ("LEI-13109-2015", "Lei 13.109/2015, art. 3º, § 1º", "Licença menor para militares que adotam criança com mais de 1 ano.", "ADI 6603", 2022),
    ("LEI-8906-1994", "Estatuto da OAB, art. 24, § 3º", "Nulidade de cláusula que tire do advogado os honorários de sucumbência.", "ADI 1194", 2009),
    ("LEI-9696-1998", "Lei 9.696/1998, art. 4º", "Criação do Conselho Federal de Educação Física por lei de iniciativa parlamentar.", "ADI 3428", 2023),
    ("LEI-9096-1995", "Lei 9.096/1995, art. 11-A, § 3º, III", "Prazo para registrar federação partidária.", "ADI 7021", 2025),
    ("CF", "Constituição, art. 100, § 9º", "Compensação de precatórios com dívida ativa.", "ADI 7047", 2023),
    ("LEI-12844-2013", "Lei 12.844/2013, art. 39, § 4º", "Presunção de boa-fé de quem compra ouro.", "ADI 7273", 2025),
]
LEITURAS = [
    ("Código Civil, arts. 186 e 927", "Jornalista ou veículo só responde civilmente em caso inequívoco de dolo ou culpa grave.", "ADI 7055"),
    ("CLT, art. 625-D", "Comissão de conciliação prévia não é obrigatória antes de ir à Justiça.", "ADI 2139"),
    ("CPP, art. 483, § 2º", "Tribunal pode anular absolvição do júri que possa ter usado a tese da legítima defesa da honra.", "ADPF 779"),
    ("Constituição, art. 114, I", "Justiça do Trabalho não julga servidor estatutário.", "ADI 3395"),
]
FALHAS_TEXTO = [
    ("Constituição, art. 29, XIV", "Cita o parágrafo único do art. 28, que virou §§ 1º e 2º."),
    ("Constituição, art. 96, I, e", "Cita o parágrafo único do art. 169, hoje §§ 1º a 7º."),
    ("ECA, art. 90, § 2º", "Cita o parágrafo único do art. 4º, hoje § 1º (Lei 15.240/2025)."),
    ("CPP, art. 282, § 4º", "Cita o parágrafo único do art. 312, hoje §§ 1º a 4º (Lei 13.964/2019)."),
    ("CLT, art. 896-C, § 14", "Cita o CPC de 1973, revogado em 2016."),
    ("LC 141/2012, art. 25", "Cita o parágrafo único do art. 160 da Constituição, hoje § 1º."),
]
CIDADES = [
    ("ADPF 457", "Novo Gama (GO)", "Lei 1.516/2015, que proibia falar de gênero nas escolas.", "nula"),
    ("ADPF 1161", "Petrópolis (RJ)", "Lei 8.585/2023, proibição da linguagem neutra.", "nula"),
    ("ADPF 413", "Guaraci (SP)", "Lei 1.171/1987, anterior à Constituição.", "nao-recepcionada"),
    ("ADPF 889", "Manaus (AM)", "Lei 1.746/1984 não recepcionada; Leis 786/2004 e 227/1993 inconstitucionais, com efeito a partir de 2022.", "nao-recepcionada"),
    ("ADPF 1151", "Balneário Camboriú (SC)", "Lei 4.797/2023, na íntegra.", "nula"),
]


QUEBRAS = [
    ("quebrou-depois", "Escrita certa, quebrou depois"),
    ("mesmo-ano", "Escrita e quebrada no mesmo ano"),
    ("nasceu-quebrada", "Já nasceu quebrada"),
    ("indeterminado", "Sem data (quase toda na Constituição)"),
]
# Conferidas na nota do texto do Senado e no conteúdo do parágrafo.
CORRECOES = [
    ("Lei 9.602/1998, art. 4º", "parágrafo único do art. 320 do CTB", "§ 1º do art. 320 (Lei 13.281/2016)"),
    ("CPP, art. 282, § 4º", "parágrafo único do art. 312", "§ 1º do art. 312 (Lei 13.964/2019)"),
    ("ECA, art. 90, § 2º", "parágrafo único do art. 4º", "§ 1º do art. 4º (Lei 15.240/2025)"),
]
# Projetos que mexem em lei já quebrada ou com decisão do STF (resultados/correlacoes/projetos_lei_quebrada.tsv).
PROJETOS_QUEBRADA = [
    ("PL 479/2015", "Reescreve o art. 35-A da LDB, revogado em 2024 pela Lei 14.945."),
    ("PL 5854/2026", "Reescreve o art. 10 da Lei 9.249/1995, que já cita um art. 6º-A inexistente, e cita um art. 16-A que também não existe."),
    ("PL 5966/2026", "Cita o inciso IV do § 2º do art. 55 da Lei de Crimes Ambientais; o art. 55 só tem parágrafo único."),
    ("PL 6040/2026", "Cita um art. 4º-B da Lei 15.392/2026 que não existe."),
    ("PLP 299/2026", "Cita o art. 3º da LC 200/2023, que o STF mandou ler de um só jeito (ADI 7641); o texto não avisa."),
    ("PL 5864/2026", "Cita o art. 20 do Código Civil, com interpretação fixada pelo STF (ADI 4815)."),
]
APELIDOS = {"Lei 14.133/2021": "Nova Lei de Licitações", "Lei 8.112/1990": "Regime dos servidores federais",
            "Lei 13.105/2015": "Código de Processo Civil", "Lei 15.257/2025": "Revogou a Lei Orgânica da Previdência",
            "Lei 9.649/1998": "Organização dos ministérios", "Lei 10.406/2002": "Código Civil"}
NOMES = {"LEI-8666-1993": "Lei 8.666/1993 (licitações)", "LEI-1711-1952": "Lei 1.711/1952 (servidores)",
         "LEI-5869-1973": "CPC de 1973", "LEI-8490-1992": "Lei 8.490/1992 (ministérios)", "LEI-3071-1916": "Código Civil de 1916"}


# Conferidos nas atas (resultados/controversias/superacao_casos.tsv). Amostra escolhida, não exaustiva.
SUPERACOES = [
    ("Vaquejada", "ADI 4983 (2016) derrubou a lei do Ceará", "Lei 13.364/2016 e EC 96/2017",
     "EC mantida (ADI 5728, 2025); a lei, com interpretação conforme (ADI 5772, 2026)"),
    ("Foro de ex-autoridades", "STF cancelou a Súmula 394 (1999)", "Lei 10.628/2002", "Lei derrubada (ADI 2797, 2005)"),
    ("Tempo de TV de partidos novos", "ADI 4430 (2012)", "Lei 12.875/2013", "Lei derrubada (ADI 5105, 2015)"),
    ("Contribuição de inativos", "ADI 2010 MC (1999)", "EC 41/2003", "EC mantida (ADI 3105, 2004)"),
    ("Compensação de precatórios", "ADI 4357 (2013)", "EC 113/2021 reeditou o mesmo § 9º", "Derrubada de novo (ADI 7047, 2023)"),
    ("Marco temporal", "RE 1.017.365 (2023)", "Lei 14.701/2023", "O marco caiu; o resto da lei ficou (ADC 87, 2025)"),
]
# ADOs procedentes cuja omissão segue sem lei no corpus (conferido; ADO 67 foi suprida pela LC 227/2026).
OMISSOES = [
    ("ADO 82", "Crime de retenção dolosa do salário (CF, art. 7º, X): prazo de 180 dias, de 2025."),
    ("ADO 74", "Adicional de penosidade (CF, art. 7º, XXIII): prazo de 18 meses, de 2024."),
    ("ADO 73", "Proteção do trabalhador diante da automação (CF, art. 7º, XXVII): prazo de 24 meses, de 2025."),
]


def grafo(sub: list[dict], decisoes: list[list[str]]) -> dict:
    """Matriz estado × artigo da CF (derrubadas de normas locais) e as contagens do diagrama de níveis."""
    g = json.loads((RES / "grafo" / "site.json").read_text(encoding="utf-8"))
    arts = sorted((x for x in g["nos"] if x["tipo"] == "cf"), key=lambda x: -x["derrubam"])[:8]
    ufs = sorted((x for x in g["nos"] if x["tipo"] == "uf"), key=lambda x: -x["stf_derrubam"])
    cel = {(a["de"], a["para"]): a["n"] for a in g["arestas"] if a["tipo"] == "derrubada-com-parametro"}
    esfera = collections.Counter(r["esfera"] for r in sub)
    return {
        "artigos": [{"id": a["id"], "rotulo": a["label"].removeprefix("CF, "), "n": a["derrubam"]} for a in arts],
        "ufs": [{"uf": u["label"], "n": u["stf_derrubam"], "celulas": [cel.get((u["id"], a["id"]), 0) for a in arts]}
                for u in ufs],
        "derrubamSubnacional": g["numeros"]["decisoes_stf_derrubam_subnacional"],
        "niveis": {"federal": sum(1 for d in decisoes if not d[1].startswith("Res. SF")),
                   "senado": sum(1 for d in decisoes if d[1].startswith("Res. SF")),
                   "estadual": esfera["estadual"], "distrital": esfera["distrital"], "municipal": esfera["municipal"]},
    }


# As votações em que a regra não dá o resultado declarado, conferidas no registro da Câmara.
DIVERGENCIAS = {
    "2613731-65": "Destaque de emenda a projeto de lei, 20/5/2026: 182 a 182, registrado como aprovado. "
                  "Empate cabe ao Presidente desempatar (RICD, art. 180, § 3º), e o painel não traz o voto dele.",
    "2236326-19": "Medida cautelar do STF contra deputado, 5/2/2020: o parecer passou com 233 votos, abaixo de 257, "
                  "40 minutos depois de a Câmara votar, por 407 a 5, que manter a medida exigia maioria absoluta. "
                  "A maioria qualificada pesava sobre quem queria manter, e o registro não diz para que lado ia o parecer.",
}
LACUNAS = [
    ("Que contagem vale", "A proclamada pelo Presidente, não a do painel", "RICD, art. 182", "muda_fonte"),
    ("Quem conta para o quórum", "Quem votou e o Presidente; obstrução não", "RICD, art. 82, § 6º, e a prática", "muda_presenca"),
    ("O que é \"maioria dos votos\"", "Mais Sim do que Não; abstenção só dá quórum", "RICD, art. 183, § 2º", "muda_maioria"),
]
API_VOTACAO = "https://dadosabertos.camara.leg.br/api/v2/votacoes/{}"


def sentido() -> dict:
    """Resumo de `lake exe sentido` (resultados/sentido/votacoes.tsv)."""
    res = tsv("sentido/votacoes.tsv")
    fatos = {r["id"]: r for r in csv.DictReader(open(LEAN / "dados" / "sentido" / "votacoes.tsv", encoding="utf-8"),
                                                delimiter="\t")}
    divergem = [r["id"] for r in res if r["diverge"] == "1"]
    assert set(divergem) == set(DIVERGENCIAS), divergem  # uma divergência nova precisa ser lida antes
    vencidas = [fatos[r["id"]] for r in res if r["vencida_pelo_quorum"] == "1"]
    datas = sorted(f["data"] for f in fatos.values())
    return {
        "votacoes": len(res), "de": datas[0][:4], "ate": datas[-1][:4],
        "batem": len(res) - len(divergem),
        "dependem": sum(any(r[k] == "1" for _, _, _, k in LACUNAS) for r in res),
        "lacunas": [{"lacuna": l, "escolha": e, "fonte": f, "votacoes": sum(r[k] == "1" for r in res)}
                    for l, e, f, k in LACUNAS],
        "divergencias": [{"id": i, "texto": DIVERGENCIAS[i], "url": API_VOTACAO.format(i)} for i in divergem],
        "vencidas": len(vencidas),
        "vencidasPor": dict(collections.Counter(
            {"urgencia-155": "urgência", "emenda-constitucional": "PEC", "lei-complementar": "lei complementar"}
            .get(f["regra_materia"], "outras") for f in vencidas).most_common()),
    }


def main() -> None:
    if sys.argv[1:] == ["--sentido"]:  # só esta parte; o resto exige as fontes do STF e do Senado
        dados = json.loads(SAIDA.read_text(encoding="utf-8"))
        dados["sentido"] = sentido()
        SAIDA.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    corpus, todas, projetos, norma = tsv("corpus.tsv"), tsv("todas.tsv"), tsv("projetos.tsv"), tsv("norma.tsv")
    sub, tj = tsv("stf-estados-municipios.tsv"), tsv("tj-adi.tsv")
    nucleo = sorted((LEAN / "dados").glob("*.tsv"))
    nucleo_linhas = [l for f in nucleo for l in f.read_text(encoding="utf-8").splitlines()]
    # \"29161 leis, 513530 dispositivos, 57062 remissões verificadas, ...\", que `lake exe todas` escreve no stderr
    resumo = {k: int(v) for v, k in re.findall(r"(\d+) ([^,\d]+?)(?=,|$)", (RES / "todas-resumo.txt").read_text(encoding="utf-8").strip())}
    decisoes = [l.split("\t") for l in (LEAN / "dados" / "stf" / "decisoes.tsv").read_text(encoding="utf-8").splitlines()]
    tipos = collections.Counter(r["tipo"] for r in todas)
    # Um dispositivo atingido por duas decisões (CF, art. 100, § 9º: ADIs 7047 e 7064) conta uma vez.
    n = collections.Counter(t for t, _ in {(r["tipo"].removesuffix("-original"), r["chave"] or r["norma"] + " " + r["dispositivo"])
                                           for r in norma})
    grupo = lambda *ks: sum(n[k] for k in ks)  # noqa: E731
    por_uf = collections.Counter(r["uf"] for r in sub if r["uf"])
    esfera = collections.Counter(r["esfera"] for r in sub)
    classes = collections.Counter(r["classe"] for r in tsv("quebras.tsv"))
    quebradores, correcoes = tsv("quebradores.tsv"), tsv("correcoes.tsv")
    grupos = tsv("correlacoes/leis_por_grupo.tsv")
    especies = {r["grupo"]: r for r in grupos if r["dimensao"] == "espécie"}
    revogadas = tsv("correlacoes/leis_revogadas_mais_citadas.tsv")
    e = next(r for r in tsv("correlacoes/projetos_por_grupo.tsv") if r["dimensao"] == "estrutura")
    alt = (e["com_achado"], e["projetos"])
    nalt = (round(float(e["fracao_resto"]) * int(e["projetos_resto"])), e["projetos_resto"])
    dados = {
        "nucleo": {"normas": len(nucleo), "dispositivos": sum(l.startswith("D\t") for l in nucleo_linhas),
                   "remissoes": sum(l.startswith("R\t") for l in nucleo_linhas), "falhas": len(corpus)},
        "todas": {
            "leis": resumo["leis"], "dispositivos": resumo["dispositivos"], "remissoes": resumo["remissões verificadas"],
            "falhas": len(todas),
            "falhasRemissao": sum(r["tipo"] in REMISSOES for r in todas),
            "leisComFalha": len({r["norma"] for r in todas}),
            "tipos": [{"tipo": k, "n": v} for k, v in tipos.most_common()],
        },
        "projetos": {"achados": len(projetos), "projetos": len({r["projeto"] for r in projetos}), "acompanhados": len(list((LEAN / "projetos").glob("*.tsv")))},
        "norma": {
            "acordaos": sum(1 for _ in open(ACORDAOS, encoding="utf-8")),
            "decisoes": sum(n.values()) - n["remissao-a-anulado"],
            "grupos": [
                {"id": "sem-aviso", "n": grupo("vigente-sem-nota"), "rotulo": "Inconstitucional ou suspenso, e o texto não avisa"},
                {"id": "nota", "n": grupo("vigente-so-com-nota"), "rotulo": "Inconstitucional ou suspenso, só uma nota avisa"},
                {"id": "marca", "n": grupo("texto-ja-marca"), "rotulo": "O texto já marca"},
                {"id": "leitura-sem", "n": grupo("leitura-sem-nota"), "rotulo": "Vale só com uma leitura, sem aviso"},
                {"id": "leitura", "n": grupo("leitura-com-nota"), "rotulo": "Vale só com uma leitura, com nota"},
                {"id": "parcial", "n": grupo("parcial-sem-nota", "parcial-com-nota"), "rotulo": "Caiu só uma parte"},
                {"id": "outros", "n": grupo("texto-revogado", "inconstitucional-em-vigor", "endereco-inexistente",
                                                         "nao-recepcionada-com-nota", "lei-inteira-nao-recepcionada",
                                                         "lei-inteira", "redacao-posterior"),
                 "rotulo": "Não recepcionado, revogado depois ou outro caso"},
            ],
            "remissoes": n["remissao-a-anulado"],
            "semAviso": [{"lei": l, "tema": t, "processo": p, "ano": a, "stf": stf(p), "texto": senado(i)}
                         for i, l, t, p, a in TEXTO_SEM_AVISO],
            "leituras": [{"lei": l, "tema": t, "processo": p, "stf": stf(p)} for l, t, p in LEITURAS],
        },
        "falhasTexto": [{"onde": o, "o_que": q} for o, q in FALHAS_TEXTO],
        "subnacional": {
            "total": len(sub), "estadual": esfera["estadual"], "distrital": esfera["distrital"],
            "municipal": esfera["municipal"],
            "porUf": [{"uf": k, "n": v} for k, v in por_uf.most_common()],
            "cidades": [{"processo": p, "cidade": c, "lei": l, "efeito": e, "stf": stf(p)} for p, c, l, e in CIDADES],
        },
        # Tribunais que o DataJud não respondeu ficam em branco no TSV e fora daqui.
        "tj": [{"tribunal": r["tribunal"], "uf": r["uf"], "adis": int(r["adis"]),
                "procedentes": int(r["procedentes"]) + int(r["parcialmente"]),
                "improcedentes": int(r["improcedentes"])} for r in tj if r["adis"]] or None,
        "tjTribunais": len(tj),
        "quebras": {
            "classes": [{"id": k, "rotulo": r, "n": classes[k]} for k, r in QUEBRAS],
            "quebradores": [{"lei": r["lei"], "ementa": APELIDOS[r["lei"]], "citacoes": int(r["citacoes_quebradas"]),
                             "normas": int(r["normas_afetadas"])} for r in quebradores[:6]],
            "totalQuebradores": sum(int(r["citacoes_quebradas"]) for r in quebradores),
            "correcoes": len(correcoes), "correcoesAlta": sum(r["confianca"] == "alta" for r in correcoes),
            "exemplos": [{"onde": o, "cita": c, "hoje": h} for o, c, h in CORRECOES],
        },
        "grafo": grafo(sub, decisoes),
        "cadeias": dict(sorted(collections.Counter(int(r["comprimento"]) for r in tsv("cadeias.tsv")).items())),
        "repristinacao": len(tsv("repristinacao.tsv")),
        "controversias": {
            "copias": [{"tema": r["descricao"], "leis": int(r["leis_derrubadas"]), "ufs": int(r["ufs"]),
                        "primeira": r["primeira_derrubada"], "depois": int(r["leis_aprovadas_depois_da_primeira"] or 0)}
                       for r in tsv("controversias/copias_temas.tsv") if r["ideia_especifica"] == "sim"][:8],
            "superacoes": [{"caso": c, "stf": s, "reacao": r, "depois": d} for c, s, r, d in SUPERACOES],
            "omissoes": [{"processo": p, "o_que": o} for p, o in OMISSOES],
        },
        "correlacoes": {
            "projetosComAchado": len({r["projeto"] for r in projetos}),
            "alteram": [int(x) for x in alt], "naoAlteram": [int(x) for x in nalt],
            "especies": [{"grupo": g, "taxa": round(float(especies[g]["falhas_por_100_remissoes"]), 1)} for g in ("DEL", "LEI", "LCP")],
            "tamanho": [{"grupo": r["grupo"], "taxa": round(float(r["falhas_por_100_remissoes"]), 1)}
                        for r in grupos if r["dimensao"] == "tamanho (dispositivos)"],
            "decadas": [{"grupo": "anos " + r["grupo"][:4], "taxa": round(float(r["falhas_por_100_remissoes"]), 1)}
                        for r in grupos if r["dimensao"] == "década" and int(r["remissoes_verificaveis"] or 0) >= 500],
            "revogadasCitadas": [{"lei": NOMES.get(r["norma"], r["norma"]), "citacoes": int(r["remissoes_de_normas_vigentes"]),
                                  "normas": int(r["normas_vigentes_que_citam"])} for r in revogadas[:3]],
            "projetosQuebrada": [{"projeto": p, "o_que": o} for p, o in PROJETOS_QUEBRADA],
        },
        "sentido": sentido(),
    }
    SAIDA.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{SAIDA}: {SAIDA.stat().st_size} bytes")


if __name__ == "__main__":
    main()
