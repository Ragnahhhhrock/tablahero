// Tabla Hero: serves the game from ./public and a small high-score API on /api/*.
//   POST /api/session  -> { id }                       call when a run starts
//   POST /api/scores   {session,name,score,accuracy,level,combo} -> { ok, rank }
//   GET  /api/scores   -> top 20 [{ name, score, level, accuracy, created }]
const MIN_RUN_MS = 40_000;        // a full song is ~50 s
const MAX_RUN_MS = 15 * 60_000;
const MAX_SCORE = 2_000_000;      // generous ceiling for ~2.5 minute runs at x4 plus every bonus
const MAX_SESSIONS_PER_HOUR = 60;
const BLOCKED = /(fuck|shit|cunt|nigg|fagg|rape|nazi|hitler)/i;

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' },
});

let schemaReady = null;
function ensureSchema(env) {
  if (!schemaReady) schemaReady = env.DB.batch([
    env.DB.prepare('CREATE TABLE IF NOT EXISTS scores (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, score INTEGER NOT NULL, accuracy REAL NOT NULL, level INTEGER NOT NULL, combo INTEGER NOT NULL, created INTEGER NOT NULL, ip TEXT NOT NULL)'),
    env.DB.prepare('CREATE INDEX IF NOT EXISTS idx_scores_score ON scores(score DESC, created ASC)'),
    env.DB.prepare('CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, started INTEGER NOT NULL, ip TEXT NOT NULL, used INTEGER NOT NULL DEFAULT 0)'),
  ]).catch(e => { schemaReady = null; throw e; });
  return schemaReady;
}
async function ipHash(req) {
  const ip = req.headers.get('cf-connecting-ip') || 'unknown';
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('tablahero:' + ip));
  return [...new Uint8Array(buf)].slice(0, 8).map(b => b.toString(16).padStart(2, '0')).join('');
}
function cleanName(raw) {
  if (typeof raw !== 'string') return null;
  const n = raw.normalize('NFKC').replace(/[^\p{L}\p{N}\p{M} _.-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 14);
  if (!n || BLOCKED.test(n.replace(/[ _.-]/g, ''))) return null;
  return n;
}

async function api(req, env, path) {
  await ensureSchema(env);
  const ip = await ipHash(req);
  if (path === '/api/session' && req.method === 'POST') {
    const recent = await env.DB.prepare('SELECT COUNT(*) AS n FROM sessions WHERE ip = ? AND started > ?').bind(ip, Date.now() - 3_600_000).first();
    if (recent.n >= MAX_SESSIONS_PER_HOUR) return json({ error: 'slow down' }, 429);
    const id = crypto.randomUUID();
    await env.DB.prepare('INSERT INTO sessions (id, started, ip) VALUES (?, ?, ?)').bind(id, Date.now(), ip).run();
    if (Math.random() < 0.05) await env.DB.prepare('DELETE FROM sessions WHERE started < ?').bind(Date.now() - 86_400_000).run();
    return json({ id });
  }
  if (path === '/api/scores' && req.method === 'GET') {
    const { results } = await env.DB.prepare('SELECT name, score, level, accuracy, created FROM scores ORDER BY score DESC, created ASC LIMIT 20').all();
    return json(results);
  }
  if (path === '/api/scores' && req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json({ error: 'bad json' }, 400); }
    const name = cleanName(b.name);
    const score = Math.floor(Number(b.score)), accuracy = Number(b.accuracy), level = Math.floor(Number(b.level)), combo = Math.floor(Number(b.combo));
    if (!name || !(score > 0 && score <= MAX_SCORE) || !(accuracy >= 0 && accuracy <= 100) || !(level >= 0 && level <= 3) || !(combo >= 0 && combo <= 1000))
      return json({ error: 'invalid score' }, 400);
    const s = await env.DB.prepare('SELECT started, used, ip FROM sessions WHERE id = ?').bind(String(b.session || '')).first();
    const age = s ? Date.now() - s.started : 0;
    if (!s || s.used || s.ip !== ip || age < MIN_RUN_MS || age > MAX_RUN_MS) return json({ error: 'invalid session' }, 403);
    await env.DB.batch([
      env.DB.prepare('UPDATE sessions SET used = 1 WHERE id = ?').bind(String(b.session)),
      env.DB.prepare('INSERT INTO scores (name, score, accuracy, level, combo, created, ip) VALUES (?, ?, ?, ?, ?, ?, ?)')
        .bind(name, score, accuracy, level, combo, Date.now(), ip),
    ]);
    const r = await env.DB.prepare('SELECT COUNT(*) AS n FROM scores WHERE score > ?').bind(score).first();
    return json({ ok: true, rank: r.n + 1 });
  }
  return json({ error: 'not found' }, 404);
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.hostname === 'www.tablahero.com') { url.hostname = 'tablahero.com'; return Response.redirect(url.toString(), 301); }
    if (url.pathname.startsWith('/api/')) {
      try { return await api(req, env, url.pathname); } catch (e) { return json({ error: 'server error' }, 500); }
    }
    return env.ASSETS.fetch(req);
  },
};
