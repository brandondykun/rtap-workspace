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
const fill = { F: C.friendly, H: C.hostile, N: C.neutral, U: C.unknown };
const units = { infantry: 'UCI---', armor: 'UCA---', recon: 'UCR---', unspecified: 'U-----' };
for (const [aff, name] of [['F', 'friendly'], ['H', 'hostile'], ['N', 'neutral'], ['U', 'unknown']]) {
  for (const [kind, fn] of Object.entries(units)) {
    const sidc = `S${aff}GP${fn}-B---`; // echelon B = squad, as an example mark
    const s = new ms.Symbol(sidc, { size: SIZE, fillColor: fill[aff], strokeWidth: 6 });
    writeFileSync(`${out}/unit-${name}-${kind}.svg`, centered(s, 1, 0));
  }
}
const points = { CP: 'GFGPGPPK------X', OP: 'GFGPDPO-------X', SP: 'GFGPGPPS------X', RP: 'GFGPGPPE------X', RLY: 'GFGPGPPR------X', LU: 'GFGPGPPL------X', TRP: 'GFGPDPT-------X', CRD: 'GFGPGPPO------X', DP: 'GFGPGPPD------X', WP: 'GFGPGPPW------X', CCP: 'GFSPPY--------X', COP: 'GFGPDPOC------X', FO: 'GFGPDPOF------X' };
for (const [p, sidc] of Object.entries(points)) {
  const s = new ms.Symbol(sidc, { size: SIZE, monoColor: C.friendly, outlineColor: C.halo, outlineWidth: 2 });
  writeFileSync(`${out}/point-${p.toLowerCase()}.svg`, centered(s, 1.8, PAD));
}
const size = SIZE + 6, c = size / 2, r = SIZE / 2 - 2;
const label = (paint) => `<text x="${c}" y="${c + 4.5}" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-weight="700" font-size="12" ${paint}>LZ</text>`;
const ring = (col, w) => `<circle cx="${c}" cy="${c}" r="${r}" fill="none" stroke="${col}" stroke-width="${w}"/>`;
writeFileSync(`${out}/point-lz.svg`, `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">${ring(C.halo, LINE + 2 * HALO)}${ring(C.friendly, LINE)}${label(`fill="none" stroke="${C.halo}" stroke-width="${2 * HALO}" stroke-linejoin="round"`)}${label(`fill="${C.friendly}"`)}</svg>`);
console.log('ok');
