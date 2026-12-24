import { getHealth, getOverview, getMatches } from "./api.js";

const $ = (id) => document.getElementById(id);
const format = (value) => new Intl.NumberFormat("tr-TR").format(value);

function renderMatches(items) {
  const host = $("match-list");
  host.replaceChildren();
  if (!items.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.innerHTML = '<div class="empty-symbol">⌁</div><h3>Henüz maç verisi yok</h3><p>Gerçek kaynak bağlantısı doğrulanıp veri toplama başlatıldığında maçlar burada listelenecek.</p>';
    host.append(empty);
    return;
  }
  for (const match of items) {
    const row = document.createElement("div");
    row.className = "match-row";
    const teams = document.createElement("strong");
    teams.textContent = `${match.home_name} — ${match.away_name}`;
    const meta = document.createElement("span");
    meta.textContent = [match.competition_name, match.status].filter(Boolean).join(" · ");
    row.append(teams, meta);
    host.append(row);
  }
}

async function refresh() {
  $("refresh-button").disabled = true;
  try {
    const [health, overview, matches] = await Promise.all([
      getHealth(), getOverview(), getMatches()
    ]);
    $("connection-dot").parentElement.classList.toggle("ok", health.status === "ok");
    $("connection-text").textContent = health.status === "ok" ? "Yerel API bağlı" : "API bağlantı hatası";
    $("matches-count").textContent = format(overview.matches);
    $("odds-count").textContent = format(overview.odds_observations);
    $("errors-count").textContent = format(overview.collection_errors);
    $("collector-status").textContent = health.collector === "not_configured" ? "HAZIR DEĞİL" : health.collector.toUpperCase();
    $("match-total").textContent = format(overview.matches) + " kayıt";
    $("updated-at").textContent = "Son kontrol: " + new Date().toLocaleTimeString("tr-TR");
    renderMatches(matches.items);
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
