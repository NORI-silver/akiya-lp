// 問い合わせを受け取り、市区町村の窓口へ自動でメールする Google Apps Script。運営者の Google アカウントに置いて動かす。
// 置き方は README の「問い合わせを受け取る仕組み」。ここを直したら、Apps Script にも貼り直して「新しいバージョン」でデプロイする。
// - はじめはテスト中で、窓口あてのメールもすべて運営者に届く。startRelay を実行すると窓口へ送り始め、stopRelay で止まる
// - 物件・窓口の名前・メールは、画面から来たものを信じず、公開サイトのデータから引く
// - 控えはスプレッドシートに置き、KEEP_DAYS 日で消す（tools/inquiry.json の keep_days と同じ数にする）
const SITE = 'https://akiya.shiokonbu.com';
const KEEP_DAYS = 90;
const DAY_LIMIT = 40; // 1日に窓口へ送る数の上限。いたずらで大量に送られるのを防ぐ。超えた分は「保留」で残る
const HEAD = ['受付日時', '状態', '窓口', '物件', '氏名', 'メール', '電話', '国・地域', '言語', '窓口への文面', '受付番号'];
const ASK = {
  open: () => 'この物件は、いまも募集中ですか。',
  view: () => '見学できますか。申し込みの方法を教えてください。',
  abroad: rent => `海外に住む外国人でも${rent ? '借りられますか' : '購入できますか'}。条件があれば教えてください。`,
  cost: () => '価格のほかにかかる費用や、利用の条件（移住、年齢など）を教えてください。',
};
// 本人への受付メール。他人のアドレスを書かれたときに悪用されないよう、入力された文章は入れない
const RECEIPT = {
  en: ['We received your inquiry', 'We are passing your inquiry to these town offices in Japan. They will reply to you directly, and may write in Japanese. If a week passes with no reply, phone the office.', `We delete our copy after ${KEEP_DAYS} days. To see, correct or delete it sooner, reply to this email. If you did not send this inquiry, reply and tell us.`],
  'zh-Hans': ['我们已收到您的咨询', '我们会把您的咨询转交给以下日本市町村的窗口。窗口会直接回复您，回复可能是日语。如果一周后还没有回复，请打电话给窗口。', `副本会在 ${KEEP_DAYS} 天后删除。想查看、更正或提前删除，请回复这封邮件。如果这不是您发送的咨询，也请回复告诉我们。`],
  'zh-Hant': ['我們已收到您的諮詢', '我們會把您的諮詢轉交給以下日本市町村的窗口。窗口會直接回覆您，回覆可能是日文。如果一週後還沒有回覆，請打電話給窗口。', `副本會在 ${KEEP_DAYS} 天後刪除。想查看、更正或提前刪除，請回覆這封郵件。如果這不是您傳送的諮詢，也請回覆告訴我們。`],
};
const props = () => PropertiesService.getScriptProperties();
const owner = () => Session.getEffectiveUser().getEmail();

// 最初に1回だけ実行する。控えのスプレッドシートと、毎日の削除を用意する
function setup() {
  if (!props().getProperty('SHEET')) {
    const book = SpreadsheetApp.create('Akiya Guide Japan 問い合わせ');
    const sheet = book.getSheets()[0];
    sheet.appendRow(HEAD);
    sheet.setFrozenRows(1);
    props().setProperty('SHEET', book.getId());
  }
  if (!ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction() === 'clean'))
    ScriptApp.newTrigger('clean').timeBased().everyDays(1).atHour(4).create();
  UrlFetchApp.fetch(SITE + '/assets/offices.json');
  MailApp.sendEmail(owner(), 'Akiya Guide Japan：受け取りの準備ができました', '問い合わせの控え：' + book_().getUrl());
}
function startRelay() { props().setProperty('LIVE', 'yes'); }
function stopRelay() { props().deleteProperty('LIVE'); }

function doPost(e) {
  let ok = false;
  try { ok = receive(JSON.parse(e.postData.contents)); } catch (err) { console.error(err.message); }
  return ContentService.createTextOutput(JSON.stringify({ ok })).setMimeType(ContentService.MimeType.JSON);
}

const book_ = () => SpreadsheetApp.openById(props().getProperty('SHEET'));
const line = (v, max) => String(v || '').replace(/[\u0000-\u001f\u007f]+/g, ' ').trim().slice(0, max);
const cell = v => (/^[=+\-@]/.test(v) ? "'" + v : v); // 入力が数式として動かないようにする

function receive(q) {
  const v = { id: line(q.id, 40), name: line(q.name, 100), email: line(q.email, 200), phone: line(q.phone, 40), country: line(q.country, 100), lang: line(q.lang, 10),
    note: String(q.note || '').replace(/\r/g, '').trim().slice(0, 1000), asks: Object.keys(ASK).filter(k => (q.asks || []).includes(k)) };
  if (q.agreed !== true || !/^[0-9a-f-]{36}$/.test(v.id) || !v.name || !/^[^\s@<>,;"]+@[^\s@<>,;"]+\.[^\s@<>,;"]+$/.test(v.email)) return false;
  if (!Array.isArray(q.homes) || !q.homes.length || q.homes.length > 7) return false;
  const groups = lookup(q.homes);
  if (!groups) return false;

  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sheet = book_().getSheets()[0], now = new Date();
    const old = sheet.getDataRange().getValues().slice(1);
    if (old.some(r => r[10] === v.id)) return true; // 送り直し。もう受け取っている
    const live = props().getProperty('LIVE') === 'yes';
    let left = Math.min(DAY_LIMIT - old.filter(r => now - new Date(r[0]) < 864e5 && r[1] === '窓口へ送信済み').length, MailApp.getRemainingDailyQuota() - 2);
    const room = left > 0;
    const results = groups.map(g => {
      const text = letter(g, v);
      let state = !g.mail ? '手動：窓口のメールが未登録' : left <= 0 ? '保留：1日の上限' : live ? '窓口へ送信済み' : 'テスト：運営者へ送信';
      // 先に控えを残す。メールで失敗しても問い合わせが消えない
      sheet.appendRow([now, '処理中', g.office, g.homes.map(h => `${SITE}/homes/?home=${encodeURIComponent(h.key)}`).join('\n'), v.name, v.email, v.phone, v.country, v.lang, text, v.id].map(x => typeof x === 'string' ? cell(x) : x));
      const row = sheet.getLastRow();
      if (g.mail && left > 0) {
        left--;
        try {
          MailApp.sendEmail({ to: live ? g.mail : owner(), replyTo: v.email, name: 'Akiya Guide Japan', subject: `${live ? '' : `【テスト ${g.office}あて】`}空き家バンクの物件への問い合わせ（${g.homes.map(h => h.no).join('、')}）`, body: text });
        } catch (err) { state = '失敗：メールを送れなかった'; console.error(err.message); }
      }
      sheet.getRange(row, 2).setValue(state);
      return `・${g.office}：${state}`;
    });
    if (room) try {
      const [title, lead, foot] = RECEIPT[v.lang] || RECEIPT.en;
      MailApp.sendEmail({ to: live ? v.email : owner(), name: 'Akiya Guide Japan', subject: `${live ? '' : '【テスト 本人あて】'}${title} | Akiya Guide Japan`,
        body: [lead, groups.map(g => `${g.office}\n${g.homes.map(h => `${SITE}/homes/?home=${encodeURIComponent(h.key)}`).join('\n')}`).join('\n\n'), foot].join('\n\n') });
    } catch (err) { console.error(err.message); }
    // お知らせには個人情報を書かない
    try { MailApp.sendEmail(owner(), 'Akiya Guide Japan：問い合わせが届きました', `${results.join('\n')}\n\n「手動」「保留」「失敗」の行は、控えにある文面を窓口へ送ってください。\n${book_().getUrl()}`); } catch (err) { console.error(err.message); }
    return true;
  } finally { lock.releaseLock(); }
}

// 物件の番号（市区町村コード-物件番号-種類）を公開中の一覧と照らし合わせ、窓口ごとにまとめる。1つでも一覧に無ければ受け取らない
function lookup(keys) {
  const get = n => JSON.parse(UrlFetchApp.fetch(`${SITE}/assets/${n}.json`).getContentText());
  const data = get('homes'), offices = get('offices'), all = new Map(), groups = new Map();
  data.homes.forEach(h => { const code = data.cities[h[2]][5], key = `${code}-${h[0]}-${'brl'[h[1]]}`; all.set(key, { key, code, no: h[0], rent: h[1] === 1, area: h[11].a || '' }); });
  for (const k of new Set(keys)) {
    const h = all.get(k);
    if (!h) return null;
    const [office, mail] = offices[h.code];
    if (!groups.has(office)) groups.set(office, { office, mail, homes: [] });
    groups.get(office).homes.push(h);
  }
  return [...groups.values()];
}

// tools/inquiry.js の letter と同じ文にする（利用者が送る前に見た文と、窓口に届く文をそろえるため）
function letter({ office, homes }, v) {
  return [`${office} 御中`, 'はじめまして。空き家バンクの次の物件について問い合わせます。',
    homes.map(h => `・物件番号：${h.no}${h.area ? `（${h.area}）` : ''}`).join('\n'),
    ...v.asks.length ? [v.asks.map((k, i) => `${i + 1}. ${ASK[k](homes[0].rent)}`).join('\n')] : [],
    ...v.note ? [`本人からのメッセージ（原文のまま）：\n${v.note}`] : [],
    ['氏名：' + v.name, 'メール：' + v.email, ...v.phone ? ['電話：' + v.phone] : [], ...v.country ? ['住んでいる国・地域：' + v.country] : []].join('\n'),
    'この問い合わせは Akiya Guide Japan（https://akiya.shiokonbu.com/homes/）の利用者からのもので、サイトの運営者が取り次いでいます。\nご返信は、上の本人のメールアドレスへ直接お願いいたします。運営者は、交渉や契約には関わりません。'].join('\n\n');
}

// 古い控えを消す（毎日4時台）
function clean() {
  const sheet = book_().getSheets()[0], rows = sheet.getDataRange().getValues();
  for (let i = rows.length - 1; i > 0; i--) if (Date.now() - new Date(rows[i][0]) > KEEP_DAYS * 864e5) sheet.deleteRow(i + 1);
}
