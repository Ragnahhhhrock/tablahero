# Promo edit decision list, in song beats (beat 0 = 156.9 s into "بطل الطبلة"). Executed inside compose.py.
GO_T = 77.9
PINK, TEAL, GOLD, WHITE = COLORS

# --- A. Title slam (b0-4)
shot(0, 'maqsum', 50, .5, .45, 1.35, 1.05, 'flash')
DARK.append((0, 3, .55))
text(0, 3, 'tabla', .5, .34, .9, 'slam'); fx(0, 'ring', y=.34); fx(0, 'burst', y=.34); fx(0, 'flash')
text(1, 3, 'hero', .5, .44, .95, 'flicker'); fx(1, 'ring', y=.44, c=TEAL)
text(2, 3, 'ar_title', .5, .56, .85, 'pop'); fx(2, 'ring', y=.56, c=GOLD); fx(2, 'sparkle', y=.45, len=1.0)
shot(3, 'menu', 2, .5, .12, 2.6, 1.0, 'zoomin')

# --- B. TAP THE BEAT (b4-8)
shot(4, 'maqsum', 12, .5, .74, 1.6, 1.4, 'zoomin'); text(4, 5, 'tap', .5, .26, 1, 'slam', 'cut')
shot(5, 'maqsum', 20, .2, .62, 1.5, 1.6, 'whipL'); text(5, 6, 'the', .5, .26, 1, 'slam', 'cut')
shot(6, 'maqsum', 30, .5, .5, 1.0, 1.15, 'spin'); text(6, 8, 'beat', .5, .26, 1, 'slam'); fx(6, 'ring', y=.26); fx(6, 'burst', y=.26)
shot(7, 'maqsum', 33, .5, .8, 1.9, 1.7, 'zoomin')

# --- C. DOUM / TEK / KA (b8-12)
shot(8, 'maqsum', 14, .5, .76, 1.9, 1.7, 'zoomin'); text(8, 9, 'doum', .5, .25, 1, 'slam', 'cut'); fx(8, 'ring', y=.8, c=GOLD)
shot(9, 'maqsum', 17, .83, .76, 1.9, 1.7, 'whipL'); text(9, 10, 'tek', .5, .25, 1, 'slam', 'cut'); fx(9, 'ring', x=.75, y=.8, c=TEAL)
shot(10, 'maqsum', 21, .17, .76, 1.9, 1.7, 'whipL'); text(10, 11, 'ka', .5, .25, 1, 'slam'); fx(10, 'ring', x=.25, y=.8, c=PINK)
shot(11, 'maqsum', 40, .5, .5, 1.25, 1.0, 'zoomout'); fx(11, 'speed', len=.5)

# --- D. Combo montage, half-beat cuts (b12-16)
for i, (src, cx, cy, z, tr) in enumerate([(5, .5, .5, 1.1, 'glitch'), (8, .3, .7, 1.7, 'whipU'), (23, .5, .3, 1.6, 'zoomin'), (29, .7, .7, 1.7, 'whipL'),
                                          (38, .5, .8, 1.9, 'zoomin'), (41, .5, .4, 1.3, 'glitch'), (47, .2, .7, 1.8, 'whipL'), (53, .5, .5, 1.0, 'spin')]):
    shot(12 + i * .5, 'maqsum', src, cx, cy, z, z * 1.08, tr)
text(12, 16, 'combo', .5, .2, 1, 'left'); text(13, 16, 'x4', .5, .33, .9, 'spin'); text(14, 16, 'streak', .5, .47, 1, 'slam')
fx(13, 'burst', y=.33); fx(14, 'ring', y=.47); fx(12, 'speed', len=1.0)
DARK.append((12, 16, .3))

# --- E. 7 Arabic rhythms (b16-22)
shot(16, 'baladi', 4, .5, .5, 1.25, 1.05, 'glitch')
DARK.append((16, 22, .4))
text(16, 22, 'seven', .5, .2, 1, 'left'); text(17, 22, 'rhythms', .5, .29, 1, 'right')
for i, name in enumerate(['maqsum', 'baladi', 'saidi', 'wahda', 'malfuf', 'ayoub', 'fallahi']):
    text(18 + i * .5, 18.5 + i * .5 if i < 6 else 22, name, .5, .5, 1.35, 'pop', 'cut')
    fx(18 + i * .5, 'ring', y=.5, c=[TEAL, PINK, GOLD][i % 3])
shot(18, 'saidi', 5, .5, .6, 1.4, 1.2, 'whipL'); shot(19, 'maqsum', 44, .5, .4, 1.4, 1.2, 'whipL')
shot(20, 'baladi', 11, .5, .6, 1.4, 1.2, 'whipL'); shot(21, 'saidi', 13, .5, .5, 1.2, 1.0, 'zoomin'); fx(21, 'burst', y=.5)

# --- F. The crowd joins in (b22-26)
shot(22, 'maqsum', 62, .5, .38, 1.5, 1.25, 'flash'); fx(22, 'flash', a=.6)
text(22, 26, 'crowd', .5, .17, 1, 'slam'); text(23, 26, 'joins', .5, .26, 1, 'pop'); fx(23, 'sparkle', y=.4, len=3)
shot(24, 'maqsum', 65, .28, .42, 1.9, 1.7, 'whipL'); shot(25, 'maqsum', 69, .72, .42, 1.9, 1.7, 'whipL')

# --- G. Bonus moves (b26-30)
shot(26, 'maqsum', 9.4, .5, .72, 1.5, 1.3, 'zoomin'); text(26, 28, 'roll', .5, .2, 1.05, 'slam'); fx(26, 'burst', y=.2)
shot(27, 'maqsum', 10.2, .3, .78, 2.0, 1.8, 'glitch')
shot(28, 'maqsum', 24.6, .5, .78, 1.6, 1.3, 'spin'); text(28, 30, 'bonus', .5, .2, 1.0, 'flicker'); fx(28, 'ring', y=.8, c=TEAL)
shot(29, 'maqsum', 25.6, .5, .5, 1.1, 1.0, 'zoomout')

# --- H. Three difficulties (b30-34)
shot(30, 'menu', 1, .5, .42, 2.3, 2.0, 'whipU'); DARK.append((30, 34, .45))
text(30, 34, 'easy', .5, .3, 1.05, 'left'); text(31, 34, 'medium', .5, .4, 1.05, 'right'); text(32, 34, 'th', .5, .52, 1.25, 'slam')
shot(32, 'maqsum', 56, .5, .5, 1.2, 1.05, 'flash'); fx(32, 'burst', y=.52); fx(32, 'ring', y=.52); fx(33, 'speed', len=.6, y=.52)

# --- I. English + Arabic (b34-38)
shot(34, 'menu', 4, .5, .28, 1.5, 1.25, 'zoomin'); text(34, 38, 'english', .5, .62, 1, 'left')
shot(35, 'menu_ar', 1, .5, .28, 1.5, 1.2, 'glitch'); text(35, 38, 'plus', .5, .7, 1, 'pop'); text(35.5, 38, 'arabic', .5, .79, 1, 'slam')
fx(35.5, 'burst', y=.79); fx(35.5, 'ring', y=.79, c=GOLD)
shot(37, 'menu_ar', 3, .5, .5, 1.1, 1.0, 'zoomout'); DARK.append((34, 38, .35))

# --- J. Beat your high score (b38-42)
shot(38, 'maqsum', GO_T + 0.3, .5, .42, 1.45, 1.25, 'flash'); text(38, 42, 'beatyour', .5, .83, 1, 'left'); text(39, 42, 'highscore', .5, .9, 1, 'slam')
fx(39, 'burst', y=.9); fx(39.5, 'sparkle', y=.45, len=2.4)
shot(40, "maqsum", GO_T + 1.7, .5, .5, 1.6, 1.4, "zoomin"); fx(40, "burst", y=.62)

# --- K. Fast montage (b42-46)
for i, (src, cx, cy, z, tr) in enumerate([(58, .5, .78, 1.9, 'zoomin'), (36, .5, .4, 1.4, 'glitch'), (61, .2, .7, 1.8, 'whipL'), (45, .8, .7, 1.8, 'whipL'),
                                          (66, .5, .45, 1.5, 'spin'), (49, .5, .8, 2.0, 'zoomin'), (70, .5, .5, 1.0, 'glitch'), (72, .5, .4, 1.3, 'zoomin')]):
    shot(42 + i * .5, 'maqsum', src, cx, cy, z, z * 1.1, tr)
text(43, 44, 'perfect', .5, .25, 1.1, 'slam', 'cut'); text(45, 46, 'fire', .5, .25, 1.1, 'slam', 'zoom'); fx(42, 'speed', len=2.2); fx(45, 'burst', y=.25)

# --- L. End card (b46-end)
shot(46, 'menu', 6, .5, .55, 1.6, 1.35, 'flash'); DARK.append((46, 60, .55)); BLURS.append((46, 60, 14))
text(46, 60, 'icon', .5, .25, .85, 'pop', 'none'); fx(46, 'ring', y=.25); fx(46, 'burst', y=.25); fx(46, 'flash')
text(47, 60, 'tabla', .5, .43, .8, 'slam', 'none'); text(47.5, 60, 'hero', .5, .515, .85, 'flicker', 'none')
text(48, 60, 'playfree', .5, .66, 1, 'slam', 'none'); fx(48, 'ring', y=.66, c=TEAL)
text(49, 60, 'url', .5, .745, 1, 'pop', 'none'); text(50, 60, 'phone', .5, .82, 1, 'up', 'none')
fx(48, 'sparkle', y=.5, len=6); fx(51.8, 'flash', a=.7); fx(51.8, 'burst', y=.4, n=40); fx(51.8, 'ring', y=.4)
fx(52.6, 'fadeout', len=.6)
