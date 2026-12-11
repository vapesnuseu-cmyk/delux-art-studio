"""Build the visitor download from the finished transparent PNG files."""
from pathlib import Path
import hashlib
import json
from zipfile import ZipFile, ZipInfo, ZIP_STORED

root=Path(__file__).resolve().parent
source=root/'work-cutouts'

def build(out=None):
    dest=Path(out) if out else root/'dist/media/works/Delux-Art-Transparent-Works.zip'
    dest.parent.mkdir(parents=True,exist_ok=True)
    paths=sorted(source.glob('*.png'))
    frames=json.loads((source/'frames.json').read_text('utf-8-sig'))['items']
    if len(frames)!=11:raise ValueError('Expected eleven framed artworks')
    for item in frames:
        p=source/item['file']
        if hashlib.sha256(p.read_bytes()).hexdigest().lower()!=item['sha256'].lower():raise ValueError(p)
        paths.append(p)
    with ZipFile(dest,'w',compression=ZIP_STORED) as z:
        for p in paths:
            member=ZipInfo(p.relative_to(source).as_posix(),date_time=(2026,1,1,0,0,0))
            z.writestr(member,p.read_bytes())
    with ZipFile(dest) as z:
        if z.testzip() is not None:raise ValueError('Invalid PNG archive')
    return dest

if __name__=='__main__':print(build())
