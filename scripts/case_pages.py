"""Compact case pages: before/after photos + summary table (content/case_summary.json)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import site_pages as S
ROOT = Path(__file__).resolve().parent.parent
E = S.E
SUMMARY = json.loads((ROOT/'content/case_summary.json').read_text())
NOTE = '치료 전후 사진은 동일 환자의 기록으로 동의를 받아 게시했습니다. 치료 결과와 기간은 개인에 따라 다르며, 치근흡수·잇몸퇴축·충치·재발 등 부작용이 생길 수 있습니다.'

def _pair(cid, b, a, cls=''):
    return (f'<div class="cs-ba{cls}"><figure><img src="/images/case-ba/{cid}-{b}.webp" alt="치료 전" loading="lazy"><figcaption>치료 전</figcaption></figure>'
            f'<figure><img src="/images/case-ba/{cid}-{a}.webp" alt="치료 후" loading="lazy"><figcaption>치료 후</figcaption></figure></div>')

def render(cid, tag, title, duration, path):
    d = SUMMARY[cid]
    rows = [('주소', '“'+d['complaint']+'”'), ('환자', d['patient']), ('진단', d['diagnosis']), ('장치', d['appliance']), ('발치', d['extraction']), ('기간', duration)]
    if d['aux']: rows.append(('보조장치', d['aux']))
    if d['extra']: rows.append(('추가 치료', d['extra']))
    dl = ''.join(f'<div class="cs-r"><dt>{k}</dt><dd>{E(v)}</dd></div>' for k, v in rows)
    photos = ''
    if (ROOT/f'images/case-ba/{cid}-fb.webp').exists():
        photos += _pair(cid, 'fb', 'fa', ' cs-face')
    photos += _pair(cid, 'b', 'a')
    content = (f'<article class="cs content-width"><p class="cs-tag">{E(tag)}</p><h1>{E(title)}</h1>{photos}'
               f'<dl class="cs-dl">{dl}</dl><p class="cs-note">{NOTE}</p><a class="cs-back" href="/cases/">← 치료 증례 전체 보기</a></article>')
    html = S.page(path, title, f"{title} · {d['patient']} · {d['appliance']} · {duration}", content, {'@type': 'WebPage'})
    out = ROOT/path.strip('/')/'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(html)

if __name__ == '__main__':
    render('224342451500', '성장기 · 발치교정', '심한 덧니와 과개교합', '2년 5개월', '/cases/sample/')
    render('224491607359', '악교정 수술', '안면비대칭', '2년 2개월', '/cases/sample-3/')
