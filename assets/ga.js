// アクセス解析。本番の akiya.shiokonbu.com 以外（手元での確認など）では何もしない。入力した内容は送らない。
(function(){
  if (location.hostname !== "akiya.shiokonbu.com") return;
  var ID = "G-ZYX17VBTWB"; // shiokonbu.com 総合（全サブドメイン共通。SEOツールは hostName で分けて読む）
  window.dataLayer = window.dataLayer || [];
  window.gtag = function(){ dataLayer.push(arguments); };
  // EU・英国・スイスなど、同意が要る地域ではクッキーを使わない
  gtag("consent", "default", {analytics_storage:"denied", ad_storage:"denied", ad_user_data:"denied", ad_personalization:"denied",
    region:["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE","IS","LI","NO","GB","CH"]});
  gtag("js", new Date());
  gtag("config", ID);
  gtag("config", "G-5DF31SDJVJ"); // akiya.shiokonbu.com だけのプロパティ（2026-12-25 追加。総合と両方に送る）
  var s = document.createElement("script"); s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID;
  document.head.appendChild(s);
  // 道具が使われた回数だけを数える（選んだ中身は送らない）
  // 町の窓口へ進んだ回数も数える（2026-12-26 Nori「つないだ数はかなり重要」）。送るのは種類とページだけ。物件番号・文の中身・名前は送らない。
  //   tel_click＝窓口の電話を押した／mail_click＝メールアプリを開いた／inquiry_copy＝日本語の問い合わせ文をコピーした／official_site＝町の公式ページへ進んだ／official_form＝町の問い合わせフォームを開いた
  document.addEventListener("click", function(e){
    var t = e.target.closest && e.target, b = t && t.closest("button[id]"), a = t && t.closest("a[href]"), d = t && t.closest("[data-ev]");
    if (b && ["b"].indexOf(b.id) >= 0) gtag("event", "tool_use", {tool: b.id, page_path: location.pathname});
    var h = a ? a.getAttribute("href") || "" : "", ev = /^tel:/.test(h) ? "tel_click" : /^mailto:/.test(h) ? "mail_click" : d ? d.getAttribute("data-ev") : "";
    if (ev) gtag("event", ev, {page_path: location.pathname});
  });
})();
