import { getHealth, getOverview, getMatches } from "./api.js";
const $=id=>document.getElementById(id);
const format=value=>new Intl.NumberFormat("tr-TR").format(value);
function renderMatches(items){
  const panel=$("match-list"); panel.replaceChildren();
  if(!items.length){
    const empty=document.createElement("div"); empty.className="empty-state";
    const title=document.createElement("h3"); title.textContent="Henüz maç verisi yok";
    const detail=document.createElement("p"); detail.textContent="Doğrulanmış gerçek kaynak verisi /api/ingest üzerinden kaydedildiğinde maçlar burada görünür.";
    empty.append(title,detail); panel.append(empty); return;
  }
  for(const match of items){
    const row=document.createElement("article"); row.className="match-row";
    const names=document.createElement("strong"); names.textContent=match.home_name+" – "+match.away_name;
    const meta=document.createElement("span");
    meta.textContent=[match.competition_name,match.status,format(match.observation_count)+" oran gözlemi"].filter(Boolean).join(" · ");
    row.append(names,meta); panel.append(row);
  }
}
async function refresh(){
  $("refresh-button").disabled=true;
  try{
    const [health,overview,matches]=await Promise.all([getHealth(),getOverview(),getMatches()]);
    $("connection-dot").parentElement.classList.toggle("ok",health.status==="ok");
    $("connection-text").textContent=health.status==="ok"?"Yerel API bağlı":"API bağlantı hatası";
    $("matches-count").textContent=format(overview.matches);
    $("odds-count").textContent=format(overview.odds_observations);
    $("errors-count").textContent=format(overview.collection_errors);
    $("collector-status").textContent=health.collector==="ingest_api_ready"?"ALIMA HAZIR":health.collector.toUpperCase();
    $("match-total").textContent=format(matches.count)+" kayıt"; renderMatches(matches.items);
    $("updated-at").textContent="Son kontrol: "+new Date().toLocaleTimeString("tr-TR");
  }catch(error){$("connection-text").textContent="API erişilemiyor";$("connection-dot").parentElement.classList.remove("ok");console.error("EXORCAN refresh failed:",error);}
  finally{$("refresh-button").disabled=false;}
}
$("refresh-button").addEventListener("click",refresh); refresh();
