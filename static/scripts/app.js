import { getHealth, getOverview } from "./api.js";

const $ = (id) => document.getElementById(id);
const format = (value) => new Intl.NumberFormat("tr-TR").format(value);

async function refresh() {
  $("refresh-button").disabled = true;
  try {
    const [health, overview] = await Promise.all([getHealth(), getOverview()]);
    $("connection-dot").parentElement.classList.toggle("ok", health.status === "ok");
    $("connection-text").textContent = health.status === "ok" ? "Yerel API bağlı" : "API bağlantı hatası";
    $("matches-count").textContent = format(overview.matches);
    $("odds-count").textContent = format(overview.odds_observations);
    $("errors-count").textContent = format(overview.collection_errors);
    $("collector-status").textContent = health.collector === "not_configured" ? "HAZIR DEĞİL" : health.collector.toUpperCase();
    $("match-total").textContent = format(overview.matches) + " kayıt";
    $("updated-at").textContent = "Son kontrol: " + new Date().toLocaleTimeString("tr-TR");
  } catch (error) {
    $("connection-text").textContent = "API erişilemiyor";
    $("connection-dot").parentElement.classList.remove("ok");
    console.error("EXORCAN refresh failed:", error);
  } finally {
    $("refresh-button").disabled = false;
  }
}

$("refresh-button").addEventListener("click", refresh);
refresh();
