// Renders promo super-text sprites as transparent PNGs using the game's fonts and neon styles.
const { chromium } = require('playwright');
const fs = require('fs');
const OUT = '/home/user/promo/text';
const T = {
  tabla: ['TABLA', 'chrome', 250], hero: ['HERO', 'neonC', 190], ar_title: ['بطل الطبلة', 'goldAr', 170],
  tap: ['TAP', 'impact', 300], the: ['THE', 'impactP', 200], beat: ['BEAT', 'impact', 330],
  doum: ['DOUM', 'laneD', 300], tek: ['TEK', 'laneT', 320], ka: ['KA', 'laneK', 360],
  combo: ['COMBO', 'chrome', 230], x4: ['×4', 'neonP', 380], streak: ['STREAK!', 'impact', 200],
  seven: ['7 ARABIC', 'impact', 170], rhythms: ['RHYTHMS', 'chrome', 210],
  maqsum: ['MAQSUM', 'tag', 120], baladi: ['BALADI', 'tag', 120], saidi: ['SAIDI', 'tag', 120], wahda: ['WAHDA', 'tag', 120],
  malfuf: ['MALFUF', 'tag', 120], ayoub: ['AYOUB', 'tag', 120], fallahi: ['FALLAHI', 'tag', 120],
  crowd: ['THE CROWD', 'impact', 170], joins: ['JOINS IN!', 'neonP', 170],
  roll: ['DRUM ROLL!', 'chrome', 170], bonus: ['BONUS MOVES', 'neonC', 110],
  easy: ['EASY', 'pillT', 120], medium: ['MEDIUM', 'pillG', 120], th: ['TABLA HERO', 'pillP', 120],
  english: ['ENGLISH', 'impact', 170], arabic: ['عربي', 'goldAr', 260], plus: ['+', 'neonP', 200],
  beatyour: ['BEAT YOUR', 'impact', 170], highscore: ['HIGH SCORE', 'chrome', 180],
  playfree: ['PLAY FREE', 'impact', 190], url: ['tablahero.com', 'neonC', 110], phone: ['ON YOUR PHONE', 'tagW', 70],
  perfect: ['PERFECT!', 'chrome', 200], fire: ['ON FIRE', 'impact', 210],
};
const CSS = `
body{margin:0;background:transparent;font-family:Audiowide}
.s{display:inline-block;padding:60px 80px;white-space:nowrap;line-height:1.1}
.chrome{font-family:Audiowide;font-style:italic;letter-spacing:4px;background:linear-gradient(#e6f7ff 0%,#9fd8ff 38%,#ffffff 49%,#3b1a5c 51%,#ff7ad1 70%,#ffd6f0 100%);-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-stroke:2px #ffffff88;filter:drop-shadow(0 0 14px #ff2fa0) drop-shadow(0 0 30px #ff2fa0) drop-shadow(0 8px 0 #2a0b3d)}
.neonC{font-family:Monoton;letter-spacing:10px;color:#dffcff;text-shadow:0 0 6px #3ff3ff,0 0 18px #3ff3ff,0 0 40px #3ff3ff,0 0 70px #3ff3ff}
.neonP{font-family:Audiowide;font-style:italic;color:#fff0fa;text-shadow:0 0 6px #ff2fa0,0 0 18px #ff2fa0,0 0 40px #ff2fa0,0 0 70px #ff2fa0}
.goldAr{padding-bottom:120px;font-family:Cairo;font-weight:900;color:#fff3c8;text-shadow:0 0 8px #ffcf4a,0 0 24px #ffcf4a,0 0 50px #ff7a3d,0 6px 0 #7a3a10}
.impact{font-family:Audiowide;font-style:italic;color:#fff;-webkit-text-stroke:6px #ff2fa0;paint-order:stroke fill;text-shadow:0 0 24px #ff2fa0,10px 12px 0 #2a0b3d}
.impactP{font-family:Audiowide;font-style:italic;color:#3ff3ff;text-shadow:0 0 20px #3ff3ff,8px 10px 0 #2a0b3d}
.laneD,.laneT,.laneK{font-family:Audiowide;font-style:italic;color:#fff;paint-order:stroke fill}
.laneD{-webkit-text-stroke:8px #ffcf4a;text-shadow:0 0 30px #ffcf4a,0 0 60px #ff7a3d,12px 14px 0 #2a0b3d}
.laneT{-webkit-text-stroke:8px #3ff3ff;text-shadow:0 0 30px #3ff3ff,0 0 60px #3ff3ff,12px 14px 0 #2a0b3d}
.laneK{-webkit-text-stroke:8px #ff2fa0;text-shadow:0 0 30px #ff2fa0,0 0 60px #ff2fa0,12px 14px 0 #2a0b3d}
.tag,.tagW,.pillT,.pillG,.pillP{font-family:Audiowide;letter-spacing:6px}
.tag>span,.pillT>span,.pillG>span,.pillP>span,.tagW>span{display:inline-block;padding:14px 46px;border-radius:999px}
.tag>span{color:#fff;border:6px solid #3ff3ff;background:#0a0614cc;box-shadow:0 0 24px #3ff3ff,inset 0 0 24px #3ff3ff88;text-shadow:0 0 14px #3ff3ff}
.tagW>span{color:#fff;letter-spacing:8px;background:#ff2fa0;box-shadow:0 0 30px #ff2fa0}
.pillT>span{color:#05242a;background:#3ff3ff;box-shadow:0 0 40px #3ff3ff}
.pillG>span{color:#2a1700;background:linear-gradient(#ffe27a,#f2a93b);box-shadow:0 0 40px #ffcf4a}
.pillP>span{color:#fff;background:linear-gradient(90deg,#ff2fa0,#8a3dff);box-shadow:0 0 40px #ff2fa0}
`;
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ args: ['--no-proxy-server'] });
  const ctx = await b.newContext({ viewport: { width: 2400, height: 1200 } });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => {
    const url = r.request().url();
    const body = require('child_process').execFileSync('curl', ['-s', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36', url]);
    r.fulfill({ body, headers: { 'content-type': url.includes('css') ? 'text/css' : 'font/woff2', 'access-control-allow-origin': '*' } });
  });
  const p = await ctx.newPage();
  const html = `<!doctype html><html><head><link href="https://fonts.googleapis.com/css2?family=Audiowide&family=Monoton&family=Cairo:wght@600;800;900&display=swap" rel="stylesheet"><style>${CSS}</style></head><body>` +
    Object.entries(T).map(([k, [txt, cls, size]]) => `<div><div id="${k}" class="s ${cls}" style="font-size:${size}px">${/^(tag|pill)/.test(cls) ? `<span>${txt}</span>` : txt}</div></div>`).join('') + '</body></html>';
  await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  for (const k of Object.keys(T)) await p.locator('#' + k).screenshot({ path: `${OUT}/${k}.png`, omitBackground: true });
  await b.close(); console.log('ok', Object.keys(T).length);
})();
