const items = [
  {section:"ÇALIŞMA ALANI", links:[["overview","◫","Genel Bakış"],["matches","▤","Canlı Maçlar"],["odds","⌁","Oran Hareketleri"],["events","◷","Maç Olayları"]]},
  {section:"YÖNETİM", links:[["sources","◎","Veri Kaynakları"]]}
];
export function renderSidebar(active) {
  const nav = items.map(group => `<div class="nav-section">${group.section}</div><nav class="nav-list">${group.links.map(([id,icon,label]) => `<a class="nav-link ${active===id?"active":""}" href="#/${id}" data-route="${id}"><span class="nav-icon">${icon}</span><span class="nav-label">${label}</span></a>`).join("")}</nav>`).join("");
  return `<a class="brand" href="#/overview"><span class="brand-mark">E</span><span class="brand-copy"><span class="brand-name">EXORCAN</span><span class="brand-caption">LIVE INTELLIGENCE</span></span></a>${nav}<div class="sidebar-spacer"></div><div class="sidebar-bottom"><div class="avatar">EX</div><div class="bottom-copy"><div class="bottom-title">Bağımsız platform</div><div class="bottom-meta">Yerel çalışma alanı</div></div></div>`;
}
