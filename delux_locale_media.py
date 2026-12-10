"""English transcript and subtitle files for the opening diary."""
from pathlib import Path
import json
from delux_diaries import _vtt_time, _caption_text, _tm
from delux_video import TITLE

def original_diary_captions(out,d):
    source=json.loads((Path(__file__).parent/'media-source/video-transcript.json').read_text('utf-8-sig'))
    dest=out/'media/blog-video'
    blocks=['WEBVTT']
    lines=[d[TITLE], '']
    for s in source['segments']:
        text=d[s['text'].strip()]
        blocks.append(f"{_vtt_time(s['start'])} --> {_vtt_time(s['end'])}\n{_caption_text(text)}")
        lines.append('['+_tm(s['start'])+'] '+text)
    if source.get('on_screen_text'):
        lines.extend(('', 'On-screen text', *[d[(s if isinstance(s,str) else s['text']).strip()] for s in source['on_screen_text']]))
    (dest/'captions-en.vtt').write_text('\n\n'.join(blocks)+'\n','utf-8',newline='\n')
    (dest/'transcript-en.txt').write_text('\n'.join(lines)+'\n','utf-8',newline='\n')
