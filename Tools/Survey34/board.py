"""Build an offline verification board for the object register.

The board is a single HTML file that works from a local folder (file://), with
no network calls of its own. For every house, shed and fence run it shows the
measured model data, the nearest 2013 panorama camera and direct links to
Google Street View and satellite view, and it stores the reviewer's verdict
(подтверждено / расхождение / не видно / нет объекта) in the browser.

Google imagery itself is never copied into the repository or the game: the
board only opens a link, exactly like the earlier review pages.

Usage:  python3 Tools/Survey34/board.py [version]
Writes  ReviewSurvey34/Проверка_34.html
"""
import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'ReviewSurvey34'
VERSION = 'Survey33'


def main():
    global VERSION
    if len(sys.argv) > 1:
        VERSION = sys.argv[1]
    reg = json.loads((OUT / 'registry' / 'objects.json').read_text(encoding='utf-8'))
    summary_path = OUT / 'audit' / 'summary.json'
    audit = json.loads(summary_path.read_text(encoding='utf-8')) if summary_path.exists() else {}
    plan = OUT / 'audit' / 'plan_core.png'
    plan_b64 = base64.b64encode(plan.read_bytes()).decode('ascii') if plan.exists() else ''
    registry_summary = json.loads((OUT / 'registry' / 'summary.json').read_text(encoding='utf-8'))

    payload = {
        'version': reg['version'],
        'year': reg['year'],
        'rows': reg['rows'],
        'cameras': reg['cameras'],
        'audit': audit,
        'registry': registry_summary,
        'plan': {'b64': plan_b64,
                 'half': 420.0,     # plan_core.png covers -half..+half metres
                 'metres_per_px': 0.5},
    }
    html = TEMPLATE.replace('__DATA__', json.dumps(payload, ensure_ascii=False))
    (OUT / 'Проверка_34.html').write_text(html, encoding='utf-8')
    print('written', (OUT / 'Проверка_34.html'), len(html) // 1024, 'KiB',
          'rows', len(reg['rows']))
    return payload


TEMPLATE = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Никольское · проверка объектов версии 33</title>
<style>
:root{--bg:#12140f;--panel:#1d2118;--line:#39402f;--txt:#e8e4d6;--dim:#a9a595;
--ok:#5fa855;--bad:#c2543e;--warn:#c9a13b;--link:#8fb6d8;}
*{box-sizing:border-box}
body{margin:0;font:14px/1.45 "Segoe UI",Roboto,Arial,sans-serif;background:var(--bg);color:var(--txt)}
header{padding:14px 18px;background:var(--panel);border-bottom:1px solid var(--line)}
h1{margin:0 0 4px;font-size:18px;font-weight:600}
.sub{color:var(--dim);font-size:12.5px}
.wrap{display:flex;gap:14px;padding:14px;align-items:flex-start}
.side{width:330px;flex:0 0 330px;position:sticky;top:14px}
.main{flex:1;min-width:0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px 12px;margin-bottom:12px}
.card h2{margin:0 0 8px;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--dim);font-weight:600}
label{display:block;font-size:12px;color:var(--dim);margin:6px 0 2px}
select,input,textarea,button{font:inherit;color:var(--txt);background:#12150f;border:1px solid var(--line);border-radius:4px;padding:4px 6px;width:100%}
button{cursor:pointer;background:#2a3122;width:auto;padding:5px 10px}
button:hover{background:#39412c}
button:disabled{opacity:.45;cursor:default}
.row2{display:flex;gap:8px}.row2>*{flex:1}
.bar{height:8px;background:#0d0f0a;border-radius:4px;overflow:hidden;margin:6px 0}
.bar>i{display:block;height:100%;background:var(--ok)}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{padding:4px 6px;border-bottom:1px solid #262b1f;text-align:left;vertical-align:top}
th{color:var(--dim);font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.04em;position:sticky;top:0;background:var(--panel)}
tr:hover td{background:#232818}
tr.sel td{background:#2d3521}
td.n{color:var(--dim);white-space:nowrap}
a{color:var(--link)}
.pill{display:inline-block;padding:1px 6px;border-radius:9px;font-size:11px;border:1px solid var(--line)}
.p-hi{color:var(--ok);border-color:#37582f}.p-mid{color:var(--warn);border-color:#5a4a20}
.p-lo{color:var(--bad);border-color:#5e3226}
.st-подтверждено{color:var(--ok)}.st-расхождение{color:var(--bad)}
.st-невидно{color:var(--warn)}
#map{position:relative;width:100%;aspect-ratio:1/1;background:#0d0f0a;border:1px solid var(--line);border-radius:4px;overflow:hidden}
#map img,#map canvas{position:absolute;inset:0;width:100%;height:100%}
#map canvas{pointer-events:none}
.small{font-size:11.5px;color:var(--dim)}
.kv{display:grid;grid-template-columns:auto 1fr;gap:2px 8px;font-size:12px}
.kv b{font-weight:600;color:var(--dim)}
.cam{display:block;padding:3px 0;border-bottom:1px solid #262b1f;font-size:12px}
.foot{padding:0 18px 18px;color:var(--dim);font-size:11.5px}
mark{background:#4a4120;color:var(--txt)}
.pager{display:flex;gap:6px;align-items:center;margin-top:8px;flex-wrap:wrap}
</style>
</head>
<body>
<header>
  <h1>Никольское · проверка домов, дворов, заборов и деревьев · версия 33</h1>
  <div class="sub" id="headline"></div>
</header>
<div class="wrap">
  <div class="side">
    <div class="card">
      <h2>Ход проверки</h2>
      <div class="bar"><i id="pbar" style="width:0%"></i></div>
      <div class="small" id="progress"></div>
      <div class="row2" style="margin-top:8px">
        <button id="exp">Скачать CSV</button>
        <button id="expj">Скачать JSON</button>
      </div>
      <div class="row2" style="margin-top:6px">
        <button id="impb">Загрузить JSON</button>
        <button id="reset">Очистить отметки</button>
      </div>
      <input type="file" id="imp" accept=".json" style="display:none">
    </div>
    <div class="card">
      <h2>Выбранный объект</h2>
      <div id="map"></div>
      <div id="detail" class="small" style="margin-top:8px">Выберите строку в таблице.</div>
    </div>
    <div class="card">
      <h2>Камеры панорам (2013-09)</h2>
      <div id="cams" style="max-height:220px;overflow:auto"></div>
    </div>
  </div>
  <div class="main">
    <div class="card">
      <h2>Фильтр</h2>
      <div class="row2">
        <div><label>Тип</label><select id="ftype"></select></div>
        <div><label>Улица</label><select id="fstreet"></select></div>
        <div><label>Опора</label><select id="fref"></select></div>
        <div><label>Статус</label><select id="fstatus"></select></div>
      </div>
      <label>Поиск по ID, координатам, материалу</label>
      <input id="q" placeholder="например H012 или забор">
    </div>
    <div class="card">
      <h2>Объекты</h2>
      <table>
        <thead><tr>
          <th>ID</th><th>Тип</th><th>Улица</th><th>X, Y (м)</th><th>Размер</th>
          <th>Опора</th><th>Панорама</th><th>Камера</th><th>Отметка</th><th>Заметка</th>
        </tr></thead>
        <tbody id="tbody"></tbody>
      </table>
      <div class="pager">
        <button id="prev">← назад</button>
        <span class="small" id="pageinfo"></span>
        <button id="next">вперёд →</button>
      </div>
    </div>
  </div>
</div>
<div class="foot">
  Координаты X, Y — метры от центра листа (54.0493 N, 37.1716 E), X на восток, Y на север.
  Ссылки открывают Google Street View и спутник; изображения Google в проект не копируются.
  Отметки хранятся в этом браузере и выгружаются кнопкой «Скачать CSV/JSON», чтобы вернуть их
  в следующую сборку.
</div>
<script>
const DATA = __DATA__;
const KEY = 'nikolskoe34-verdicts-' + DATA.version;
const STATUSES = ['не проверено','подтверждено','расхождение','не видно','нет объекта'];
let verdicts = {};
try { verdicts = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch(e) { verdicts = {}; }
let page = 0, pageSize = 60, filtered = [], selected = null;

const $ = id => document.getElementById(id);
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

function save(){
  try { localStorage.setItem(KEY, JSON.stringify(verdicts)); }
  catch(e){ /* file:// без хранилища: отметки живут до закрытия вкладки */ }
}

function counts(){
  const c = {total: DATA.rows.length};
  STATUSES.forEach(s => c[s] = 0);
  DATA.rows.forEach(r => { const v = verdicts[r.id]; if (v && v.status) c[v.status] = (c[v.status]||0)+1; });
  c['не проверено'] = c.total - STATUSES.filter(s => s !== 'не проверено').reduce((a,s)=>a+c[s],0);
  return c;
}

function refreshProgress(){
  const c = counts();
  const done = c.total - (c['не проверено']||0);
  $('pbar').style.width = (100*done/Math.max(1,c.total)).toFixed(1) + '%';
  $('progress').innerHTML = `Проверено <b>${done}</b> из <b>${c.total}</b><br>` +
    `подтверждено: ${c['подтверждено']||0} · расхождение: ${c['расхождение']||0} · ` +
    `не видно: ${c['не видно']||0} · нет объекта: ${c['нет объекта']||0}`;
}

function opt(sel, values, all){
  const el = $(sel), keep = el.value;
  el.innerHTML = `<option value="">${all}</option>` +
    values.map(v => `<option value="${esc(v)}">${esc(v)}</option>`).join('');
  if (values.includes(keep)) el.value = keep;
}

function initFilters(){
  const uniq = key => [...new Set(DATA.rows.map(r => r[key]))].filter(Boolean).sort();
  opt('ftype', uniq('type'), 'все');
  opt('fstreet', uniq('street'), 'все');
  opt('fref', uniq('reference'), 'все');
  opt('fstatus', STATUSES, 'все');
}

function apply(){
  const t = $('ftype').value, st = $('fstreet').value, rf = $('fref').value;
  const sv = $('fstatus').value, q = $('q').value.trim().toLowerCase();
  filtered = DATA.rows.filter(r => {
    if (t && r.type !== t) return false;
    if (st && r.street !== st) return false;
    if (rf && r.reference !== rf) return false;
    const cs = (verdicts[r.id] && verdicts[r.id].status) || 'не проверено';
    if (sv && cs !== sv) return false;
    if (nearIds && !nearIds.includes(r.id)) return false;
    if (q){
      const hay = (r.id + ' ' + r.type + ' ' + (r.subtype||'') + ' ' + r.x + ' ' + r.y + ' ' +
                   (r.note||'') + ' ' + (r.reference||'')).toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
  page = 0;
  render();
}

function confClass(c){ return c === 'высокая' ? 'p-hi' : c === 'средняя' ? 'p-mid' : 'p-lo'; }

function render(){
  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
  page = Math.min(page, pages - 1);
  const slice = filtered.slice(page*pageSize, page*pageSize + pageSize);
  $('tbody').innerHTML = slice.map(r => {
    const v = verdicts[r.id] || {};
    const sel = selected === r.id ? ' class="sel"' : '';
    const st = v.status || 'не проверено';
    return `<tr data-id="${r.id}"${sel}>
      <td class="n">${esc(r.id)}</td>
      <td>${esc(r.type)}<div class="small">${esc(r.subtype||'')}</div></td>
      <td>${esc(r.street||'')}</td>
      <td class="n">${r.x}, ${r.y}</td>
      <td class="n">${r.size_m2 == null ? '' : r.size_m2} ${r.type === 'забор' ? 'м' : 'м²'}</td>
      <td><span class="pill ${confClass(r.confidence)}">${esc(r.reference||'')}</span></td>
      <td><a href="${esc(r.pano)}" target="_blank" rel="noopener">смотреть</a>
          <div class="small">${r.camera_id ? 'камера ' + esc(r.camera_id) : 'ближайшая точка'}</div></td>
      <td class="n">${r.camera_distance_m == null ? '' : r.camera_distance_m + ' м'}</td>
      <td><select data-id="${r.id}" class="st st-${esc(st.replace(/ /g,''))}" style="min-width:120px">
        ${STATUSES.map(s => `<option value="${s}"${s === st ? ' selected' : ''}>${s}</option>`).join('')}
      </select></td>
      <td><input data-id="${r.id}" class="nt" value="${esc(v.note||'')}" placeholder="что не совпало" style="min-width:150px"></td>
    </tr>`;
  }).join('');
  $('pageinfo').textContent = `страница ${page+1} из ${pages} · объектов: ${filtered.length}`;
  $('prev').disabled = page === 0;
  $('next').disabled = page >= pages - 1;
  refreshProgress();
}

document.addEventListener('change', e => {
  const id = e.target.dataset && e.target.dataset.id;
  if (!id) return;
  verdicts[id] = verdicts[id] || {};
  if (e.target.classList.contains('st')) verdicts[id].status = e.target.value;
  if (e.target.classList.contains('nt')) verdicts[id].note = e.target.value;
  save(); refreshProgress();
  if (e.target.classList.contains('st')) render();
});
document.addEventListener('input', e => {
  const id = e.target.dataset && e.target.dataset.id;
  if (id && e.target.classList.contains('nt')){
    verdicts[id] = verdicts[id] || {};
    verdicts[id].note = e.target.value; save();
  }
});
document.addEventListener('click', e => {
  const tr = e.target.closest('tr[data-id]');
  if (tr && !e.target.closest('a,select,input')){
    selected = tr.dataset.id; showSelected(); render();
  }
});

function showSelected(){
  const r = DATA.rows.find(x => x.id === selected);
  if (!r) return;
  const v = verdicts[r.id] || {};
  $('detail').innerHTML =
    `<div class="kv">
      <b>ID</b><span>${esc(r.id)} · ${esc(r.type)}</span>
      <b>Где</b><span>${esc(r.street||'')} · X ${r.x}, Y ${r.y}</span>
      <b>Широта</b><span>${r.lat}, ${r.lon}</span>
      <b>Размер</b><span>${r.size_m2 == null ? '—' : r.size_m2 + (r.type==='забор'?' м':' м²')}</span>
      <b>Опора</b><span>${esc(r.reference||'')} ${r.support !== '' && r.support != null ? '(' + r.support + ')' : ''}</span>
      <b>Уверенность</b><span>${esc(r.confidence||'')}</span>
      <b>Год</b><span>${esc(r.year||'панорама не привязана')}</span>
     </div>
     <div style="margin-top:6px">
       <a href="${esc(r.pano)}" target="_blank" rel="noopener">панорама</a> ·
       <a href="${esc(r.sat)}" target="_blank" rel="noopener">спутник</a>
     </div>
     <div class="small" style="margin-top:4px">${esc(r.note||'')} ${v.note ? '<br>ваша заметка: ' + esc(v.note) : ''}</div>`;
  drawMap(r);
}

function drawMap(r){
  const box = $('map');
  box.innerHTML = '';
  if (!DATA.plan.b64){ box.textContent = 'план не найден'; return; }
  const img = new Image();
  img.src = 'data:image/png;base64,' + DATA.plan.b64;
  img.style.imageRendering = 'pixelated';
  box.appendChild(img);
  const cv = document.createElement('canvas');
  cv.width = 600; cv.height = 600;
  box.appendChild(cv);
  img.onload = () => {
    const g = cv.getContext('2d');
    const half = DATA.plan.half, mpp = DATA.plan.metres_per_px;
    const px = (r.x + half) / mpp, py = (half - r.y) / mpp;      // pixel in plan
    const size = DATA.plan.cvs || img.naturalWidth;
    const sx = cv.width / size;
    g.clearRect(0,0,cv.width,cv.height);
    g.strokeStyle = '#ffcc33'; g.lineWidth = 3;
    g.beginPath(); g.arc(px*sx, py*sx, 14, 0, Math.PI*2); g.stroke();
    g.beginPath(); g.moveTo(px*sx-22, py*sx); g.lineTo(px*sx+22, py*sx);
    g.moveTo(px*sx, py*sx-22); g.lineTo(px*sx, py*sx+22); g.stroke();
  };
}

$('prev').onclick = () => { if (page > 0){ page--; render(); } };
$('next').onclick = () => { page++; render(); };
['ftype','fstreet','fref','fstatus'].forEach(id => $(id).onchange = apply);
$('q').oninput = apply;

function download(name, text){
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], {type:'text/plain;charset=utf-8'}));
  a.download = name; a.click(); URL.revokeObjectURL(a.href);
}
$('exp').onclick = () => {
  const head = ['id','type','street','x','y','lat','lon','size_m2','reference','status','note'];
  const lines = [head.join(';')];
  DATA.rows.forEach(r => {
    const v = verdicts[r.id] || {};
    const cells = [r.id, r.type, r.street, r.x, r.y, r.lat, r.lon, r.size_m2, r.reference,
                   v.status || 'не проверено', (v.note || '').replace(/[;\n]/g, ',')];
    lines.push(cells.map(x => x == null ? '' : x).join(';'));
  });
  download('Проверка_34_отметки.csv', '\ufeff' + lines.join('\r\n'));
};
$('expj').onclick = () => download('Проверка_34_отметки.json',
  JSON.stringify({version: DATA.version, verdicts}, null, 1));
$('impb').onclick = () => $('imp').click();
$('imp').onchange = e => {
  const f = e.target.files[0]; if (!f) return;
  const rd = new FileReader();
  rd.onload = () => {
    try {
      const d = JSON.parse(rd.result);
      Object.assign(verdicts, d.verdicts || d);
      save(); render();
    } catch(err){ alert('Не удалось прочитать файл: ' + err.message); }
  };
  rd.readAsText(f);
};
$('reset').onclick = () => {
  if (confirm('Очистить все отметки в этом браузере?')){
    verdicts = {}; save(); render();
  }
};

let nearIds = null;
function initCams(){
  const list = DATA.cameras.slice().sort((a,b) => (a.street||'').localeCompare(b.street||'') || a.id.localeCompare(b.id));
  $('cams').innerHTML = `<div class="small" id="nearnote" style="margin-bottom:6px"></div>` + list.map(c =>
    `<span class="cam"><b>${esc(c.id)}</b> ${esc(c.street||'')} · X ${c.x}, Y ${c.y}
       <a href="${esc(c.link)}" target="_blank" rel="noopener">панорама</a> ·
       <a href="#" data-near="${esc(c.id)}">объекты рядом (${c.near_count || 0})</a></span>`).join('');
}
document.addEventListener('click', e => {
  const a = e.target.closest('a[data-near]');
  if (!a) return;
  e.preventDefault();
  const cam = DATA.cameras.find(c => c.id === a.dataset.near);
  if (!cam) return;
  nearIds = (cam.near || []).map(x => x.id);
  const note = $('nearnote');
  if (note) note.innerHTML = nearIds.length
    ? `камера <b>${esc(cam.id)}</b>: ${nearIds.length} объектов в радиусе 40 м · <a href="#" id="clearnear">сбросить</a>`
    : `камера <b>${esc(cam.id)}</b>: в реестре нет объектов в радиусе 40 м · <a href="#" id="clearnear">сбросить</a>`;
  apply();
});
document.addEventListener('click', e => {
  if (e.target.id === 'clearnear'){
    e.preventDefault(); nearIds = null;
    const note = $('nearnote'); if (note) note.innerHTML = '';
    apply();
  }
});

$('headline').textContent =
  `${DATA.version} · объектов в реестре: ${DATA.rows.length} · камер панорам: ${DATA.cameras.length} · ` +
  `год панорам: ${DATA.year}` +
  (DATA.audit.street_ways_in_core != null ?
    ` · улиц OSM в ядре: ${DATA.audit.street_ways_in_core} · домов: ${DATA.audit.buildings_modelled}` : '');
initFilters(); initCams(); apply();
</script>
</body>
</html>
"""

if __name__ == '__main__':
    main()
