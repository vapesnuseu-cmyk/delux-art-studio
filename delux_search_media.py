"""Build responsive previews of opaque studio photos while retaining original photo links."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import NamedTemporaryFile
import json
import re
import shutil

ROOT = Path(__file__).resolve().parent
MEDIA = {m['id']: m for m in json.loads((ROOT / 'delux_media.json').read_text('utf-8-sig'))}
ROOM_IDS = {1, 2, 4, 5, 7, 8, 9, 10, 11, 14}
# The hero switches from full width to 1.04 of 2.04 grid tracks at 641px.
# Each formula subtracts the hero frame, grid gap and container margins.
HERO = ('(max-width: 640px) calc(100vw - 50px), '
        '(max-width: 899px) calc(45.882vw - 33.25px), '
        '(max-width: 1333px) calc(43.333vw - 20px), '
        '(max-width: 1520px) calc(591.765px - 2.549vw), 553px')
POSTCARD = ('(max-width: 640px) calc(24vw - 12px), '
            '(max-width: 899px) calc(11.012vw - 7.98px), '
            '(max-width: 1333px) calc(10.4vw - 4.8px), '
            '(max-width: 1520px) calc(142.024px - .612vw), 133px')
# Room thumbnails occupy two, three or four columns. The container caps at 1200px.
ROOM = ('(max-width: 640px) calc(50vw - 25px), '
        '(max-width: 680px) calc(45vw - 7px), '
        '(max-width: 850px) calc(30vw - 12px), '
        '(max-width: 857px) calc(22.5vw - 13.5px), '
        '(max-width: 1333px) 20.925vw, '
        '(max-width: 1714px) calc(300px - 1.575vw), 273px')
PLANS = {
    'hero': (HERO, (320, 384, 640, 768, 960, 1200)),
    'postcard': (POSTCARD, (96, 160, 192, 256, 384, 512)),
    'room': (ROOM, (192, 320, 480, 640, 960)),
}
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())


def _exports(out, number, widths):
    filename = f'{number:02}.webp'
    source = out / 'media' / filename
    if not source.is_file():
        # A separate build directory may start empty. Copy the full-size fallback as well.
        original = ROOT / 'dist' / 'media' / filename
        if not original.is_file():
            raise FileNotFoundError(f'Missing original studio photo: {original}')
        source.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(original, source)
    target_dir = source.parent / 'responsive'
    target_dir.mkdir(exist_ok=True)
    native_width = MEDIA[number]['width']
    targets = {w: target_dir / f'{number:02}-{w}.webp' for w in widths if w < native_width}
    stale = [(w, p) for w, p in targets.items() if not p.is_file() or p.stat().st_size == 0
             or p.stat().st_mtime_ns < source.stat().st_mtime_ns]
    if stale:
        from PIL import Image
        with Image.open(source) as original:
            if original.mode != 'RGB' or original.size != (native_width, MEDIA[number]['height']):
                raise ValueError(f'Original photo dimensions or colour mode changed: {filename}')
            for width, target in stale:
                height = round(original.height * width / native_width)
                preview = original.resize((width, height), Image.Resampling.LANCZOS)
                with NamedTemporaryFile(dir=target_dir, suffix='.webp', delete=False) as tmp:
                    temporary = Path(tmp.name)
                try:
                    preview.save(temporary, 'WEBP', quality=82, method=5)
                    temporary.replace(target)
                finally:
                    temporary.unlink(missing_ok=True)
    return list(targets)


class _Images(HTMLParser):
    """Track only image ancestors. Keep all other markup, including scripts, byte-for-byte."""
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.ancestors, self.matches = [], []
        self.line_offsets = [0] + [m.end() for m in re.finditer(r'\n', source)]

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        classes = set((props.get('class') or '').split())
        if tag == 'img' and 'srcset' not in props:
            src = props.get('src') or ''
            local = re.fullmatch(r'((?:\.\./|\./)*)media/(\d\d)\.webp', src)
            if local:
                n = int(local[2])
                kind = None
                if 'studio-hero-photo' in classes and n == 5:
                    kind = 'hero'
                elif 'brand-postcard' in classes and n == 24:
                    kind = 'postcard'
                elif n in ROOM_IDS and any('room-archive' in cs for _, cs in self.ancestors):
                    kind = 'room'
                if kind:
                    ln, col = self.getpos()
                    start = self.line_offsets[ln - 1] + col
                    self.matches.append((start, self.get_starttag_text(), props, local[1], n, kind))
        if tag not in VOID:
            self.ancestors.append((tag, classes))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.ancestors)-1, -1, -1):
            if self.ancestors[i][0] == tag:
                del self.ancestors[i:]
                return


def optimize(html, route, out):
    """Return HTML with local srcset/sizes; generate missing previews beneath out/media."""
    route = str(route).replace('\\', '/').strip('/')
    if route not in ('', 'index.html', 'gallery', 'gallery/index.html'):
        return html
    parser = _Images(html)
    parser.feed(html)
    parser.close()
    chunks, cursor, seen = [], 0, {}
    for start, tag, attrs, prefix, n, kind in parser.matches:
        sizes, widths = PLANS[kind]
        if (n, kind) not in seen:
            seen[n, kind] = _exports(Path(out), n, widths)
        image = MEDIA[n]
        candidates = [f'{prefix}media/responsive/{n:02}-{w}.webp {w}w' for w in seen[n, kind]]
        candidates.append(f"{attrs['src']} {image['width']}w")
        extra = {'srcset': ', '.join(candidates), 'sizes': sizes}
        extra.update({k: str(image[k]) for k in ('width', 'height') if k not in attrs})
        added = ''.join(f' {k}="{escape(v, quote=True)}"' for k, v in extra.items())
        end = '/>' if tag.endswith('/>') else '>'
        chunks.extend((html[cursor:start], tag[:-len(end)] + added + end))
        cursor = start + len(tag)
    chunks.append(html[cursor:])
    return ''.join(chunks)
