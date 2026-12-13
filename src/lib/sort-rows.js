// Sorting for the lists that read as tables (ranking and deputies), inlined
// before each page's own script.

// The first pt-BR number in a row's text ("8,47", "1.234,5", " · 260º"), or
// null when there is none.
function sortNumber(text) {
  const found = text?.match(/\d[\d.,]*/)?.[0];
  return found ? Number(found.replace(/\./g, "").replace(",", ".")) : null;
}

// The column buttons ([data-sort], wide screens) and the "Ordenar por" select
// ([data-sort-select], phones) share one state. `keys` maps each key to
// [read(row), first direction]: 1 for A–Z or lowest first, -1 for highest
// first. A key read as null (no points yet) always goes last. Returns
// order(rows), which sorts by the current pick; `changed` runs after each pick.
function sortRows(keys, changed) {
  const buttons = [...document.querySelectorAll("[data-sort]")];
  const select = document.querySelector("[data-sort-select]");
  const text = new Intl.Collator("pt-BR").compare;
  let key = select.value;
  let dir = keys[key][1];
  const show = () => {
    select.value = key;
    for (const button of buttons) {
      const on = button.dataset.sort === key;
      button.setAttribute("aria-pressed", on);
      button.dataset.dir = on ? (dir > 0 ? "asc" : "desc") : "";
      // The arrow is decorative; screen readers hear the direction instead.
      button.ariaLabel = on
        ? `${button.textContent}, ${dir > 0 ? "crescente" : "decrescente"}`
        : null;
    }
  };
  const pick = (next, flip) => {
    dir = next === key && flip ? -dir : keys[next][1];
    key = next;
    show();
    changed();
  };
  for (const button of buttons) {
    button.disabled = false;
    button.addEventListener("click", () => pick(button.dataset.sort, true));
  }
  select.parentElement.hidden = false;
  select.addEventListener("change", () => pick(select.value, false));
  show();
  return (rows) =>
    rows
      .map((row) => [row, keys[key][0](row)])
      .sort(([, a], [, b]) =>
        a === null || b === null
          ? (a === null) - (b === null)
          : dir * (typeof a === "number" ? a - b : text(a, b)),
      )
      .map(([row]) => row);
}
