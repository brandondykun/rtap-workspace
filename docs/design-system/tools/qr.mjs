import { createRequire } from 'node:module';
const require = createRequire(new URL('../../../map/package.json', import.meta.url));
const QR = require('qrcode');
const q = QR.create(process.argv[2], { errorCorrectionLevel: 'M' });
const n = q.modules.size, d = q.modules.data;
let p = '';
for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (d[y * n + x]) p += `M${x} ${y}h1v1h-1z`;
console.log(JSON.stringify({ n, path: p }));
