import portal from "#lib/portal.ts";
import { listGroup, normalize } from "#lib/format.ts";
import { deputies } from "#lib/server/deputies.ts";

const MAX_SEARCHED_AUTHORS = 10;

// Rows for the homepage and the full list (/propostas/), newest first.
// Ship only row and search fields, never full voting histories or source captures.
// `limit` keeps the newest rows only, so the homepage stays within its budget.
export function listProposals(limit = Infinity) {
  // Groups are relative to the collection day in Brasília, not to the visit:
  // the site is a static snapshot.
  const reference = Date.parse(
    new Intl.DateTimeFormat("en-CA", { timeZone: "America/Sao_Paulo" }).format(
      new Date(portal.collectedAt),
    ),
  );
  const propositions = portal.propositions
    .map((p) => {
      // What makes a proposal "hot" is its latest movement, not its age.
      const events = [
        { date: p.presentedAt },
        // On ties the earlier entry wins, so a vote beats a generic step.
        ...p.votes.map((vote) => ({ date: vote.date })),
        { date: p.status?.dataHora },
      ]
        .filter((event): event is { date: string } => Boolean(event.date))
        .map((event) => event.date.slice(0, 10));
      const latest = events.reduce((a, b) => (b > a ? b : a));
      // Without an AI summary the official ementa is the title.
      const title = p.summary?.title ?? p.ementa;
      return {
        group: listGroup(reference, latest),
        row: {
          id: p.id,
          label: p.label,
          date: latest,
          title,
          // "Apresentação de Proposição" is the first step; the date already says it.
          stage:
            p.status?.descricaoSituacao ??
            (p.status?.descricaoTramitacao === "Apresentação de Proposição"
              ? null
              : p.status?.descricaoTramitacao),
          topic: p.summary?.topic ?? null,
          // Only what the row does not show; feed.js adds the row's own text.
          // Bills signed by dozens of deputies would outgrow the homepage
          // budget, so their authors are left out of the homepage search.
          search: normalize(
            `${title === p.ementa ? "" : p.ementa} ${p.authors.length <= MAX_SEARCHED_AUTHORS ? p.authors.map((a) => a.name).join(" ") : ""}`,
          ),
        },
      };
    })
    .toSorted((a, b) => b.row.date.localeCompare(a.row.date));
  const listed = propositions.slice(0, limit);
  // Rows are sorted by date, so each group is one run of equal ids.
  const groups: (ReturnType<typeof listGroup> & {
    propositions: (typeof listed)[number]["row"][];
  })[] = [];
  for (const { group, row } of listed) {
    const last = groups.at(-1);
    if (last?.id === group.id) last.propositions.push(row);
    else groups.push({ ...group, propositions: [row] });
  }
  return {
    collectedAt: portal.collectedAt,
    // "Quem é o meu deputado?": a plain GET form to /deputados/?uf=.
    states: [
      ...new Set(
        (deputies?.deputies ?? [])
          .map((d) => d.state)
          .filter((s) => s !== null),
      ),
    ].sort(),
    total: propositions.length,
    listed: listed.length,
    groups,
  };
}
