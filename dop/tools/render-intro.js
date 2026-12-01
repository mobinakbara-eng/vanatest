// Renders the intro video frame by frame from intro/render.html and encodes it with ffmpeg.
// Usage (from the dop folder, with a static server on :8765 serving it):
//   node tools/render-intro.js desktop   -> intro/intro-desktop.mp4 + intro/end-desktop.jpg
//   node tools/render-intro.js mobile    -> intro/intro-mobile.mp4  + intro/end-mobile.jpg
// Needs Playwright with Chromium and ffmpeg. Every frame is a pure function of t, so workers run in parallel.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');

const MODE = process.argv[2] || 'desktop';
const CFG = MODE === 'mobile'
  ? { w: 1080, h: 1920, bg: 'bg-9x16.jpg' }
  : { w: 1920, h: 1080, bg: 'bg-16x9.jpg' };
const FPS = 60, DURATION = 9.1, PR = 2, WORKERS = 3;
const N = Math.round(FPS * DURATION) + 1;
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'dop-frames-'));
const out = path.join(__dirname, '..', 'intro');

(async () => {
  const t0 = Date.now();
  await Promise.all(Array.from({ length: WORKERS }, async (_, w) => {
    const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
    const page = await browser.newPage({ viewport: { width: CFG.w, height: CFG.h } });
    page.on('pageerror', e => console.error('page error', e.message));
    await page.goto(`http://localhost:8765/intro/render.html?w=${CFG.w}&h=${CFG.h}&bg=${CFG.bg}&pr=${PR}`);
    await page.waitForFunction(() => window.ready, null, { timeout: 120000 });
    await page.evaluate(() => window.ready);
    for (let i = w; i < N; i += WORKERS) {
      await page.evaluate(t => window.renderAt(t), i / FPS);
      await page.screenshot({ path: path.join(dir, `f${String(i).padStart(4, '0')}.png`) });
      if (i % 60 === w) console.log(`${MODE}: frame ${i}/${N} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
    }
    await browser.close();
  }));
  const mp4 = path.join(out, `intro-${MODE}.mp4`);
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(FPS), '-i', path.join(dir, 'f%04d.png'),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', mp4]);
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', path.join(dir, `f${String(N - 1).padStart(4, '0')}.png`), '-q:v', '3', path.join(out, `end-${MODE}.jpg`)]);
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', path.join(dir, 'f0000.png'), '-q:v', '3', path.join(out, `start-${MODE}.jpg`)]);
  fs.rmSync(dir, { recursive: true, force: true });
  console.log(`${MODE}: done in ${((Date.now() - t0) / 1000).toFixed(0)} s -> ${mp4} (${(fs.statSync(mp4).size / 1e6).toFixed(1)} MB)`);
})();
