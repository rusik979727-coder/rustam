// Usage:
//   node render.js out.mp4 [audio.m4a]      -> full video (30 fps, 1080x1920)
//   node render.js --stills 1,5,12 dir/     -> PNG frames at given seconds (preview)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

(async () => {
  const args = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const timings = path.join(__dirname, 'timings.json');
  if (fs.existsSync(timings)) {
    const tl = fs.readFileSync(timings, 'utf8');
    await page.addInitScript(`window.TL_OVERRIDE = ${tl};`);
  }
  await page.goto('file://' + path.join(__dirname, 'index.html'));
  await page.evaluate(async () => {
    await Promise.all(['500', '700', '800', '900'].map(w => document.fonts.load(`${w} 40px Montserrat`, 'ҚәғңөұүһіАBғ')));
    await document.fonts.ready;
  });
  const dur = await page.evaluate(() => window.TL.dur);

  if (args[0] === '--stills') {
    const dir = args[2] || 'stills';
    fs.mkdirSync(dir, { recursive: true });
    for (const s of args[1].split(',').map(Number)) {
      await page.evaluate(t => render(t), s);
      await page.screenshot({ path: path.join(dir, `t${String(s).padStart(5, '0')}.png`) });
    }
    await browser.close();
    return;
  }

  const out = args[0] || 'out.mp4', audio = args[1], fps = 30;
  const ff = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', fps, '-i', '-'];
  if (audio) ff.push('-i', audio);
  ff.push('-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', fps);
  if (audio) ff.push('-c:a', 'aac', '-b:a', '192k', '-shortest');
  ff.push('-movflags', '+faststart', out);
  const proc = spawn('ffmpeg', ff.map(String), { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(dur * fps);
  for (let f = 0; f < total; f++) {
    await page.evaluate(t => render(t), f / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!proc.stdin.write(buf)) await new Promise(r => proc.stdin.once('drain', r));
    if (f % 150 === 0) console.log(`frame ${f}/${total}`);
  }
  proc.stdin.end();
  await new Promise(r => proc.on('close', r));
  await browser.close();
  console.log('done:', out);
})();
