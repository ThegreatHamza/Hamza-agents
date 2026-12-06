"""
comic.py — comic-book animation engine for vertical shorts (1080x1920, 30 fps).

Style (from Hamza's reference video "The 2-Minute Rule"):
  dark page, bright halftone panels with thick black borders that SLAM in,
  a simple round-headed character with spiky hair, yellow caption boxes,
  white speech bubbles (Comic Neue), Bangers SFX in starbursts, speed lines,
  a grey series title under the page. No subtitles.

An episode file (episode.py) does:  from comic import *
and defines TITLE, SCRIPT and build(tl) -> list[Page].
All positions inside a panel are FRACTIONS of the panel (0..1).
Sizes are fractions of the panel WIDTH.
Times are seconds — always take them from the Timeline (tl), never guess.
"""
import math, os, re, shutil, subprocess, random
import cairo

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- colours
def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

PAGE_BG = hexc('#1B1A20')
BLACK = hexc('#111111'); WHITE = hexc('#FFFFFF')
SKY = hexc('#7FD3F7'); BLUE = hexc('#3D86EC'); GREEN = hexc('#5AD86F')
PINK = hexc('#F78FB3'); ORANGE = hexc('#F7962E'); YELLOW = hexc('#FFE14A')
RED = hexc('#E8343A'); PURPLE = hexc('#A47CF2'); TEAL = hexc('#38CDBE')
CREAM = hexc('#FFF1C9'); GREY = hexc('#8A8A93'); LIME = hexc('#B6E84A')
NAVY = hexc('#26326B'); BROWN = hexc('#A0522D'); SKIN = hexc('#F5C79A')
SKIN2 = hexc('#C98B5B'); SKIN3 = hexc('#8D5A3B'); SHIRT = hexc('#3A6FE0')
PANEL_COLORS = [SKY, GREEN, PINK, ORANGE, BLUE, PURPLE, TEAL, YELLOW]

def darker(c, k=0.82):
    return (c[0] * k, c[1] * k, c[2] * k, c[3])

def with_alpha(c, a):
    return (c[0], c[1], c[2], c[3] * a)

# ---------------------------------------------------------------- fonts
FONT_TEXT = "Comic Neue"   # bubbles, captions
FONT_SFX = "Bangers"       # SFX, big titles, footer

def ensure_fonts():
    """Install the bundled OFL fonts for fontconfig (idempotent)."""
    dst = os.path.expanduser('~/.fonts')
    os.makedirs(dst, exist_ok=True)
    changed = False
    for f in os.listdir(os.path.join(HERE, 'fonts')):
        if f.endswith('.ttf') and not os.path.exists(os.path.join(dst, f)):
            shutil.copy(os.path.join(HERE, 'fonts', f), dst)
            changed = True
    if changed:
        subprocess.run(['fc-cache', '-f'], check=False)

ensure_fonts()

def set_font(ctx, family, size, bold=True):
    ctx.select_font_face(family, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def tw(ctx, s):
    return ctx.text_extents(s).x_advance

def wrap(ctx, text, maxw):
    out = []
    for para in text.split('\n'):
        line = ''
        for w in para.split():
            cand = (line + ' ' + w).strip()
            if line and tw(ctx, cand) > maxw:
                out.append(line); line = w
            else:
                line = cand
        out.append(line)
    return out

def text_at(ctx, s, cx, base, fill=BLACK, stroke=None, lw=0, align='center', shadow=None):
    """Draw one line. align: center|left|right relative to cx. shadow=(dx,dy,color)."""
    w = tw(ctx, s)
    x = cx - w / 2 if align == 'center' else (cx if align == 'left' else cx - w)
    if shadow:
        dx, dy, sc = shadow
        ctx.move_to(x + dx, base + dy); ctx.text_path(s)
        ctx.set_source_rgba(*sc)
        if stroke: ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
        ctx.fill()
    ctx.move_to(x, base); ctx.text_path(s)
    if stroke:
        ctx.set_source_rgba(*stroke); ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgba(*fill); ctx.fill()
    ctx.new_path()

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def ease_back(x, s=1.9):
    x = clamp(x); c3 = s + 1
    return 1 + c3 * (x - 1) ** 3 + s * (x - 1) ** 2
def prog(t, t0, dur): return clamp((t - t0) / dur) if dur > 0 else (1.0 if t >= t0 else 0.0)

# ---------------------------------------------------------------- timeline
def _norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))

class Match:
    """start/end of a phrase. m.of('seconds') = start time of a word inside the phrase."""
    def __init__(self, start, end, i0, i1, tl=None):
        self.start, self.end, self.i0, self.i1, self.tl = start, end, i0, i1, tl
    def of(self, word):
        w = _norm(word)
        for i in range(self.i0, self.i1 + 1):
            if self.tl.n[i] == w: return self.tl.words[i][1]
        raise ValueError(f"'{word}' is not inside this match")
    def __repr__(self): return f"Match({self.start:.2f}-{self.end:.2f})"

class Timeline:
    """Word timings. tl.find('i will start') -> Match(start,end). Searches FORWARD
    from the previous match, so repeated words resolve in spoken order.
    tl.at(p) = start time, tl.end_of(p) = end time (each call advances).
    tl.word(i) gives (text,start,end) of word i. tl.total = video length."""
    def __init__(self, words, tail=1.6):
        self.words = [(w, float(s), float(e)) for w, s, e in words if _norm(w)]
        self.n = [_norm(w) for w, _, _ in self.words]
        self.cur = 0
        self.total = (self.words[-1][2] if self.words else 5) + tail

    def find(self, phrase, after=None):
        target = [_norm(x) for x in phrase.split() if _norm(x)]
        start_i = self.cur
        if after is not None:
            start_i = next((i for i, (_, s, _) in enumerate(self.words) if s >= after), len(self.words))
        for i in range(start_i, len(self.n) - len(target) + 1):
            if self.n[i:i + len(target)] == target:
                self.cur = i + len(target)
                return Match(self.words[i][1], self.words[i + len(target) - 1][2], i, i + len(target) - 1, self)
        near = ' '.join(self.n[start_i:start_i + 25])
        raise ValueError(f"Timeline: '{phrase}' not found after word {start_i}. Next words: {near}")

    def at(self, phrase, after=None): return self.find(phrase, after).start
    def end_of(self, phrase, after=None): return self.find(phrase, after).end
    def word(self, i): return self.words[i]

def load_words(path):
    """words.txt ('word start end|word start end|...') or words.json ([{word,start,end}] or [[w,s,e]])."""
    import json
    txt = open(path, encoding='utf-8').read().strip()
    if path.endswith('.json'):
        data = json.loads(txt)
        if isinstance(data, dict): data = data.get('words', data)
        out = []
        for d in data:
            if isinstance(d, dict):
                if d.get('type', 'word') != 'word': continue
                out.append((d.get('word') or d.get('text'), d['start'], d['end']))
            else:
                out.append(tuple(d))
        return out
    out = []
    for chunk in re.split(r'[|\n]', txt):
        p = chunk.strip().rsplit(' ', 2)
        if len(p) == 3:
            out.append((p[0], float(p[1]), float(p[2])))
    return out

def estimate_words(script, wps=2.7, start=0.3):
    """Fake timings for previews before the voice exists."""
    out, t = [], start
    for w in script.split():
        d = 1 / wps
        out.append((w, t, t + d * 0.9)); t += d
        if w[-1] in '.!?': t += 0.35
        elif w[-1] in ',:;': t += 0.15
    return out

# ---------------------------------------------------------------- halftone cache
_HT = {}
def halftone(w, h, color, spacing=16):
    key = (int(w), int(h), color, spacing)
    if key in _HT: return _HT[key]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w), int(h))
    c = cairo.Context(s)
    c.set_source_rgba(*color); c.paint()
    c.set_source_rgba(*darker(color, 0.86))
    row = 0
    y = 0.0
    while y < h + spacing:
        x = (spacing / 2) if row % 2 else 0.0
        while x < w + spacing:
            k = (x / max(w, 1) * 0.35 + y / max(h, 1) * 0.65)
            r = spacing * (0.17 + 0.09 * k)
            c.arc(x, y, r, 0, 2 * math.pi); c.fill()
            x += spacing
        y += spacing * 0.87; row += 1
    _HT[key] = s
    return s

# ---------------------------------------------------------------- base element
class El:
    """Base element. t = appear time. until = disappear time (optional).
    path = [(t, x, y), ...] keyframes (eased) to move the element.
    pop = 'pop' | 'fade' | 'none' | 'slide' entrance."""
    def __init__(self, x=0.5, y=0.5, t=0.0, until=None, path=None, pop='pop', dur=0.28):
        self.x, self.y, self.t, self.until, self.path = x, y, t, until, path
        self.pop, self.dur = pop, dur

    def visible(self, t):
        return t >= self.t - 1e-6 and (self.until is None or t < self.until)

    def pos(self, t):
        if not self.path: return self.x, self.y
        pts = [(self.t, self.x, self.y)] + list(self.path)
        if t <= pts[0][0]: return pts[0][1], pts[0][2]
        for (t0, x0, y0), (t1, x1, y1) in zip(pts, pts[1:]):
            if t <= t1:
                k = ease_in_out((t - t0) / max(t1 - t0, 1e-6))
                return lerp(x0, x1, k), lerp(y0, y1, k)
        return pts[-1][1], pts[-1][2]

    def enter(self, t):
        """returns (scale, alpha) of entrance animation."""
        p = prog(t, self.t, self.dur)
        fade_out = 1.0
        if self.until is not None:
            fade_out = 1 - prog(t, self.until - 0.15, 0.15)
        if self.pop == 'pop':
            return max(0.001, ease_back(p)), clamp(p * 3) * fade_out
        if self.pop == 'fade':
            return 1.0, ease_out(p) * fade_out
        return 1.0, fade_out

    def render(self, ctx, t, pw, ph):
        if not self.visible(t): return
        sc, al = self.enter(t)
        x, y = self.pos(t)
        cx, cy = x * pw, y * ph
        ctx.save()
        if self.pop == 'slide':
            ctx.translate(-(1 - ease_out(prog(t, self.t, self.dur))) * pw * 0.6, 0)
        ctx.translate(cx, cy); ctx.scale(sc, sc); ctx.translate(-cx, -cy)
        if al < 0.999:
            ctx.push_group(); self.draw(ctx, t, pw, ph, cx, cy); ctx.pop_group_to_source(); ctx.paint_with_alpha(al)
        else:
            self.draw(ctx, t, pw, ph, cx, cy)
        ctx.restore()

    def draw(self, ctx, t, pw, ph, cx, cy):
        raise NotImplementedError

def _lw(s): return max(3.0, s)

def _stroke_fill(ctx, fill, lw, stroke=BLACK):
    ctx.set_source_rgba(*fill); ctx.fill_preserve()
    ctx.set_source_rgba(*stroke); ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()

def _rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

# ---------------------------------------------------------------- text elements
class Caption(El):
    """Yellow narration box in a panel corner. corner: tl | tr | bl | br."""
    def __init__(self, text, t=0.0, corner='tl', size=None, color=YELLOW, **kw):
        super().__init__(0, 0, t, pop=kw.pop('pop', 'slide'), dur=kw.pop('dur', 0.22), **kw)
        self.text, self.corner, self.size, self.color = text.upper(), corner, size, color
    def draw(self, ctx, t, pw, ph, cx, cy):
        fs = self.size * pw if self.size else clamp(0.066 * pw, 34, 50)
        set_font(ctx, FONT_TEXT, fs)
        while tw(ctx, self.text) > pw - 70 and fs > 16:
            fs -= 1; set_font(ctx, FONT_TEXT, fs)
        w = tw(ctx, self.text) + fs * 0.9; h = fs * 1.45; m = 16
        x = m if self.corner in ('tl', 'bl') else pw - m - w
        y = m if self.corner in ('tl', 'tr') else ph - m - h
        ctx.rectangle(x, y, w, h); _stroke_fill(ctx, self.color, _lw(fs * 0.11))
        text_at(ctx, self.text, x + w / 2, y + h * 0.72, BLACK)

class Bubble(El):
    """Speech bubble centred at (x,y); tail points to (tx,ty). kind: speech|thought|shout."""
    def __init__(self, text, x, y, t=0.0, tail=None, kind='speech', maxw=0.6, size=None, **kw):
        super().__init__(x, y, t, **kw)
        self.text, self.tail, self.kind, self.maxw, self.size = text, tail, kind, maxw, size
    def draw(self, ctx, t, pw, ph, cx, cy):
        fs = self.size * pw if self.size else clamp(0.07 * pw, 34, 56)
        set_font(ctx, FONT_TEXT, fs)
        lines = wrap(ctx, self.text, self.maxw * pw)
        bw = max(tw(ctx, l) for l in lines); lh = fs * 1.12; bh = lh * len(lines)
        rx, ry = bw / 2 * 1.22 + fs * 0.6, bh / 2 * 1.3 + fs * 0.55
        lw = _lw(fs * 0.12)
        shapes = []
        if self.tail and self.kind != 'thought':
            tx, ty = self.tail[0] * pw, self.tail[1] * ph
            ang = math.atan2(ty - cy, tx - cx)
            bx, by = cx + math.cos(ang) * rx * 0.75, cy + math.sin(ang) * ry * 0.75
            px, py = -math.sin(ang), math.cos(ang); bwid = min(rx, ry) * 0.28
            def tail_path():
                ctx.move_to(bx + px * bwid, by + py * bwid); ctx.line_to(tx, ty)
                ctx.line_to(bx - px * bwid, by - py * bwid); ctx.close_path()
            shapes.append(tail_path)
        def body():
            if self.kind == 'shout':
                n = 22
                for i in range(n * 2):
                    a = i / (n * 2) * 2 * math.pi
                    k = 1.18 if i % 2 == 0 else 0.98
                    (ctx.move_to if i == 0 else ctx.line_to)(cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k)
                ctx.close_path()
            else:
                ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        shapes.append(body)
        if self.kind == 'thought' and self.tail:
            tx, ty = self.tail[0] * pw, self.tail[1] * ph
            for k, r in ((0.55, 0.16), (0.78, 0.1), (0.95, 0.06)):
                px_, py_ = lerp(cx, tx, k), lerp(cy + ry * 0.6, ty, k)
                rr = min(rx, ry) * r
                shapes.append(lambda px_=px_, py_=py_, rr=rr: (ctx.new_sub_path(), ctx.arc(px_, py_, rr, 0, 2 * math.pi)))
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        for sh in shapes:  # double-width outline then fill = clean union outline
            sh(); ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw * 2); ctx.stroke()
        for sh in shapes:
            sh(); ctx.set_source_rgba(*WHITE); ctx.fill()
        set_font(ctx, FONT_TEXT, fs)
        y0 = cy - bh / 2 + fs * 0.85
        for i, l in enumerate(lines):
            text_at(ctx, l, cx, y0 + i * lh, BLACK)

class Text(El):
    """Plain text. font: 'comic' or 'sfx'. size = fraction of panel width."""
    def __init__(self, text, x, y, t=0.0, size=0.07, font='comic', color=BLACK, stroke=None,
                 align='center', rot=0, maxw=0.9, **kw):
        super().__init__(x, y, t, **kw)
        self.text, self.size, self.font, self.color, self.stroke = text, size, font, color, stroke
        self.align, self.rot, self.maxw = align, rot, maxw
    def draw(self, ctx, t, pw, ph, cx, cy):
        fs = self.size * pw
        set_font(ctx, FONT_SFX if self.font == 'sfx' else FONT_TEXT, fs)
        lines = wrap(ctx, self.text, self.maxw * pw)
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(self.rot))
        for i, l in enumerate(lines):
            text_at(ctx, l, 0, (i - (len(lines) - 1) / 2) * fs * 1.1 + fs * 0.35, self.color,
                    self.stroke, fs * 0.12 if self.stroke else 0, self.align)
        ctx.restore()

class BigText(El):
    """Huge Bangers headline. lines pop one by one at times[i] (defaults to t)."""
    def __init__(self, lines, x=0.5, y=0.3, t=0.0, times=None, size=0.15, color=YELLOW, rot=-4, **kw):
        super().__init__(x, y, t, pop='none', **kw)
        self.lines = [l.upper() for l in lines]
        self.times = times or [t] * len(lines)
        self.size, self.color, self.rot = size, color, rot
    def draw(self, ctx, t, pw, ph, cx, cy):
        fs = self.size * pw
        set_font(ctx, FONT_SFX, fs)
        mx = max(tw(ctx, l) for l in self.lines)
        if mx > pw * 0.9: fs *= pw * 0.9 / mx; set_font(ctx, FONT_SFX, fs)
        n = len(self.lines)
        for i, (l, ti) in enumerate(zip(self.lines, self.times)):
            if t < ti: continue
            sc = ease_back(prog(t, ti, 0.3), 2.4)
            ly = cy + (i - (n - 1) / 2) * fs * 1.05
            ctx.save(); ctx.translate(cx, ly); ctx.rotate(math.radians(self.rot)); ctx.scale(sc, sc)
            text_at(ctx, l, 0, fs * 0.36, self.color, BLACK, fs * 0.1, shadow=(fs * 0.05, fs * 0.06, BLACK))
            ctx.restore()

class Sfx(El):
    """Comic sound-effect word inside a starburst (burst=False for just the word)."""
    def __init__(self, text, x, y, t=0.0, size=0.14, burst=True, burst_color=RED, color=YELLOW,
                 rot=-8, points=12, **kw):
        super().__init__(x, y, t, **kw)
        self.text, self.size, self.burst, self.bc, self.color = text.upper(), size, burst, burst_color, color
        self.rot, self.points = rot, points
    def draw(self, ctx, t, pw, ph, cx, cy):
        fs = self.size * pw
        set_font(ctx, FONT_SFX, fs)
        wob = math.sin((t - self.t) * 9) * 2 * (1 - prog(t, self.t, 0.8))
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(self.rot + wob))
        R = max(tw(ctx, self.text) * 0.72, fs * 0.95)
        fit = min(1.0, (0.46 * ph) / (R * 0.95), (0.48 * pw) / (R * 1.1))
        if fit < 1.0:
            fs *= fit; R *= fit; set_font(ctx, FONT_SFX, fs)
        if self.burst:
            n = self.points
            rnd = random.Random(hash(self.text) & 0xffff)
            for i in range(n * 2):
                a = i / (n * 2) * 2 * math.pi
                k = (1.0 + rnd.uniform(-0.05, 0.12)) if i % 2 == 0 else 0.68
                (ctx.move_to if i == 0 else ctx.line_to)(math.cos(a) * R * k, math.sin(a) * R * k * 0.82)
            ctx.close_path(); _stroke_fill(ctx, self.bc, _lw(fs * 0.07))
        text_at(ctx, self.text, 0, fs * 0.36, self.color, BLACK, fs * 0.1, shadow=(fs * 0.05, fs * 0.06, BLACK))
        ctx.restore()

class SpeedLines(El):
    """White streaks streaming across the panel (energy / speed)."""
    def __init__(self, t=0.0, count=22, color=None, direction='left', **kw):
        super().__init__(0.5, 0.5, t, pop='fade', **kw)
        self.count, self.color, self.direction = count, color or with_alpha(WHITE, 0.75), direction
    def draw(self, ctx, t, pw, ph, cx, cy):
        rnd = random.Random(7)
        ctx.set_source_rgba(*self.color); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(self.count):
            y = rnd.uniform(0.03, 0.97) * ph; ln = rnd.uniform(0.12, 0.3) * pw
            sp = rnd.uniform(0.9, 1.6) * pw; off = rnd.uniform(0, pw * 2)
            x = (off - (t - self.t) * sp) % (pw * 1.6) - ln * 0.5
            if self.direction == 'right': x = pw - x
            ctx.set_line_width(rnd.uniform(3, 6))
            ctx.move_to(x, y); ctx.line_to(x + ln, y); ctx.stroke()

# ---------------------------------------------------------------- marks
class Strike(El):
    """Red line drawn on from (x,y) to (x2,y2) — cross things out."""
    def __init__(self, x, y, x2, y2, t=0.0, color=RED, width=0.022, **kw):
        super().__init__(x, y, t, pop='none', **kw)
        self.x2, self.y2, self.color, self.width = x2, y2, color, width
    def draw(self, ctx, t, pw, ph, cx, cy):
        k = ease_out(prog(t, self.t, 0.25))
        ctx.set_source_rgba(*self.color); ctx.set_line_width(self.width * pw); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(cx, cy); ctx.line_to(lerp(cx, self.x2 * pw, k), lerp(cy, self.y2 * ph, k)); ctx.stroke()

class Mark(El):
    """'check' (green tick) or 'cross' (red X), drawn on. size = fraction of pw."""
    def __init__(self, kind, x, y, t=0.0, size=0.12, **kw):
        super().__init__(x, y, t, pop='none', **kw)
        self.kind, self.size = kind, size
    def draw(self, ctx, t, pw, ph, cx, cy):
        s = self.size * pw; k = ease_out(prog(t, self.t, 0.3))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        if self.kind == 'check':
            pts = [(-0.45, 0.0), (-0.12, 0.35), (0.5, -0.4)]; col = hexc('#22B14C')
        else:
            pts = None; col = RED
        for lw, c in ((s * 0.26, BLACK), (s * 0.16, col)):
            ctx.set_source_rgba(*c); ctx.set_line_width(lw)
            if pts:
                segs = [(pts[0], pts[1]), (pts[1], pts[2])]
                tot = k * 2
                for j, (a, b) in enumerate(segs):
                    kk = clamp(tot - j)
                    if kk <= 0: continue
                    ctx.move_to(cx + a[0] * s, cy + a[1] * s)
                    ctx.line_to(cx + lerp(a[0], b[0], kk) * s, cy + lerp(a[1], b[1], kk) * s)
                ctx.stroke()
            else:
                k1, k2 = clamp(k * 2), clamp(k * 2 - 1)
                ctx.move_to(cx - 0.4 * s, cy - 0.4 * s); ctx.line_to(cx + lerp(-0.4, 0.4, k1) * s, cy + lerp(-0.4, 0.4, k1) * s)
                if k2 > 0:
                    ctx.move_to(cx + 0.4 * s, cy - 0.4 * s); ctx.line_to(cx + lerp(0.4, -0.4, k2) * s, cy + lerp(-0.4, 0.4, k2) * s)
                ctx.stroke()

class Arrow(El):
    """Thick comic arrow drawn from (x,y) to (x2,y2). bend bows the line."""
    def __init__(self, x, y, x2, y2, t=0.0, color=BLACK, width=0.018, bend=0.0, dur=0.35, **kw):
        super().__init__(x, y, t, pop='none', dur=dur, **kw)
        self.x2, self.y2, self.color, self.width, self.bend = x2, y2, color, width, bend
    def draw(self, ctx, t, pw, ph, cx, cy):
        k = ease_out(prog(t, self.t, self.dur)); x2, y2 = self.x2 * pw, self.y2 * ph
        mx, my = (cx + x2) / 2 - (y2 - cy) * self.bend, (cy + y2) / 2 + (x2 - cx) * self.bend
        pts = []
        for i in range(31):
            u = i / 30 * k
            pts.append(((1 - u) ** 2 * cx + 2 * (1 - u) * u * mx + u * u * x2, (1 - u) ** 2 * cy + 2 * (1 - u) * u * my + u * u * y2))
        lw = self.width * pw
        ctx.set_source_rgba(*self.color); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.stroke()
        if k > 0.05:
            (ax, ay), (bx, by) = pts[-2], pts[-1]; a = math.atan2(by - ay, bx - ax); hl = lw * 3
            ctx.move_to(bx + math.cos(a) * lw, by + math.sin(a) * lw)
            ctx.line_to(bx + math.cos(a + 2.5) * hl, by + math.sin(a + 2.5) * hl)
            ctx.line_to(bx + math.cos(a - 2.5) * hl, by + math.sin(a - 2.5) * hl); ctx.close_path(); ctx.fill()

# ---------------------------------------------------------------- data widgets
class Timer(El):
    """Countdown clock. Red wedge grows from t to t_end; shows sec_from→sec_to."""
    def __init__(self, x, y, t=0.0, t_end=None, sec_from=120, sec_to=0, size=0.32, **kw):
        super().__init__(x, y, t, **kw)
        self.t_end, self.a, self.b, self.size = t_end or t + 3, sec_from, sec_to, size
    def draw(self, ctx, t, pw, ph, cx, cy):
        r = self.size * pw / 2; k = prog(t, self.t, self.t_end - self.t)
        ctx.arc(cx, cy, r, 0, 2 * math.pi); _stroke_fill(ctx, WHITE, _lw(r * 0.07))
        if k > 0:
            ctx.move_to(cx, cy); ctx.arc(cx, cy, r * 0.93, -math.pi / 2, -math.pi / 2 + 2 * math.pi * k * 0.999)
            ctx.close_path(); ctx.set_source_rgba(*with_alpha(RED, 0.85)); ctx.fill()
        sec = int(round(lerp(self.a, self.b, k)))
        set_font(ctx, FONT_SFX, r * 0.62)
        text_at(ctx, f"{sec // 60}:{sec % 60:02d}", cx, cy + r * 0.22, BLACK)

class Counter(El):
    """Number rolling from v0 to v1 between t and t_end. Bangers, stroked."""
    def __init__(self, x, y, t=0.0, t_end=None, v0=0, v1=100, prefix='', suffix='', decimals=0,
                 size=0.18, color=YELLOW, **kw):
        super().__init__(x, y, t, **kw)
        self.t_end, self.v0, self.v1 = t_end or t + 1.2, v0, v1
        self.prefix, self.suffix, self.dec, self.size, self.color = prefix, suffix, decimals, size, color
    def draw(self, ctx, t, pw, ph, cx, cy):
        v = lerp(self.v0, self.v1, ease_out(prog(t, self.t, self.t_end - self.t)))
        s = f"{self.prefix}{v:,.{self.dec}f}{self.suffix}"
        fs = self.size * pw; set_font(ctx, FONT_SFX, fs)
        text_at(ctx, s, cx, cy + fs * 0.36, self.color, BLACK, fs * 0.1, shadow=(fs * 0.05, fs * 0.06, BLACK))

class Bars(El):
    """Bar chart standing on baseline y. values relative; bars grow one after another."""
    def __init__(self, x, y, values, t=0.0, w=0.7, h=0.4, colors=None, labels=None, stagger=0.15, **kw):
        super().__init__(x, y, t, pop='none', **kw)
        self.values, self.w, self.h, self.colors, self.labels, self.stagger = values, w, h, colors, labels, stagger
    def draw(self, ctx, t, pw, ph, cx, cy):
        n = len(self.values); W_ = self.w * pw; gap = W_ * 0.08; bw = (W_ - gap * (n - 1)) / n
        mx = max(self.values); x0 = cx - W_ / 2
        for i, v in enumerate(self.values):
            k = ease_back(prog(t, self.t + i * self.stagger, 0.4), 1.2)
            bh = v / mx * self.h * ph * k
            col = (self.colors or PANEL_COLORS)[i % len(self.colors or PANEL_COLORS)]
            ctx.rectangle(x0 + i * (bw + gap), cy - bh, bw, bh); _stroke_fill(ctx, col, _lw(pw * 0.008))
            if self.labels and k > 0.2:
                set_font(ctx, FONT_TEXT, min(bw * 0.32, pw * 0.05))
                text_at(ctx, self.labels[i], x0 + i * (bw + gap) + bw / 2, cy + pw * 0.06, BLACK)
        ctx.move_to(x0 - 10, cy); ctx.line_to(x0 + W_ + 10, cy)
        ctx.set_source_rgba(*BLACK); ctx.set_line_width(_lw(pw * 0.01)); ctx.stroke()

class Checklist(El):
    """Lines of text with tick boxes; item i appears at times[i] and gets ticked at ticks[i]."""
    def __init__(self, items, x, y, times, ticks=None, size=0.06, gap=1.9, **kw):
        super().__init__(x, y, times[0], pop='none', **kw)
        self.items, self.times, self.ticks, self.size, self.gap = items, times, ticks, size, gap
    def draw(self, ctx, t, pw, ph, cx, cy):
        fs = self.size * pw
        for i, (it, ti) in enumerate(zip(self.items, self.times)):
            if t < ti: continue
            k = ease_out(prog(t, ti, 0.25)); y = cy + i * fs * self.gap
            ctx.save(); ctx.translate((1 - k) * -pw * 0.3, 0)
            b = fs * 1.05
            ctx.rectangle(cx, y - b * 0.8, b, b); _stroke_fill(ctx, WHITE, _lw(fs * 0.1))
            set_font(ctx, FONT_TEXT, fs); text_at(ctx, it, cx + b * 1.4, y, BLACK, align='left')
            if self.ticks and i < len(self.ticks) and self.ticks[i] is not None and t >= self.ticks[i]:
                Mark('check', 0, 0, self.ticks[i], size=b / pw * 1.2).draw(ctx, t, pw, ph, cx + b * 0.55, y - b * 0.3)
            ctx.restore()

# ---------------------------------------------------------------- character
class Character(El):
    """Round-headed comic person. (x,y) = bottom centre of the body (y=1.0 sits on panel bottom).
    size 1.0 -> head radius = 0.1 * panel width.
    expr: happy | neutral | tired | shock | sad | angry | excited | thinking | smug | wink
    exprs=[(time, expr), ...] changes the face later. hair: spiky | flat | bun | curly | bald | hijab
    hold: None | 'phone' | 'laptop' | 'coffee' | 'money'. sweat / zzz: start time or True.
    shake=(t0,t1) trembles. talk=[(t0,t1),...] moves the mouth while speaking."""
    def __init__(self, x=0.5, y=1.0, t=0.0, size=1.0, expr='happy', exprs=None, hair='spiky',
                 hair_color=BLACK, skin=SKIN, shirt=SHIRT, look=0.0, hold=None, sweat=None, zzz=None,
                 shake=None, talk=None, flip=False, **kw):
        kw.setdefault('pop', 'none')
        super().__init__(x, y, t, **kw)
        self.size, self.expr, self.exprs, self.hair, self.hc = size, expr, exprs or [], hair, hair_color
        self.skin, self.shirt, self.look, self.hold = skin, shirt, look, hold
        self.sweat, self.zzz, self.shake, self.talk, self.flip = sweat, zzz, shake, talk or [], flip

    def cur_expr(self, t):
        e = self.expr
        for ti, ex in self.exprs:
            if t >= ti: e = ex
        return e

    def draw(self, ctx, t, pw, ph, cx, cy):
        r = 0.1 * pw * self.size
        lw = _lw(r * 0.075)
        if self.shake and self.shake[0] <= t < self.shake[1]:
            cx += math.sin(t * 70) * r * 0.06
        cy += math.sin((t - self.t) * 2.4) * r * 0.025  # breathing
        e = self.cur_expr(t)
        # body
        bw = 1.25 * r
        ctx.move_to(cx - bw, cy + r); ctx.line_to(cx - bw, cy - 0.9 * r)
        ctx.curve_to(cx - bw, cy - 1.75 * r, cx - 0.6 * r, cy - 2.05 * r, cx, cy - 2.05 * r)
        ctx.curve_to(cx + 0.6 * r, cy - 2.05 * r, cx + bw, cy - 1.75 * r, cx + bw, cy - 0.9 * r)
        ctx.line_to(cx + bw, cy + r); _stroke_fill(ctx, self.shirt, lw)
        hx, hy = cx, cy - 2.75 * r
        if self.hair == 'hijab':
            ctx.move_to(hx - 1.22 * r, hy + 0.1 * r)
            ctx.arc(hx, hy + 0.05 * r, 1.22 * r, math.pi, 2 * math.pi)
            ctx.curve_to(hx + 1.25 * r, hy + 0.9 * r, hx + 1.4 * r, hy + 1.25 * r, hx + 1.35 * r, hy + 1.55 * r)
            ctx.curve_to(hx + 0.5 * r, hy + 1.75 * r, hx - 0.5 * r, hy + 1.75 * r, hx - 1.35 * r, hy + 1.55 * r)
            ctx.curve_to(hx - 1.4 * r, hy + 1.25 * r, hx - 1.25 * r, hy + 0.9 * r, hx - 1.22 * r, hy + 0.1 * r)
            ctx.close_path(); _stroke_fill(ctx, self.hc, lw)
        if self.hair == 'bun':
            ctx.arc(hx, hy - 1.05 * r, 0.42 * r, 0, 2 * math.pi); _stroke_fill(ctx, self.hc, lw)
        fr = r * (0.86 if self.hair == 'hijab' else 1.0)
        ctx.arc(hx, hy + (0.08 * r if self.hair == 'hijab' else 0), fr, 0, 2 * math.pi); _stroke_fill(ctx, self.skin, lw)
        self._hair(ctx, hx, hy, r, lw)
        self._face(ctx, t, e, hx, hy, r, lw)
        if self.hold: self._hold(ctx, hx, hy, cx, cy, r, lw)
        if self.sweat is not None and t >= (self.t if self.sweat is True else self.sweat):
            dt = t - (self.t if self.sweat is True else self.sweat)
            for i, (dx, dy) in enumerate(((1.05, -0.55), (-1.1, -0.35))):
                yy = hy + dy * r + ((dt * 0.6 + i * 0.5) % 1) * r * 0.5
                ctx.move_to(hx + dx * r, yy - 0.22 * r)
                ctx.curve_to(hx + dx * r + 0.13 * r, yy, hx + dx * r + 0.1 * r, yy + 0.12 * r, hx + dx * r, yy + 0.12 * r)
                ctx.curve_to(hx + dx * r - 0.1 * r, yy + 0.12 * r, hx + dx * r - 0.13 * r, yy, hx + dx * r, yy - 0.22 * r)
                _stroke_fill(ctx, hexc('#7FD3F7'), lw * 0.6)
        if self.zzz is not None and t >= (self.t if self.zzz is True else self.zzz):
            set_font(ctx, FONT_SFX, r * 0.7)
            for i in range(3):
                ph_ = ((t * 0.7) + i / 3) % 1
                text_at(ctx, 'Z', hx + r * (0.9 + ph_ * 0.9), hy - r * (0.6 + ph_ * 1.2), with_alpha(NAVY, 1 - ph_ * 0.7),
                        WHITE, r * 0.08)

    def _hair(self, ctx, hx, hy, r, lw):
        c = self.hc
        if self.hair in ('bald', 'hijab'): return
        if self.hair == 'spiky':
            spikes = [(-1.02, 0.15), (-1.15, -0.55), (-0.62, -0.75), (-0.45, -1.42), (-0.1, -0.98), (0.28, -1.5),
                      (0.45, -0.98), (0.98, -1.15), (0.85, -0.6), (1.18, -0.42), (1.0, 0.0)]
            ctx.move_to(hx - 1.0 * r, hy + 0.1 * r)
            for dx, dy in spikes: ctx.line_to(hx + dx * r, hy + dy * r)
            ctx.curve_to(hx + 0.75 * r, hy - 0.25 * r, hx + 0.35 * r, hy - 0.42 * r, hx - 0.05 * r, hy - 0.35 * r)
            ctx.line_to(hx - 0.35 * r, hy - 0.5 * r); ctx.line_to(hx - 0.55 * r, hy - 0.3 * r)
            ctx.curve_to(hx - 0.8 * r, hy - 0.2 * r, hx - 0.95 * r, hy, hx - 1.0 * r, hy + 0.1 * r)
            _stroke_fill(ctx, c, lw, c)
        elif self.hair in ('flat', 'bun'):
            ctx.arc(hx, hy, r * 1.03, math.pi * 1.0, math.pi * 2.0)
            ctx.curve_to(hx + 0.9 * r, hy - 0.55 * r, hx + 0.2 * r, hy - 0.45 * r, hx - 0.2 * r, hy - 0.62 * r)
            ctx.curve_to(hx - 0.6 * r, hy - 0.4 * r, hx - 0.95 * r, hy - 0.3 * r, hx - 1.03 * r, hy)
            _stroke_fill(ctx, c, lw, c)
        elif self.hair == 'curly':
            for a in range(0, 181, 22):
                ang = math.radians(180 + a)
                ctx.new_sub_path(); ctx.arc(hx + math.cos(ang) * r * 0.92, hy + math.sin(ang) * r * 0.85 - 0.08 * r, r * 0.33, 0, 2 * math.pi)
            _stroke_fill(ctx, c, lw * 0.5, c)

    def _face(self, ctx, t, e, hx, hy, r, lw):
        lk = self.look * r * 0.18 * (-1 if self.flip else 1)
        ex, ey = 0.36 * r, hy + 0.08 * r
        ctx.set_source_rgba(*BLACK); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(lw)
        talking = any(a <= t < b for a, b in self.talk) and int(t * 9) % 2 == 0
        def dots(rad=0.1):
            for s in (-1, 1):
                ctx.arc(hx + s * ex + lk, ey, rad * r, 0, 2 * math.pi); ctx.fill()
        def mouth_arc(cyo, rad, a0, a1):
            ctx.arc(hx + lk * 0.5, hy + cyo * r, rad * r, a0, a1); ctx.stroke()
        def open_mouth(w, h, col=hexc('#C0392B')):
            ctx.save(); ctx.translate(hx + lk * 0.5, hy + 0.5 * r); ctx.scale(w * r, h * r); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
            _stroke_fill(ctx, col, lw * 0.8)
        if e in ('happy', 'excited', 'smug', 'wink'):
            if e == 'wink':
                ctx.arc(hx - ex + lk, ey, 0.1 * r, 0, 2 * math.pi); ctx.fill()
                ctx.move_to(hx + ex - 0.14 * r, ey); ctx.line_to(hx + ex + 0.14 * r, ey); ctx.stroke()
            else:
                dots()
            if e == 'excited' or talking:
                ctx.new_path(); ctx.arc(hx + lk * 0.5, hy + 0.3 * r, 0.36 * r, 0, math.pi); ctx.close_path()
                _stroke_fill(ctx, hexc('#C0392B'), lw * 0.8)
            elif e == 'smug':
                ctx.move_to(hx - 0.25 * r, hy + 0.45 * r)
                ctx.curve_to(hx, hy + 0.55 * r, hx + 0.3 * r, hy + 0.45 * r, hx + 0.4 * r, hy + 0.28 * r); ctx.stroke()
                ctx.move_to(hx + ex - 0.18 * r, ey - 0.3 * r); ctx.line_to(hx + ex + 0.18 * r, ey - 0.38 * r); ctx.stroke()
            else:
                mouth_arc(0.12, 0.4, math.radians(25), math.radians(155))
        elif e == 'neutral' or e == 'thinking':
            if e == 'thinking':
                for s in (-1, 1):
                    ctx.arc(hx + s * ex + 0.06 * r, ey - 0.1 * r, 0.1 * r, 0, 2 * math.pi); ctx.fill()
                ctx.move_to(hx - 0.1 * r, hy + 0.5 * r); ctx.line_to(hx + 0.25 * r, hy + 0.45 * r); ctx.stroke()
            else:
                dots()
                if talking: open_mouth(0.18, 0.12)
                else:
                    ctx.move_to(hx - 0.25 * r + lk * 0.5, hy + 0.5 * r); ctx.line_to(hx + 0.25 * r + lk * 0.5, hy + 0.48 * r); ctx.stroke()
        elif e == 'tired':
            for s in (-1, 1):
                ctx.move_to(hx + s * ex - 0.16 * r, ey); ctx.line_to(hx + s * ex + 0.16 * r, ey); ctx.stroke()
            open_mouth(0.11, 0.14)
        elif e == 'sad':
            dots()
            for s in (-1, 1):
                ctx.move_to(hx + s * (ex - 0.18 * r), ey - 0.3 * r); ctx.line_to(hx + s * (ex + 0.15 * r), ey - 0.2 * r); ctx.stroke()
            mouth_arc(0.75, 0.3, math.radians(210), math.radians(330))
        elif e == 'angry':
            dots()
            for s in (-1, 1):
                ctx.move_to(hx + s * (ex - 0.2 * r), ey - 0.18 * r); ctx.line_to(hx + s * (ex + 0.2 * r), ey - 0.36 * r); ctx.stroke()
            mouth_arc(0.75, 0.3, math.radians(210), math.radians(330))
        elif e == 'shock':
            for s in (-1, 1):
                ctx.arc(hx + s * ex, ey - 0.05 * r, 0.2 * r, 0, 2 * math.pi); _stroke_fill(ctx, WHITE, lw * 0.7)
                ctx.arc(hx + s * ex + lk * 0.4, ey - 0.03 * r, 0.07 * r, 0, 2 * math.pi); ctx.set_source_rgba(*BLACK); ctx.fill()
            open_mouth(0.17, 0.2)
        ctx.new_path()

    def _hold(self, ctx, hx, hy, cx, cy, r, lw):
        h = self.hold
        if h == 'phone':
            ctx.save(); ctx.translate(hx + 1.25 * r, hy + 0.2 * r); ctx.rotate(0.2)
            _rrect(ctx, -0.32 * r, -0.6 * r, 0.64 * r, 1.15 * r, 0.1 * r); _stroke_fill(ctx, hexc('#555A66'), lw)
            ctx.rectangle(-0.22 * r, -0.48 * r, 0.44 * r, 0.88 * r); ctx.set_source_rgba(*hexc('#A8E6FF')); ctx.fill()
            ctx.restore()
        elif h == 'laptop':
            ctx.save(); ctx.translate(cx, cy - 0.55 * r)
            _rrect(ctx, -1.05 * r, -0.95 * r, 2.1 * r, 1.0 * r, 0.08 * r); _stroke_fill(ctx, hexc('#9AA3B2'), lw)
            ctx.rectangle(-1.3 * r, 0.02 * r, 2.6 * r, 0.22 * r); _stroke_fill(ctx, hexc('#C9CFD8'), lw)
            ctx.arc(0, -0.45 * r, 0.12 * r, 0, 2 * math.pi); ctx.set_source_rgba(*WHITE); ctx.fill()
            ctx.restore()
        elif h == 'coffee':
            ctx.save(); ctx.translate(cx + 0.95 * r, cy - 1.0 * r)
            ctx.rectangle(-0.3 * r, -0.4 * r, 0.6 * r, 0.75 * r); _stroke_fill(ctx, WHITE, lw)
            ctx.arc(0.38 * r, -0.05 * r, 0.17 * r, -math.pi / 2, math.pi / 2); ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw); ctx.stroke()
            ctx.restore()
        elif h == 'money':
            ctx.save(); ctx.translate(cx + 0.95 * r, cy - 1.05 * r); ctx.rotate(-0.25)
            for i in range(3):
                ctx.rectangle(-0.55 * r, -0.3 * r - i * 0.12 * r, 1.1 * r, 0.55 * r); _stroke_fill(ctx, hexc('#6FCF5B'), lw * 0.7)
            set_font(ctx, FONT_SFX, 0.42 * r); text_at(ctx, '$', 0, 0.08 * r - 0.24 * r, hexc('#1E7A2E'))
            ctx.restore()

# ---------------------------------------------------------------- icons / props
class Icon(El):
    """Flat comic prop. size = width as fraction of panel width.
    kinds: laptop phone desk calendar coin cash robot gear chart_up chart_down envelope bell
           lightbulb rocket flag trophy cart chat doc clock bolt store flow brain hourglass target
    extra kw: text (laptop/phone/doc/calendar), header (calendar), label (under icon),
              type_t=(t0,t1) types `text` on laptop, labels=[...] for 'flow', color, badge (envelope/bell)."""
    def __init__(self, kind, x, y, t=0.0, size=0.3, color=None, text=None, header=None, label=None,
                 type_t=None, labels=None, badge=None, rot=0, **kw):
        super().__init__(x, y, t, **kw)
        self.kind, self.size, self.color, self.text, self.header = kind, size, color, text, header
        self.label, self.type_t, self.labels, self.badge, self.rot = label, type_t, labels, badge, rot

    def draw(self, ctx, t, pw, ph, cx, cy):
        s = self.size * pw; lw = _lw(s * 0.03)
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(self.rot))
        getattr(self, '_' + self.kind)(ctx, t, s, lw)
        ctx.restore()
        if self.label:
            set_font(ctx, FONT_SFX, max(26, s * 0.18))
            text_at(ctx, self.label.upper(), cx, cy + s * 0.62, BLACK, WHITE, s * 0.03)
        ctx.new_path()

    def _typed(self, t):
        if not self.text: return ''
        if not self.type_t: return self.text
        k = prog(t, self.type_t[0], self.type_t[1] - self.type_t[0])
        return self.text[:int(len(self.text) * k)] + ('|' if int(t * 3) % 2 == 0 or k < 1 else '')

    def _laptop(self, ctx, t, s, lw):
        _rrect(ctx, -0.45 * s, -0.36 * s, 0.9 * s, 0.6 * s, 0.03 * s); _stroke_fill(ctx, hexc('#5B6474'), lw)
        ctx.rectangle(-0.4 * s, -0.31 * s, 0.8 * s, 0.5 * s); _stroke_fill(ctx, WHITE, lw * 0.6)
        ctx.move_to(-0.55 * s, 0.24 * s); ctx.line_to(0.55 * s, 0.24 * s); ctx.line_to(0.5 * s, 0.32 * s); ctx.line_to(-0.5 * s, 0.32 * s)
        ctx.close_path(); _stroke_fill(ctx, hexc('#9AA3B2'), lw)
        if self.text:
            set_font(ctx, FONT_TEXT, s * 0.07)
            for i, l in enumerate(wrap(ctx, self._typed(t), 0.7 * s)[:5]):
                text_at(ctx, l, -0.36 * s, -0.2 * s + i * s * 0.085, BLACK, align='left')

    def _phone(self, ctx, t, s, lw):
        _rrect(ctx, -0.27 * s, -0.5 * s, 0.54 * s, 1.0 * s, 0.07 * s); _stroke_fill(ctx, hexc('#2B2F38'), lw)
        ctx.rectangle(-0.22 * s, -0.42 * s, 0.44 * s, 0.82 * s); ctx.set_source_rgba(*hexc('#A8E6FF')); ctx.fill()
        if self.text:
            set_font(ctx, FONT_TEXT, s * 0.075)
            ls = wrap(ctx, self.text, 0.34 * s)[:4]
            _rrect(ctx, -0.21 * s, -0.34 * s, 0.42 * s, (0.06 + 0.085 * len(ls)) * s, 0.04 * s); _stroke_fill(ctx, WHITE, lw * 0.5)
            for i, l in enumerate(ls):
                text_at(ctx, l, 0, -0.25 * s + i * s * 0.085, BLACK)

    def _desk(self, ctx, t, s, lw):
        ctx.rectangle(-0.5 * s, -0.12 * s, s, 0.16 * s); _stroke_fill(ctx, hexc('#9B4E2C'), lw)
        ctx.rectangle(-0.56 * s, 0.04 * s, 1.12 * s, 0.12 * s); _stroke_fill(ctx, hexc('#B85C3A'), lw)

    def _calendar(self, ctx, t, s, lw):
        ctx.rectangle(-0.4 * s, -0.4 * s, 0.8 * s, 0.8 * s); _stroke_fill(ctx, WHITE, lw)
        ctx.rectangle(-0.4 * s, -0.4 * s, 0.8 * s, 0.24 * s); _stroke_fill(ctx, self.color or RED, lw)
        set_font(ctx, FONT_SFX, s * 0.16); text_at(ctx, (self.header or 'DUE').upper(), 0, -0.22 * s, WHITE)
        if self.text:
            set_font(ctx, FONT_SFX, s * 0.2)
            fs = s * 0.2
            while tw(ctx, self.text.upper()) > 0.7 * s: fs *= 0.92; set_font(ctx, FONT_SFX, fs)
            text_at(ctx, self.text.upper(), 0, 0.12 * s, BLACK)

    def _coin(self, ctx, t, s, lw):
        sq = abs(math.cos((t - self.t) * 3))  # spin
        ctx.save(); ctx.scale(max(0.15, sq), 1)
        ctx.arc(0, 0, 0.45 * s, 0, 2 * math.pi); _stroke_fill(ctx, hexc('#FFC83D'), lw)
        ctx.arc(0, 0, 0.34 * s, 0, 2 * math.pi); _stroke_fill(ctx, hexc('#FFD95E'), lw * 0.6)
        set_font(ctx, FONT_SFX, s * 0.5); text_at(ctx, '$', 0, 0.18 * s, hexc('#B07A00'))
        ctx.restore()

    def _cash(self, ctx, t, s, lw):
        for i in range(4):
            ctx.rectangle(-0.45 * s, -0.1 * s - i * 0.1 * s, 0.9 * s, 0.4 * s); _stroke_fill(ctx, hexc('#6FCF5B'), lw * 0.7)
        ctx.arc(0, -0.2 * s, 0.11 * s, 0, 2 * math.pi); _stroke_fill(ctx, hexc('#A8EF8F'), lw * 0.5)
        set_font(ctx, FONT_SFX, s * 0.15); text_at(ctx, '$', 0, -0.15 * s, hexc('#1E7A2E'))

    def _robot(self, ctx, t, s, lw):
        blink = (t % 3) < 0.12
        ctx.move_to(0, -0.42 * s); ctx.line_to(0, -0.3 * s); ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw); ctx.stroke()
        ctx.arc(0, -0.45 * s, 0.05 * s, 0, 2 * math.pi); _stroke_fill(ctx, RED, lw * 0.6)
        _rrect(ctx, -0.32 * s, -0.3 * s, 0.64 * s, 0.46 * s, 0.1 * s); _stroke_fill(ctx, self.color or hexc('#C9D3E0'), lw)
        _rrect(ctx, -0.24 * s, -0.22 * s, 0.48 * s, 0.24 * s, 0.06 * s); _stroke_fill(ctx, hexc('#24314A'), lw * 0.6)
        for sx in (-0.11, 0.11):
            if blink:
                ctx.move_to(sx * s - 0.04 * s, -0.1 * s); ctx.line_to(sx * s + 0.04 * s, -0.1 * s)
                ctx.set_source_rgba(*hexc('#5EF2FF')); ctx.set_line_width(lw); ctx.stroke()
            else:
                ctx.arc(sx * s, -0.1 * s, 0.045 * s, 0, 2 * math.pi); ctx.set_source_rgba(*hexc('#5EF2FF')); ctx.fill()
        ctx.rectangle(-0.12 * s, 0.06 * s, 0.24 * s, 0.04 * s); ctx.set_source_rgba(*BLACK); ctx.fill()
        _rrect(ctx, -0.26 * s, 0.18 * s, 0.52 * s, 0.3 * s, 0.06 * s); _stroke_fill(ctx, self.color or hexc('#C9D3E0'), lw)
        ctx.arc(0, 0.33 * s, 0.06 * s, 0, 2 * math.pi); _stroke_fill(ctx, YELLOW, lw * 0.5)

    def _gear(self, ctx, t, s, lw):
        ctx.save(); ctx.rotate((t - self.t) * 1.6)
        n = 10; R, r_ = 0.45 * s, 0.35 * s
        for i in range(n * 4):
            a = i / (n * 4) * 2 * math.pi
            rr = R if (i % 4) in (1, 2) else r_
            (ctx.move_to if i == 0 else ctx.line_to)(math.cos(a) * rr, math.sin(a) * rr)
        ctx.close_path(); _stroke_fill(ctx, self.color or hexc('#9AA3B2'), lw)
        ctx.arc(0, 0, 0.14 * s, 0, 2 * math.pi); _stroke_fill(ctx, WHITE, lw)
        ctx.restore()

    def _chart(self, ctx, t, s, lw, up):
        ctx.rectangle(-0.45 * s, -0.4 * s, 0.9 * s, 0.8 * s); _stroke_fill(ctx, WHITE, lw)
        k = ease_out(prog(t, self.t, 0.9))
        ys = [0.25, 0.1, 0.15, -0.05, -0.25] if up else [-0.25, -0.1, -0.15, 0.05, 0.25]
        xs = [-0.35, -0.17, 0.0, 0.17, 0.35]
        n = 1 + k * (len(xs) - 1)
        ctx.move_to(xs[0] * s, ys[0] * s)
        for i in range(1, len(xs)):
            if i <= n: ctx.line_to(xs[i] * s, ys[i] * s)
            else:
                f = n - (i - 1); ctx.line_to(lerp(xs[i - 1], xs[i], f) * s, lerp(ys[i - 1], ys[i], f) * s); break
        ctx.set_source_rgba(*(hexc('#22B14C') if up else RED)); ctx.set_line_width(lw * 2.2)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()

    def _chart_up(self, ctx, t, s, lw): self._chart(ctx, t, s, lw, True)
    def _chart_down(self, ctx, t, s, lw): self._chart(ctx, t, s, lw, False)

    def _badge(self, ctx, x, y, s, lw):
        if self.badge is None: return
        ctx.arc(x, y, 0.13 * s, 0, 2 * math.pi); _stroke_fill(ctx, RED, lw * 0.7)
        set_font(ctx, FONT_SFX, 0.15 * s); text_at(ctx, str(self.badge), x, y + 0.055 * s, WHITE)

    def _envelope(self, ctx, t, s, lw):
        ctx.rectangle(-0.45 * s, -0.3 * s, 0.9 * s, 0.6 * s); _stroke_fill(ctx, WHITE, lw)
        ctx.move_to(-0.45 * s, -0.3 * s); ctx.line_to(0, 0.05 * s); ctx.line_to(0.45 * s, -0.3 * s)
        ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw); ctx.stroke()
        self._badge(ctx, 0.42 * s, -0.3 * s, s, lw)

    def _bell(self, ctx, t, s, lw):
        ctx.save(); ctx.rotate(math.sin((t - self.t) * 14) * 0.25 * (1 - prog(t, self.t, 1.2)))
        ctx.move_to(-0.35 * s, 0.25 * s); ctx.curve_to(-0.3 * s, -0.45 * s, 0.3 * s, -0.45 * s, 0.35 * s, 0.25 * s)
        ctx.close_path(); _stroke_fill(ctx, self.color or YELLOW, lw)
        ctx.arc(0, 0.3 * s, 0.08 * s, 0, 2 * math.pi); _stroke_fill(ctx, self.color or YELLOW, lw)
        ctx.restore(); self._badge(ctx, 0.3 * s, -0.3 * s, s, lw)

    def _lightbulb(self, ctx, t, s, lw):
        g = 0.5 + 0.5 * math.sin((t - self.t) * 5)
        for i in range(8):
            a = i / 8 * 2 * math.pi
            ctx.move_to(math.cos(a) * 0.42 * s, -0.1 * s + math.sin(a) * 0.42 * s)
            ctx.line_to(math.cos(a) * (0.5 + 0.04 * g) * s, -0.1 * s + math.sin(a) * (0.5 + 0.04 * g) * s)
        ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw); ctx.stroke()
        ctx.arc(0, -0.1 * s, 0.3 * s, math.radians(140), math.radians(40)); ctx.line_to(0.12 * s, 0.3 * s)
        ctx.line_to(-0.12 * s, 0.3 * s); ctx.close_path(); _stroke_fill(ctx, YELLOW, lw)
        ctx.rectangle(-0.13 * s, 0.3 * s, 0.26 * s, 0.12 * s); _stroke_fill(ctx, hexc('#9AA3B2'), lw)

    def _rocket(self, ctx, t, s, lw):
        fl = 0.8 + 0.2 * math.sin(t * 30)
        ctx.move_to(-0.1 * s, 0.32 * s); ctx.line_to(0, (0.32 + 0.25 * fl) * s); ctx.line_to(0.1 * s, 0.32 * s); ctx.close_path()
        _stroke_fill(ctx, ORANGE, lw)
        for sx in (-1, 1):
            ctx.move_to(sx * 0.14 * s, 0.05 * s); ctx.line_to(sx * 0.3 * s, 0.32 * s); ctx.line_to(sx * 0.12 * s, 0.3 * s); ctx.close_path()
            _stroke_fill(ctx, RED, lw)
        ctx.move_to(0, -0.48 * s); ctx.curve_to(0.24 * s, -0.25 * s, 0.18 * s, 0.2 * s, 0.14 * s, 0.32 * s)
        ctx.line_to(-0.14 * s, 0.32 * s); ctx.curve_to(-0.18 * s, 0.2 * s, -0.24 * s, -0.25 * s, 0, -0.48 * s)
        _stroke_fill(ctx, WHITE, lw)
        ctx.arc(0, -0.1 * s, 0.08 * s, 0, 2 * math.pi); _stroke_fill(ctx, SKY, lw)

    def _flag(self, ctx, t, s, lw):
        ctx.move_to(-0.35 * s, -0.45 * s); ctx.line_to(-0.35 * s, 0.45 * s); ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw * 1.5); ctx.stroke()
        n = 4; cw = 0.18 * s
        for i in range(n):
            for j in range(3):
                ctx.rectangle(-0.35 * s + i * cw, -0.45 * s + j * cw, cw, cw)
                ctx.set_source_rgba(*(BLACK if (i + j) % 2 == 0 else WHITE)); ctx.fill()
        ctx.rectangle(-0.35 * s, -0.45 * s, n * cw, 3 * cw); ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw); ctx.stroke()

    def _trophy(self, ctx, t, s, lw):
        for sx in (-1, 1):
            ctx.arc(sx * 0.3 * s, -0.2 * s, 0.12 * s, 0, 2 * math.pi); ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw * 1.4); ctx.stroke()
        ctx.move_to(-0.3 * s, -0.4 * s); ctx.line_to(0.3 * s, -0.4 * s); ctx.curve_to(0.3 * s, 0.05 * s, 0.1 * s, 0.1 * s, 0.05 * s, 0.15 * s)
        ctx.line_to(-0.05 * s, 0.15 * s); ctx.curve_to(-0.1 * s, 0.1 * s, -0.3 * s, 0.05 * s, -0.3 * s, -0.4 * s)
        _stroke_fill(ctx, hexc('#FFC83D'), lw)
        ctx.rectangle(-0.06 * s, 0.15 * s, 0.12 * s, 0.15 * s); _stroke_fill(ctx, hexc('#FFC83D'), lw)
        ctx.rectangle(-0.22 * s, 0.3 * s, 0.44 * s, 0.12 * s); _stroke_fill(ctx, hexc('#8B5A2B'), lw)

    def _cart(self, ctx, t, s, lw):
        ctx.move_to(-0.5 * s, -0.3 * s); ctx.line_to(-0.35 * s, -0.3 * s); ctx.line_to(-0.22 * s, 0.15 * s)
        ctx.line_to(0.35 * s, 0.15 * s); ctx.line_to(0.45 * s, -0.2 * s); ctx.line_to(-0.3 * s, -0.2 * s)
        ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw * 1.4); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
        for x in (-0.15, 0.28):
            ctx.arc(x * s, 0.28 * s, 0.07 * s, 0, 2 * math.pi); _stroke_fill(ctx, WHITE, lw)

    def _chat(self, ctx, t, s, lw):
        _rrect(ctx, -0.45 * s, -0.3 * s, 0.9 * s, 0.5 * s, 0.12 * s); ctx.new_path()
        _rrect(ctx, -0.45 * s, -0.3 * s, 0.9 * s, 0.5 * s, 0.12 * s); _stroke_fill(ctx, WHITE, lw)
        ctx.move_to(-0.2 * s, 0.2 * s); ctx.line_to(-0.3 * s, 0.38 * s); ctx.line_to(0.0, 0.2 * s); _stroke_fill(ctx, WHITE, lw)
        for i in range(3):
            up = math.sin(t * 8 - i) * 0.03 * s
            ctx.arc((-0.18 + i * 0.18) * s, -0.05 * s + up, 0.055 * s, 0, 2 * math.pi); ctx.set_source_rgba(*GREY); ctx.fill()

    def _doc(self, ctx, t, s, lw):
        ctx.move_to(-0.32 * s, -0.45 * s); ctx.line_to(0.18 * s, -0.45 * s); ctx.line_to(0.32 * s, -0.3 * s)
        ctx.line_to(0.32 * s, 0.45 * s); ctx.line_to(-0.32 * s, 0.45 * s); ctx.close_path(); _stroke_fill(ctx, WHITE, lw)
        if self.text:
            set_font(ctx, FONT_SFX, s * 0.12); text_at(ctx, self.text.upper(), 0, -0.22 * s, BLACK)
        for i in range(5):
            ctx.move_to(-0.22 * s, (-0.08 + i * 0.1) * s); ctx.line_to((0.22 - (i % 2) * 0.1) * s, (-0.08 + i * 0.1) * s)
        ctx.set_source_rgba(*GREY); ctx.set_line_width(lw * 0.8); ctx.stroke()

    def _clock(self, ctx, t, s, lw):
        ctx.arc(0, 0, 0.45 * s, 0, 2 * math.pi); _stroke_fill(ctx, WHITE, lw)
        for a, ln, sp in ((t * 0.5, 0.22, lw * 1.5), (t * 6, 0.34, lw)):
            ctx.move_to(0, 0); ctx.line_to(math.sin(a) * ln * s, -math.cos(a) * ln * s)
            ctx.set_source_rgba(*BLACK); ctx.set_line_width(sp); ctx.stroke()

    def _bolt(self, ctx, t, s, lw):
        pts = [(0.1, -0.5), (-0.3, 0.05), (-0.02, 0.05), (-0.12, 0.5), (0.32, -0.08), (0.04, -0.08), (0.18, -0.5)]
        ctx.move_to(pts[0][0] * s, pts[0][1] * s)
        for x, y in pts[1:]: ctx.line_to(x * s, y * s)
        ctx.close_path(); _stroke_fill(ctx, self.color or YELLOW, lw)

    def _store(self, ctx, t, s, lw):
        ctx.rectangle(-0.42 * s, -0.1 * s, 0.84 * s, 0.5 * s); _stroke_fill(ctx, WHITE, lw)
        for i in range(5):
            ctx.rectangle((-0.45 + i * 0.18) * s, -0.35 * s, 0.18 * s, 0.25 * s)
            _stroke_fill(ctx, RED if i % 2 == 0 else WHITE, lw * 0.7)
        ctx.rectangle(-0.1 * s, 0.1 * s, 0.2 * s, 0.3 * s); _stroke_fill(ctx, hexc('#A0522D'), lw)
        if self.text:
            set_font(ctx, FONT_SFX, s * 0.13); text_at(ctx, self.text.upper(), 0, -0.41 * s, BLACK, WHITE, s * 0.02)

    def _flow(self, ctx, t, s, lw):
        """automation: boxes joined by arrows; a token runs along them."""
        labels = self.labels or ['IN', 'AI', 'OUT']
        n = len(labels); gap = s / n
        set_font(ctx, FONT_SFX, s * 0.09)
        for i, lb in enumerate(labels):
            x = -s / 2 + gap * (i + 0.5)
            k = ease_back(prog(t, self.t + i * 0.25, 0.3))
            if k <= 0: continue
            ctx.save(); ctx.translate(x, 0); ctx.scale(k, k)
            _rrect(ctx, -gap * 0.36, -gap * 0.3, gap * 0.72, gap * 0.6, gap * 0.1)
            _stroke_fill(ctx, PANEL_COLORS[(i * 3) % len(PANEL_COLORS)], lw)
            fs = s * 0.09
            while tw(ctx, lb.upper()) > gap * 0.64 and fs > 10: fs *= 0.92; set_font(ctx, FONT_SFX, fs)
            text_at(ctx, lb.upper(), 0, fs * 0.35, BLACK); set_font(ctx, FONT_SFX, s * 0.09)
            ctx.restore()
            if i < n - 1 and t > self.t + i * 0.25 + 0.2:
                ctx.move_to(x + gap * 0.38, 0); ctx.line_to(x + gap * 0.62, 0)
                ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw * 1.4); ctx.stroke()
                ctx.move_to(x + gap * 0.64, 0); ctx.line_to(x + gap * 0.56, -gap * 0.06); ctx.line_to(x + gap * 0.56, gap * 0.06); ctx.fill()
        t0 = self.t + n * 0.25 + 0.3
        if t > t0:
            u = ((t - t0) * 0.6) % 1
            ctx.arc(-s / 2 + gap * 0.5 + u * gap * (n - 1), -gap * 0.42, gap * 0.08, 0, 2 * math.pi); _stroke_fill(ctx, YELLOW, lw * 0.6)

    def _brain(self, ctx, t, s, lw):
        for dx, dy, r in ((-0.18, -0.1, 0.22), (0.12, -0.16, 0.22), (0.25, 0.08, 0.18), (-0.25, 0.12, 0.17), (0.0, 0.1, 0.2)):
            ctx.new_sub_path(); ctx.arc(dx * s, dy * s, r * s, 0, 2 * math.pi)
        _stroke_fill(ctx, self.color or hexc('#F7A8C4'), lw)
        ctx.arc(0, 0, 0.16 * s, 0, 2 * math.pi); ctx.set_source_rgba(*hexc('#F7A8C4')); ctx.fill()
        ctx.move_to(0, -0.3 * s); ctx.curve_to(-0.08 * s, -0.1 * s, 0.08 * s, 0.05 * s, 0, 0.28 * s)
        ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw); ctx.stroke()

    def _hourglass(self, ctx, t, s, lw):
        k = prog(t, self.t, 4)
        ctx.move_to(-0.28 * s, -0.42 * s); ctx.line_to(0.28 * s, -0.42 * s); ctx.line_to(0.04 * s, 0)
        ctx.line_to(0.28 * s, 0.42 * s); ctx.line_to(-0.28 * s, 0.42 * s); ctx.line_to(-0.04 * s, 0); ctx.close_path()
        _stroke_fill(ctx, hexc('#E8F7FF'), lw)
        top = 0.38 * (1 - k)
        ctx.move_to(-0.2 * s * (1 - k * 0.6), (-top) * s); ctx.line_to(0.2 * s * (1 - k * 0.6), -top * s); ctx.line_to(0, -0.02 * s); ctx.close_path()
        ctx.set_source_rgba(*hexc('#F2B33D')); ctx.fill()
        ctx.move_to(-0.25 * s, 0.4 * s); ctx.line_to(0.25 * s, 0.4 * s); ctx.line_to(0, (0.4 - 0.3 * k) * s); ctx.close_path(); ctx.fill()

    def _target(self, ctx, t, s, lw):
        for i, c in enumerate((RED, WHITE, RED, WHITE)):
            ctx.arc(0, 0, (0.45 - i * 0.11) * s, 0, 2 * math.pi); _stroke_fill(ctx, c, lw)
        k = ease_out(prog(t, self.t + 0.3, 0.25))
        if k > 0:
            ex, ey = lerp(0.9, 0, k) * s, lerp(-0.9, 0, k) * s
            ctx.move_to(ex, ey); ctx.line_to(ex + 0.35 * s, ey - 0.35 * s); ctx.set_source_rgba(*BLACK); ctx.set_line_width(lw * 1.4); ctx.stroke()

# ---------------------------------------------------------------- custom drawing hook
class Draw(El):
    """Escape hatch: Draw(fn, t=...) calls fn(ctx, t, pw, ph) — for one-off shapes."""
    def __init__(self, fn, t=0.0, **kw):
        kw.setdefault('pop', 'none'); super().__init__(0, 0, t, **kw); self.fn = fn
    def draw(self, ctx, t, pw, ph, cx, cy): self.fn(ctx, t, pw, ph)

# ---------------------------------------------------------------- panels & pages
AREA = (56, 214, 968, 1376)   # page area on the 1080x1920 canvas (x, y, w, h) — TikTok safe
GUT = 26

def layout(name):
    """Panel rectangles for a page. names: full, 2x1 (2 stacked), 1x2 (side by side), 2x2, 3x1,
    1+2 (top wide + 2 below), 2+1 (2 on top + wide below), 3x2 (6 panels), top (upper 55% only)."""
    x, y, w, h = AREA; g = GUT
    def grid(rows, cols, x=x, y=y, w=w, h=h):
        cw, chh = (w - g * (cols - 1)) / cols, (h - g * (rows - 1)) / rows
        return [(x + c * (cw + g), y + r * (chh + g), cw, chh) for r in range(rows) for c in range(cols)]
    if name == 'full': return [(x, y, w, h)]
    if name == '2x1': return grid(2, 1)
    if name == '1x2': return grid(1, 2)
    if name == '2x2': return grid(2, 2)
    if name == '3x1': return grid(3, 1)
    if name == '3x2': return grid(3, 2)
    if name == 'top': return [(x, y, w, h * 0.55)]
    if name == '1+2':
        h1 = h * 0.45
        return [(x, y, w, h1)] + grid(1, 2, y=y + h1 + g, h=h - h1 - g)
    if name == '2+1':
        h1 = h * 0.5
        return grid(1, 2, h=h1) + [(x, y + h1 + g, w, h - h1 - g)]
    raise ValueError('unknown layout ' + name)

class Panel:
    """A bordered halftone panel. anim: slam | slide | pop | none. tilt = final rotation in degrees."""
    def __init__(self, rect, color=SKY, t=0.0, anim='slam', tilt=0.0, halftone_on=True, until=None):
        self.rect, self.color, self.t, self.anim, self.tilt = rect, color, t, anim, tilt
        self.els, self.ht, self.until = [], halftone_on, until
        self.seed = (int(rect[0]) * 7 + int(rect[1]) * 3) % 5 - 2

    def add(self, *els):
        self.els.extend(els); return self

    def render(self, ctx, t, dx=0.0):
        if t < self.t - 1e-6 or (self.until is not None and t >= self.until): return
        x, y, w, h = self.rect; x += dx
        p = prog(t, self.t, 0.3)
        ctx.save()
        ctx.translate(x + w / 2, y + h / 2)
        rot = self.tilt
        if self.anim == 'slam':
            s = lerp(1.22, 1.0, ease_back(p, 1.4)); rot += lerp(4.0 * (1 if self.seed >= 0 else -1), 0, ease_out(p))
            ctx.scale(s, s)
        elif self.anim == 'pop':
            s = max(0.01, ease_back(p)); ctx.scale(s, s)
        elif self.anim == 'slide':
            ctx.translate((1 - ease_out(p)) * W, 0)
        ctx.rotate(math.radians(rot))
        ctx.translate(-w / 2, -h / 2)
        # body
        ctx.save(); ctx.rectangle(0, 0, w, h); ctx.clip()
        if self.ht: ctx.set_source_surface(halftone(w, h, self.color), 0, 0)
        else: ctx.set_source_rgba(*self.color)
        ctx.paint()
        for el in self.els: el.render(ctx, t, w, h)
        if self.anim == 'slam' and p < 1:
            ctx.set_source_rgba(1, 1, 1, 0.85 * (1 - ease_out(p))); ctx.paint()
        ctx.restore()
        ctx.rectangle(0, 0, w, h); ctx.set_source_rgba(*BLACK); ctx.set_line_width(10); ctx.stroke()
        ctx.restore()

class Page:
    """One screen of panels shown from `start` until the next page starts.
    transition: 'swipe' (slides in from the right) | 'cut' | 'flash'."""
    def __init__(self, start, transition='swipe'):
        self.start, self.transition, self.panels = start, transition, []
    def panel(self, rect, color=SKY, t=None, anim=None, **kw):
        t = self.start if t is None else t
        if anim is None:
            anim = 'none' if (self.transition == 'swipe' and abs(t - self.start) < 0.02) else 'slam'
        p = Panel(rect, color, t, anim, **kw); self.panels.append(p); return p
    def render(self, ctx, t, dx=0.0):
        for p in self.panels: p.render(ctx, t, dx)

# ---------------------------------------------------------------- frame compositor
def render_frame(ctx, pages, t, title=None, title_color=GREY):
    ctx.set_source_rgba(*PAGE_BG); ctx.paint()
    idx = 0
    for i, pg in enumerate(pages):
        if t >= pg.start - 1e-6: idx = i
    cur = pages[idx]
    TR = 0.32
    if idx > 0 and cur.transition == 'swipe' and t - cur.start < TR:
        k = ease_in_out((t - cur.start) / TR)
        pages[idx - 1].render(ctx, t, -W * k)
        cur.render(ctx, t, W * (1 - k))
    else:
        cur.render(ctx, t)
        if cur.transition == 'flash' and t - cur.start < 0.2:
            ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - (t - cur.start) / 0.2)); ctx.paint()
    if title:
        set_font(ctx, FONT_SFX, 46)
        text_at(ctx, title.upper(), W / 2, AREA[1] + AREA[3] + 80, title_color)
