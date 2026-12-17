// Genera la imagen base de cada póster en Google Flow (Nano Banana 3, 3:4, 0 créditos) con la foto
// real del producto como referencia. Uso: node scripts/posters_lote.mjs <lista.json> <carpeta_salida> [desde] [hasta]
// Salta los que ya tienen <handle>.jpg/png en <salida>/base. Registro en <salida>/lote.log.
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from '/home/camilo/srzGoogleFlowMCP/node_modules/playwright-core/index.mjs';
import { uploadFile, generateImages, listAssets } from '/home/camilo/srzGoogleFlowMCP/src/flow.js';
import { withFlowLock } from '/home/camilo/srzGoogleFlowMCP/src/lock.js';
import { CDP_PORT, ensureChrome } from '/home/camilo/srzGoogleFlowMCP/src/chrome.js';

const [lista, out, desde = 0, hasta = 1e9] = process.argv.slice(2);
const items = JSON.parse(fs.readFileSync(lista, 'utf8')).slice(Number(desde), Number(hasta));
const base = path.join(out, 'base'), refs = path.join(out, 'refs');
fs.mkdirSync(base, { recursive: true }); fs.mkdirSync(refs, { recursive: true });
const log = (s) => { const l = `${new Date().toISOString().slice(11, 19)} ${s}`; console.log(l); fs.appendFileSync(path.join(out, 'lote.log'), l + '\n'); };

export const prompt = (it) => `Premium vertical product poster photograph, photorealistic studio advertising shot.
HERO PRODUCT: reproduce EXACTLY the container from @{${it.ref}}: same shape, cap, colors, logo and every label text letter by letter, no changes, no translation, no invented text. One single unit, upright, facing camera, label fully visible and razor sharp, centered horizontally, its base resting at about 76% of the image height, occupying about 40% of the image height.
SCENE: ${it.escena}
COMPOSITION: keep the top 28% of the image as clean, softly lit empty background with no objects (space for a headline), and keep the bottom 20% as a simple plain surface with nothing important on it.
LIGHT: ${it.luz || "soft diffused key light on the label, subtle rim light, gentle realistic shadow, airy and luminous, high-end wellness catalog look, crisp fine detail."}
RULES: no added text, no logos, no watermark, no people, no duplicate product, no distorted label.`;

// 2K y una sola vez: generateImages no toca la resolución, así que queda puesta.
async function set2K() {
  await ensureChrome();
  const b = await chromium.connectOverCDP(`http://127.0.0.1:${CDP_PORT}`);
  const page = b.contexts()[0].pages().find((p) => p.url().includes('flow.google.com'));
  const panel = page.locator('flow-prompt-box-settings');
  if (!(await panel.isVisible())) await page.locator('button.settings-trigger-button').click();
  await panel.waitFor({ state: 'visible', timeout: 5000 });
  await panel.getByText('2K', { exact: true }).click();
  await page.keyboard.press('Escape'); await page.keyboard.press('Escape');
  await b.close();
}

async function bajar(it) {
  if (it.file) return it.file;
  const f = path.join(refs, `${it.handle}.jpg`);
  if (!fs.existsSync(f)) {
    const r = await fetch(it.img);
    if (!r.ok) throw new Error(`foto ${r.status}`);
    fs.writeFileSync(f, Buffer.from(await r.arrayBuffer()));
  }
  return f;
}

await withFlowLock(listAssets); // abre el proyecto en el Chrome de Flow
await withFlowLock(set2K).catch((e) => log(`aviso: no pude poner 2K (${e.message})`));
let ok = 0, fallas = 0;
for (const it of items) {
  if (['jpg', 'png'].some((e) => fs.existsSync(path.join(base, `${it.handle}.${e}`)))) continue;
  it.ref = `p_${it.handle}`.slice(0, 60);
  for (let intento = 1; intento <= 2; intento++) {
    try {
      const file = await bajar(it);
      await withFlowLock(() => uploadFile({ filePath: file, name: it.ref }));
      const r = await withFlowLock(() => generateImages({ prompt: prompt(it), aspect: '3:4', model: 'pro', outDir: base, timeoutMs: 300000 }));
      const ext = path.extname(r.files[0]);
      fs.renameSync(r.files[0], path.join(base, `${it.handle}${ext}`));
      log(`OK ${it.handle} ${r.model} ${r.seconds}s`); ok++;
      break;
    } catch (e) {
      log(`FALLA ${it.handle} intento ${intento}: ${String(e.message).slice(0, 200)}`);
      if (intento === 2) fallas++;
    }
  }
}
log(`FIN ok=${ok} fallas=${fallas}`);
process.exit(0);
