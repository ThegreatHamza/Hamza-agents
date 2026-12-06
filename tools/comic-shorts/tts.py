#!/usr/bin/env python3
"""
ElevenLabs voice + exact word timings in ONE call (path A — needs ELEVENLABS_API_KEY).

  python3 tools/comic-shorts/tts.py shorts/<folder>            # reads <folder>/voice_script.txt
  python3 tools/comic-shorts/tts.py shorts/<folder> --dry-run  # shows chars/credits, no call

Writes <folder>/voice.mp3 and <folder>/words.json. ONE take only — it refuses to
run again if voice.mp3 already exists (credits cost money); delete it on purpose
to regenerate.

Env: ELEVENLABS_API_KEY (required, never commit it)
     ELEVENLABS_VOICE_ID (default Eric 3Qc2SrJq4us6etYTOtzn — American male)
     ELEVENLABS_MODEL    (default eleven_multilingual_v2)
Uses POST /v1/text-to-speech/{voice_id}/with-timestamps.
"""
import argparse, base64, json, os, sys, urllib.request, urllib.error

DEFAULT_VOICE = '3Qc2SrJq4us6etYTOtzn'

def chars_to_words(al):
    chars, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    words, cur, s0, e0 = [], '', None, None
    for c, s, e in zip(chars, st, en):
        if c.isspace():
            if cur: words.append({'word': cur, 'start': round(s0, 3), 'end': round(e0, 3)})
            cur, s0 = '', None
        else:
            if s0 is None: s0 = s
            cur += c; e0 = e
    if cur: words.append({'word': cur, 'start': round(s0, 3), 'end': round(e0, 3)})
    return words

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('folder'); ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    text = open(os.path.join(a.folder, 'voice_script.txt'), encoding='utf-8').read().strip()
    print(f"{len(text)} characters (~{len(text)} credits on multilingual v2)")
    if a.dry_run: return
    mp3 = os.path.join(a.folder, 'voice.mp3')
    if os.path.exists(mp3): sys.exit('voice.mp3 already exists — one take only. Delete it on purpose to regenerate.')
    key = os.environ.get('ELEVENLABS_API_KEY')
    if not key: sys.exit('NO_API_KEY: set ELEVENLABS_API_KEY or use the ElevenLabs connector path (see agent file).')
    voice = os.environ.get('ELEVENLABS_VOICE_ID', DEFAULT_VOICE)
    body = json.dumps({'text': text, 'model_id': os.environ.get('ELEVENLABS_MODEL', 'eleven_multilingual_v2'),
                       'voice_settings': {'stability': 0.45, 'similarity_boost': 0.8, 'style': 0.25}}).encode()
    req = urllib.request.Request(
        f'https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128',
        data=body, headers={'xi-api-key': key, 'Content-Type': 'application/json'})
    try:
        data = json.load(urllib.request.urlopen(req, timeout=180))
    except urllib.error.HTTPError as e:
        sys.exit(f'HTTP {e.code}: {e.read()[:400]!r}')
    except urllib.error.URLError as e:
        sys.exit(f'NETWORK_BLOCKED: {e} — use the ElevenLabs connector path instead.')
    open(mp3, 'wb').write(base64.b64decode(data['audio_base64']))
    words = chars_to_words(data.get('alignment') or data['normalized_alignment'])
    json.dump(words, open(os.path.join(a.folder, 'words.json'), 'w'), indent=0)
    print(f"voice.mp3 + words.json ({len(words)} words, ends {words[-1]['end']:.2f}s)")

if __name__ == '__main__':
    main()
