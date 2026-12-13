// Progressive enhancement for the ranking. Without JavaScript every deputy
// stays listed in ranking order; with it, the name search filters the rows and
// the columns sort them (sortRows, src/lib/sort-rows.js, is inlined before).
(() => {
  const clean = (value) =>
    value.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().trim();
  const search = document.querySelector("[data-search]");
  const input = document.querySelector("#busca");
  const more = document.querySelector("details.more");
  const lists = document.querySelectorAll("ol.rows");
  const rows = [...document.querySelectorAll("[data-name]")];
  const empty = document.querySelector("[data-empty]");
  search.hidden = false;
  input.addEventListener("input", () => {
    const query = clean(input.value);
    let shown = 0;
    for (const row of rows) {
      row.hidden = !clean(row.dataset.name).includes(query);
      if (!row.hidden) shown++;
    }
    if (query && more) more.open = true;
    empty.hidden = shown > 0;
  });

  const cell = (row, selector) => row.querySelector(selector).textContent;
  const order = sortRows(
    {
      posicao: [(row) => parseInt(cell(row, ".pos")), 1],
      nome: [(row) => row.dataset.name, 1],
      partido: [(row) => cell(row, ".row-meta > span"), 1],
      // "2º–7º" sorts by its best place, then its worst.
      faixa: [
        (row) => {
          const [from, to = from] = cell(row, ".row-meta > span:last-child")
            .match(/\d+/g)
            .map(Number);
          return from * 1000 + to;
        },
        1,
      ],
      pontos: [(row) => sortNumber(cell(row, ".row-trail strong")), -1],
    },
    () => {
      // The first 20 stay in view; the rest go behind "Ver todos".
      const sorted = order(rows);
      lists[0].append(...sorted.slice(0, 20));
      lists[1]?.append(...sorted.slice(20));
    },
  );
})();
