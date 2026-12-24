export function oddsPage() {
 return {title:"Oran Hareketleri",render:()=>`
 <div class="heading-row"><div><div class="eyebrow">PİYASA İZLEME</div><h1 class="page-heading">Oran Hareketleri</h1><p class="page-subtitle">Her oran değişimini kendi zaman damgasıyla izleyin; aynı dakika içindeki hareketleri kaybetmeyin.</p></div></div>
 <div class="filter-bar"><input class="filter-input" type="search" placeholder="Maç / market ara…" disabled><select class="filter-input" disabled><option>Tüm marketler</option></select><span class="soft-pill">Kayıt yok</span></div>
 <section class="panel"><div class="panel-head"><div><h2 class="panel-title">Oran geçmişi</h2><div class="panel-description">Append-only gözlem geçmişi · UTC zaman damgası</div></div></div><div class="table-wrap"><table class="data-table"><thead><tr><th>Zaman (UTC)</th><th>Karşılaşma</th><th>Market</th><th>Seçim</th><th>Oran</th><th>Kaynak</th></tr></thead><tbody><tr><td colspan="6" style="text-align:center;padding:34px">Henüz gerçek oran gözlemi bulunmuyor.</td></tr></tbody></table></div></section>
 <div class="info-banner"><span>ⓘ</span><div>Birbirinden farklı oran değişimleri, aynı dakika içinde gerçekleşse bile ayrı kayıtlar olarak saklanacak. Yalnızca birebir aynı gözlemler tekilleştirilebilir.</div></div>`
 };
}
