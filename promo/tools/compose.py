"""Tabla Hero promo compositor: beat-synced cuts, zoom punches, super text, transitions, flourishes.
usage: python3 -I compose.py [out.mp4] [--preview]   (preview = half res, every 2nd frame)"""
import sys, math, random, subprocess, functools
import numpy as np, cv2

ROOT = '/home/user/promo'
AUDIO = '/home/user/tablahero/public/track-maqsum.mp3'
FIT = [-1.337163473e-08, -3.237489694e-06, 0.5865872071, 0.1708588673]
B0 = 268                      # song beat where the promo starts (bar 67)
A0 = float(np.polyval(FIT, B0))
A1 = 188.05                   # end of song
DUR = A1 - A0
FPS = 30
PREVIEW = '--preview' in sys.argv
W, H = (540, 960) if PREVIEW else (1080, 1920)
OUT = next((a for a in sys.argv[1:] if not a.startswith('--')), f'{ROOT}/out/promo.mp4')

def beat_t(b):  # promo time (s) of promo beat b
    return float(np.polyval(FIT, B0 + b)) - A0
BEATS = [beat_t(b) for b in range(0, 60)]
BL = BEATS[1] - BEATS[0]
def t_beat(t):  # fractional promo beat of time t
    i = max(0, min(len(BEATS) - 2, int(t / BL)))
    while i > 0 and BEATS[i] > t: i -= 1
    while BEATS[i + 1] <= t: i += 1
    return i + (t - BEATS[i]) / (BEATS[i + 1] - BEATS[i])

# ---------- sources ----------
@functools.lru_cache(maxsize=96)
def src_frame(clip, idx):
    import os
    p = f'{ROOT}/cap/{clip}/{idx:05d}.jpg'
    if not os.path.exists(p):
        n = len(os.listdir(f'{ROOT}/cap/{clip}'))
        p = f'{ROOT}/cap/{clip}/{min(idx, n - 1):05d}.jpg'
    im = cv2.imread(p)
    if PREVIEW: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    return im

@functools.lru_cache(maxsize=None)
def sprite(name, scale_base=1.0):
    im = cv2.imread(f'{ROOT}/text/{name}.png', cv2.IMREAD_UNCHANGED) if not name.startswith('/') else cv2.imread(name, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    k = scale_base * (0.5 if PREVIEW else 1.0)
    if k != 1: im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    f = im.astype(np.float32) / 255.0
    f[..., :3] *= f[..., 3:4]   # premultiply
    return f

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out_back(x, s=2.2): x -= 1; return 1 + x * x * ((s + 1) * x + s)
def ease_out_cubic(x): return 1 - (1 - x) ** 3
def ease_in_cubic(x): return x ** 3
def elastic(x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * (2 * math.pi) / 3) + 1

COLORS = [(160, 47, 255), (255, 243, 63), (74, 207, 255), (255, 255, 255)]   # BGR: pink, teal, gold, white
# ---------- timeline ----------
# shot: (beat_start, clip, src_seconds_at_start, cx, cy, zoom_start, zoom_end, transition_in, speed)
SHOTS = []
def shot(b, clip, src, cx=0.5, cy=0.5, z0=1.0, z1=None, tr='cut', speed=1.0, rot=0.0):
    SHOTS.append(dict(b=b, clip=clip, src=src, cx=cx, cy=cy, z0=z0, z1=z0 if z1 is None else z1, tr=tr, speed=speed, rot=rot))
TEXTS = []
def text(b0, b1, name, x=0.5, y=0.5, s=1.0, anim='slam', out='zoom', rot=0.0, wob=True):
    TEXTS.append(dict(b0=b0, b1=b1, name=name, x=x, y=y, s=s, anim=anim, out=out, rot=rot, wob=wob))
FX = []   # (beat, kind, params)
def fx(b, kind, **kw): FX.append(dict(b=b, kind=kind, **kw))
DARK = []  # (b0, b1, amount)
BLURS = []  # (b0, b1, sigma)

exec(open(f'{ROOT}/tools/timeline.py').read())
SHOTS.sort(key=lambda s: s['b'])

def shot_at(t):
    cur = None
    for s in SHOTS:
        if beat_t(s['b']) <= t + 1e-6: cur = s
    return cur

# ---------- rendering helpers ----------
def warp(img, scale, cx, cy, rot=0.0, dx=0.0, dy=0.0):
    """zoom into source point (cx,cy normalised) so it lands at frame centre + (dx,dy)."""
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((cx * w, cy * h), rot, scale * W / w)
    M[0, 2] += W / 2 - cx * w + dx
    M[1, 2] += H / 2 - cy * h + dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def clamp_center(cx, cy, z):
    # keep the zoomed view inside the frame
    hw, hh = 0.5 / z, 0.5 / z
    return clamp(cx, hw, 1 - hw) if z >= 1 else 0.5, clamp(cy, hh, 1 - hh) if z >= 1 else 0.5

def zoom_blur(img, amount, cx=0.5, cy=0.5, n=6):
    acc = img.astype(np.float32)
    for i in range(1, n):
        k = 1 + amount * i / n
        M = cv2.getRotationMatrix2D((cx * W, cy * H), 0, k)
        acc += cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return (acc / n).astype(np.uint8)

def motion_blur_x(img, k):
    k = int(k) | 1
    return cv2.blur(img, (k, 1)) if k > 1 else img

def rgb_split(img, d):
    d = int(d)
    if d == 0: return img
    out = img.copy()
    out[..., 2] = np.roll(img[..., 2], d, axis=1)
    out[..., 0] = np.roll(img[..., 0], -d, axis=1)
    return out

def glitch(img, rng, strength):
    out = rgb_split(img, strength * 14 * (0.5 if PREVIEW else 1))
    for _ in range(int(6 * strength) + 2):
        y = rng.randint(0, H - 20); h = rng.randint(8, int(H * 0.06))
        out[y:y + h] = np.roll(out[y:y + h], rng.randint(-int(W * 0.12), int(W * 0.12)), axis=1)
    return out

def comp_sprite(frame_f, spr, x, y, scale, rot=0.0, alpha=1.0, blur=0):
    """additively-premultiplied alpha composite of a sprite centred at (x,y) px."""
    if alpha <= 0.003 or scale <= 0.01: return
    h, w = spr.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
    M[0, 2] += x - w / 2; M[1, 2] += y - h / 2
    # bounding box in frame
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ M.T
    x0, y0 = np.floor(corners.min(0)).astype(int); x1, y1 = np.ceil(corners.max(0)).astype(int)
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return
    M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    s = cv2.warpAffine(spr, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if blur: s = cv2.blur(s, (int(blur) | 1, 1))
    s *= alpha
    roi = frame_f[y0:y1, x0:x1]
    roi *= (1 - s[..., 3:4])
    roi += s[..., :3]

def star_pts(x, y, r, rot):
    pts = []
    for i in range(8):
        a = rot + i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return np.array(pts, np.int32)


def draw_fx(glow, frame, t, rng_seed):
    sc = W / 1080
    for e in FX:
        tb = beat_t(e['b']); dt = t - tb
        if e['kind'] == 'ring' and 0 <= dt < 0.7:
            k = dt / 0.7
            r = int((80 + 1100 * ease_out_cubic(k)) * sc)
            col = e.get('c', COLORS[0])
            cv2.circle(glow, (int(e.get('x', .5) * W), int(e.get('y', .5) * H)), r, tuple(c * (1 - k) for c in col), max(1, int(26 * (1 - k) * sc)), cv2.LINE_AA)
        elif e['kind'] == 'burst' and 0 <= dt < 1.0:
            rng = random.Random(e['b'] * 1000 + 7)
            k = dt / 1.0
            for i in range(e.get('n', 26)):
                a = rng.uniform(0, 2 * math.pi); v = rng.uniform(300, 1300) * sc
                px = e.get('x', .5) * W + math.cos(a) * v * ease_out_cubic(min(1, dt * 1.6))
                py = e.get('y', .5) * H + math.sin(a) * v * ease_out_cubic(min(1, dt * 1.6)) + 500 * sc * dt * dt
                col = COLORS[i % 4]; fade = (1 - k) ** 1.5
                cv2.fillPoly(glow, [star_pts(px, py, rng.uniform(14, 34) * sc * (1 - k * 0.5), dt * 6 + i)], tuple(c * fade for c in col), cv2.LINE_AA)
        elif e['kind'] == 'speed' and 0 <= dt < e.get('len', 1.0):
            rng = random.Random(int(t * FPS))
            fade = 1 - dt / e.get('len', 1.0)
            for i in range(40):
                a = rng.uniform(0, 2 * math.pi); r0 = rng.uniform(0.25, 0.45) * H
                cx, cy = W / 2, H * e.get('y', .5)
                cv2.line(glow, (int(cx + math.cos(a) * r0), int(cy + math.sin(a) * r0)), (int(cx + math.cos(a) * H), int(cy + math.sin(a) * H)),
                         tuple(c * 0.55 * fade for c in (255, 255, 255)), max(1, int(rng.uniform(2, 7) * sc)), cv2.LINE_AA)
        elif e['kind'] == 'sparkle' and 0 <= dt < e.get('len', 2.0):
            rng = random.Random(e['b'] * 31)
            for i in range(18):
                px = rng.uniform(0.08, 0.92) * W; py = (e.get('y', .5) + rng.uniform(-0.12, 0.12)) * H
                ph = rng.uniform(0, 2 * math.pi); tw = max(0.0, math.sin(dt * 7 + ph))
                cv2.fillPoly(glow, [star_pts(px, py, (10 + 26 * tw) * sc, ph)], tuple(c * tw for c in COLORS[i % 4]), cv2.LINE_AA)

# ---------- main frame ----------
def text_state(tx, t):
    tb0, tb1 = beat_t(tx['b0']), beat_t(tx['b1'])
    if t < tb0 or t >= tb1: return None
    a = t - tb0; rem = tb1 - t
    s, al, rot, dx, dy, blur = tx['s'], 1.0, tx['rot'], 0.0, 0.0, 0
    an = tx['anim']
    if an == 'slam':
        k = clamp(a / 0.13); s *= 1 + 2.2 * (1 - ease_out_cubic(k)); al = clamp(a / 0.06)
        if a > 0.13: s *= 1 + 0.12 * math.exp(-(a - 0.13) / 0.06) * math.cos((a - 0.13) * 40)
    elif an == 'pop':
        s *= max(0.0, ease_out_back(clamp(a / 0.22), 3.0)); al = clamp(a / 0.05)
    elif an == 'elastic':
        s *= elastic(clamp(a / 0.6))
    elif an in ('left', 'right'):
        k = ease_out_cubic(clamp(a / 0.16)); d = (1 if an == 'left' else -1)
        dx = -d * W * 1.1 * (1 - k); blur = 60 * (1 - k) * W / 1080
    elif an in ('up', 'down'):
        k = ease_out_back(clamp(a / 0.2), 1.6); d = (1 if an == 'up' else -1)
        dy = d * H * 0.5 * (1 - k); al = clamp(a / 0.08)
    elif an == 'spin':
        k = ease_out_back(clamp(a / 0.25), 1.8); rot += -200 * (1 - k); s *= max(0.0, k)
    elif an == 'flicker':
        al = 1.0 if a > 0.25 else (1.0 if (int(a * 60) % 3) else 0.15)
    # beat pulse + wobble while held
    if tx['wob']:
        bp = t_beat(t); fr = bp - math.floor(bp)
        s *= 1 + 0.06 * math.exp(-fr * 6)
        rot += 1.5 * math.sin(t * 5 + tx['b0'])
    # exit
    ex = tx['out']
    if rem < 0.09 and ex == 'zoom':
        k = 1 - rem / 0.09; s *= 1 + 1.5 * k; al *= 1 - k
    elif rem < 0.09 and ex == 'fade':
        al *= rem / 0.09
    elif rem < 0.12 and ex == 'drop':
        k = 1 - rem / 0.12; dy += H * 0.4 * k * k; al *= 1 - k
    return s, al, rot, dx, dy, blur

def render(fi):
    t = fi / FPS
    bp = t_beat(t); beat_i = int(math.floor(bp)); fr = bp - beat_i
    sh = shot_at(t)
    st = beat_t(sh['b'])
    # next shot boundary
    later = [s for s in SHOTS if beat_t(s['b']) > t + 1e-6]
    nxt_t = beat_t(later[0]['b']) if later else DUR + 1
    nxt_tr = later[0]['tr'] if later else 'cut'
    local = t - st; span = max(0.001, nxt_t - st)
    z = sh['z0'] + (sh['z1'] - sh['z0']) * ease_out_cubic(clamp(local / span)) if sh['z0'] != sh['z1'] else sh['z0']
    # beat punch zoom (stronger on downbeats)
    punch = (0.11 if beat_i % 4 == 0 else 0.06) * math.exp(-fr * BL / 0.11)
    z *= 1 + punch
    # transition-in shaping
    tr = sh['tr']; ti = local
    extra_rot = sh['rot']; dx = dy = 0.0
    if tr == 'zoomin' and ti < 0.2: z *= 1 + 0.6 * (1 - ease_out_cubic(ti / 0.2))
    if tr == 'zoomout' and ti < 0.2: z *= 1 - 0.3 * (1 - ease_out_cubic(ti / 0.2))
    if tr == 'spin' and ti < 0.25: extra_rot += 35 * (1 - ease_out_cubic(ti / 0.25)); z *= 1 + 0.5 * (1 - ease_out_cubic(ti / 0.25))
    if tr == 'whipL' and ti < 0.16: dx = W * 0.9 * (1 - ease_out_cubic(ti / 0.16))
    if tr == 'whipU' and ti < 0.16: dy = H * 0.6 * (1 - ease_out_cubic(ti / 0.16))
    # shake on downbeats
    if beat_i % 4 == 0 and fr * BL < 0.15:
        rr = random.Random(fi); amp = 18 * (W / 1080) * (1 - fr * BL / 0.15)
        dx += rr.uniform(-amp, amp); dy += rr.uniform(-amp, amp)
    idx = int(round((sh['src'] + local * sh['speed']) * FPS))
    img = src_frame(sh['clip'], idx)
    cx, cy = clamp_center(sh['cx'], sh['cy'], z)
    frame = warp(img, z, cx, cy, extra_rot, dx, dy)
    # transition blur effects
    if tr in ('zoomin', 'spin', 'zoomblur') and ti < 0.12: frame = zoom_blur(frame, 0.25 * (1 - ti / 0.12))
    if tr == 'whipL' and ti < 0.16: frame = motion_blur_x(frame, 90 * (W / 1080) * (1 - ti / 0.16))
    if tr == 'whipU' and ti < 0.16: frame = cv2.blur(frame, (1, int(90 * (W / 1080) * (1 - ti / 0.16)) | 1))
    to_next = nxt_t - t
    if nxt_tr in ('zoomin', 'spin', 'zoomblur') and to_next < 0.1: frame = zoom_blur(frame, 0.3 * (1 - to_next / 0.1))
    if nxt_tr == 'whipL' and to_next < 0.1: frame = motion_blur_x(warp(frame, 1, .5, .5, 0, -W * 0.4 * (1 - to_next / 0.1)), 90 * (W / 1080))
    if tr == 'glitch' and ti < 0.2: frame = glitch(frame, random.Random(fi), 1 - ti / 0.2)
    # chromatic punch on downbeats
    if beat_i % 4 == 0 and fr * BL < 0.1: frame = rgb_split(frame, 10 * (W / 1080) * (1 - fr * BL / 0.1))
    for b0_, b1_, sg in BLURS:
        if beat_t(b0_) <= t < beat_t(b1_): frame = cv2.GaussianBlur(frame, (0, 0), sg * W / 1080 * min(1, (t - beat_t(b0_)) / 0.3 + 0.2))
    f = frame.astype(np.float32) / 255.0
    # darken for text legibility
    for d0, d1, amt in DARK:
        if beat_t(d0) <= t < beat_t(d1):
            k = min(clamp((t - beat_t(d0)) / 0.1), clamp((beat_t(d1) - t) / 0.1)); f *= 1 - amt * k
    # glow layer (additive)
    glow = np.zeros((H, W, 3), np.float32)
    draw_fx(glow, f, t, fi)
    if glow.any():
        g2 = cv2.GaussianBlur(glow, (0, 0), 8 * W / 1080)
        f += (glow * 0.9 + g2 * 1.2) / 255.0
    # texts
    for tx in TEXTS:
        stt = text_state(tx, t)
        if stt is None: continue
        s, al, rot, tdx, tdy, blur = stt
        spr = sprite(tx['name'])
        fit = (W * 0.95 + 150 * W / 1080) / spr.shape[1]
        if tx['s'] > fit: s *= fit / tx['s']
        comp_sprite(f, spr, tx['x'] * W + tdx, tx['y'] * H + tdy, s, rot, al, blur)
    # flash on cuts marked 'flash' and on FX flashes
    for e in FX:
        if e['kind'] == 'flash':
            dt = t - beat_t(e['b'])
            if 0 <= dt < 0.14: f = f + e.get('a', 0.85) * (1 - dt / 0.14) * np.array(e.get('c', (1, 1, 1)), np.float32)
        if e['kind'] == 'fadeout':
            dt = t - beat_t(e['b'])
            if dt >= 0: f *= clamp(1 - dt / e.get('len', 1.0))
        if e['kind'] == 'fadein':
            dt = t - beat_t(e['b'])
            if dt >= 0 and dt < e.get('len', 0.3): f *= dt / e.get('len', 0.3)
    if tr == 'flash' and ti < 0.12: f = f + 0.9 * (1 - ti / 0.12)
    # downbeat colour pulse (pink light leak)
    if beat_i % 4 == 0 and fr * BL < 0.2:
        k = 0.18 * (1 - fr * BL / 0.2)
        f += k * VIG_LEAK
    f *= VIGNETTE
    return np.clip(f * 255, 0, 255).astype(np.uint8)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIGNETTE = np.clip(1.15 - 0.45 * rr ** 2, 0.45, 1)[..., None]
VIG_LEAK = (np.clip(rr - 0.4, 0, 1)[..., None] * np.array([0.63, 0.18, 1.0], np.float32))

if __name__ == '__main__':
    import os
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    nframes = int(DUR * FPS)
    step = 2 if PREVIEW else 1
    only = [int(a.split('=')[1]) for a in sys.argv if a.startswith('--frame=')]
    if only:
        for fi in only: cv2.imwrite(f'{ROOT}/work/f{fi:04d}.jpg', render(fi))
        sys.exit()
    fps_out = FPS // step
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps_out), '-i', '-',
           '-ss', f'{A0:.3f}', '-t', f'{DUR:.3f}', '-i', AUDIO,
           '-filter_complex', f'[1:a]afade=t=in:d=0.05,afade=t=out:st={DUR - 0.6:.3f}:d=0.6[a]', '-map', '0:v', '-map', '[a]',
           '-c:v', 'libx264', '-preset', 'medium' if not PREVIEW else 'veryfast', '-crf', '18' if not PREVIEW else '26', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(0, nframes, step):
        p.stdin.write(render(fi).tobytes())
        if fi % 150 == 0: print('frame', fi, '/', nframes, flush=True)
    p.stdin.close(); p.wait()
    print('done', OUT)
