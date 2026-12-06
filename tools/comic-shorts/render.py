#!/usr/bin/env python3
"""
Render a comic short.

  python3 tools/comic-shorts/render.py shorts/<folder> --preview      # PNG per page + contact sheet
  python3 tools/comic-shorts/render.py shorts/<folder> --frame 12.5   # one PNG at 12.5 s
  python3 tools/comic-shorts/render.py shorts/<folder>                # full MP4
  python3 tools/comic-shorts/render.py shorts/<folder> --remux voice.mp3   # add voice to a silent render

The folder holds episode.py (TITLE, SCRIPT, build(tl)), and when available
words.json / words.txt (word timings) and voice.mp3. Without timings the
renderer estimates them from SCRIPT (preview only — never publish that).
"""
import argparse, importlib.util, os, re, subprocess, sys, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo
import comic
from comic import W, H, FPS

def load_episode(folder):
    spec = importlib.util.spec_from_file_location('episode', os.path.join(folder, 'episode.py'))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def load_timeline(folder, ep):
    for name in ('words.json', 'words.txt'):
        p = os.path.join(folder, name)
        if os.path.exists(p):
            words = comic.load_words(p)
            print(f"timings: {name} ({len(words)} words, last ends {words[-1][2]:.2f}s)")
            return comic.Timeline(words, getattr(ep, 'TAIL', 1.6)), True
    print("WARNING: no words.json/words.txt — using ESTIMATED timings (preview only)")
    return comic.Timeline(comic.estimate_words(ep.SCRIPT), getattr(ep, 'TAIL', 1.6)), False

def build(folder):
    ep = load_episode(folder)
    tl, real = load_timeline(folder, ep)
    pages = ep.build(tl)
    pages.sort(key=lambda p: p.start)
    # the first frame is the TikTok thumbnail: show page 1 already in place from t=0
    first = pages[0]
    if first.start > 0:
        for pn in first.panels:
            if pn.t <= first.start + 0.05:
                pn.t, pn.anim = 0.0, 'none'
                for el in pn.els:
                    if el.t <= first.start + 0.05:
                        el.t, el.pop = 0.0, 'none'
        first.start = 0.0
    total = getattr(ep, 'TOTAL', None) or tl.total
    return ep, tl, pages, total, real

def surface_at(ep, pages, t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    comic.render_frame(cairo.Context(s), pages, t, getattr(ep, 'TITLE', None))
    return s

def audio_duration(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout.strip()
    return float(out) if out else 0.0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    ap.add_argument('--preview', action='store_true')
    ap.add_argument('--frame', type=float)
    ap.add_argument('--audio')
    ap.add_argument('--out')
    ap.add_argument('--remux')
    a = ap.parse_args()
    folder = os.path.abspath(a.folder)
    slug = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', os.path.basename(folder.rstrip('/')))
    out = a.out or os.path.join(folder, f'{slug}.mp4')

    if a.remux:
        total = None
        ep, tl, pages, total, real = build(folder)
        silent = out.replace('.mp4', '-silent.mp4') if os.path.exists(out.replace('.mp4', '-silent.mp4')) else out
        tmp = out + '.tmp.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', a.remux, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', f'{total:.3f}',
                        '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, out); print('remuxed ->', out); return

    ep, tl, pages, total, real = build(folder)
    print(f"pages: {len(pages)}  length: {total:.2f}s")

    if a.frame is not None:
        p = os.path.join(folder, f'frame_{a.frame:05.2f}.png')
        surface_at(ep, pages, a.frame).write_to_png(p); print(p); return

    if a.preview:
        from PIL import Image
        prev = os.path.join(folder, 'preview'); os.makedirs(prev, exist_ok=True)
        shots = []
        for i, pg in enumerate(pages):
            end = pages[i + 1].start if i + 1 < len(pages) else total
            for tag, tt in (('a', pg.start + 0.45), ('b', end - 0.08)):
                if tag == 'a' and end - pg.start < 1.2: continue
                p = os.path.join(prev, f'p{i:02d}{tag}_{tt:05.2f}.png')
                surface_at(ep, pages, tt).write_to_png(p); shots.append(p)
        ims = [Image.open(p).convert('RGB').resize((270, 480)) for p in shots]
        cols = 6; rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 270, rows * 480), (40, 40, 40))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
        sp = os.path.join(folder, 'contact_sheet.png'); sheet.save(sp)
        print('contact sheet ->', sp); return

    audio = a.audio or (os.path.join(folder, 'voice.mp3') if os.path.exists(os.path.join(folder, 'voice.mp3')) else None)
    if audio:
        d = audio_duration(audio)
        print(f"audio: {audio} ({d:.2f}s)")
        if real and abs(d - tl.words[-1][2]) > 1.5:
            print(f"WARNING: audio length {d:.2f}s vs last word {tl.words[-1][2]:.2f}s — timings may not match this MP3")
    if not real:
        print("NOTE: estimated timings — this render is a draft, not for posting")
    target = out if audio else out.replace('.mp4', '-silent.mp4')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if audio:
        cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-af', 'apad']
    else:
        cmd += ['-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-map', '0:v', '-map', '1:a', '-c:a', 'aac']
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
            '-t', f'{total:.3f}', '-movflags', '+faststart', target]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(total * FPS) + 1
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    for f in range(n):
        ctx.save(); comic.render_frame(ctx, pages, f / FPS, getattr(ep, 'TITLE', None)); ctx.restore()
        surf.flush(); proc.stdin.write(bytes(surf.get_data()))
        if f % 150 == 0: print(f"  frame {f}/{n}", flush=True)
    proc.stdin.close(); proc.wait()
    if proc.returncode != 0: sys.exit('ffmpeg failed')
    print('video ->', target)

if __name__ == '__main__':
    main()
