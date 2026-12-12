import { contourPaths, gridLines } from '../../../map/src/features/landing/landing-art.ts';
import { writeFileSync } from 'node:fs';
const out = process.argv[2];
// Page strength (PageChrome) and the welcome screen's stronger lines.
const looks = { page: { grid: 0.05, contour: 0.08 }, welcome: { grid: 0.08, contour: 0.14 } };
for (const [w, h, name] of [[390, 844, 'portrait'], [844, 390, 'landscape']] as const) {
  for (const [look, o] of Object.entries(looks)) {
    const grid = gridLines(w, h).path;
    const contours = contourPaths(w, h).map((d) => `<path d="${d}"/>`).join('');
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" stroke-width="1">` +
      `<path d="${grid}" stroke="#fafaf9" stroke-opacity="${o.grid}"/>` +
      `<g stroke="#f59e0b" stroke-opacity="${o.contour}">${contours}</g></svg>`;
    writeFileSync(`${out}/topo-${look}-${name}.svg`, svg);
  }
}
console.log('ok');
