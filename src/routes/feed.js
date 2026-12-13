// Progressive enhancement for the homepage. Without JavaScript every proposal
// stays listed; with it, search and topic chips filter the rows.
(() => {
  const $ = (selector) => document.querySelector(selector);
  const input = $("#busca");
  const rows = [...document.querySelectorAll("[data-search]")];
  const chips = [...document.querySelectorAll("[data-topic-filter]")];
  const count = $("[data-count]");
  const groups = [...document.querySelectorAll("[data-group]")];
  const jumps = document.querySelectorAll("[data-jump]");
  const mores = [...document.querySelectorAll(".more")];
  const empty = $("[data-empty]");
  const clean = (value) =>
    value
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();
  // data-search holds only what a row does not show, so add its visible text.
  const text = new Map(
    rows.map((row) => [row, clean(`${row.textContent} ${row.dataset.search}`)]),
  );
  let topic = "";
  const update = () => {
    const query = clean(input.value);
    const filtering = query !== "" || topic !== "";
    let shown = 0;
    for (const row of rows) {
      const match =
        text.get(row).includes(query) &&
        (!topic || row.dataset.topic === topic);
      row.hidden = !match;
      if (match) shown++;
    }
    // A match may sit behind "Ver todos", so filtering opens those lists.
    for (const more of mores) more.open = filtering;
    for (const group of groups) {
      const visible = group.querySelectorAll("[data-search]:not([hidden])");
      group.hidden = !visible.length;
      group.querySelector("[data-group-count]").textContent = visible.length;
    }
    // Shortcuts follow their group: same count, and gone once it has no match.
    for (const jump of jumps) {
      const group = document.getElementById(jump.dataset.jump);
      jump.hidden = group.hidden;
      jump.querySelector("[data-jump-count]").textContent =
        group.querySelector("[data-group-count]").textContent;
    }
    for (const chip of chips)
      chip.setAttribute("aria-pressed", chip.dataset.topicFilter === topic);
    count.textContent = `${shown} ${shown === 1 ? "proposta" : "propostas"}`;
    empty.hidden = shown > 0;
  };
  for (const part of document.querySelectorAll("[data-filters]"))
    part.hidden = false;
  input.addEventListener("input", update);
  for (const chip of chips)
    chip.addEventListener("click", () => {
      topic = chip.dataset.topicFilter;
      update();
    });
  $("[data-clear]").addEventListener("click", () => {
    input.value = "";
    topic = "";
    update();
    input.focus();
  });
})();
