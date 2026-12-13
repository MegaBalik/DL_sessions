/* Local drafts are never financial transactions. Only an explicit submit writes to Django. */
(() => {
  "use strict";
  const user = document.body.dataset.user;
  const menu = document.getElementById("mobile-menu");
  menu?.addEventListener("click", () => {
    const open = document.getElementById("sidebar").classList.toggle("is-open");
    menu.setAttribute("aria-expanded", String(open));
  });
  document.addEventListener("click", event => {
    if (!event.target.closest("#sidebar, #mobile-menu")) {
      document.getElementById("sidebar")?.classList.remove("is-open");
      menu?.setAttribute("aria-expanded", "false");
    }
  });
  function connection() {
    const offline = !navigator.onLine;
    const banner = document.getElementById("offline-banner");
    if (banner) banner.hidden = !offline;
    const label = document.getElementById("connection-label");
    if (label) label.textContent = offline ? "Offline" : "Online";
    document.querySelector(".live-dot")?.style.setProperty("background", offline ? "#c69d45" : "#48a88b");
  }
  window.addEventListener("online", connection);
  window.addEventListener("offline", connection);
  connection();

  if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
  let installPrompt;
  const installButton = document.getElementById("install-app");
  window.addEventListener("beforeinstallprompt", event => {
    event.preventDefault(); installPrompt = event;
    if (installButton) installButton.hidden = false;
  });
  installButton?.addEventListener("click", async () => {
    if (!installPrompt) return;
    await installPrompt.prompt();
    const choice = await installPrompt.userChoice;
    if (choice.outcome === "accepted") installButton.hidden = true;
    installPrompt = null;
  });

  // Scoped by account and exact route (including a preselected student).
  const database = new Promise((resolve, reject) => {
    const request = indexedDB.open("lektorsky-zapisnik", 1);
    request.onupgradeneeded = () => request.result.createObjectStore("drafts", {keyPath: "key"});
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
  database.catch(() => {});
  async function store(mode, operation) {
    const db = await database;
    return new Promise((resolve, reject) => {
      const transaction = db.transaction("drafts", mode);
      const request = operation(transaction.objectStore("drafts"));
      let value;
      request.onsuccess = () => { value = request.result; };
      transaction.oncomplete = () => resolve(value);
      transaction.onerror = () => reject(transaction.error);
      transaction.onabort = () => reject(transaction.error);
    });
  }
  const scope = `${user}:`;
  const savedPath = document.body.dataset.savedDraft;
  if (user && savedPath) store("readwrite", s => s.delete(scope + savedPath)).catch(() => {});

  const form = document.querySelector("[data-draft-form]");
  if (form && user) {
    const key = scope + location.pathname + location.search;
    const status = document.getElementById("draft-status");
    const banner = document.getElementById("draft-banner");
    const fields = [...form.elements].filter(el => el.name && el.name !== "csrfmiddlewaretoken" && el.type !== "password" && el.type !== "submit");
    let timer;
    let existing;
    let restoring = false;
    let submitting = false;
    async function save() {
      try {
        const values = Object.fromEntries(fields.map(el => [el.name, el.type === "checkbox" ? el.checked : el.value]));
        await store("readwrite", s => s.put({key, user, values, updated: Date.now()}));
        status.textContent = "Koncept uložen v zařízení";
      } catch (_) { status.textContent = "Koncept se nepodařilo uložit. Text si zkopírujte."; }
    }
    store("readonly", s => s.get(key)).then(draft => {
      if (draft && !form.querySelector(".form-errors, .field-error")) { existing = draft; banner.hidden = false; }
    }).catch(() => { status.textContent = "Lokální úložiště není dostupné."; });
    document.getElementById("restore-draft")?.addEventListener("click", () => {
      if (!existing) return;
      restoring = true;
      fields.forEach(el => {
        if (!Object.prototype.hasOwnProperty.call(existing.values, el.name)) return;
        if (el.type === "checkbox") el.checked = existing.values[el.name];
        else el.value = existing.values[el.name];
      });
      restoring = false;
      banner.hidden = true;
      status.textContent = "Koncept obnoven. Zkontrolujte údaje a uložte.";
    });
    document.getElementById("discard-draft")?.addEventListener("click", async () => {
      await store("readwrite", s => s.delete(key)); banner.hidden = true; existing = null;
      status.textContent = "Koncept odstraněn";
    });
    form.addEventListener("input", () => {
      if (restoring) return;
      status.textContent = "Ukládám koncept…";
      clearTimeout(timer); timer = setTimeout(save, 350);
    });
    form.addEventListener("change", () => { clearTimeout(timer); void save(); });
    form.addEventListener("submit", async event => {
      event.preventDefault();
      if (submitting) return;
      submitting = true;
      clearTimeout(timer);
      const submitButton = form.querySelector('button[type="submit"]');
      if (submitButton) submitButton.disabled = true;
      await save();
      if (!navigator.onLine) {
        submitting = false;
        if (submitButton) submitButton.disabled = false;
        status.textContent = "Jste offline. Koncept zůstává v zařízení; odešlete jej po připojení.";
      } else {
        form.submit();
      }
    });
    const defaults = document.getElementById("student-defaults");
    if (defaults && form.dataset.isEdit !== "true") {
      const data = JSON.parse(defaults.textContent || "[]") || [];
      document.getElementById("id_student")?.addEventListener("change", event => {
        const student = data.find(s => String(s.id) === event.target.value);
        if (student) {
          document.getElementById("id_price").value = student.default_price;
          document.getElementById("id_duration").value = student.default_duration;
          void save();
        }
      });
    }
  }
  document.querySelector("[data-logout]")?.addEventListener("submit", async event => {
    event.preventDefault();
    try {
      const drafts = (await store("readonly", s => s.getAll())).filter(d => d.user === user);
      if (drafts.length && !window.confirm("Odhlášení odstraní místní koncepty tohoto účtu. Chcete se odhlásit?")) return;
      await Promise.all(drafts.map(d => store("readwrite", s => s.delete(d.key))));
    } catch (_) { /* Logout must remain available if browser storage is disabled. */ }
    event.target.submit();
  });
  // Keep ordinary forms and links working if HTMX or JavaScript is unavailable.
  document.addEventListener("htmx:responseError", () => {
    const results = document.getElementById("student-results");
    if (results) results.insertAdjacentHTML("afterbegin", '<p class="message error">Vyhledávání se nepodařilo. Obnovte stránku a zkuste to znovu.</p>');
  });
})();
