<script lang="ts">
  import { asset, resolve } from "$app/paths";
  import type { PageData } from "./$types";
  import { date, partyState } from "#lib/format.ts";
  import AskAI from "#lib/AskAI.svelte";
  import DeputiesTabs from "#lib/DeputiesTabs.svelte";
  import sortRows from "#lib/sort-rows.js?raw";
  import script from "./deputados.js?raw";

  let { data }: { data: PageData } = $props();
</script>

<svelte:head
  ><title>Deputados — Vigia do Povo</title><meta
    name="description"
    content="Perfis dos deputados federais em exercício: partido, estado, situação, votos registrados, proposições, discursos e comissões, com dados oficiais da Câmara."
  /></svelte:head
>

<main id="conteudo" class="wrap page deputies-page">
  <header class="page-head">
    {#if data.ranking}<DeputiesTabs current="lista" />{/if}
    <h1>Deputados</h1>
    {#if data.collectedAt}<p class="snapshot">
        Atualizado em {date(data.collectedAt)}
      </p>{:else}<p class="hint">
        Os perfis ainda não foram gerados nesta versão do site.
      </p>{/if}
  </header>

  <div
    class="filter-bar"
    data-filters
    data-history={asset(
      "deputados-mandatos.json" as Parameters<typeof asset>[0],
    )}
    hidden
  >
    <label class="search-field"
      ><svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        aria-hidden="true"
        ><circle cx="11" cy="11" r="7" /><path d="m20 20-4-4" /></svg
      ><span class="sr-only">Buscar deputado pelo nome</span><input
        id="busca-deputado"
        type="search"
        autocomplete="off"
        placeholder="Nome do deputado"
      /></label
    >
    <div class="filter-row">
      <label class="sr-only" for="uf">Estado</label>
      <select id="uf" class="select"
        ><option value="">Estado</option>{#each data.states as uf}<option
            >{uf}</option
          >{/each}</select
      >
      <label class="sr-only" for="partido">Partido</label>
      <select id="partido" class="select"
        ><option value="">Partido</option>{#each data.parties as party}<option
            >{party}</option
          >{/each}</select
      >
      <label class="sr-only" for="mandato">Mandato</label>
      <select id="mandato" class="select"
        ><option value="atual">Em exercício</option>{#if data.everyone}<option
            value="todos">Desde 1826</option
          >{/if}{#each data.legislatures as l}<option value={l.id}
            >{l.id}ª · {l.start.slice(0, 4)}–{l.end?.slice(2, 4) ??
              "atual"}</option
          >{/each}</select
      >
    </div>
  </div>
  <div class="list-bar">
    <p class="count" data-count aria-live="polite">
      {data.deputies.length} deputados em exercício
    </p>
    <label class="sort-by" hidden
      >Ordenar por <select class="select" data-sort-select autocomplete="off"
        ><option value="nome">Nome</option><option value="partido"
          >Partido</option
        ><option value="pontos">Mais pontos</option><option value="posicao"
          >Posição</option
        ></select
      ></label
    >
  </div>

  <!-- Column buttons sort the list; without JavaScript they stay disabled. -->
  <div class="rows-head">
    <span></span><button type="button" data-sort="nome" disabled
      >Deputado</button
    ><button type="button" data-sort="partido" disabled>Partido</button><button
      type="button"
      class="num"
      data-sort="pontos"
      disabled>Pontos</button
    ><button type="button" class="num" data-sort="posicao" disabled
      >Posição</button
    >
  </div>
  <ul class="rows table">
    {#each data.deputies as d}<li
        class="row tap"
        data-deputy
        data-search={d.search}
        data-party={d.party ?? ""}
        data-state={d.state ?? ""}
        data-legislatures={d.legislatures.join(" ")}
        data-parties={d.parties}
        data-current
      >
        <!-- Photo paths are root-relative; asset() adds the deploy base path. -->
        {#if d.photo}<img
            class="avatar"
            src={asset(d.photo.slice(1) as Parameters<typeof asset>[0])}
            alt=""
            width="44"
            height="44"
            loading="lazy"
            decoding="async"
          />{:else}<span class="avatar no-photo" aria-hidden="true">◉</span
          >{/if}
        <div class="row-main">
          <a class="row-title clamp-2" href={resolve(`deputados/${d.id}/`)}
            >{d.name}</a
          >
          <p class="row-meta">
            {partyState(d.party, d.state)}{d.condition &&
            d.condition !== "Titular"
              ? `, ${d.condition.toLowerCase()}`
              : ""}
          </p>
        </div>
        {#if d.points !== null}<span class="row-trail cells"
            ><span class="num"
              ><strong
                >{d.points.toLocaleString("pt-BR", {
                  maximumFractionDigits: 2,
                })}</strong
              > pts</span
            ><span class="num"
              ><span class="cell-sep">{" · "}</span>{d.rank}º</span
            ></span
          >{/if}
        <span class="chev" aria-hidden="true"></span>
      </li>{/each}
  </ul>
  <p class="hint" data-status hidden></p>
  <button type="button" class="button secondary block" data-more hidden
    >Mostrar mais</button
  >
  <p class="empty-state" data-empty hidden>
    Nenhum deputado com esses filtros.
  </p>
  {#if data.collectedAt}<details class="disclosure">
      <summary>Fontes e downloads</summary>
      <p class="prose">
        Fotos oficiais: Câmara dos Deputados. Dados:
        <a
          href={asset("deputados.json" as Parameters<typeof asset>[0])}
          download>deputados.json</a
        >{#if data.everyone}
          · mandatos desde 1826:
          <a
            href={asset(
              "deputados-mandatos.json" as Parameters<typeof asset>[0],
            )}
            download>deputados-mandatos.json</a
          >{/if}
      </p>
    </details>{/if}
  <AskAI
    href={resolve("deputados-historico.md")}
    what="todos os deputados desde 1826"
  />
</main>
{@html `<script>${sortRows}${script}<\/script>`}

<style>
  /* Columns on wide screens: photo, name, party, points, position, chevron. */
  .deputies-page {
    --cols: 44px minmax(0, 1fr) 10rem 6rem 4.5rem 12px;
  }
  /* The count and, on phones, "Ordenar por" share one line. */
  .list-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0 12px;
    margin-top: 8px;
  }
  .list-bar .sort-by {
    margin: 0;
  }
  .count {
    margin: 0;
    font-size: 14px;
    font-weight: 700;
    color: var(--ink);
  }
  .rows {
    margin-top: 8px;
  }
  .filter-row {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1.5fr);
  }
  .filter-row > .select {
    padding-left: 10px;
    padding-right: 24px;
  }
  .rows :global(.no-photo) {
    display: grid;
    place-items: center;
    font-size: 18px;
    color: var(--muted);
  }
  .block {
    margin-top: 12px;
  }
  .empty-state {
    margin-top: 12px;
  }
</style>
