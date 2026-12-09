<script lang="ts">
  import leis from "#lib/data/leis.json";

  let { data } = $props();
  const repo = $derived(
    `https://github.com/${data.repository}/tree/main/direito`,
  );
  const n = (v: number) => v.toLocaleString("pt-BR");

  const nomes: Record<string, string> = {
    "lei-revogada": "Cita uma lei revogada por inteiro",
    revogado: "Cita um dispositivo revogado",
    inexistente: "Cita um dispositivo que não existe",
    lacuna: "Numeração que pula",
    repeticao: "Mesmo número duas vezes",
    "unico-com-outros": "Parágrafo único ao lado de §§ numerados",
    vetado: "Cita um dispositivo vetado",
    "fora-de-ordem": "Numeração fora de ordem",
    inconstitucional: "Cita um dispositivo inconstitucional",
  };
  const maiorTipo = Math.max(...leis.todas.tipos.map((t) => t.n));

  const tons: Record<string, string> = {
    "sem-aviso": "rejected",
    nota: "warn",
    marca: "law",
    "leitura-sem": "active",
    leitura: "info",
    parcial: "neutral",
    outros: "approved",
  };
  const totalDecisoes = leis.norma.grupos.reduce((s, g) => s + g.n, 0);

  const ufs = leis.subnacional.porUf;
  const maiorUf = Math.max(...ufs.map((u) => u.n));
  const tj = leis.tj as
    | {
        tribunal: string;
        uf: string;
        adis: number;
        procedentes: number;
        improcedentes: number;
      }[]
    | null;
  const tjOrdenado = tj ? [...tj].sort((a, b) => b.adis - a.adis) : [];
  const maiorTj = tj ? Math.max(...tj.map((t) => t.adis)) : 1;
  const totalTj = tj ? tj.reduce((s, t) => s + t.adis, 0) : 0;

  const q = leis.quebras;
  const totalQuebras = q.classes.reduce((s, c) => s + c.n, 0);
  const maiorQuebrador = Math.max(...q.quebradores.map((x) => x.citacoes));
  const c = leis.correlacoes;
  const maiorTaxa = Math.max(
    ...[...c.especies, ...c.tamanho, ...c.decadas].map((x) => x.taxa),
  );
  const especie: Record<string, string> = {
    DEL: "Decreto-lei",
    LEI: "Lei ordinária",
    LCP: "Lei complementar",
  };
  const blocos = [
    { titulo: "Por espécie", lista: c.especies, nome: especie },
    { titulo: "Por tamanho (dispositivos)", lista: c.tamanho, nome: {} },
    { titulo: "Por década da lei", lista: c.decadas, nome: {} },
  ] as {
    titulo: string;
    lista: typeof c.tamanho;
    nome: Record<string, string>;
  }[];
  const grafo = leis.grafo;
  const maiorCelula = Math.max(...grafo.ufs.flatMap((u) => u.celulas));
  const cx = leis.controversias;
  const pct = (a: number, b: number) => Math.round((100 * a) / b);
  const taxa = (v: number) =>
    v.toLocaleString("pt-BR", { minimumFractionDigits: 1 });
</script>

<svelte:head>
  <title>A lei escrita e a lei que vale — Vigia do Povo</title>
  <meta
    name="description"
    content="Inspirados na Lexifina, conferimos 29 mil leis federais com o provador Lean e cruzamos o texto oficial com 7.806 decisões do STF: {n(
      leis.todas.falhas,
    )} falhas no texto e dispositivos declarados inconstitucionais que seguem no texto sem aviso."
  />
</svelte:head>

<main id="conteudo" class="wrap page article">
  <header class="page-head">
    <h1>A lei escrita e a lei que vale</h1>
    <p class="lead">
      Conferimos todas as leis federais com um provador matemático e cruzamos o
      texto oficial com as decisões do STF.
    </p>
  </header>

  <ul class="kpis">
    <li class="kpi">
      <span class="kpi-value">{n(leis.todas.leis)}</span>
      <span class="kpi-label">leis federais conferidas</span>
    </li>
    <li class="kpi">
      <span class="kpi-value">{n(leis.todas.falhas)}</span>
      <span class="kpi-label">falhas no texto</span>
    </li>
    <li class="kpi">
      <span class="kpi-value">{leis.norma.grupos[0].n}</span>
      <span class="kpi-label"
        >declarados inconstitucionais ou suspensos, sem aviso no texto</span
      >
    </li>
  </ul>
  <p class="caveat">
    Falhas de estrutura, não de mérito. Conferidas por amostra no texto oficial.
  </p>

  <section aria-labelledby="ideia">
    <h2 id="ideia">De onde veio a ideia</h2>
    <div class="prose">
      <p>
        Em 5 de dezembro de 2026, a Lexifina publicou
        <a href="https://lexifina.com/blog/logical-errors-in-us-law"
          >“Formally detecting logical errors in US law”</a
        >: toda a lei federal dos Estados Unidos escrita em
        <a href="https://lean-lang.org/">Lean</a>, uma linguagem em que o
        computador confere provas matemáticas. “Proof can show a reference
        points nowhere”, escreveram (<a
          href="https://x.com/lexifinadotcom/status/2129733723381706938"
          >publicação</a
        >). Fizemos o mesmo com o direito brasileiro, e fomos além do texto:
        cruzamos com o que o STF decidiu.
      </p>
      <p>
        Cada artigo, parágrafo, inciso e alínea vira um dado no Lean, tirado do
        texto oficial do Senado. Cada vez que um artigo cita outro ("conforme o
        art. 28, parágrafo único"), o Lean confere se o citado existe e está em
        vigor. Também confere se a numeração segue as regras de redação de leis
        (Lei Complementar 95/1998): começa em 1, não pula, não repete.
      </p>
    </div>

    <figure class="fluxo" aria-labelledby="fluxo-legenda">
      <svg viewBox="0 0 340 300" role="img" aria-labelledby="fluxo-titulo">
        <title id="fluxo-titulo"
          >Texto do Senado e decisões do STF entram no Lean, que compara o texto
          com a norma em vigor</title
        >
        <defs>
          <marker
            id="seta"
            viewBox="0 0 10 10"
            refX="9"
            refY="5"
            markerWidth="7"
            markerHeight="7"
            orient="auto-start-reverse"
          >
            <path d="M0 0 10 5 0 10z" class="seta" />
          </marker>
        </defs>
        <g class="caixa">
          <rect x="8" y="8" width="150" height="54" rx="10" />
          <text x="83" y="31">Texto do Senado</text>
          <text x="83" y="49" class="sub">29 mil leis</text>
        </g>
        <g class="caixa">
          <rect x="182" y="8" width="150" height="54" rx="10" />
          <text x="257" y="31">Decisões do STF</text>
          <text x="257" y="49" class="sub">7.806 acórdãos</text>
        </g>
        <g class="caixa destaque">
          <rect x="40" y="112" width="260" height="62" rx="12" />
          <text x="170" y="138">Lean</text>
          <text x="170" y="158" class="sub">confere remissões e numeração</text>
        </g>
        <g class="caixa">
          <rect x="8" y="226" width="150" height="66" rx="10" />
          <text x="83" y="250">O texto</text>
          <text x="83" y="268" class="sub">{n(leis.todas.falhas)} falhas</text>
        </g>
        <g class="caixa">
          <rect x="182" y="226" width="150" height="66" rx="10" />
          <text x="257" y="250">A norma que vale</text>
          <text x="257" y="268" class="sub">diferenças com o texto</text>
        </g>
        <path d="M83 62 L140 110" marker-end="url(#seta)" class="linha" />
        <path d="M257 62 L200 110" marker-end="url(#seta)" class="linha" />
        <path d="M130 174 L90 224" marker-end="url(#seta)" class="linha" />
        <path d="M210 174 L250 224" marker-end="url(#seta)" class="linha" />
      </svg>
      <figcaption id="fluxo-legenda">
        O texto vem do Senado; as decisões, do STF. O Lean verifica os dois.
      </figcaption>
    </figure>
  </section>

  <section aria-labelledby="texto">
    <h2 id="texto">O texto oficial tem {n(leis.todas.falhas)} falhas</h2>
    <p class="prose">
      Em {n(leis.todas.leisComFalha)} das leis em vigor, um artigo cita outro que
      foi revogado, renumerado ou nunca existiu. Quase sempre a causa é uma lei posterior
      que mudou um artigo e esqueceu os que o citavam.
    </p>
    <ul class="rows chart" aria-label="Falhas por tipo">
      {#each leis.todas.tipos as t (t.tipo)}
        <li class="row">
          <div class="row-main">
            <span class="row-text">{nomes[t.tipo] ?? t.tipo}</span>
            <span class="bar" style:--value={(100 * t.n) / maiorTipo}
              ><span></span></span
            >
          </div>
          <span class="valor">{n(t.n)}</span>
        </li>
      {/each}
    </ul>
    <details class="disclosure">
      <summary>Exemplos conferidos no texto</summary>
      <ul class="rows bare">
        {#each leis.falhasTexto as f (f.onde)}
          <li class="row">
            <div class="row-main">
              <span class="row-title">{f.onde}</span>
              <span class="row-text">{f.o_que}</span>
            </div>
          </li>
        {/each}
      </ul>
    </details>
  </section>

  <section aria-labelledby="quando">
    <h2 id="quando">A maioria quebrou depois</h2>
    <p class="prose">
      Datamos {n(totalQuebras)} citações quebradas pela ficha de cada lei no Senado.
      {pct(q.classes[0].n, totalQuebras)}% estavam certas quando foram escritas:
      uma lei posterior mudou o alvo e ninguém atualizou quem o citava.
    </p>
    <ul class="rows chart" aria-label="Quando a citação quebrou">
      {#each q.classes as k (k.id)}
        <li class="row">
          <div class="row-main">
            <span class="row-text">{k.rotulo}</span>
            <span class="bar" style:--value={(100 * k.n) / q.classes[0].n}
              ><span></span></span
            >
          </div>
          <span class="valor">{n(k.n)}</span>
        </li>
      {/each}
    </ul>

    <h3>Quem quebrou</h3>
    <p class="prose">
      Nos Estados Unidos, as citações quebram em leis que alteram dezenas de
      outras. Aqui quebram quando um código novo substitui o antigo: as seis
      leis abaixo quebraram {pct(
        q.quebradores.reduce((s, x) => s + x.citacoes, 0),
        q.totalQuebradores,
      )}% das {n(q.totalQuebradores)} citações que quebraram depois de escritas.
    </p>
    <ul class="rows chart" aria-label="Leis que mais quebraram citações">
      {#each q.quebradores as x (x.lei)}
        <li class="row">
          <div class="row-main">
            <span class="row-title">{x.lei}</span>
            <span class="row-text">{x.ementa} · {x.normas} leis afetadas</span>
            <span
              class="bar"
              style:--value={(100 * x.citacoes) / maiorQuebrador}
              ><span></span></span
            >
          </div>
          <span class="valor">{n(x.citacoes)}</span>
        </li>
      {/each}
    </ul>
    <p class="prose">
      A lei revogada mais citada ainda é a {c.revogadasCitadas[0].lei}:
      {n(c.revogadasCitadas[0].citacoes)} citações em {c.revogadasCitadas[0]
        .normas}
      leis em vigor.
    </p>
    <details class="disclosure">
      <summary>{q.correcoes} correções que dá para fazer já</summary>
      <p class="prose">
        Quando a nota do Senado diz que o parágrafo único virou § 1º e o
        conteúdo bate, a citação certa é conhecida. {q.correcoesAlta} das
        {q.correcoes} propostas têm confirmação na nota e no texto.
      </p>
      <ul class="rows bare">
        {#each q.exemplos as x (x.onde)}
          <li class="row">
            <div class="row-main">
              <span class="row-title">{x.onde}</span>
              <span class="row-text">Cita o {x.cita}; hoje é o {x.hoje}.</span>
            </div>
          </li>
        {/each}
      </ul>
    </details>
  </section>

  <section aria-labelledby="padroes">
    <h2 id="padroes">Leis pequenas e decretos-leis erram mais</h2>
    <p class="prose">
      Falhas a cada 100 citações conferidas. Leis pequenas e sem texto
      atualizado no Senado ficam esquecidas quando a lei citada muda. Os
      decretos-leis são velhos; as leis complementares, poucas e muito revistas.
    </p>
    {#each blocos as bloco (bloco.titulo)}
      <h3>{bloco.titulo}</h3>
      <ul class="rows chart" aria-label={bloco.titulo}>
        {#each bloco.lista as x (x.grupo)}
          <li class="row">
            <div class="row-main">
              <span class="row-text">{bloco.nome[x.grupo] ?? x.grupo}</span>
              <span class="bar" style:--value={(100 * x.taxa) / maiorTaxa}
                ><span></span></span
              >
            </div>
            <span class="valor">{taxa(x.taxa)}</span>
          </li>
        {/each}
      </ul>
    {/each}
    <p class="caveat">
      Associação, não causa: leis mais antigas tiveram mais tempo para ver o
      alvo revogado. Fizemos 37 testes e corrigimos os valores de p para isso.
      Leis grandes têm mais falhas no total só porque têm mais citações.
    </p>
  </section>

  <section aria-labelledby="norma">
    <h2 id="norma">O texto não é a norma</h2>
    <p class="prose">
      O STF pode declarar um dispositivo inconstitucional (em regra, desde a
      origem), suspendê-lo por cautelar, declarar que a Constituição de 1988 o
      revogou (não recepção), fixar como deve ser lido ou excluir hipóteses de
      aplicação. O texto publicado continua igual. Aplicamos ao texto as {n(
        totalDecisoes,
      )}
      decisões do STF sobre leis federais e a Constituição de São Paulo, e o Lean
      comparou as duas versões.
    </p>
    <div
      class="empilhada"
      role="img"
      aria-label="Como o texto mostra cada decisão do STF"
    >
      {#each leis.norma.grupos as g (g.id)}
        <span
          data-tone={tons[g.id]}
          style:flex-grow={g.n}
          title="{g.rotulo}: {g.n}"
        ></span>
      {/each}
    </div>
    <ul class="rows legenda">
      {#each leis.norma.grupos as g (g.id)}
        <li class="row">
          <span class="ponto" data-tone={tons[g.id]} aria-hidden="true"></span>
          <span class="row-text">{g.rotulo}</span>
          <span class="valor">{g.n}</span>
        </li>
      {/each}
    </ul>

    <h3>Declarados inconstitucionais, e o texto não avisa</h3>
    <p class="prose">
      Quem lê o texto oficial vê estes dispositivos como em vigor. O STF os
      declarou inconstitucionais ou suspendeu sua eficácia.
    </p>
    <ul class="rows">
      {#each leis.norma.semAviso as x (x.lei)}
        <li class="row">
          <div class="row-main">
            {#if x.texto}<a class="row-title" href={x.texto}>{x.lei}</a
              >{:else}<span class="row-title">{x.lei}</span>{/if}
            <span class="row-text">{x.tema}</span>
          </div>
          <a class="chip" data-tone="rejected" href={x.stf}
            >{x.processo} · {x.ano}</a
          >
        </li>
      {/each}
    </ul>
    <p class="caveat">
      Entre os demais: 12 parágrafos da LC 116/2003 (ISS) e 6 artigos da LC
      175/2020, derrubados juntos na ADI 5835 (no texto da LC 116, só o caput do
      art. 3º remete à ação), e 3 cautelares de 1991 e 1992 sem julgamento de
      mérito na base de acórdãos (se o processo foi extinto, a cautelar caiu). A
      lista inteira está em resultados/norma.tsv.
    </p>

    <h3>Vale só com a leitura do STF</h3>
    <ul class="rows">
      {#each leis.norma.leituras as x (x.lei)}
        <li class="row">
          <div class="row-main">
            <span class="row-title">{x.lei}</span>
            <span class="row-text">{x.tema}</span>
          </div>
          <a class="chip" data-tone="active" href={x.stf}>{x.processo}</a>
        </li>
      {/each}
    </ul>
    <p class="prose">
      E {leis.norma.remissoes} remissões passam no texto, mas falham na norma: citam
      um dispositivo que o STF declarou inconstitucional. Os arts. 1º e 4º a 10 da
      Lei 9.055/1995, por exemplo, ainda remetem ao art. 2º, que permitia o amianto
      e foi derrubado na ADI 3937.
    </p>
  </section>

  <section aria-labelledby="niveis">
    <h2 id="niveis">Da Constituição às cidades</h2>
    <p class="prose">
      Cada norma tira sua validade da que está acima, até a Constituição. O Lean
      prova que essa cadeia não tem ciclo e que só o texto original da
      Constituição não tem nada acima. Também prova quem pode julgar o quê: lei
      federal e estadual vão ao STF por ação direta; lei municipal vai ao
      Tribunal de Justiça do estado e, no STF, só por ADPF ou em recurso contra
      a decisão do TJ.
    </p>
    <figure class="fluxo niveis" aria-labelledby="niveis-legenda">
      <svg viewBox="0 0 340 400" role="img" aria-labelledby="niveis-titulo">
        <title id="niveis-titulo"
          >Constituição, leis federais, estaduais e municipais, e as decisões do
          STF e dos Tribunais de Justiça sobre cada nível</title
        >
        <defs>
          <marker
            id="seta-n"
            viewBox="0 0 10 10"
            refX="9"
            refY="5"
            markerWidth="7"
            markerHeight="7"
            orient="auto-start-reverse"
          >
            <path d="M0 0 10 5 0 10z" class="seta" />
          </marker>
        </defs>
        <g class="caixa destaque">
          <rect x="8" y="8" width="176" height="54" rx="10" />
          <text x="96" y="31">Constituição Federal</text>
          <text x="96" y="49" class="sub">e emendas</text>
        </g>
        <g class="caixa">
          <rect x="8" y="114" width="176" height="54" rx="10" />
          <text x="96" y="137">Leis federais</text>
          <text x="96" y="155" class="sub">{n(leis.todas.leis)} no Senado</text>
        </g>
        <g class="caixa">
          <rect x="8" y="220" width="176" height="54" rx="10" />
          <text x="96" y="243">Estados e DF</text>
          <text x="96" y="261" class="sub">Constituições e leis</text>
        </g>
        <g class="caixa">
          <rect x="8" y="326" width="176" height="54" rx="10" />
          <text x="96" y="349">Municípios</text>
          <text x="96" y="367" class="sub">leis orgânicas e leis</text>
        </g>
        <path
          d="M96 112 V64"
          marker-end="url(#seta-n)"
          class="linha tracejada"
        />
        <path
          d="M96 218 V170"
          marker-end="url(#seta-n)"
          class="linha tracejada"
        />
        <path
          d="M96 324 V276"
          marker-end="url(#seta-n)"
          class="linha tracejada"
        />
        <g class="caixa tribunal">
          <rect x="250" y="86" width="82" height="54" rx="10" />
          <text x="291" y="109">STF</text>
          <text x="291" y="127" class="sub">ADI · ADPF</text>
        </g>
        <g class="caixa tribunal">
          <rect x="250" y="292" width="82" height="54" rx="10" />
          <text x="291" y="315">TJs</text>
          <text x="291" y="333" class="sub">ADI</text>
        </g>
        <path d="M250 120 L186 141" marker-end="url(#seta-n)" class="linha" />
        <path d="M262 142 L186 242" marker-end="url(#seta-n)" class="linha" />
        <path
          d="M282 142 L186 346"
          marker-end="url(#seta-n)"
          class="linha fina"
        />
        <path d="M250 312 L186 258" marker-end="url(#seta-n)" class="linha" />
        <path d="M252 334 L186 356" marker-end="url(#seta-n)" class="linha" />
        <text x="218" y="122" class="rotulo-seta">{grafo.niveis.federal}</text>
        <text x="196" y="196" class="rotulo-seta"
          >{n(grafo.niveis.estadual + grafo.niveis.distrital)}</text
        >
        <text x="252" y="232" class="rotulo-seta">{grafo.niveis.municipal}</text
        >
        <text x="194" y="306" class="rotulo-seta">{n(totalTj)}</text>
      </svg>
      <figcaption id="niveis-legenda">
        Setas tracejadas: de onde a norma tira validade. Setas cheias: decisões
        na base. STF: {grafo.niveis.federal} sobre leis federais e a Constituição,
        {n(grafo.niveis.estadual + grafo.niveis.distrital)} sobre normas estaduais
        e distritais, {grafo.niveis.municipal} sobre municipais (só por ADPF). TJs:
        {n(totalTj)} ações diretas em {tj?.length ?? 0} de 27 tribunais.
      </figcaption>
    </figure>

    <h3>Que artigo da Constituição derruba lei local</h3>
    <p class="prose">
      Decisões do STF que derrubaram norma estadual, distrital ou municipal, por
      estado e por artigo da Constituição citado no acórdão. Os mais citados são
      regras de competência: o que só a União pode legislar (art. 22), o limite
      das normas gerais (art. 24) e o que só o governador pode propor (art. 61).
    </p>
    <div class="matriz-wrap">
      <table class="matriz">
        <caption class="sr-only"
          >Decisões que derrubaram norma local, por estado e artigo da
          Constituição</caption
        >
        <thead>
          <tr>
            <th scope="col">UF · art.</th>
            {#each grafo.artigos as a (a.id)}
              <th scope="col">{a.rotulo.replace("art. ", "")}</th>
            {/each}
          </tr>
        </thead>
        <tbody>
          {#each grafo.ufs as u (u.uf)}
            <tr>
              <th scope="row">{u.uf}</th>
              {#each u.celulas as v, i (i)}
                <td
                  style:--v={Math.round((100 * v) / maiorCelula)}
                  class:forte={v / maiorCelula > 0.5}>{v || ""}</td
                >
              {/each}
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
    <p class="caveat">
      O artigo vem do índice de legislação de cada acórdão, que também lista o
      que foi citado só nos votos: numa amostra, o artigo era o fundamento em
      cerca de 7 de cada 10 decisões. Os arts. 1º e 5º aparecem muito por isso.
    </p>

    <h3>A mesma lei, de novo, em outro estado</h3>
    <p class="prose">
      Em dois temas, os estados continuaram aprovando leis do mesmo tipo depois
      que o STF já as derrubava: porte de armas e crimes de responsabilidade. Na
      maioria, a primeira derrubada encerrou o assunto. Leis derrubadas por
      tema, e quantas foram aprovadas depois da primeira derrubada:
    </p>
    <ul class="rows">
      {#each cx.copias as x (x.tema)}
        <li class="row">
          <div class="row-main">
            <span class="row-title">{x.tema}</span>
            <span class="row-text"
              >{x.leis} leis em {x.ufs} estados · primeira: {x.primeira.replace(
                /-\d\d-\d\d\)/,
                ")",
              )}</span
            >
          </div>
          <span class="valor" title="aprovadas depois da primeira derrubada"
            >{x.depois}</span
          >
        </li>
      {/each}
    </ul>
    <p class="caveat">
      O número à direita conta leis aprovadas depois da primeira derrubada do
      tema; a data da lei vem só do ano. Temas classificados por palavras-chave,
      conferidos à mão (cerca de 7 em 10 corretos).
    </p>

    <h3>Quando o Congresso responde ao STF</h3>
    <p class="prose">
      Nos casos abaixo, conferidos nas atas, as leis que só reeditaram o que o
      STF derrubou caíram de novo no ponto reeditado; a emenda que mudou a
      própria regra da Constituição ficou, e a que só repetiu o texto anulado
      caiu. São casos escolhidos, não uma amostra: não dá para generalizar.
    </p>
    <ul class="rows">
      {#each cx.superacoes as x (x.caso)}
        <li class="row">
          <div class="row-main">
            <span class="row-title">{x.caso}</span>
            <span class="row-text">{x.stf} → {x.reacao} → {x.depois}</span>
          </div>
        </li>
      {/each}
    </ul>

    <h3>O STF mandou legislar, e a lei não veio</h3>
    <ul class="rows">
      {#each cx.omissoes as x (x.processo)}
        <li class="row">
          <div class="row-main">
            <span class="row-text">{x.o_que}</span>
          </div>
          <span class="chip" data-tone="active">{x.processo}</span>
        </li>
      {/each}
    </ul>
  </section>

  <section aria-labelledby="estados">
    <h2 id="estados">Estados e cidades</h2>
    <p class="prose">
      O STF também julgou {n(leis.subnacional.total)} vezes leis estaduais ({n(
        leis.subnacional.estadual,
      )}), do Distrito Federal ({n(leis.subnacional.distrital)}) e de municípios
      ({n(leis.subnacional.municipal)}). O texto dessas leis não está no nosso
      conjunto, exceto a Constituição de São Paulo: das suas 14 decisões, 4 já
      estão marcadas no texto, 1 é sobre redação já substituída, e as outras 9
      derrubaram só uma expressão ou um item; em 5 delas o texto não avisa.
    </p>
    <ul
      class="rows chart"
      aria-label="Decisões do STF sobre leis locais, por estado"
    >
      {#each ufs.slice(0, 10) as u (u.uf)}
        <li class="row">
          <span class="uf">{u.uf}</span>
          <div class="row-main">
            <span class="bar" style:--value={(100 * u.n) / maiorUf}
              ><span></span></span
            >
          </div>
          <span class="valor">{u.n}</span>
        </li>
      {/each}
    </ul>
    <details class="disclosure more">
      <summary>Outros {ufs.length - 10} estados</summary>
      <ul class="rows bare chart">
        {#each ufs.slice(10) as u (u.uf)}
          <li class="row">
            <span class="uf">{u.uf}</span>
            <div class="row-main">
              <span class="bar" style:--value={(100 * u.n) / maiorUf}
                ><span></span></span
              >
            </div>
            <span class="valor">{u.n}</span>
          </li>
        {/each}
      </ul>
    </details>

    <h3>Leis municipais invalidadas pelo STF ou não recepcionadas</h3>
    <ul class="rows">
      {#each leis.subnacional.cidades as c (c.processo)}
        <li class="row">
          <div class="row-main">
            <span class="row-title">{c.cidade}</span>
            <span class="row-text">{c.lei}</span>
          </div>
          <a
            class="chip"
            data-tone={c.efeito === "nula" ? "rejected" : "warn"}
            href={c.stf}>{c.processo}</a
          >
        </li>
      {/each}
    </ul>

    {#if tj}
      <h3>Tribunais de Justiça</h3>
      <p class="prose">
        A maior parte das leis municipais não chega ao STF: é julgada pelo
        Tribunal de Justiça do estado, contra a Constituição estadual, inclusive
        normas da Constituição Federal que o estado é obrigado a reproduzir
        (Tema 484 do STF). Nos {tj.length}
        tribunais que a base nacional do CNJ respondeu até agora, de {leis.tjTribunais},
        são {n(totalTj)} ações diretas de inconstitucionalidade. O TJ de São Paulo,
        o maior, tem cerca de 5.500 e ainda não entrou.
      </p>
      <ul
        class="rows chart"
        aria-label="Ações diretas nos Tribunais de Justiça"
      >
        {#each tjOrdenado.slice(0, 10) as t (t.tribunal)}
          <li class="row">
            <span class="uf">{t.uf}</span>
            <div class="row-main">
              <span class="bar" style:--value={(100 * t.adis) / maiorTj}
                ><span></span></span
              >
              <span class="row-text"
                >{n(t.procedentes)} procedentes · {n(t.improcedentes)} improcedentes</span
              >
            </div>
            <span class="valor">{n(t.adis)}</span>
          </li>
        {/each}
      </ul>
    {:else}
      <p class="caveat">
        Decisões dos Tribunais de Justiça, onde se julga a maioria das leis
        municipais, ainda em coleta.
      </p>
    {/if}
  </section>

  <section aria-labelledby="sentido">
    <h2 id="sentido">O que a regra quer dizer</h2>
    <div class="prose">
      <p>
        Conferir remissões e numeração prova que o texto se encaixa, não o que
        ele quer dizer. O passo seguinte, como escreveu
        <a
          href="https://mjdotblog.ai/formalization/formalizing-informal-domains/"
          >Michael Jordan</a
        >, é decidir o sentido de cada regra onde o texto não decide, e dizer
        quem decidiu. Fizemos isso num domínio pequeno, em que dá para conferir:
        quando uma votação da Câmara aprova o que foi posto a voto.
      </p>
      <p>
        A Constituição diz "maioria dos votos, presente a maioria absoluta". Não
        diz se a abstenção conta, se o Presidente está presente, nem que
        contagem vale quando o painel e a ata discordam. Escrevemos cada lacuna
        como uma escolha no Lean, com as alternativas, e aplicamos as regras às {n(
          leis.sentido.votacoes,
        )} votações nominais do Plenário de {leis.sentido.de} a {leis.sentido
          .ate}.
      </p>
    </div>
    <ul class="kpis">
      <li class="kpi">
        <span class="kpi-value">{n(leis.sentido.batem)}</span>
        <span class="kpi-label"
          >de {n(leis.sentido.votacoes)} dão o resultado que a Câmara declarou</span
        >
      </li>
      <li class="kpi">
        <span class="kpi-value">{leis.sentido.dependem}</span>
        <span class="kpi-label">mudam de resultado conforme a leitura</span>
      </li>
      <li class="kpi">
        <span class="kpi-value">{leis.sentido.vencidas}</span>
        <span class="kpi-label"
          >tiveram mais Sim do que Não e caíram pela maioria qualificada</span
        >
      </li>
    </ul>
    <div class="tabela">
      <table>
        <thead>
          <tr
            ><th scope="col">Lacuna</th><th scope="col">Nossa leitura</th><th
              scope="col">Quem decide</th
            ><th scope="col">Votações que ela decide</th></tr
          >
        </thead>
        <tbody>
          {#each leis.sentido.lacunas as l (l.lacuna)}
            <tr>
              <th scope="row">{l.lacuna}</th>
              <td data-label="Nossa leitura">{l.escolha}</td>
              <td data-label="Quem decide">{l.fonte}</td>
              <td data-label="Votações que ela decide">{l.votacoes}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
    <p class="prose">
      Nas votações que dependiam dessas leituras, o resultado declarado é o que
      elas dão. Em quatro, 256 deputados votaram e só o Presidente completava o
      quórum de 257, e a Câmara declarou o resultado. Isso não é prova
      independente: algumas regras que leem o registro foram ajustadas depois de
      vermos as divergências.
    </p>
    <h3>Onde a regra e o registro não batem</h3>
    <ul class="rows">
      {#each leis.sentido.divergencias as d (d.id)}
        <li class="row">
          <div class="row-main">
            <a class="row-title" href={d.url}>Votação {d.id}</a>
            <span class="row-text">{d.texto}</span>
          </div>
        </li>
      {/each}
    </ul>
    <p class="caveat">
      O Lean prova as regras para qualquer contagem, fixa estas listas num
      teorema e prova o critério de cada uma. Qual regra vale para cada votação,
      e para que lado foi o Sim, é lido do texto do registro por um script, fora
      da prova.
    </p>
  </section>

  <section aria-labelledby="comparacao">
    <h2 id="comparacao">Estados Unidos e Brasil</h2>
    <div class="prose">
      <p>
        O trabalho da Lexifina é muito maior: 302.443 seções e 1,2 milhão de
        remissões. Ela também procura erros de sentido, como valores que não
        batem e definições circulares, e chegou a 2.365 depois de uma segunda
        leitura de cada seção. Esses erros vêm da leitura, não da prova: no
        próprio <a href="https://github.com/lexifina/lean-us-law">repositório</a
        >, nenhum dos erros de lógica está provado no Lean.
      </p>
      <p>
        Aqui não há leitura. Toda falha desta página sai de uma verificação
        mecânica, que qualquer um pode refazer. Em troca, achamos menos tipos de
        erro. A novidade é a segunda camada: o texto comparado com a norma que o
        STF deixou de pé.
      </p>
    </div>
    <div class="tabela">
      <table>
        <thead>
          <tr
            ><th scope="col"></th><th scope="col">Lexifina (EUA)</th><th
              scope="col">Vigia do Povo (Brasil)</th
            ></tr
          >
        </thead>
        <tbody>
          <tr>
            <th scope="row">Leis</th>
            <td data-label="Lexifina (EUA)"
              >Constituição, US Code e CFR: 302.443 seções</td
            >
            <td data-label="Vigia do Povo (Brasil)"
              >Constituição, Constituição de SP e {n(leis.todas.leis)} leis federais:
              {n(leis.todas.dispositivos)} dispositivos</td
            >
          </tr>
          <tr>
            <th scope="row">Remissões conferidas</th>
            <td data-label="Lexifina (EUA)">1.214.903</td>
            <td data-label="Vigia do Povo (Brasil)"
              >{n(leis.todas.remissoes)}</td
            >
          </tr>
          <tr>
            <th scope="row">Falhas de estrutura</th>
            <td data-label="Lexifina (EUA)">26.186 provadas no Lean</td>
            <td data-label="Vigia do Povo (Brasil)"
              >{n(leis.todas.falhas)}; as {n(leis.todas.falhasRemissao)} de remissão
              e as {leis.nucleo.falhas} do núcleo fixadas num teorema</td
            >
          </tr>
          <tr>
            <th scope="row">Erros de sentido</th>
            <td data-label="Lexifina (EUA)">2.365, por leitura confirmada</td>
            <td data-label="Vigia do Povo (Brasil)">Não procurados</td>
          </tr>
          <tr>
            <th scope="row">Sentido das regras</th>
            <td data-label="Lexifina (EUA)">Não formalizado</td>
            <td data-label="Vigia do Povo (Brasil)"
              >Regras de votação da Câmara, com cada lacuna como escolha
              nomeada:
              {n(leis.sentido.votacoes)} votações</td
            >
          </tr>
          <tr>
            <th scope="row">Decisões judiciais</th>
            <td data-label="Lexifina (EUA)"
              >Precedentes da Suprema Corte no conjunto</td
            >
            <td data-label="Vigia do Povo (Brasil)"
              >{n(leis.norma.acordaos)} acórdãos do STF aplicados ao texto</td
            >
          </tr>
          <tr>
            <th scope="row">Projetos de lei</th>
            <td data-label="Lexifina (EUA)">Um projeto, H.R. 930: 7 erros</td>
            <td data-label="Vigia do Povo (Brasil)"
              >{leis.projetos.acompanhados} projetos: {leis.projetos.achados} problemas
              em {leis.projetos.projetos}</td
            >
          </tr>
        </tbody>
      </table>
    </div>
    <p class="caveat">
      <span
        >Números da Lexifina no texto de 5/12/2026; o repositório deles foi
        revisto depois. Um crítico, <a
          href="https://michaelbommarito.com/blog/compiling-the-law/"
          >Michael Bommarito</a
        >, lembra que um build verde só prova que o código concorda consigo
        mesmo. Vale aqui também.</span
      >
    </p>
  </section>

  <section aria-labelledby="projetos">
    <h2 id="projetos">Antes de virar lei</h2>
    <p class="prose">
      As mesmas regras conferem os {leis.projetos.acompanhados} projetos que o site
      acompanha: {leis.projetos.achados} problemas em {leis.projetos.projetos} deles.
      Sete dizem "acrescentar" um artigo que a lei já tem, e apagariam o atual.
    </p>
    <p class="prose">
      O que mais prevê erro é o projeto mexer em outra lei: {c.alteram[0]} de
      {c.alteram[1]} projetos que alteram uma lei têm problema, contra {c
        .naoAlteram[0]} de {c.naoAlteram[1]} que não alteram. O partido do autor não
      fez diferença detectável.
    </p>
    <details class="disclosure">
      <summary>
        {c.projetosQuebrada.length} projetos mexem em lei já quebrada ou decidida
        pelo STF
      </summary>
      <ul class="rows bare">
        {#each c.projetosQuebrada as x (x.projeto)}
          <li class="row">
            <div class="row-main">
              <span class="row-title">{x.projeto}</span>
              <span class="row-text">{x.o_que}</span>
            </div>
          </li>
        {/each}
      </ul>
    </details>
  </section>

  <section aria-labelledby="prova">
    <h2 id="prova">O que está provado</h2>
    <div class="accordion">
      <details class="disclosure">
        <summary>Provado pelo Lean, para qualquer lei</summary>
        <div class="prose">
          <p>
            Uma remissão sem falha cita um dispositivo que existe e está em
            vigor. Uma numeração sem falha está em ordem, sem pulos nem
            repetições. Aplicar decisões do STF não cria nem apaga artigos, e
            toda remissão que vale na norma vale no texto. No modelo atual, a
            norma só acrescenta falhas; ele ainda não trata a repristinação,
            quando a decisão que derruba uma lei faz voltar a lei que ela
            revogara. As provas usam só os axiomas padrão do Lean.
          </p>
          <p>
            O verificador também é completo: uma numeração passa se e só se é 1,
            2, …, n (alíneas: a, b, c, pulando k, w e y), com as letras de
            artigo acrescido no lugar certo. Toda falha aponta o artigo que
            cita. Quando o alvo foi revogado, vetado ou derrubado, a causa é a
            lei que, pelo texto oficial, lhe deu essa situação. Aplicar as
            mesmas decisões do STF duas vezes, ou em outra ordem, dá a mesma
            situação para cada artigo, e uma decisão a mais nunca apaga uma
            falha. O conferidor de projetos acusa "acrescenta artigo que já
            existe" exatamente quando o artigo já existe.
          </p>
          <p>
            A lista exata de falhas também é um teorema, conferido pelo núcleo
            do Lean sem atalhos: as {leis.nucleo.falhas} das 15 normas principais
            (Constituição, códigos, Constituição de SP) e as {n(
              leis.todas.falhasRemissao,
            )} remissões quebradas de todas as leis federais. Se uma lei mudar e uma
            falha surgir ou sumir, a prova deixa de valer até alguém revisar. A numeração
            das outras leis é conferida pelo programa que roda as mesmas funções provadas.
          </p>
        </div>
      </details>
      <details class="disclosure">
        <summary>Provado pelo Lean, sobre as regras de votação</summary>
        <div class="prose">
          <p>
            Para qualquer contagem e qualquer das 12 leituras: 257 e 308 são o
            menor número acima da metade e o menor que alcança três quintos de
            513; o que passa por três quintos passa por maioria absoluta, e o
            que passa por maioria absoluta passa por maioria simples; trocar um
            Não por um Sim nunca tira uma aprovação. Na maioria qualificada,
            obstruir é o mesmo que votar Não; na simples, a obstrução pode
            derrubar o quórum que o Não manteria. Abster-se em vez de faltar
            nunca prejudica a aprovação na leitura do Regimento, mas
            prejudicaria se a maioria fosse sobre todos os votantes.
          </p>
          <p>
            As listas exatas das {leis.sentido.votacoes - leis.sentido.batem} divergências,
            das {leis.sentido.dependem} votações que dependem da leitura e das {leis
              .sentido.vencidas} vencidas pela maioria qualificada são teoremas conferidos
            pelo núcleo do Lean, sem atalhos.
          </p>
        </div>
      </details>
      <details class="disclosure">
        <summary>O que não está provado</summary>
        <div class="prose">
          <p>
            A leitura do texto: scripts tiram artigos e remissões do texto do
            Senado e das atas do STF, e um erro de leitura vira um fato errado.
            Conferimos amostras de cada tipo de falha e cada exemplo desta
            página.
          </p>
          <p>
            O mérito: contradições de sentido, valores que não batem e
            definições circulares exigem leitura humana. Leis sem compilação
            atualizada no Senado têm só a remissão conferida, não a numeração.
          </p>
        </div>
      </details>
      <details class="disclosure">
        <summary>Fontes e código</summary>
        <div class="prose">
          <p>
            Texto: <a href="https://legis.senado.leg.br/">Senado Federal</a>,
            compilação vigente. Decisões:
            <a href="https://jurisprudencia.stf.jus.br/"
              >jurisprudência do STF</a
            >, acórdãos de ADI, ADC, ADO e ADPF{#if tj}; Tribunais de Justiça:
              <a href="https://datajud-wiki.cnj.jus.br/api-publica/"
                >DataJud, CNJ</a
              >{/if}. Votações:
            <a href="https://dadosabertos.camara.leg.br/"
              >dados abertos da Câmara</a
            >. Código, dados e todas as listas:
            <a href={repo}>pasta direito do repositório</a>.
          </p>
        </div>
      </details>
    </div>
  </section>
</main>

<style>
  .page-head {
    padding-bottom: 20px;
  }
  .lead {
    margin: 0;
  }
  section {
    margin-top: 32px;
  }
  h2 {
    margin: 0 0 10px;
  }
  h3 {
    margin: 22px 0 8px;
    font-size: 17px;
  }
  .article .prose {
    max-width: 68ch;
  }
  .prose + .rows,
  .rows + .disclosure,
  .rows + .caveat,
  .rows + .prose,
  .tabela + .caveat,
  .tabela + .prose {
    margin-top: 12px;
  }
  .kpis + .tabela {
    margin-top: 18px;
  }
  .chart .row {
    min-height: 44px;
  }
  .chart .row-main {
    gap: 6px;
  }
  .valor {
    flex: none;
    min-width: 5ch;
    text-align: right;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
    color: var(--green);
  }
  .uf {
    flex: none;
    width: 3.2ch;
    white-space: nowrap;
    font-weight: 700;
    color: var(--ink-2);
  }
  .fluxo {
    margin: 18px 0 0;
    max-width: 460px;
  }
  .fluxo svg {
    display: block;
    width: 100%;
    height: auto;
  }
  .fluxo figcaption {
    margin-top: 6px;
    font-size: 13px;
    color: var(--muted);
  }
  .caixa rect {
    fill: var(--surface);
    stroke: var(--line);
  }
  .caixa.destaque rect {
    fill: var(--soft);
    stroke: var(--green-2);
  }
  .caixa text {
    text-anchor: middle;
    font-size: 14px;
    font-weight: 700;
    fill: var(--green);
  }
  .caixa text.sub {
    font-size: 12px;
    font-weight: 500;
    fill: var(--muted);
  }
  .linha {
    fill: none;
    stroke: var(--green-2);
    stroke-width: 1.6;
  }
  .seta {
    fill: var(--green-2);
  }
  .linha.tracejada {
    stroke-dasharray: 4 4;
  }
  .linha.fina {
    stroke-width: 1;
  }
  .caixa.tribunal rect {
    fill: var(--warn-bg);
    stroke: var(--warn-fg);
  }
  .caixa.tribunal text {
    fill: var(--warn-fg);
  }
  .rotulo-seta {
    font-size: 12px;
    font-weight: 800;
    fill: var(--ink-2);
    paint-order: stroke;
    stroke: var(--bg);
    stroke-width: 4px;
  }
  .matriz-wrap {
    overflow-x: auto;
    margin-top: 12px;
  }
  .matriz {
    width: auto;
    border-collapse: separate;
    border-spacing: 2px;
    font-size: 13px;
    font-variant-numeric: tabular-nums;
  }
  .matriz th {
    padding: 2px 6px;
    border-top: 0;
    font-weight: 700;
    color: var(--ink-2);
    text-align: center;
  }
  .matriz tbody th {
    text-align: left;
  }
  .matriz td {
    min-width: 30px;
    height: 24px;
    padding: 2px 4px;
    border-top: 0;
    vertical-align: middle;
    text-align: center;
    border-radius: 4px;
    color: var(--ink);
    background: color-mix(
      in srgb,
      var(--green-2) calc(var(--v) * 0.85%),
      var(--surface)
    );
  }
  .matriz td.forte {
    color: var(--on-green);
  }
  .sr-only {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip: rect(0 0 0 0);
  }
  .empilhada {
    display: flex;
    gap: 2px;
    height: 22px;
    margin-top: 14px;
    border-radius: 8px;
    overflow: hidden;
  }
  .empilhada span {
    flex-basis: 0;
    background: var(--tone-fg);
  }
  .legenda {
    margin-top: 10px;
  }
  .legenda .row {
    min-height: 40px;
  }
  .legenda .row-text {
    flex: 1;
  }
  .ponto {
    flex: none;
    width: 12px;
    height: 12px;
    border-radius: 3px;
    background: var(--tone-fg);
  }
  .row .chip {
    flex: none;
    text-decoration: none;
  }
  .tabela {
    overflow-x: auto;
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: var(--radius);
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
  }
  th,
  td {
    padding: 10px 12px;
    text-align: left;
    vertical-align: top;
    border-top: 1px solid var(--divider);
  }
  thead th {
    border-top: 0;
    color: var(--muted);
    font-size: 13px;
  }
  tbody th {
    color: var(--green);
  }
  @media (max-width: 560px) {
    .tabela table,
    .tabela tbody,
    .tabela tr,
    .tabela th,
    .tabela td {
      display: block;
    }
    .tabela thead {
      display: none;
    }
    .tabela th,
    .tabela td {
      border-top: 0;
      padding-block: 4px;
    }
    .tabela tbody th {
      padding-top: 12px;
    }
    .tabela td:last-child {
      padding-bottom: 12px;
    }
    .tabela td::before {
      content: attr(data-label);
      display: block;
      font-size: 12.5px;
      font-weight: 600;
      color: var(--muted);
    }
    .tabela tr + tr {
      border-top: 1px solid var(--divider);
    }
  }
  .accordion {
    display: grid;
    gap: 8px;
  }
</style>
