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
      '<figure><img alt="치료 전 파노라마 전체"><figcaption>치료 전</figcaption></figure><figure><img alt="치료 후 파노라마 전체"><figcaption>치료 후</figcaption></figure></dialog>')
ASP = {'prof': '4/3'}

def slider(b, a, alt='', asp='3/2', box_id='', lazy=True):
    ld = ' loading="lazy"' if lazy else ''
    return (f'<div class="bx"{f" id={chr(34)}{box_id}{chr(34)}" if box_id else ""} style="aspect-ratio:{asp}" role="slider" tabindex="0" '
            f'aria-label="치료 전 · 후 비교 (좌우로 끌어서 보기)" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50">'
            f'<img class="bx-a" src="{a}" alt="{E(alt)} 치료 후"{ld} decoding="async"><img class="bx-b" src="{b}" alt="{E(alt)} 치료 전"{ld} decoding="async">'
            f'<span class="bx-line" aria-hidden="true"><span class="bx-h"></span></span><span class="bx-t is-b">치료 전</span><span class="bx-t is-a">치료 후</span></div>')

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
    phs = [ph for ph in d.get('photos', [{'k': 'io', 'label': '구내 정면'}]) if (ROOT/f'images/case-ba/{cid}-{ph["k"]}-b.webp').exists()]
    if phs:
        u = lambda k, t: f'/images/case-ba/{cid}-{k}-{t}.webp'
        full = lambda ph: (u(ph['full'], 'b') + '|' + u(ph['full'], 'a')) if ph.get('full') else ''
        p0 = phs[0]
        dt = d.get('photo_dates') or ['', '']
        when = f'<p class="cs-when">촬영 {dt[0]} – {dt[1]} · 손창한 대표원장 진료</p>' if dt[0] else ''
        photos = when + slider(u(p0['k'], 'b'), u(p0['k'], 'a'), p0['label'], ASP.get(p0['k'], '3/2'), 'csBx', lazy=False)
        if len(phs) > 1:
            photos += '<div class="cs-tabs" role="tablist" data-for="csBx">' + ''.join(
                f'<button type="button" role="tab" aria-selected="{str(i == 0).lower()}"{" class=on" if i == 0 else ""} data-b="{u(ph["k"], "b")}" data-a="{u(ph["k"], "a")}" data-asp="{ASP.get(ph["k"], "3/2")}" data-full="{full(ph)}">{E(ph["label"])}</button>'
                for i, ph in enumerate(phs)) + '</div>'
        if any(ph.get('full') for ph in phs):
            photos += f'<button type="button" class="cs-full" data-full="{full(p0)}"{"" if p0.get("full") else " hidden"}>파노라마 전체 보기</button>' + LB
    if not photos: photos = '<div class="cs-nophoto">치료 전후 사진 준비 중</div>'
    acc = ''
    if d.get('dx_text'):
        acc = (f'<details class="cs-acc"><summary>진단 내용 보기<i aria-hidden="true"></i></summary><div class="cs-acc-b">'
               f'<h3>진단</h3><p>{E(d["dx_text"])}</p><h3>치료 계획</h3><p>{E(d["plan_text"])}</p></div></details>')
    content = (f'<article class="cs content-width"><p class="cs-tag">{E(tag)}</p><h1>{E(title)}</h1>{photos}'
               f'<dl class="cs-dl">{dl}</dl>{acc}<p class="cs-note">{NOTE}</p><a class="cs-back" href="/cases/">← 치료 증례 전체 보기</a></article><script src="/ba.js" defer></script>')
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
