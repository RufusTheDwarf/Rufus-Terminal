(() => {
  "use strict";

  const search = document.querySelector("#project-search");
  const filters = [...document.querySelectorAll("[data-filter]")];
  const cards = [...document.querySelectorAll(".project[data-category]")];
  const count = document.querySelector("#result-count");
  const empty = document.querySelector("#empty");
  const controls = document.querySelector("#project-controls");
  let category = "all";

  function normalize(value) {
    return value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  }

  function filterProjects() {
    if (!search || !count || !empty) return;
    const query = normalize(search.value.trim());
    let visible = 0;
    for (const card of cards) {
      const match = (category === "all" || card.dataset.category === category)
        && normalize(card.textContent).includes(query);
      card.hidden = !match;
      if (match) visible += 1;
    }
    count.textContent = `${visible} / ${cards.length} projets et ressources`;
    empty.hidden = visible !== 0;
  }

  function selectCategory(value) {
    category = filters.some(button => button.dataset.filter === value) ? value : "all";
    for (const button of filters) {
      button.setAttribute("aria-pressed", String(button.dataset.filter === category));
    }
    filterProjects();
  }

  if (controls && search) {
    const params = new URLSearchParams(location.search);
    search.value = (params.get("q") || "").slice(0, 100);
    controls.hidden = false;
    search.addEventListener("input", filterProjects);
    for (const button of filters) {
      button.addEventListener("click", () => selectCategory(button.dataset.filter));
    }
    selectCategory(params.get("category") || "all");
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
      ["projets", "/projets/"], ["apps", "/apps/"], ["applications", "/apps/"], ["games", "/jeux/"], ["jeux", "/jeux/"],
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
        append("Navigation : ls · cd <dossier> · projects · apps · games · guides · journal · devlog · atelier · about\nRecherche  : search <mot> · filter <all|infra|security|dev|games|guides>\nAutre      : whoami · now · fortune · date · github · contact · clear\n↑ / ↓ pour l’historique.");
      } else if (["whoami", "cat about.txt"].includes(command)) {
        append("RufusTheDwarf : étudiant en informatique et développeur indépendant.\nRéseau, systèmes, sécurité, et des petits jeux quand il reste du temps.");
      } else if (["ls", "ls -l", "ls -la"].includes(command)) {
        append("a-propos/  projets/  apps/  jeux/  guides/  devlog/  journal/  atelier/");
      } else if (command === "pwd") {
        append("/home/rufus/terminal");
      } else if (["now", "encemoment", "en ce moment"].includes(command)) {
        const items = [...document.querySelectorAll(".now-list li")].map(li => {
          const name = li.querySelector("strong");
          const state = li.querySelector(".status");
          return `· ${name ? name.textContent : ""}${state ? " (" + state.textContent.toLowerCase() + ")" : ""}`;
        });
        append(items.length ? `Sur l’établi en ce moment :\n${items.join("\n")}` : "Rien en cours. Ça n’arrive jamais.");
      } else if (command === "fortune") {
        append(fortunes[Math.floor(Math.random() * fortunes.length)]);
      } else if (command === "date") {
        append(new Date().toLocaleString("fr-CH", { dateStyle: "full", timeStyle: "short" }));
      } else if (["hello", "bonjour", "salut", "hi"].includes(command)) {
        append("Salut ! Content que tu sois passé. Tape help si tu cherches quelque chose.");
      } else if (command === "sudo" || command.startsWith("sudo ")) {
        append("Pas besoin de root pour lire ce portfolio.");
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
        if (!["all", "infra", "security", "dev", "games", "guides"].includes(value)) {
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

    // A short greeting, typed once. Static text stays for no-JS and reduced motion.
    const welcome = document.querySelector("#terminal-welcome");
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (welcome && !reduce) {
      const message = "Salut. Ici, c’est le terminal du site : tape help pour voir ce qu’il sait faire.";
      const caret = document.createElement("span");
      caret.className = "caret";
      caret.setAttribute("aria-hidden", "true");
      let i = 0;
      let timer = 0;
      welcome.textContent = "";
      welcome.append(document.createTextNode(""), caret);
      const finish = () => { clearTimeout(timer); welcome.firstChild.textContent = message; };
      const tick = () => {
        welcome.firstChild.textContent = message.slice(0, ++i);
        if (i < message.length) timer = setTimeout(tick, message[i - 1] === "." || message[i - 1] === ":" ? 260 : 24 + Math.random() * 30);
      };
      timer = setTimeout(tick, 500);
      input.addEventListener("keydown", finish, { once: true });
    }
  }

  // Pause the decorative background without affecting navigation or the terminal.
  const motionToggle = document.querySelector("#motion-toggle");
  if (motionToggle) {
    const root = document.documentElement;
    let paused = false;
    try {
      paused = localStorage.getItem("terminal-motion") === "paused";
    } catch (_) { /* Storage may be disabled. */ }
    function updateMotion() {
      root.toggleAttribute("data-motion-paused", paused);
      motionToggle.setAttribute("aria-pressed", String(paused));
      motionToggle.textContent = paused ? "Animer décor" : "Pause décor";
    }
    updateMotion();
    motionToggle.hidden = !document.body.classList.contains("home-page");
    motionToggle.addEventListener("click", () => {
      paused = !paused;
      try { localStorage.setItem("terminal-motion", paused ? "paused" : "active"); }
      catch (_) { /* Keep the current page preference. */ }
      updateMotion();
    });
  }

  // The same preference applies to all pages on this origin.
  const themeSelect = document.querySelector("#theme-select");
  if (themeSelect) {
    const root = document.documentElement;
    const systemTheme = window.matchMedia("(prefers-color-scheme: light)");
    const themeMeta = document.querySelector('meta[name="theme-color"]');
    const syncThemeColor = () => {
      const light = root.dataset.theme === "light" || (!root.dataset.theme && systemTheme.matches);
      if (themeMeta) themeMeta.content = light ? "#f1ebdc" : "#131915";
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
    systemTheme.addEventListener("change", syncThemeColor);
    syncThemeColor();
  }
})();
