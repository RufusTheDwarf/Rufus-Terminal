(() => {
  "use strict";

  const params = new URLSearchParams(location.search);
  const normalize = value => value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  function matches(row, query) {
    const text = normalize(row.textContent + " " + row.dataset.terms);
    return normalize(query.trim()).split(/\s+/).every(term => text.includes(term));
  }

  const results = document.querySelector("#results");
  if (results) {
    const query = (params.get("q") || "").slice(0, 100);
    document.querySelector("#portal-search").value = query;
    let total = 0;
    for (const row of results.children) {
      row.hidden = !matches(row, query);
      if (!row.hidden) total++;
    }
    document.querySelector("#hits").textContent = query
      ? total + " résultat" + (total > 1 ? "s" : "") + " pour « " + query + " »."
      : "Index complet. Utilisez le champ de recherche en haut de page.";
  }

  const search = document.querySelector("#project-search");
  if (search) {
    const buttons = [...document.querySelectorAll("[data-filter]")];
    const rows = [...document.querySelectorAll(".project")];
    let category = params.get("category");
    if (!buttons.some(b => b.dataset.filter === category)) category = "all";
    function update(changeURL) {
      let count = 0;
      for (const row of rows) {
        row.hidden = !(category === "all" || row.dataset.category === category || row.dataset.topic === category)
          || !matches(row, search.value);
        if (!row.hidden) count++;
      }
      for (const button of buttons) {
        button.setAttribute("aria-pressed", String(category === button.dataset.filter));
      }
      document.querySelector("#result-count").textContent = count + " / " + rows.length;
      document.querySelector("#empty").hidden = count !== 0;
      if (changeURL) {
        const url = new URL(location.href);
        if (category === "all") url.searchParams.delete("category");
        else url.searchParams.set("category", category);
        if (search.value) url.searchParams.set("q", search.value);
        else url.searchParams.delete("q");
        try { history.replaceState(null, "", url); } catch (_) { /* Local files or blocked history. */ }
      }
    }
    search.value = (params.get("q") || "").slice(0, 100);
    search.addEventListener("input", () => update(true));
    buttons.forEach(button => button.addEventListener("click", () => {
      category = button.dataset.filter;
      update(true);
    }));
    document.querySelector("#project-controls").hidden = false;
    update(false);
  }

  const terminal = document.querySelector("#terminal-form");
  if (terminal) {
    const input = document.querySelector("#terminal-input");
    const output = document.querySelector("#terminal-output");
    const history = [];
    const fortunes = [
      "Lire la documentation avant de toucher à une configuration.",
      "Comprendre comment ça marche, pas juste recopier des commandes.",
      "Une limite documentée vaut mieux qu’un projet faussement terminé.",
      "Un Pod peut tomber. Les données persistantes, elles, doivent rester.",
      "Un dépôt public n’est pas automatiquement sous licence libre.",
      "Ce qui a été observé n’est pas ce qui reste à vérifier."
    ];
    let cursor = 0;
    const destinations = new Map([
      ["home", "/"], ["accueil", "/"], ["about", "/a-propos/"],
      ["apropos", "/a-propos/"], ["skills", "/#competences"],
      ["competences", "/#competences"], ["projects", "/projets/"],
      ["projets", "/projets/"], ["apps", "/apps/"], ["telechargements", "/telechargements/"], ["archives", "/archives/"], ["actualites", "/actualites/"], ["liens", "/liens/"], ["ressources", "/ressources/"], ["laboratoires", "/laboratoires/"], ["applications", "/apps/"], ["games", "/jeux/"], ["jeux", "/jeux/"],
      ["guides", "/guides/"], ["devlog", "/devlog/"], ["lab", "/lab/"], ["atelier", "/lab/"], ["journal", "/journal/"],
      ["contact", "/#streams"], ["stream", "/#streams"], ["streams", "/#streams"]
    ]);
    function append(value, isCommand = false) {
      const line = document.createElement("p");
      line.textContent = value;
      if (isCommand) line.className = "accent";
      output.append(line);
      while (output.children.length > 80) output.firstElementChild.remove();
      output.scrollTop = output.scrollHeight;
    }
    function run(raw) {
      const command = raw.toLowerCase().replace(/\s+/g, " ");
      if (command === "clear") {
        output.replaceChildren();
        return;
      }
      append(`guest:~$ ${raw}`, true);
      if (command === "help") {
        append("Navigation : ls · cd <dossier> · projects · apps · games · guides · journal · devlog · atelier · about\nRecherche  : search <mot> · filter <all|infra|security|dev|games|guides|network|android>\nAutre      : whoami · now · fortune · date · github · contact · clear\n↑ / ↓ pour l’historique.");
      } else if (["whoami", "cat about.txt"].includes(command)) {
        append("RufusTheDwarf : étudiant en informatique et développeur indépendant.\nRéseau, systèmes, sécurité, et des petits jeux quand il reste du temps.");
      } else if (["ls", "ls -l", "ls -la"].includes(command)) {
        append("a-propos/  projets/  apps/  jeux/  guides/  devlog/  journal/  atelier/  archives/  actualites/  telechargements/  ressources/  liens/  laboratoires/");
      } else if (command === "pwd") {
        append("/home/rufus/terminal");
      } else if (["now", "encemoment", "en ce moment"].includes(command)) {
        const items = [...document.querySelectorAll(".now-list li")].map(li => {
          const name = li.querySelector("strong");
          const state = li.querySelector(".status");
          return `· ${name ? name.textContent : ""}${state ? " (" + state.textContent.toLowerCase() + ")" : ""}`;
        });
        append(items.length ? `Sur l’établi en ce moment :\n${items.join("\n")}` : "Aucun projet en cours dans le catalogue.");
      } else if (command === "fortune") {
        append(fortunes[Math.floor(Math.random() * fortunes.length)]);
      } else if (command === "date") {
        append(new Date().toLocaleString("fr-CH", { dateStyle: "full", timeStyle: "short" }));
      } else if (["hello", "bonjour", "salut", "hi"].includes(command)) {
        append("Salut ! Content que tu sois passé. Tape help si tu cherches quelque chose.");
      } else if (command === "sudo" || command.startsWith("sudo ")) {
        append("Pas besoin de root pour lire ce site.");
      } else if (command.startsWith("rm ")) {
        append("Bien essayé. Rien n’a été supprimé.");
      } else if (["exit", "logout", "quit"].includes(command)) {
        append("Il n’y a pas de sortie ici, seulement des liens. Mais merci de la visite.");
      } else if (command === "cd" || command === "cd ~" || command === "cd /") {
        location.assign("/");
      } else if (command.startsWith("cd ")) {
        const target = command.slice(3).replace(/^\.\//, "").replace(/\/$/, "").replace("-", "");
        if (destinations.has(target)) location.assign(destinations.get(target));
        else append(`cd: ${raw.slice(3).trim()}: aucun dossier de ce nom. Essaie ls.`);
      } else if (command === "github") {
        const link = document.createElement("a");
        link.href = "https://github.com/RufusTheDwarf";
        link.textContent = "Ouvrir le profil GitHub ↗";
        output.append(link);
        output.scrollTop = output.scrollHeight;
      } else if (command.startsWith("search ")) {
        location.assign(`/projets/?${new URLSearchParams({ q: raw.slice(7).trim() })}`);
      } else if (command.startsWith("filter ")) {
        const value = command.slice(7).trim();
        if (!["all", "infra", "security", "dev", "games", "guides", "network", "android"].includes(value)) {
          append("Catégorie inconnue. Tape help.");
          return;
        }
        location.assign(`/projets/?${new URLSearchParams({ category: value })}`);
      } else if (destinations.has(command)) {
        location.assign(destinations.get(command));
      } else {
        append(`Commande inconnue : ${raw}. Tape help pour les commandes disponibles.`);
      }
    }
    terminal.addEventListener("submit", event => {
      event.preventDefault();
      const raw = input.value.trim();
      if (!raw) return;
      history.push(raw);
      if (history.length > 50) history.shift();
      cursor = history.length;
      input.value = "";
      run(raw);
    });
    input.addEventListener("keydown", event => {
      if (event.key !== "ArrowUp" && event.key !== "ArrowDown") return;
      event.preventDefault();
      cursor = Math.max(0, Math.min(history.length, cursor + (event.key === "ArrowUp" ? -1 : 1)));
      input.value = history[cursor] || "";
    });
    terminal.hidden = false;

    const body = terminal.closest(".term-body");
    if (body) {
      body.addEventListener("click", event => {
        if (event.target.closest("a, button, input")) return;
        if (window.getSelection && String(window.getSelection())) return;
        input.focus({ preventScroll: true });
      });
    }
  }

  // The same preference applies to all pages on this origin.
  const themeSelect = document.querySelector("#theme-select");
  if (themeSelect) {
    const root = document.documentElement;
    const themeMeta = document.querySelector('meta[name="theme-color"]');
    const syncThemeColor = () => {
      const light = root.dataset.theme === "light";
      if (themeMeta) themeMeta.content = light ? "#f1ebdc" : root.dataset.theme === "dark" ? "#131915" : "#e9e9e9";
    };
    themeSelect.value = root.dataset.theme || "auto";
    themeSelect.closest(".theme-control").hidden = false;
    themeSelect.addEventListener("change", () => {
      const theme = themeSelect.value;
      if (theme === "auto") delete root.dataset.theme;
      else root.dataset.theme = theme;
      try {
        if (theme === "auto") localStorage.removeItem("rufus-theme");
        else localStorage.setItem("rufus-theme", theme);
      } catch (_) { /* The theme still works for this page. */ }
      syncThemeColor();
    });
    syncThemeColor();
  }
})();
