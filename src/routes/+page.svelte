<script lang="ts">
  import { resolve } from "$app/paths";
  import AskAI from "#lib/AskAI.svelte";
  import type { PageData } from "./$types";
  import { date } from "#lib/format.ts";
  import feed from "./feed.js?raw";

  type Group = PageData["groups"][number];
  type Proposal = Group["propositions"][number];

  // Longer groups show their first proposals; the rest sit behind "Ver todos".
  const SHOWN = 10;

  let { data: portal }: { data: PageData } = $props();
  const topics = $derived([
    ...new Set(
      portal.groups
        .flatMap((group) => group.propositions.map((p) => p.topic))
        .filter((t): t is string => !!t),
    ),
  ]);
</script>

<svelte:head
  ><title>Vigia do Povo — Política sem complicação</title><meta
    name="description"
    content="Entenda propostas e votações da Câmara dos Deputados em linguagem simples. Resumos com inteligência artificial, fontes oficiais e transparência em cada etapa."
  /></svelte:head
>

<!-- A day group already says the date; a month group shows it per row. -->
{#snippet proposal(p: Proposal, byDay: boolean)}
  <li class="row tap" data-search={p.search} data-topic={p.topic ?? ""}>
    <div class="row-main">
      <a
        class="row-title clamp-2"
        class:official={p.topic === null}
        href={resolve(`proposta/${p.id}/`)}>{p.title}</a
      >
      <p class="row-meta clamp-1">
        {[p.label, p.stage, p.topic ?? (p.stage ? null : "ementa oficial")]
          .filter(Boolean)
          .join(" · ")}
      </p>
    </div>
    {#if !byDay}<span class="row-trail">{date(p.date).slice(0, 5)}</span>{/if}
    <span class="chev" aria-hidden="true"></span>
  </li>
{/snippet}

<main id="conteudo" class="page wrap">
  <h1 class="home-title">O que a Câmara decide</h1>

  <form class="deputy" method="get" action={resolve("deputados/")}>
    <label for="inicio-uf">Quem é o meu deputado?</label>
    <select id="inicio-uf" name="uf" class="select" required>
      <option value="">Estado</option>
      {#each portal.states as uf}<option>{uf}</option>{/each}
    </select>
    <button type="submit" class="button primary">Ver</button>
  </form>

  <!-- Where the days come from: the date of each bill's latest movement. -->
  <p class="hint list-source">
    {portal.listed < portal.total
      ? `As ${portal.listed} propostas com movimento mais recente na Câmara`
      : `Todas as ${portal.total} propostas coletadas`}, separadas pelo dia do
    último movimento: apresentação, votação ou tramitação.{portal.listed ===
    portal.total
      ? " Depois de 7 dias, por mês."
      : ""} Dados coletados em {date(portal.collectedAt)}.
  </p>
  <!-- Search and the day shortcuts stay at hand while the list scrolls. The
       search needs feed.js; the shortcuts are plain anchors. -->
  <div class="finder section-nav">
    <label class="search-field" data-filters hidden
      ><svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        aria-hidden="true"
        ><circle cx="11" cy="11" r="7" /><path d="m20 20-4-4" /></svg
      ><span class="sr-only">Buscar propostas</span><input
        id="busca"
        type="search"
        autocomplete="off"
        placeholder="Assunto, número ou autor"
      /></label
    >
    {#if portal.groups.length > 1}
      <nav aria-label="Ir para o período">
        <ol>
          {#each portal.groups as group}
            <li data-jump={group.id}>
              <a href={`#${group.id}`}
                >{group.short}
                <span class="jump-count" data-jump-count
                  >{group.propositions.length}</span
                ></a
              >
            </li>
          {/each}
        </ol>
      </nav>
    {/if}
  </div>
  <div
    class="chips"
    role="group"
    aria-label="Filtrar por tema"
    data-filters
    hidden
  >
    <button type="button" data-topic-filter="" aria-pressed="true">Todos</button
    >{#each topics as t}<button
        type="button"
        data-topic-filter={t}
        aria-pressed="false">{t}</button
      >{/each}
  </div>
  <p class="caveat">Resumos por IA, sem revisão humana. Proposta não é lei.</p>
  <p class="sr-only" data-count aria-live="polite">
    {portal.listed} propostas
  </p>

  <div id="propostas">
    {#each portal.groups as group}
      <section id={group.id} data-group>
        <h2 class="group-title">
          {group.title}
          <span class="group-count" data-group-count
            >{group.propositions.length}</span
          >
        </h2>
        <ul class="rows">
          {#each group.propositions.slice(0, SHOWN) as p (p.id)}
            {@render proposal(p, group.byDay)}
          {/each}
        </ul>
        {#if group.propositions.length > SHOWN}
          <details class="more">
            <summary>Ver todos ({group.propositions.length})</summary>
            <ul class="rows">
              {#each group.propositions.slice(SHOWN) as p (p.id)}
                {@render proposal(p, group.byDay)}
              {/each}
            </ul>
          </details>
        {/if}
      </section>
    {/each}
  </div>
  {#if portal.listed < portal.total}
    <a class="card-link" href={resolve("propostas/")}
      >Ver todas as {portal.total} propostas</a
    >
  {/if}
  <div class="empty-state" data-empty hidden>
    <h3>Nenhuma proposta encontrada.</h3>
    <p>Tente outra palavra ou outro tema.</p>
    <button type="button" class="button secondary" data-clear
      >Limpar busca e tema</button
    >
  </div>

  <p class="snapshot">
    Atualizado em {date(portal.collectedAt)} · amostra da Câmara
  </p>

  <div class="accordion">
    <details class="disclosure">
      <summary>Como funciona</summary>
      <div class="prose">
        <ol>
          <li>
            <strong>Fonte oficial.</strong> API de Dados Abertos da Câmara, com autoria,
            datas e links.
          </li>
          <li>
            <strong>Linguagem simples.</strong> A IA explica só a ementa. Não inventa
            impactos nem indica voto.
          </li>
          <li>
            <strong>Você confere.</strong> Cada proposta leva ao texto oficial e à
            ficha na Câmara.
          </li>
        </ol>
      </div>
      <a class="card-link" href={resolve("sobre/")}>Fontes, método e limites</a>
    </details>
    <details class="disclosure">
      <summary>Usar com IA</summary>
      <AskAI
        href={resolve("llms.txt")}
        what="todas as propostas, votações e deputados"
        copy
      />
    </details>
  </div>
</main>
{@html `<script>${feed}<\/script>`}

<style>
  .home-title {
    margin: 4px 0 12px;
  }
  /* Official ementa, not an AI title: lighter and ink-2 so the two differ,
     and one more line, since ementas open with the law they change. */
  .official {
    font-weight: 500;
    color: var(--ink-2);
    -webkit-line-clamp: 3;
    line-clamp: 3;
  }
  .deputy {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 12px;
  }
  .deputy label {
    flex: none;
    font-size: 13px;
    font-weight: 600;
    color: var(--ink);
  }
  .deputy .select {
    flex: 1 1 0;
    width: auto;
    padding-inline: 10px 26px;
  }
  .deputy .button {
    flex: none;
    min-width: 56px;
    padding-inline: 10px;
  }
  /* Below 360px the question takes its own line so the select stays readable. */
  @media (max-width: 359px) {
    .deputy {
      flex-wrap: wrap;
    }
    .deputy label {
      flex-basis: 100%;
    }
  }
  .caveat {
    margin-block: 10px 16px;
    font-size: 12px;
  }
  .list-source {
    margin-bottom: 8px;
  }
  .jump-count {
    margin-left: 6px;
    font-weight: 400;
    font-variant-numeric: tabular-nums;
    color: var(--muted);
  }
  .finder {
    display: grid;
    /* minmax(0, …) lets a long row of shortcuts scroll instead of widening the page. */
    grid-template-columns: minmax(0, 1fr);
    gap: 8px;
    margin-bottom: 12px;
  }
  .chips {
    margin-bottom: 4px;
  }
  /* Anchors and keyboard focus stop below the sticky finder, not under it. */
  :global(html) {
    scroll-padding-top: 136px;
  }
  /* Nothing to show (no JavaScript and one group, or a search with no match):
     no empty bar and no empty navigation landmark. */
  .finder:not(:has(> :not([hidden]))),
  .finder nav:not(:has(li:not([hidden]))) {
    display: none;
  }
  .group-title {
    display: flex;
    align-items: baseline;
    gap: 8px;
    margin: 24px 0 8px;
    font-size: 17px;
  }
  .group-count {
    font-size: 14px;
    font-weight: 400;
    font-variant-numeric: tabular-nums;
    color: var(--muted);
  }
  .snapshot {
    margin-top: 16px;
  }
  .accordion {
    margin-top: 16px;
  }
</style>
