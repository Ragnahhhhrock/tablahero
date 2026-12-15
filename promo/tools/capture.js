// Deterministic frame capture of Tabla Hero with a virtual clock.
// usage: node capture.js <clip> ...   clips: menu, menu_ar, maqsum, baladi, saidi
const { chromium } = require('playwright');
const fs = require('fs');
const FPS = 30, OUT = '/home/user/promo/cap';

const INIT = `(() => {
  let vt = 0; const timers = []; let tid = 1; let rafs = new Map(); let rid = 1;
  performance.now = () => 1000 + vt*1000;
  Date.now = (() => { const b = Date.now(); return () => b + vt*1000; })();
  Object.defineProperty(BaseAudioContext.prototype, 'currentTime', { get(){ return vt; }, configurable:true });
  window.requestAnimationFrame = cb => { rafs.set(rid, cb); return rid++; };
  window.cancelAnimationFrame = id => rafs.delete(id);
  window.setTimeout = (fn, ms = 0, ...a) => { const id = tid++; timers.push({ id, at: vt + (ms||0)/1000, fn: () => typeof fn === 'function' ? fn(...a) : 0 }); return id; };
  window.clearTimeout = id => { const i = timers.findIndex(t => t.id === id); if (i >= 0) timers.splice(i, 1); };
  window.__auto = false; let sweepAng = null, rollLast = -1;
  window.__vt = () => vt;
  window.__step = (dt) => {
    vt += dt;
    if (window.__auto && window.__g && __g.game && !__g.game.tutorial && !__g.game.demo){
      const game = __g.game, now = __g.now, hit = __g.hit, padCentre = __g.padCentre, layout = __g.layout, cv = __g.cv;
      const t = now();
      for (const n of game.notes){
        if (n.t > t) break;
        if (n.judged) continue;
        const save = vt; vt = vt - (t - n.t); hit(n.lane); vt = save;
      }
      const roll = game.bonus.find(b => b.type === 'roll' && !b.done && t >= b.t && t <= b.t + b.dur);
      if (roll){ const k = Math.floor(t*15); if (k !== rollLast){ rollLast = k; hit(roll.lane); } }
      const sw = game.bonus.find(b => b.type === 'sweep' && !b.done && t >= b.t - 0.05 && t <= b.t + b.dur);
      const [cx, cy] = padCentre(), L = layout(), r = L.padH*0.32;
      const pos = a => ({ pointerId: 77, clientX: cx + r*Math.cos(a), clientY: cy + r*Math.sin(a)*0.6, bubbles:true });
      if (sw && sweepAng === null){ sweepAng = -Math.PI/2; cv.dispatchEvent(new PointerEvent('pointerdown', pos(sweepAng))); }
      else if (sw){ sweepAng += 0.22; const p = pos(sweepAng); cv.dispatchEvent(new PointerEvent('pointermove', p)); }
      else if (sweepAng !== null){ cv.dispatchEvent(new PointerEvent('pointerup', pos(sweepAng))); sweepAng = null; }
    }
    timers.sort((a,b) => a.at - b.at);
    while (timers.length && timers[0].at <= vt){ const t = timers.shift(); try { t.fn(); } catch(e){ console.error(e); } }
    const list = rafs; rafs = new Map();
    for (const cb of list.values()){ try { cb(1000 + vt*1000); } catch(e){ console.error(e); } }
  };
})();`;

async function run(clip){
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--no-proxy-server'] 
  });
  const ctx = await browser.newContext({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2, ignoreHTTPSErrors: true, hasTouch: false });
  await ctx.route(/googletagmanager|google-analytics/, r => r.abort());
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => {
    const url = r.request().url();
    const body = require('child_process').execFileSync('curl', ['-s', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36', url]);
    r.fulfill({ body, headers: { 'content-type': url.includes('css') ? 'text/css' : 'font/woff2', 'access-control-allow-origin': '*' } });
  });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('[page]', m.text()); });
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  const ar = clip === 'menu_ar';
  const stage = { maqsum: 0, baladi: 1, saidi: 2 }[clip] ?? 0;
  await ctx.addInitScript(`try{localStorage.setItem('dh_lang','${ar ? 'ar' : 'en'}');localStorage.setItem('th_diff','2');localStorage.setItem('th_stage','${stage}');localStorage.setItem('th_stage_max','2');localStorage.setItem('dh_best_maqsum_2','15000');}catch(e){}`);
  await ctx.addInitScript(INIT);
  await page.goto('http://127.0.0.1:8766/index.html');
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(800);
  const dir = `${OUT}/${clip}`; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  let fi = 0;
  const shoot = async (secs) => {
    const n = Math.round(secs*FPS);
    for (let i = 0; i < n; i++){
      await page.evaluate(dt => window.__step(dt), 1/FPS);
      await page.screenshot({ path: `${dir}/${String(fi++).padStart(5,'0')}.jpg`, type: 'jpeg', quality: 90 });
    }
  };
  const idle = async (secs) => { for (let i = 0; i < Math.round(secs*FPS); i++) await page.evaluate(dt => window.__step(dt), 1/FPS); };
  if (clip.startsWith('menu')){
    await idle(0.5); await shoot(ar ? 5 : 9);
  } else {
    const secs = { maqsum: 75, baladi: 20, saidi: 20 }[clip];
    await page.evaluate(() => { window.__auto = true; window.__sg = __g.startGame(false); });
    for (let i = 0; i < 600; i++){ const ok = await page.evaluate(() => __g.game && !__g.game.tutorial); if (ok) break; await page.evaluate(() => window.__step(1/30)); await page.waitForTimeout(20); }
    await page.evaluate(s => { __g.game.end = __g.game.start + s; }, secs);
    await shoot(secs + (clip === 'maqsum' ? 9 : 0));
  }
  console.log(clip, 'frames', fi);
  await browser.close();
}
(async () => { for (const c of process.argv.slice(2)) await run(c); })();
