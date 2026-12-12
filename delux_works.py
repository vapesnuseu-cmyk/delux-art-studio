"""Finished artwork previews and links to the photographs supplied by the studio."""
from dataclasses import dataclass, replace
from functools import lru_cache
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile
import json
import shutil
import struct

ROOT = Path(__file__).resolve().parent
CUTOUTS = ROOT / 'work-cutouts'
MEDIA = {m['id']: m for m in json.loads((ROOT / 'delux_media.json').read_text('utf-8-sig'))}
WORK_ALTS = {
    3: 'Тёмно-синяя картина с луной и рельефными волнами из белых бусин.',
    4: 'Праздничная открытка с мандаринами, еловыми ветками и новогодним столом.',
    6: 'Две десертные свечи в стеклянных баночках с ягодным и шоколадным декором.',
    12: 'Эпоксидная смола — бирюзовое кольцо с волнистым краем и золотыми вкраплениями.',
    13: 'Красная десертная свеча с ягодным декором в округлой стеклянной баночке.',
    15: 'Розовая десертная свеча с шоколадным декором в стеклянной баночке.',
    16: 'Флюид-арт — синяя фигурка медведя с розовыми и фиолетовыми разводами.',
    23: 'Пять светлых рельефных картин в рамках с золотистыми деталями.',
    25: 'Шесть зимних картин в рамках с ёлками, оленем, снеговиком и украшениями.',
}
COLLECTIONS = {23: 5, 25: 6}
SUPPLIED_PAINTINGS = {
    'oil-lemons': ('Лимоны и листья · масло',
                   'Живопись маслом. Жёлтые лимоны, зелёные листья и розовые цветы на голубом фоне.', 193, 248),
    'acrylic-rabbit': ('Кролик среди цветов · акрил',
                       'Картина акрилом. Коричневый кролик сидит среди ромашек и оранжевых цветов.', 198, 281),
    'textured-mountains': ('Горный пейзаж · текстурная живопись',
                           'Текстурный пейзаж с рельефными горными хребтами, елями и светлой рекой.', 233, 313),
    'right-brain-abstract': ('Абстракция · правополушарное рисование',
                             'Абстрактная картина для правополушарного рисования с крупными светлыми, бирюзовыми и красными мазками.', 232, 299),
}
SCENTED_KEY = 'orange-cinnamon-candles'
SUPPLIED_REFERENCES = {
    **SUPPLIED_PAINTINGS,
    SCENTED_KEY: ('Ароматические свечи «Апельсин и корица»',
                  'Две свечи Delux Art в стеклянных баночках с апельсином, корицей и бадьяном. На переднем плане горит фитиль.', 1280, 1169),
}

def supplied_image(key):
    return (f'media/workshops/{key}.png', SUPPLIED_REFERENCES[key][1])

@lru_cache(maxsize=1)
def frames():
    items = json.loads((CUTOUTS / 'frames.json').read_text('utf-8-sig'))['items']
    ordered = sorted(items, key=lambda item: (item['source_id'], item['order']))
    expected = [f'{group:02}-{piece:02}' for group, count in COLLECTIONS.items() for piece in range(1, count+1)]
    if [item['id'] for item in ordered] != expected:
        raise ValueError('The framed artwork manifest must contain all eleven individual paintings.')
    return {item['id']:item for item in ordered}

@lru_cache(maxsize=None)
def _dimensions(i):
    with (CUTOUTS / f'{i:02}.png').open('rb') as file:
        header = file.read(24)
    if header[:8] != b'\x89PNG\r\n\x1a\n' or header[12:16] != b'IHDR':
        raise ValueError(f'Unexpected image format for work {i:02}')
    return struct.unpack('>II', header[16:24])

@dataclass(frozen=True)
class Photo:
    src: str
    original: str
    alt: str
    original_alt: str
    width: int
    height: int
    cutout: bool
    individual: bool = False
    native_crop: bool = False

    def img(self, eager=False):
        loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
        cls = ' class="dc-native-art"' if self.native_crop else (' class="delux-work-image"' if self.cutout else '')
        return (f'<img{cls} src="{escape(self.src,quote=True)}" alt="{escape(self.alt,quote=True)}" '
                f'width="{self.width}" height="{self.height}" {loading} decoding="async">')

    def link(self, label, cls='', eager=False, show_label=None):
        """One link per preview, so lightbox navigation never duplicates a photo."""
        visible = (self.cutout or self.native_crop) if show_label is None else show_label
        classes = ' '.join(filter(None, (cls, 'work-original' if visible else '')))
        hint_text = 'Рассмотреть' if self.individual or self.native_crop else 'Открыть оригинал'
        hint = f'<span class="work-original-hint" aria-hidden="true">{hint_text}</span>' if visible else ''
        return (f'<a class="{escape(classes,quote=True)}" href="{escape(self.original,quote=True)}" data-lightbox '
                f'data-description="{escape(self.original_alt,quote=True)}" aria-label="{escape(label,quote=True)}">'
                f'{self.img(eager)}{hint}</a>')

def frame_for(frame_id, prefix=''):
    item = frames()[frame_id]
    detail = item['src']
    preview = item.get('preview_src') or str(Path(detail).with_suffix('.webp').as_posix())
    return Photo(prefix+preview, prefix+detail, item['alt'], item['alt'],
                 item['width'], item['height'], True, individual=True)

def supplied_photo(key, prefix=''):
    path, alt = supplied_image(key)
    _,_,width,height = SUPPLIED_REFERENCES[key]
    if key == SCENTED_KEY:
        return Photo(prefix+path.removesuffix('.png')+'.webp',prefix+path,alt,alt,width,height,False,individual=True)
    return Photo(prefix+path,prefix+path,alt,alt,width,height,False,individual=True,native_crop=True)

def photo_for(record, *, context, prefix=''):
    if context not in ('work', 'room'):
        raise ValueError(f'Unknown photo context: {context!r}')
    i = record['id']
    original = prefix + record['src']
    if context == 'work' and i in COLLECTIONS:
        # A category or workshop remains one offering, illustrated by a representative painting.
        return replace(frame_for(f'{i:02}-01', prefix), original=original,
                       original_alt=record['alt'], individual=False)
    if context == 'work' and i in WORK_ALTS:
        return Photo(prefix + f'media/works/{i:02}.webp', original, WORK_ALTS[i],
                     record['alt'], *_dimensions(i), True)
    return Photo(original, original, record['alt'], record['alt'],
                 record['width'], record['height'], False)

def export_webp(source, target, *, lossless=False):
    if target.is_file() and target.stat().st_size and target.stat().st_mtime_ns >= source.stat().st_mtime_ns:
        return
    from PIL import Image
    with Image.open(source) as im:
        if im.mode != 'RGBA' or im.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'Missing transparency in {source.name}')
        with NamedTemporaryFile(dir=target.parent, suffix='.webp', delete=False) as tmp:
            temporary = Path(tmp.name)
        try:
            im.save(temporary, 'WEBP', quality=100 if lossless else 91, method=6,
                    lossless=lossless, exact=lossless, alpha_quality=100)
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)

def build_assets(out):
    """Keep alpha at original resolution and export derivatives only when needed."""
    dest = Path(out) / 'media' / 'works'
    dest.mkdir(parents=True, exist_ok=True)
    # Native canvas-only excerpts from studio-supplied photos; no chat UI or timestamps.
    workshop_dir = Path(out) / 'media' / 'workshops'
    workshop_dir.mkdir(parents=True,exist_ok=True)
    for key in SUPPLIED_REFERENCES:
        shutil.copyfile(ROOT/'media-source'/(key+'.png'),workshop_dir/(key+'.png'))
    from PIL import Image
    with Image.open(ROOT/'media-source'/(SCENTED_KEY+'.png')) as original:
        original.save(workshop_dir/(SCENTED_KEY+'.webp'), 'WEBP', quality=92, method=6)
    for i in WORK_ALTS:
        export_webp(CUTOUTS / f'{i:02}.png', dest / f'{i:02}.webp')
    shutil.copyfile(ROOT / 'delux_works.css', Path(out) / 'works.css')
    frame_dir = dest / 'frames'
    frame_dir.mkdir(exist_ok=True)
    for item in frames().values():
        src_png = CUTOUTS / item['file']
        dst_png = frame_dir / src_png.name
        if not dst_png.is_file() or dst_png.stat().st_mtime_ns < src_png.stat().st_mtime_ns:
            shutil.copy2(src_png, dst_png)
        export_webp(src_png, dst_png.with_suffix('.webp'), lossless=True)
    shutil.copyfile(CUTOUTS / 'frames.json', frame_dir / 'frames.json')
