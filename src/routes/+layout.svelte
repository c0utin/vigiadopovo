<script>
  import { asset, resolve } from "$app/paths";
  import "@fontsource-variable/atkinson-hyperlegible-next";
  import "../app.css";
  import { page } from "$app/state";
  let { children } = $props();
  const navigation = [
    {
      href: resolve("/"),
      label: "Início",
      section: "/",
      icon: "M4 11l8-7 8 7v9h-5v-6H9v6H4z",
    },
    {
      href: resolve("deputados/"),
      label: "Deputados",
      section: "/deputados",
      icon: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8m-7 9a7 7 0 0 1 14 0",
    },
    {
      href: resolve("dados/"),
      label: "Votações",
      section: "/dados",
      icon: "M4 5h16v14H4zM8 12l3 3 5-6",
    },
    {
      href: resolve("leis/"),
      label: "Leis",
      section: "/leis",
      icon: "M6 3h9l4 4v14H6zM14 3v5h5M9 13h7M9 17h5",
    },
    {
      href: resolve("sobre/"),
      label: "Sobre",
      section: "/sobre",
      icon: "M12 8h.01M12 11v6M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18",
    },
  ];
  // Proposals are listed on the home page, and the method pages hang off
  // Sobre; otherwise the section that prefixes the route wins (the ranking
  // lives under /deputados).
  const route = $derived(
    page.route.id?.startsWith("/transparencia") ? "/sobre" : page.route.id,
  );
  const current = $derived(
    navigation.find(
      (item) => item.section !== "/" && route?.startsWith(item.section),
    )?.section ?? "/",
  );
</script>

<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
<header id="topo" class="site-header wrap">
  <a class="brand" href={resolve("/")} aria-label="Vigia do Povo, início"
    ><span class="brand-icon" aria-hidden="true">◉</span>vigia<span
      class="brand-light">do</span
    >povo<span class="brand-dot">.</span></a
  >
  <nav aria-label="Navegação principal">
    {#each navigation as item}
      <a
        href={item.href}
        aria-current={current === item.section ? "page" : undefined}
      >
        <svg
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"><path d={item.icon} /></svg
        >
        {item.label}
      </a>
    {/each}
  </nav>
</header>
{@render children()}
<footer class="wrap site-footer">
  <div>
    <a class="brand" href={resolve("/")} aria-label="Vigia do Povo, início"
      >vigia<span class="brand-light">do</span>povo<span class="brand-dot"
        >.</span
      ></a
    >
    <p>Iniciativa independente, sem vínculo com governo ou partidos.</p>
  </div>
  <div class="footer-links">
    <a href={resolve("transparencia/")}>Transparência dos dados</a><a
      href={asset("dados.json")}
      download>Baixar dados abertos</a
    ><a href={resolve("llms.txt")}>Dados para IA (llms.txt)</a>
  </div>
</footer>
<!-- A plain anchor, so it works on the pages that ship no JavaScript. -->
<a
  class="to-top"
  href="#topo"
  aria-label="Voltar ao topo"
  title="Voltar ao topo"
  ><svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="2"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"><path d="M6 15l6-6 6 6" /></svg
  ></a
>
