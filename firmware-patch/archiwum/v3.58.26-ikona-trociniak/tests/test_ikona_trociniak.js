// Test na PC (node): ILU.trociny z HTML centrali 3.58.26 — wywolywany przez uruchom_testy.sh,
// ktory podaje sciezke do wycietego IIFE ILU (plik .js) jako argv[2].
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const g = {}; (new Function('global', 'window', src))(g, undefined);
const ILU = g.ILU;
let n = 0, bledy = 0;
function spr(w, opis) { n++; if (!w) { bledy++; console.log('  BLAD ' + n + ': ' + opis); } }
function xmlOk(svg) { // prosta kontrola domkniec: kazdy <tag ...> ma </tag> albo />
  const open = [...svg.matchAll(/<([a-zA-Z][\w-]*)([^>]*)>/g)].filter(m => !m[2].endsWith('/')).map(m => m[1]);
  const close = [...svg.matchAll(/<\/([a-zA-Z][\w-]*)>/g)].map(m => m[1]);
  return open.length === close.length && open.every(t => close.includes(t));
}
spr(ILU && ILU.trociny && typeof ILU.trociny.svg === 'function', 'ILU.trociny.svg istnieje');
spr(typeof ILU.trociny.ico === 'function' && typeof ILU.trociny.key === 'function', 'ILU.trociny.ico / key istnieja');
const u = ILU.trociny.svg(null), c = ILU.trociny.svg({ t_trociny: 20 }), w = ILU.trociny.svg({ t_trociny: 33 }), p = ILU.trociny.svg({ t_trociny: 40 }), h = ILU.trociny.svg({ t_trociny: 60 });
for (const [nazwa, s] of [['unknown', u], ['20', c], ['33', w], ['40', p], ['60', h]]) {
  spr(s.startsWith('<svg viewBox="0 0 24 24"') && s.endsWith('</svg>') && xmlOk(s), 'SVG ' + nazwa + ' poprawnie domkniety');
  spr(s.includes('M5.2 2.6h13.6l-3.4 5.2H8.6Z') && s.includes('fill="#b45309"'), 'SVG ' + nazwa + ': lej + trociny w leju');
  spr(s.includes('M5.5 20.5h13a1 1 0 0 0 1-1v-9.2'), 'SVG ' + nazwa + ': korpus kotla jak Piec C.O.');
  spr(s.includes('class="plomien-zew"') && s.includes('class="plomien-sr"') && s.includes('class="plomien-wew"'), 'SVG ' + nazwa + ': 3 warstwy plomienia');
}
spr(u.includes('opacity="0"') && u.includes('#64748b'), 'brak odczytu: plomien zgaszony, szary');
spr(c.includes('style="opacity:.25"'), '20 C: plomien slaby (.25)');
spr(w.includes('style="opacity:.6"'), '33 C: plomien sredni (.6)');
spr(p.includes('style="opacity:1"') && p.includes('#fb923c') && p.includes('class="iskra i1"'), '40 C: pelny plomien + iskry (prog mieszadla 35 C)');
spr(h.includes('#ea580c'), '60 C: plomien ciemniejszy (goracy)');
spr(!c.includes('iskra'), '20 C: bez iskier');
spr(ILU.trociny.key(null) === 'troc_unknown' && ILU.trociny.key({ t_trociny: 20 }) === 'troc_cold' && ILU.trociny.key({ t_trociny: 33 }) === 'troc_warm' && ILU.trociny.key({ t_trociny: 40 }) === 'troc_work' && ILU.trociny.key({ t_trociny: 60 }) === 'troc_hot', 'klucze troc_unknown/cold/warm/work/hot');
const ico = ILU.trociny.ico();
spr(ico.startsWith('<svg width="22" height="22"') && xmlOk(ico) && ico.includes('style="opacity:1"'), 'ico(): 22 px, pelny plomien, domkniety');
// Piec C.O. bez zmian
const o = ILU.ogrz.svg({ t_ogrz: 60 });
spr(o.includes('M5.5 19.5h13a1 1 0 0 0 1-1v-12') && !o.includes('M5.2 2.6h13.6'), 'ILU.ogrz (Piec C.O.) bez leja, bez zmian');
console.log('IKONA-TROCINIAK: ' + n + ' sprawdzen, ' + bledy + ' bledow');
process.exit(bledy ? 1 : 0);
