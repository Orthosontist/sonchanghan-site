"""Compact case pages: before/after photos + summary table (content/case_summary.json).
The longer blog write-up is not shown; its summary stays in meta/JSON-LD for search and AI readers."""
import json
from pathlib import Path
import site_pages as S
ROOT = Path(__file__).resolve().parent.parent
E = S.E
SUMMARY = json.loads((ROOT/'content/case_summary.json').read_text())
NOTE = '치료 전후 사진은 동일 환자의 기록으로 동의를 받아 게시했습니다. 치료 결과와 기간은 개인에 따라 다르며, 치근흡수·잇몸퇴축·충치·재발 등 부작용이 생길 수 있습니다.'

def duration(row):
    m = row.get('duration_months')
    if not m: return ''
    y, mo = divmod(int(m), 12)
    return ((f'{y}년 ' if y else '') + (f'{mo}개월' if mo else '')).strip()

LB = ('<dialog class="cs-lb" id="csLb"><button class="cs-lbx" aria-label="닫기">×</button>'
      '<figure><img alt="치료 전 파노라마"><figcaption>치료 전</figcaption></figure><figure><img alt="치료 후 파노라마"><figcaption>치료 후</figcaption></figure></dialog>'
      '<script>(()=>{const d=document.getElementById("csLb");if(!d)return;const im=d.querySelectorAll("img");'
      'document.querySelectorAll(".cs-zoom").forEach(z=>z.addEventListener("click",()=>{const u=z.dataset.full.split("|");im[0].src=u[0];im[1].src=u[1];d.showModal()}));'
      'd.addEventListener("click",e=>{if(e.target===d||e.target.closest(".cs-lbx"))d.close()})})()</script>')

def _pair(cid, b, a, cls=''):
    dt = SUMMARY.get(cid, {}).get('photo_dates') or ['', '']
    cap = lambda k, x: k + (f' · {x}' if x else '')
    return (f'<div class="cs-ba{cls}"><figure><img src="/images/case-ba/{cid}-{b}.webp" alt="치료 전" loading="lazy"><figcaption>{cap("치료 전", dt[0])}</figcaption></figure>'
            f'<figure><img src="/images/case-ba/{cid}-{a}.webp" alt="치료 후" loading="lazy"><figcaption>{cap("치료 후", dt[1])}</figcaption></figure></div>')

def render(cid, tag, title, dur, url, out, summary=''):
    d = SUMMARY[cid]
    rows = [('주소', '“'+d['complaint']+'”'), ('환자', d['patient']), ('진단', d['diagnosis']), ('장치', d['appliance']), ('발치', d['extraction']), ('기간', dur)]
    if d['aux']: rows.append(('보조장치', d['aux']))
    if d['extra']: rows.append(('추가 치료', d['extra']))
    dl = ''.join(f'<div class="cs-r"><dt>{k}</dt><dd>{E(v)}</dd></div>' for k, v in rows if v)
    photos = ''
    for ph in d.get('photos', [{'k': 'io', 'label': '구내 정면'}]):
        k = ph['k']
        if not (ROOT/f'images/case-ba/{cid}-{k}-b.webp').exists(): continue
        pair = _pair(cid, f'{k}-b', f'{k}-a', f' cs-{k}')
        if ph.get('full'):
            f = ph['full']
            pair = pair.replace('<div class="cs-ba', f'<div data-full="/images/case-ba/{cid}-{f}-b.webp|/images/case-ba/{cid}-{f}-a.webp" class="cs-zoom cs-ba', 1)
            pair = pair.replace('</div>', '<span class="cs-zhint">눌러서 전체 보기</span></div>', 1)
        photos += f'<p class="cs-cap">{E(ph["label"])}</p>' + pair
    if not photos: photos = '<div class="cs-nophoto">치료 전후 사진 준비 중</div>'
    content = (f'<article class="cs content-width"><p class="cs-tag">{E(tag)}</p><h1>{E(title)}</h1>{photos}'
               f'<dl class="cs-dl">{dl}</dl>{LB if "cs-zoom" in photos else ""}<p class="cs-note">{NOTE}</p><a class="cs-back" href="/cases/">← 치료 증례 전체 보기</a></article>')
    desc = summary or f"{title} · {d['patient']} · {d['appliance']} · {dur}"
    data = {'@type': 'MedicalWebPage', 'name': title, 'url': S.BASE+url, 'description': desc, 'inLanguage': 'ko-KR',
            'about': {'@type': 'MedicalCondition', 'name': d['diagnosis']},
            'mainEntity': {'@type': 'MedicalTherapy', 'name': d['appliance'], 'description': ' · '.join(x for x in [d['extraction'], dur, d['aux'], d['extra']] if x)}}
    html = S.page(url, title, desc, content, data)
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text(html)

def build(root, cases, case_titles):
    # Compact pages live at /cases/<id>/. The original write-ups (journal/*.html) are left as they are,
    # because rebuild_site reads their bodies back as source; every site link is pointed at the compact page.
    links = {}
    for row in cases:
        if row['id'] not in SUMMARY: continue
        tag, short = case_titles.get(row['id'], ('치료 증례', row['title']))
        url = f"/cases/{row['id']}/"
        render(row['id'], tag, short, duration(row), url, root/url.strip('/')/'index.html', row.get('summary', ''))
        links['/'+row['path']] = url
    for f in list(root.glob('*.html')) + [p for d in ('cases', 'guide', 'consultation', 'doctor', 'opening', 'about', 'journal') for p in (root/d).rglob('*.html')]:
        t = f.read_text(); n = t
        for old, new in links.items():
            n = n.replace(f'href="{old}"', f'href="{new}"').replace(f'href="{old.lstrip("/")}"', f'href="{new}"')
        if n != t: f.write_text(n)
