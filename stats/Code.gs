/**
 * Visitor stats for the job-growth chart.
 * Paste into the sheet's Extensions > Apps Script, run setup() once,
 * then Deploy > New deployment > Web app (Execute as: Me, Who has access: Anyone).
 * The page posts one row per event: visit, vinote_click, code_copy, share_click, follow_click, lang_choice.
 * Only the country is stored: no IP address.
 */
const EVENTS = ['visit', 'vinote_click', 'code_copy', 'share_click', 'follow_click', 'lang_choice'];
const HEAD = ['Time', 'Event', 'Country', 'Visitor', 'Source', 'Device', 'Browser language', 'X view', 'Site language'];

function doPost(e) {
  try {
    const d = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    if (EVENTS.indexOf(d.ev) < 0) return out('ignored');
    const s = v => String(v == null ? '' : v).replace(/^[=+\-@]/, "'").slice(0, 80); // no formula injection
    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      sheet('Events').appendRow([new Date(), d.ev, s(d.country) || 'Unknown', s(d.vid), s(d.src) || 'Direct', s(d.dev), s(d.lang), s(d.view), s(d.site)]);
    } finally { lock.releaseLock(); }
    return out('ok');
  } catch (err) { return out('error'); }
}
function doGet() { return out('Stats endpoint is running.'); }
function out(t) { return ContentService.createTextOutput(t).setMimeType(ContentService.MimeType.TEXT); }
const SHEET_ID = '1k8FCcKT_rXjxOp9sf1STYBL24oRn_QXpcarnUF5WnN0';
function book() { return SpreadsheetApp.getActive() || SpreadsheetApp.openById(SHEET_ID); }
function sheet(n) { const ss = book(); return ss.getSheetByName(n) || ss.insertSheet(n); }

/** Run once: builds the Events log and the Dashboard tab. Safe to run again. */
function setup() {
  const ss = book();
  const ev = sheet('Events');
  ev.getRange(1, 1, 1, HEAD.length).setValues([HEAD]).setFontWeight('bold');
  ev.setFrozenRows(1);
  ev.getRange('A:A').setNumberFormat('yyyy-mm-dd hh:mm');

  const db = sheet('Dashboard');
  db.clear(); db.getCharts().forEach(c => db.removeChart(c));
  const V = "Events!B2:B", C = "Events!C2:C";
  const rows = [
    ['Job growth chart: visitor stats', ''],
    ['', ''],
    ['Visits', `=COUNTIF(${V},"visit")`],
    ['Unique visitors', `=IFERROR(COUNTUNIQUE(FILTER(Events!D2:D,${V}="visit")),0)`],
    ['Countries', `=IFERROR(COUNTUNIQUE(FILTER(${C},${V}="visit")),0)`],
    ['ViNote clicks', `=COUNTIF(${V},"vinote_click")`],
    ['ViNote click rate', `=IFERROR(B6/B4,0)`],
    ['Discount code copies', `=COUNTIF(${V},"code_copy")`],
    ['Share on X clicks', `=COUNTIF(${V},"share_click")`],
    ['Follow on X clicks', `=COUNTIF(${V},"follow_click")`],
    ['Visits today', `=COUNTIFS(${V},"visit",Events!A2:A,">="&TODAY())`],
    ['Persian visitors', `=IFERROR(COUNTUNIQUE(FILTER(Events!D2:D,Events!I2:I="Persian")),0)`],
    ['English visitors', `=IFERROR(COUNTUNIQUE(FILTER(Events!D2:D,Events!I2:I="English")),0)`],
    ['Language picks (guide or button)', `=COUNTIF(${V},"lang_choice")`],
  ];
  db.getRange(1, 1, rows.length, 2).setValues(rows);
  db.getRange('A1').setFontSize(16).setFontWeight('bold');
  db.getRange('A3:A14').setFontColor('#666666');
  db.getRange('B3:B14').setFontWeight('bold').setFontSize(13).setHorizontalAlignment('left');
  db.getRange('B7').setNumberFormat('0.0%');

  const q = (cell, title, query) => {
    db.getRange(cell).offset(-1, 0).setValue(title).setFontWeight('bold');
    db.getRange(cell).setFormula(`=IFERROR(QUERY(Events!A1:I,"${query}",1),"No data yet")`);
  };
  q('D3', 'Visits by country', "select C, count(B) where B = 'visit' group by C order by count(B) desc label C 'Country', count(B) 'Visits'");
  q('G3', 'ViNote clicks by country', "select C, count(B) where B = 'vinote_click' group by C order by count(B) desc label C 'Country', count(B) 'Clicks'");
  q('J3', 'Where visitors came from', "select E, count(B) where B = 'visit' group by E order by count(B) desc label E 'Source', count(B) 'Visits'");
  q('M3', 'Visits by day', "select toDate(A), count(B) where B = 'visit' group by toDate(A) order by toDate(A) desc label toDate(A) 'Day', count(B) 'Visits'");
  q('P3', 'Device', "select F, count(B) where B = 'visit' group by F order by count(B) desc label F 'Device', count(B) 'Visits'");
  q('S3', 'Visits by site language', "select I, count(B) where B = 'visit' group by I order by count(B) desc label I 'Site language', count(B) 'Visits'");
  q('V3', 'Language picked', "select I, count(B) where B = 'lang_choice' group by I order by count(B) desc label I 'Picked', count(B) 'Times'");
  db.getRange('M4:M').setNumberFormat('yyyy-mm-dd');
  db.setColumnWidth(1, 170);
  [4, 7, 10, 13, 16, 19, 22].forEach(c => db.setColumnWidth(c, 150));

  db.insertChart(db.newChart().setChartType(Charts.ChartType.BAR)
    .addRange(db.getRange('D3:E23')).setPosition(17, 1, 0, 0)
    .setOption('title', 'Top countries (visits)').setOption('legend', { position: 'none' })
    .setOption('width', 520).setOption('height', 360).build());
  db.insertChart(db.newChart().setChartType(Charts.ChartType.COLUMN)
    .addRange(db.getRange('M3:N33')).setPosition(17, 7, 0, 0)
    .setOption('title', 'Visits per day').setOption('legend', { position: 'none' })
    .setOption('width', 520).setOption('height', 360).build());

  ss.setActiveSheet(db); ss.moveActiveSheet(1);
  const blank = ss.getSheetByName('Sheet1');
  if (blank && blank.getLastRow() === 0) ss.deleteSheet(blank);
}
