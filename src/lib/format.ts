export function date(value: string) {
  if (value.endsWith("Z"))
    return new Intl.DateTimeFormat("pt-BR", {
      timeZone: "America/Sao_Paulo",
    }).format(new Date(value));
  // Câmara timestamps without offsets are local civil times, not UTC.
  const [year, month, day] = value.slice(0, 10).split("-");
  return `${day}/${month}/${year}`;
}

// "PSD-RJ", the way the press and the Câmara write a deputy's party and state.
// Without a party, `none` is shown with the state ("Sem partido (SP)").
export function partyState(
  party: string | null | undefined,
  state: string | null | undefined,
  none = "Sem partido",
) {
  if (!party) return none && state ? `${none} (${state})` : none || state || "";
  return state ? `${party}-${state}` : party;
}

// The proposal lists show the last week day by day and older movements by
// month. `reference` is the collection day (UTC midnight of the civil date);
// a date after it, such as a scheduled vote, also counts as recent.
const DAY_WINDOW = 7;
const dayHeading = /* @__PURE__ */ new Intl.DateTimeFormat("pt-BR", {
  weekday: "long",
  day: "numeric",
  month: "long",
  timeZone: "UTC",
});
const monthHeading = /* @__PURE__ */ new Intl.DateTimeFormat("pt-BR", {
  month: "long",
  year: "numeric",
  timeZone: "UTC",
});
const dayShort = /* @__PURE__ */ new Intl.DateTimeFormat("pt-BR", {
  weekday: "short",
  day: "numeric",
  timeZone: "UTC",
});
const monthShort = /* @__PURE__ */ new Intl.DateTimeFormat("pt-BR", {
  month: "short",
  year: "numeric",
  timeZone: "UTC",
});
const capital = (text: string) => text[0].toUpperCase() + text.slice(1);
// The group's anchor (id), heading (title) and shortcut label (short):
// "dia-2026-12-11", "Sexta-feira, 11 de dezembro", "Sex 11"; or
// "mes-2026-11", "Novembro de 2026", "Nov 2026".
export function listGroup(reference: number, latest: string) {
  const byDay = (reference - Date.parse(latest)) / 86_400_000 <= DAY_WINDOW;
  // "2026-12-11" is a civil date: read it at noon UTC so no zone shifts the day.
  const date = new Date(`${latest}T12:00:00Z`);
  // "sex., 11" and "dez. de 2026" lose their punctuation and filler words.
  const short = (byDay ? dayShort : monthShort)
    .formatToParts(date)
    .filter((part) => part.type !== "literal")
    .map((part) => part.value.replace(".", ""))
    .join(" ");
  return {
    byDay,
    id: byDay ? `dia-${latest}` : `mes-${latest.slice(0, 7)}`,
    title: capital((byDay ? dayHeading : monthHeading).format(date)),
    short: capital(short),
  };
}

export function normalize(value: string) {
  return value
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
}
