import zipfile, pathlib, re, json
root=pathlib.Path('.')
units=json.loads(re.search(r'const UNITS=(.*?);\n', (root/'index.html').read_text(), re.S).group(1))
words=list(dict.fromkeys(w['en'] for u in units for w in u['words']))
out=root/'images'
out.mkdir(exist_ok=True)
for archive in sorted(root.glob('vocab_batch*.zip')):
    batch=int(re.search(r'(\d+)\.zip$',archive.name).group(1))
    expected=words[(batch-1)*50:batch*50]
    def slug(s): return re.sub(r'\s+','-',s.strip().lower())
    with zipfile.ZipFile(archive) as z:
        entries=[n for n in z.namelist() if n.lower().endswith('.webp') and not n.startswith('__MACOSX')]
        for word in expected:
            key=slug(word)
            matches=[n for n in entries if re.sub(r'^\d+[-_ ]+','',pathlib.Path(n).stem.lower()).replace('_',' ').replace(' ','-')==key]
            if len(matches)!=1: raise ValueError(f'{word}: {matches}; archive entries: {entries}')
            data=z.read(matches[0])
            if data[:4]!=b'RIFF' or data[8:12]!=b'WEBP': raise ValueError(matches[0])
            (out/(key+'.webp')).write_bytes(data)
        print(f'{archive}: {len(expected)} images verified')
