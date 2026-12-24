export function matchesPage() {
 return {title:"Canlı Maçlar",render:()=>`
 <div class="heading-row"><div><div class="eyebrow">KARŞILAŞMA TAKİBİ</div><h1 class="page-heading">Canlı Maçlar</h1><p class="page-subtitle">Kaynaklardan alınan maç kimlikleri, skor ve oyun saati.</p></div></div>
 <div class="filter-bar"><input class="filter-input" type="search" placeholder="Takım veya maç ara…" disabled><select class="filter-input" disabled><option>Tüm ligler</option></select><span class="soft-pill">0 kayıt</span></div>
 <section class="panel"><div class="panel-head"><div><h2 class="panel-title">Karşılaşma listesi</h2><div class="panel-description">Maçlar yalnızca doğrulanmış kaynak kayıtlarından listelenir.</div></div></div><div class="empty-state"><div class="empty-icon">▤</div><div class="empty-title">Maç verisi henüz alınmadı</div><div class="empty-copy">Canlı maç listesi bağlantısı tamamlandığında maçlar burada görünecek. Filtreler veri servisiyle birlikte etkinleşecek.</div></div></section>`
 };
}
