import { renderSidebar } from "../components/sidebar.js";
import { renderTopbar } from "../components/header.js";
import { routes, getPage } from "./router.js";
import { request } from "../services/api.js";

const app = document.querySelector("#app");
const sidebar = document.querySelector("#sidebar");
const topbar = document.querySelector("#topbar");

function currentRoute() {
  const route = location.hash.replace(/^#\/?/, "");
  return routes[route] ? route : "overview";
}

function render() {
  const route = currentRoute();
  const page = getPage(route);
  sidebar.innerHTML = renderSidebar(route);
  topbar.innerHTML = renderTopbar(page.title);
  app.innerHTML = page.render();
  document.title = `EXORCAN · ${page.title}`;
  bindActions();
}

function bindActions() {
  document.querySelectorAll("[data-action='refresh']").forEach(button => {
    button.addEventListener("click", async () => {
      const original = button.textContent;
      button.disabled = true;
      button.textContent = "Kontrol ediliyor…";
      const status = document.querySelector("#connection-state");
      try {
        const health = await request("/api/health");
        if (!health || health.status !== "ok") throw new Error("Beklenmeyen sağlık yanıtı");
        if (status) status.textContent = "API bağlantısı hazır";
        if (status) status.style.color = "var(--green)";
      } catch (error) {
        if (status) status.textContent = "API erişilemiyor";
        if (status) status.style.color = "var(--amber)";
        console.info("EXORCAN API health check:", error.message);
      } finally {
        button.disabled = false;
        button.textContent = original;
      }
    });
  });
}

window.addEventListener("hashchange", render);
render();

function updateClock() {
  const el = document.querySelector("#footer-clock");
  if (el) el.textContent = new Intl.DateTimeFormat("tr-TR", {hour:"2-digit",minute:"2-digit",second:"2-digit"}).format(new Date());
}
updateClock();
window.setInterval(updateClock, 1000);
