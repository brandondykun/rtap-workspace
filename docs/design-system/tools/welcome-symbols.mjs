// Mirrors map/src/features/symbology/render/symbol-svg.ts with the app's own milsymbol install.
import { createRequire } from 'node:module';
import { writeFileSync } from 'node:fs';
const require = createRequire(new URL('../../../map/package.json', import.meta.url));
const ms = require('milsymbol');
const out = process.argv[2];
const C = { friendly: '#7dd3fc', hostile: '#f87171', neutral: '#86efac', unknown: '#fde047', halo: '#0a0a0a' };
const SIZE = 30, PX = SIZE / 100, LINE = 3 * 1.8 * PX, HALO = 2 * 1.8 * PX, PAD = HALO + LINE;
const thicken = (s, f) => s.replace(/stroke-width="([\d.]+)"/g, (_, w) => `stroke-width="${Number(w) * f}"`);
const mid = (s) => s.replace(/<text\b[^>]*\sdominant-baseline="middle"[^>]*>/g, (t) => { const fs = Number(/\sfont-size="([\d.]+)"/.exec(t)?.[1] ?? 0); return t.replace(/\sdominant-baseline="middle"/, '').replace(/\sy="(-?[\d.]+)"/, (_, y) => ` y="${Number(y) + 0.35 * fs}"`); });
function centered(sym, scale, pad) {
  const { x, y } = sym.getAnchor(); const { width, height } = sym.getSize();
  const w = 2 * Math.max(x, width - x) + 2 * pad, h = 2 * Math.max(y, height - y) + 2 * pad;
  const inner = mid(thicken(sym.asSVG(), scale)).replace('<svg ', '<svg overflow="visible" ');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><g transform="translate(${w / 2 - x} ${h / 2 - y})">${inner}</g></svg>`;
}

const list = { 'welcome-alpha-1': ['SFGPUCI----D---', C.friendly], 'welcome-bravo-2': ['SFGPUCR----C---', C.friendly], 'welcome-hos-1': ['SHGPUCA----E---', C.hostile] };
for (const [n, [sidc, col]] of Object.entries(list)) {
  const s = new ms.Symbol(sidc, { size: SIZE, fillColor: col, strokeWidth: 6 });
  const svg = mid(s.asSVG()).replace("<svg ", "<svg xmlns=\"http://www.w3.org/2000/svg\" ").replace(/xmlns="http:\/\/www.w3.org\/2000\/svg" xmlns=/, "xmlns=");
  writeFileSync(`${out}/${n}.svg`, svg);
  console.log(n, /width="([\d.]+)" height="([\d.]+)"/.exec(svg).slice(1).join('x'));
}
