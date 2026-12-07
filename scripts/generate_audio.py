import asyncio, pathlib, re, json
import edge_tts
root=pathlib.Path(__file__).resolve().parents[1]
words={w['en'] for u in json.loads(re.search(r'const UNITS=(.*?);\n', (root/'index.html').read_text(),re.S)[1]) for w in u['words']}
async def main():
    folder=root/'audio'
    folder.mkdir(exist_ok=True)
    for word in sorted(words):
        path=folder/(word.lower().replace(' ','-')+'.mp3')
        if path.exists() and path.stat().st_size>1000: continue
        for attempt in range(4):
            try:
                await edge_tts.Communicate(word, 'en-GB-SoniaNeural', rate='-15%').save(str(path))
                if path.stat().st_size<1000: raise RuntimeError('Empty audio')
                break
            except Exception:
                path.unlink(missing_ok=True)
                if attempt==3: raise
                await asyncio.sleep(2**attempt)
asyncio.run(main())
