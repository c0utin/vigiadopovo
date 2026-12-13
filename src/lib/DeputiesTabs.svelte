<script lang="ts">
  import { resolve } from "$app/paths";

  // The list and the ranking share the Deputados tab of the main navigation.
  let { current }: { current: "lista" | "ranking" } = $props();
</script>

<nav class="subnav" aria-label="Seções de Deputados">
  <a
    href={resolve("deputados/")}
    aria-current={current === "lista" ? "page" : undefined}>Lista</a
  >
  <a
    href={resolve("deputados/ranking/")}
    aria-current={current === "ranking" ? "page" : undefined}>Ranking</a
  >
</nav>
