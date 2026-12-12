"""Fluid art figurine previews and their full-resolution lightbox originals."""
from pathlib import Path
from shutil import copy2
from PIL import Image


FIGURINES = (
    ('rabbit', 'Длинноухий зайчик'),
    ('couple', 'Обнимающаяся пара'),
    ('bust', 'Бюст с бабочками'),
    ('grip', 'Руки на предплечье'),
    ('bear', 'Угловатый медведь'),
    ('palms', 'Сложенные ладони'),
)


def gallery():
    cards = []
    for slug, label in FIGURINES:
        image = f'../media/figurines/{slug}'
        cards.append(f'''<li><a href="{image}.png" data-lightbox data-description="{label}">
          <img loading="lazy" decoding="async" width="384" height="320" src="{image}.webp" alt="">
          <span>{label}</span></a></li>''')
    return f'''<section id="fluid-figurines" class="fluid-figurines" aria-labelledby="fluid-figurines-title" data-gallery>
      <h4 id="fluid-figurines-title">Фигурки для флюид-арта</h4><ul>{''.join(cards)}</ul></section>'''


def build_assets(out):
    source_dir = Path(__file__).parent / 'media-source'
    dest = Path(out) / 'media' / 'figurines'
    dest.mkdir(parents=True, exist_ok=True)
    for slug, _ in FIGURINES:
        source = source_dir / f'figurine-{slug}.png'
        copy2(source, dest / f'{slug}.png')
        with Image.open(source) as image:
            figure = image.convert('RGBA')
            bounds = figure.getchannel('A').getbbox()
            if not bounds:
                raise ValueError(f'Empty figurine image: {source.name}')
            figure = figure.crop(bounds)
            figure.thumbnail((360, 296), Image.Resampling.LANCZOS)
            tile = Image.new('RGBA', (384, 320))
            tile.alpha_composite(figure, ((tile.width - figure.width) // 2, (tile.height - figure.height) // 2))
            tile.save(dest / f'{slug}.webp', quality=92, method=6, alpha_quality=100)
