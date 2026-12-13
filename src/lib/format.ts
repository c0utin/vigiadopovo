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

export function normalize(value: string) {
  return value
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
}
