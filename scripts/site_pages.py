"""Shared four-page presentation; article content stays in the existing pipeline."""
import html
import json
import re

from pathlib import Path as _PathForRoot
_ROOT = _PathForRoot(__file__).resolve().parents[1]
BASE = 'https://drsonchanghan.com'
KAKAO_CHAT = 'https://pf.kakao.com/_dvxkeX/chat'
E = lambda value: html.escape(str(value), quote=True)
NAV = [('/doctor/', '주치의 손창한'), ('/opening/', '진료 안내'), ('/guide/', '교정 고민'), ('/cases/', '치료 증례'), ('/consultation/', '상담 일기')]

# Clinic opening facts shared by the homepage section and /opening/.
OPENING_MONTH = '2027년 3월'
OPENING_PLACE = '광명사거리역(7호선) 3번 출구 · 해솔빌딩 6층'
# Change '현' to '전' when the fellowship ends (before the March 2027 opening).
CAREER_LINE = '현 서울대학교치과병원 치과교정과 임상강사'
SITE_NAME = '서울클리어치과교정과 광명점'
LEGAL_NAME = '서울클리어치과교정과의원 광명점'  # 사업자 정식 명칭
PARKING = '건물 지하 주차장(자주식 · 기계식) 무료'
# 공식 소개 한 문단 (개원 안내 페이지와 동일, 개원 후 마지막 문장 삭제)
INTRO_OFFICIAL = '서울클리어치과교정과의원 광명점은 광명사거리역 3번 출구 앞 해솔빌딩 6층에 있는 교정치과입니다. 서울대학교치과병원에서 수련한 치과교정과 전문의 손창한 대표원장이 성장기 아이부터 성인까지 치아교정을 진료하고, 스케일링·구강검진 등 기본 진료도 함께 합니다. 2027년 3월 8일 개원합니다.'
CLINIC_PHONE = '02-2612-2828'
CLINIC_FAX = '02-2612-2829'
NAVER_BOOKING = '#'  # 네이버 예약 링크 (개원 시 입력)
BIZ_NO = '385-30-01907'
NAVER_TALK = '#'  # 네이버 톡톡 링크 (talk.naver.com/...)
OPENING_ADDRESS = '경기도 광명시 광명로 896, 해솔빌딩 6층'
OPENING_WALK = '광명사거리역(7호선) 3번 출구에서 도보 1분'
OPENING_MAP_QUERY = '광명로 896 해솔빌딩'
OPENING_HOURS = [('월 · 수', '14:00 – 21:00 (야간진료)'), ('화 · 금', '10:00 – 19:00 (점심시간 13:00 – 14:00)'), ('토', '09:00 – 14:30 (점심시간 없음)'), ('휴진', '목요일 · 일요일 · 공휴일')]
CARE_AREAS = [
    ('6–12세', '성장기 교정', '턱 성장 조절, 영구치 나올 공간 확보'),
    ('12–19세', '청소년 교정', '치아 배열과 위아래 물림'),
    ('20세 이상', '성인 · 시니어 교정', '잇몸과 뼈 상태 확인 후 전체 · 부분 교정, 재교정'),
    ('전 연령', '브라켓 · 투명교정', '브라켓 교정, 투명교정(인비절라인 등)'),
    ('성인', '수술 · 비수술 교정', '원인이 턱뼈인지 치아인지 진단 후 결정'),
    ('전 연령', '기본 진료', '스케일링, 구강검진, 미백, 턱관절 치료, 간단한 충치 치료, 실런트'),
]
# Kakao Map embed ('지도 퍼가기') for 광명로 896, labelled 해솔빌딩 6층. Regenerate on map.kakao.com if the location changes.
KAKAO_MAP = {'timestamp': '1796307885299', 'key': '648zypwyhvb'}


CONSULT_GROUPS = [('kids', '어린이 교정'), ('before', '교정 시작 전'), ('surgery', '수술교정'), ('during', '교정 중 궁금증'), ('after', '교정 후 유지')]
CASE_GROUPS = [('full', '전체교정'), ('partial', '부분교정'), ('surgery', '수술교정'), ('growth', '성장기 교정'), ('aligner', '투명교정'), ('impacted', '매복치 견인')]
SUBMENU = {
    '/doctor/': [('/doctor/#philosophy', '진료 철학'), ('/doctor/#profile', '약력'), ('/doctor/#principles', '진료 원칙')],
    '/guide/': [('/guide/#symptom', '증상별'), ('/guide/#method', '치료 방법별'), ('/guide/#people', '나이·상황별')],
    '/consultation/': [(f'/consultation/#{k}', v) for k, v in CONSULT_GROUPS],
    '/cases/': [(f'/cases/#{k}', v) for k, v in CASE_GROUPS],
    '/opening/': [('/opening/#hours', '진료 시간'), ('/opening/#location', '오시는 길'), ('/opening/#first-visit', '처음 오시면'), ('/opening/#equipment', '진단 장비'), ('/opening/#care', '진료 분야')],
}


CLARITY = '<script data-clarity>(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);})(window,document,"clarity","script","zu5ynr3tju");</script>'


def navigation(active):
    links = ''.join(f'<a href="{url}"' + (' aria-current="page"' if url == active else '') + f'>{label}</a>' for url, label in NAV)
    mega = ''.join('<div>' + ''.join(f'<a href="{u}">{t}</a>' for u, t in SUBMENU.get(url, [])) + '</div>' for url, _ in NAV)
    fab = '<a class="talk-card" href="'+NAVER_TALK+'" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16v12H9l-5 4z"/><path d="M9 8v3M15 8v3"/></svg><strong>간편 1:1 상담</strong></a>'
    # 휴대폰 하단 바 (강조색은 예약 하나에만)
    ic = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
    fab += ('<nav class="bottom-bar" aria-label="빠른 메뉴"><a href="tel:'+CLINIC_PHONE.replace('-','')+'">'+ic('M6 3h4l2 5-3 2a12 12 0 0 0 5 5l2-3 5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 4 5a2 2 0 0 1 2-2z')+'전화</a>'
            '<a href="/opening/#location">'+ic('M12 21s7-6.500 7-12a7 7 0 0 0-14 0c0 5.500 7 12 7 12zM12 11.500a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5z')+'오시는 길</a>'
            '<a href="'+NAVER_TALK+'">'+ic('M4 5h16v11H11l-5 4v-4H4z')+'문의</a><a class="bb-book" href="'+NAVER_BOOKING+'">예약</a></nav>')
    # Side emblems (licensed SNU emblem). Rendered only when the approved file is present.
    emblem_file = next((f for f in ('snu-emblem.svg', 'snu-emblem.png') if (_ROOT/'images'/f).exists()), None)
    side = f'<div class="side-emblems" aria-hidden="true"><img src="/images/{emblem_file}" alt=""><img src="/images/{emblem_file}" alt=""></div>' if emblem_file else ''
    return side+'<a class="skip-link" href="#main-content">본문 바로가기</a><header class="site-header"><div class="site-header-inner"><a class="site-brand clinic-brand" href="/" aria-label="서울클리어치과교정과 광명점 홈"><img class="cb-logo" src="/images/seoulclear-logo.png" alt="서울 클리어 교정치과" width="618" height="111"><span class="cb-branch">광명점</span></a><nav class="site-nav" aria-label="주 메뉴">'+links+'<a class="nav-book" href="'+NAVER_BOOKING+'">예약</a></nav></div><div class="mega-menu"><div class="mega-grid">'+mega+'</div></div></header><script>(function(){var n=document.querySelectorAll(".site-nav a"),c=document.querySelectorAll(".mega-grid>div"),g=document.querySelector(".mega-grid");function f(){if(!g)return;var b=g.getBoundingClientRect().left;var h=0;n.forEach(function(a,i){if(c[i]){c[i].style.left=(a.getBoundingClientRect().left-b)+"px";h=Math.max(h,c[i].scrollHeight)}});if(h)g.style.height=(h+44)+"px"}f();addEventListener("resize",f);document.querySelector(".site-header").addEventListener("mouseenter",f)})();</script>'+fab


def footer():
    return '<footer class="site-footer"><div><strong>'+LEGAL_NAME+'</strong><p>대표 손창한 · 사업자등록번호 '+BIZ_NO+'</p><p>'+OPENING_ADDRESS+'</p><p>대표전화 '+CLINIC_PHONE+' <span class="ft-fax">· 팩스 '+CLINIC_FAX+'</span></p><p class="ft-network">서울클리어치과 치아교정 네트워크 · 전국 '+str(len(NETWORK_BRANCHES))+'곳 · 모든 원장 서울대 교정과 출신</p></div><a href="/opening/">진료 안내</a><a href="/about/">치과 기본 정보</a><a href="/medical-info/">의료정보 이용 안내</a><a href="https://blog.naver.com/ckdtgks" target="_blank" rel="noopener noreferrer">원장 블로그</a></footer>'


def person():
    return {'@type':'Person','@id':BASE+'/#author','name':'손창한','alternateName':'Son Chang Han','url':BASE+'/doctor/','jobTitle':'치과교정과 전문의 · 서울대학교치과병원 임상강사','sameAs':['https://blog.naver.com/ckdtgks'],'worksFor':{'@type':'Organization','name':'서울대학교치과병원'}}


def page(path, title, description, content, data):
    data = {'@context':'https://schema.org','@graph':(data['@graph'] if '@graph' in data else [data])+[person()]}
    encoded = json.dumps(data,ensure_ascii=False).replace('</','<\\/')
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="naver-site-verification" content="8a4c2e35112128d95ba61bfb9086642aeb8e21cc">
<title>{E(title)} | {SITE_NAME}</title><meta name="description" content="{E(description)}"><meta name="author" content="손창한">
<link rel="canonical" href="{BASE+path}"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR"><meta property="og:title" content="{E(title)} | 손창한"><meta property="og:description" content="{E(description)}"><meta property="og:url" content="{BASE+path}">
<script type="application/ld+json">{encoded}</script>
<link rel="stylesheet" href="/site.css">{CLARITY}</head><body class="site-page">{navigation('/cases/' if path.startswith('/cases/') else '/consultation/' if path.startswith('/consultation/') else '/guide/' if path.startswith('/guide/') else path)}<main id="main-content">{content}</main>{footer()}</body></html>
'''


def tile(row, case_titles):
    from case_duration import markup as duration_markup
    is_case = row['category'] == 'case'
    label, title = case_titles.get(row['id'], ('치료 증례', row['title'])) if is_case else ('상담 일기', row['title'])
    if is_case:title=row['title']
    return f'<a class="record-card {"case-record" if is_case else "journal-record"}" href="/{E(row["path"])}"><div class="record-copy"><p class="record-meta">{E(label)} <time datetime="{E(row["date"])}">{E(row["date"][:10])}</time></p><h2>{E(title)}</h2>{duration_markup(row)}<p>{E(row["summary"])}</p><span class="read-link">{"증례" if is_case else "일기"} 읽기 →</span></div></a>'


SHOW_CASE_PHOTOS = True


# 홈의 상담 일기 4개: 앞의 3개는 고정, 마지막 자리는 항상 가장 최근 글 (개원전·개원후 홈피 공통)
CONSULT_FIXED = ['224413505279', '224412518452', '224303524267']
def consult_picks(posts):
    ids = {p['id']: p for p in posts}
    new = [p for p in sorted(posts, key=lambda p: p['date'], reverse=True) if p.get('category') == 'consultation' and p['id'] not in CONSULT_FIXED]
    return [ids[i] for i in CONSULT_FIXED if i in ids] + new[:1]

def latest_attr(p):  # functions/index.js 가 이 표시를 보고 최신 글로 바꾼다
    return '' if p['id'] in CONSULT_FIXED else f' data-latest="{",".join(CONSULT_FIXED)}" data-id="{p["id"]}"'

def consultation_list(rows):
    import json as _json
    groups = _json.loads((_ROOT/'scripts/consultation_groups.json').read_text())
    names = dict(CONSULT_GROUPS)
    chips = '<button type="button" data-g="all" class="on">전체</button>' + ''.join(f'<button type="button" data-g="{k}">{v}</button>' for k, v in CONSULT_GROUPS)
    items = ''.join(f'<li data-g="{groups.get(r["id"], "other")}"><a href="/{E(r["path"])}"><span class="big-list-title">{E(r["title"])}</span><span class="consult-meta">{E(" · ".join(names.get(g, "") for g in groups.get(r["id"], "").split() if g in names))}<time datetime="{E(r["date"])}">{E(r["date"][:10].replace("-", "."))}</time></span></a></li>' for r in rows)
    return f'''<section class="gal-head"><div class="content-width"><h1>상담 일기</h1><p>진료실에서 자주 받는 질문에 먼저 짧게 답하고, 그 이유를 차근히 설명합니다.</p><div class="gal-chips" role="group" aria-label="상담 일기 분류">{chips}</div></div></section><section class="content-width gal-body"><p class="gal-total">상담 일기 <span class="gal-count">{len(rows)}</span></p><ol class="big-list consult-list">{items}</ol></section>'''+'<script>(function(){var b=document.querySelectorAll(".gal-chips button"),it=document.querySelectorAll("[data-g]:not(button)"),n=document.querySelector(".gal-count");function f(g){var c=0;b.forEach(function(y){y.classList.toggle("on",y.dataset.g===g)});it.forEach(function(i){var s=g==="all"||(" "+i.dataset.g+" ").indexOf(" "+g+" ")>=0;i.hidden=!s;if(s)c++});if(n)n.textContent=c}b.forEach(function(x){x.addEventListener("click",function(){history.replaceState(null,"",x.dataset.g==="all"?location.pathname:"#"+x.dataset.g);f(x.dataset.g)})});function h(){var g=location.hash.slice(1);f([].some.call(b,function(y){return y.dataset.g===g})?g:"all")}addEventListener("hashchange",h);h()})();</script>'


def case_gallery(rows, case_titles):
    _CASE_SUM = json.loads((_PathForRoot(__file__).resolve().parents[1]/'content/case_summary.json').read_text())
    from case_duration import markup as _dur
    from pathlib import Path as _P
    root = _P(__file__).resolve().parents[1]
    def group(label):
        groups = []
        for key, slug in (('수술교정', 'surgery'), ('부분교정', 'partial'), ('성장기', 'growth')):
            if key in label: groups.append(slug); break
        else:
            groups.append('full')
        if '매복' in label: groups.append('impacted')
        if '투명교정' in label: groups.append('aligner')
        return ' '.join(groups)
    ALSO_FULL = {'224342451500'}  # growth-stage case that is also a comprehensive (full) treatment
    chips = '<button type="button" data-g="all" class="on">전체</button>' + ''.join(f'<button type="button" data-g="{k}">{v}</button>' for k, v in CASE_GROUPS)
    items = ''
    for row in rows:
        label, short = case_titles.get(row['id'], ('치료 증례', row['title']))
        img = f'/images/case-ba/{row["id"]}-b.webp' if (_PathForRoot(__file__).resolve().parents[1]/f'images/case-ba/{row["id"]}-b.webp').exists() else f'/images/case-grid/{row["id"]}.webp'
        # Case photos stay hidden until high-quality originals are supplied (set SHOW_CASE_PHOTOS = True).
        has_img = SHOW_CASE_PHOTOS and (root/img.lstrip('/')).exists()
        _a = f'/images/case-ba/{row["id"]}-a.webp'
        if has_img and (root/_a.lstrip('/')).exists():
            from case_pages import slider as _slider
            pic = _slider(img, _a, short, '3/2')
        else:
            pic = f'<img src="{img}" alt="{E(short)} 치료 전 사진" loading="lazy" decoding="async">' if has_img else f'<span class="gal-ph-label">{E(label)}</span>'
        face = f'/images/case-grid/{row["id"]}-face.webp'
        if has_img and 'class="bx"' not in pic and (root/face.lstrip('/')).exists():
            # Surgical cases: intraoral and facial photos cross-fade in the same card.
            pic += f'<img class="gal-alt" src="{face}" alt="{E(short)} 치료 전 얼굴 사진" loading="lazy" decoding="async">'
        months = row.get('duration_months')
        dur = ''
        if months:
            y, m = divmod(int(months), 12)
            dur = ('약 ' if row.get('duration_approximate') else '') + (f'{y}년 ' if y else '') + (f'{m}개월' if m else '')
        _cs = _CASE_SUM.get(row['id'])
        meta = ' · '.join(x for x in ([_cs['appliance'].replace(' (부분)',''), '발치' if _cs['extraction'].startswith('발치') else '비발치', dur.replace('약 ','').strip()] if _cs else [label if has_img else '', ('치료 기간 ' + dur.strip()) if dur.strip() else '']) if x)
        items += f'<a class="gal-item" draggable="false" data-g="{group(label) + (' full' if row['id'] in ALSO_FULL else '')}" href="/{E(row["path"])}"><div class="gal-img{' has-img' if has_img else ''}">{pic}</div><h2>{E(short)}</h2><p>{E(meta)}</p></a>'
    script = '<script>(function(){var b=document.querySelectorAll(".gal-chips button"),it=document.querySelectorAll("[data-g]:not(button)"),n=document.querySelector(".gal-count");function f(g){var c=0;b.forEach(function(y){y.classList.toggle("on",y.dataset.g===g)});it.forEach(function(i){var s=g==="all"||(" "+i.dataset.g+" ").indexOf(" "+g+" ")>=0;i.hidden=!s;if(s)c++});if(n)n.textContent=c}b.forEach(function(x){x.addEventListener("click",function(){history.replaceState(null,"",x.dataset.g==="all"?location.pathname:"#"+x.dataset.g);f(x.dataset.g)})});function h(){var g=location.hash.slice(1);f([].some.call(b,function(y){return y.dataset.g===g})?g:"all")}addEventListener("hashchange",h);h()})();</script>'
    return f'''<section class="gal-head"><div class="content-width"><h1>치료 증례</h1><p>손창한 대표원장이 직접 진단 · 치료한 증례입니다.</p><p class="gal-note">치료 결과와 기간은 개인에 따라 다르며, 치근흡수·잇몸퇴축·충치·재발 등 부작용이 생길 수 있습니다.</p><div class="gal-chips" role="group" aria-label="증례 분류">{chips}</div></div></section><section class="content-width gal-body"><p class="gal-total">전체 증례 <span class="gal-count">{len(rows)}</span></p><div class="gal-grid">{items}</div></section>{script}<script src="/ba.js" defer></script>'''


def archive(kind, rows, case_titles, page_number=1):
    is_case = kind == 'case'
    if not is_case and page_number == 1:
        description = '진료실에서 자주 만나는 질문에 먼저 짧게 답하고, 그 이유를 차근히 설명합니다.'
        data = {'@type':'CollectionPage','name':'상담 일기','description':description,'url':BASE+'/consultation/','inLanguage':'ko-KR','author':{'@id':BASE+'/#author'},'mainEntity':{'@type':'ItemList','numberOfItems':len(rows),'itemListElement':[{'@type':'ListItem','position':i,'url':BASE+'/'+row['path'],'name':row['title']} for i,row in enumerate(rows,1)]}}
        return page('/consultation/','상담 일기',description,consultation_list(rows),data)
    if is_case and page_number == 1:
        description = '환자의 고민에서 진단, 치료계획과 결과까지. 치료를 선택한 이유와 과정을 기록합니다.'
        data = {'@type':'CollectionPage','name':'치료 증례','description':description,'url':BASE+'/cases/','inLanguage':'ko-KR','author':{'@id':BASE+'/#author'},'mainEntity':{'@type':'ItemList','numberOfItems':len(rows),'itemListElement':[{'@type':'ListItem','position':i,'url':BASE+'/'+row['path'],'name':row['title']} for i,row in enumerate(rows,1)]}}
        return page('/cases/','치료 증례',description,case_gallery(rows,case_titles),data)
    label, path, english = ('치료 증례','/cases/','Clinical cases') if is_case else ('상담 일기','/consultation/','Consultation journal')
    description = '환자의 고민에서 진단, 치료계획과 결과까지. 치료를 선택한 이유와 과정을 기록합니다.' if is_case else '진료실에서 자주 만나는 질문에 먼저 짧게 답하고, 그 이유를 차근히 설명합니다.'
    base_path = path
    page_count = max(1, (len(rows)+9)//10)
    start_index = (page_number-1)*10
    visible = rows[start_index:start_index+10]
    path = base_path if page_number == 1 else base_path+f'page/{page_number}/'
    content = f'<section class="page-heading"><div class="content-width"><h1>{label}</h1><p class="lead">{description}</p></div></section><div class="content-width archive-section"><p class="collection-count">전체 {len(rows)}편 · {page_number} / {page_count} 페이지</p><ol class="compact-record-list" start="{start_index+1}">'
    for i,row in enumerate(visible,start_index+1):
        content += f'<li><a href="/{E(row["path"])}"><span class="list-number" aria-hidden="true">{i:02}</span><span class="list-title">{E(row["title"])}</span><span aria-hidden="true">→</span></a></li>'
    content += '</ol><nav class="archive-pagination" aria-label="목록 페이지">'
    for number in range(1,page_count+1):
        target = base_path if number == 1 else base_path+f'page/{number}/'
        current = ' aria-current="page"' if number == page_number else ''
        content += f'<a href="{target}" aria-label="{number}페이지"{current}>{number}</a>'
    content += '</nav>'
    content += '<div class="record-grid '+('case-grid' if is_case else 'journal-grid')+'">'+''.join(tile(row,case_titles) for row in rows)+'</div>'
    if is_case: content += '<p class="case-note">개별 환자의 치료 기록입니다. 치료 방법과 기간, 결과는 환자의 상태에 따라 달라질 수 있습니다.</p>'
    content += '</div>'
    data = {'@type':'CollectionPage','name':label,'description':description,'url':BASE+path,'inLanguage':'ko-KR','author':{'@id':BASE+'/#author'},'mainEntity':{'@type':'ItemList','numberOfItems':len(rows),'itemListElement':[{'@type':'ListItem','position':i,'url':BASE+'/'+row['path'],'name':row['title']} for i,row in enumerate(rows,1)]}}
    return page(path,label,description,content,data)


CONCERNS = [
    ('/guide/surgery/', '주걱턱이나 얼굴 비대칭이 고민이에요', '교정만으로 가능한지, 수술이 필요한지'),
    ('/guide/protrusion/', '입이 튀어나와 보여요', '앞니 각도, 턱뼈 위치, 그리고 옆모습의 균형'),
    ('/guide/crowding/', '덧니가 있고 치아가 삐뚤어졌어요', '부족한 공간을 어디서, 얼마나 만들지'),
    ('/guide/clear-aligner/', '투명교정으로 할 수 있을까요', '투명교정으로 충분한 경우와 브라켓이 나은 경우'),
    ('/guide/kids/', '아이 교정, 언제 시작해야 할까요', '만 7세 첫 검진, 지금 시작할지 더 지켜볼지'),
    ('/guide/adult/', '40대 이후에도 교정할 수 있나요', '나이는 숫자일 뿐, 잇몸이 중요한 이유'),
]


def concerns():
    tiles = ''.join(f'<a class="concern-tile" href="{u}"><strong>{E(t)}</strong><span>{E(d)}</span><em>→</em></a>' for u, t, d in CONCERNS)
    chips = ''.join(f'<a href="/guide/#{k}">{v} →</a>' for k, v in (('symptom', '증상별'), ('method', '치료 방법별'), ('people', '나이·상황별')))
    return f'<section class="content-width big-section concern-section" id="concerns"><div class="big-bar"><h2 class="big-heading">어떤 고민이 있으세요?</h2><a class="big-more" href="/guide/">교정 고민 전체 →</a></div><div class="concern-grid">{tiles}</div><div class="concern-more"><span>다른 고민도 찾아보세요</span>{chips}</div></section>'


HOME_HERO_CASES = ['224342451500', '224353239670', '224348849201', '224363724085']
HOME_BA = ['224342451500', '224379790553', '224353239670', '224348849201', '224363724085', '224347421988', '224367766837']
HOME_CASES = ['224491607359', '224367766837', '224342451500']


NETWORK_BRANCHES = ['김해', '서울 창동', '하남 미사', '일산 화정', '서울 잠실', '서울 연신내', '서울 성북', '인천 청라', '서울 압구정', '군산', '평택 고덕', '부산 서면', '수원 망포', '광명']
HOME_CONCERNS = [('/guide/clear-aligner/','투명교정','투명교정으로 충분한 경우'),('/guide/kids/','우리 아이<br>첫 교정','지금 시작할지, 더 지켜볼지'),('/guide/protrusion/','돌출입','앞니 각도와 옆모습의 균형'),('/guide/surgery/','주걱턱','교정만으로 될지, 수술이 필요할지')]


def home(consultations, cases, case_titles):
    by_id = {r['id']: r for r in consultations + cases}
    names = dict(CONSULT_GROUPS); groups = json.loads((_ROOT/'scripts/consultation_groups.json').read_text())
    picks = consult_picks(list(by_id.values()))
    rows = ''.join(f'<li><a{latest_attr(r)} href="/{E(r["path"])}"><span>{E(r["title"])}</span></a></li>' for r in picks)
    def _ba(r):
        label, short = case_titles.get(r['id'], ('치료 증례', r['title']))
        return f'<a class="ba-item" href="/{E(r["path"])}"><div class="ba-pair"><figure><img src="/images/case-ba/{r["id"]}-b.webp" alt="{E(short)} 치료 전" loading="lazy" decoding="async"><figcaption>전</figcaption></figure><figure><img src="/images/case-ba/{r["id"]}-a.webp" alt="{E(short)} 치료 후" loading="lazy" decoding="async"><figcaption>후</figcaption></figure></div><span>{E(short)}</span></a>'
    ba = ''.join(_ba(by_id[i]) for i in HOME_BA if i in by_id and (_ROOT/f'images/case-ba/{i}-a.webp').exists())
    tiles = ''.join(f'<a class="mf-tile mf-t{k}" href="{u}"><span class="mf-tile-no">0{k}</span><strong>{t}</strong><small>{E(d)}</small><i>→</i></a>' for k,(u,t,d) in enumerate(HOME_CONCERNS,1))
    content = f'''<div class="mf">
<section class="mf-hero"><p class="mf-hello">언제 오시든,</p><h1>나의 <strong>교정 주치의</strong></h1><p class="mf-sub">아이 교정은 언제가 좋은지, 어른도 늦지 않았는지<br>광명에서, 서울대 교정과의 기준으로 답해 드립니다.</p>
<button type="button" class="mf-doccard" onclick="document.getElementById('doc-modal').showModal()" aria-haspopup="dialog"><figure class="mf-doc"><img src="/images/hero-photo.jpg" alt="교정과 전문의 손창한" fetchpriority="high"></figure><span class="mf-docname"><small>Dr. Son Changhan</small><strong><b>손창한</b> 대표원장</strong><i aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M6 18 18 6M8 6h10v10"/></svg></i></span><span class="mf-docline">서울대학교 치의학대학원 수석 졸업 · 서울대학교치과병원 수련</span></button></section>
<dialog id="doc-modal" class="doc-modal" onclick="if(event.target===this)this.close()"><div class="dm-inner"><button type="button" class="dm-close" onclick="this.closest('dialog').close()" aria-label="닫기"><svg viewBox="0 0 24 24"><path d="M5 5l14 14M19 5 5 19"/></svg></button><div class="dm-body"><div class="dm-quote" tabindex="-1" autofocus><p>시작할 때는 충분히 이해하고,<br>마칠 때는 서로 납득할 수 있는 것.</p><p>그것이 제가 생각하는<br><strong>\'좋은\' 교정 치료입니다.</strong></p></div><div class="cred"><div class="cred-top"><div class="cred-name"><h2><b>손창한</b><span class="cr-role">대표원장</span><span class="cr-sep">|</span><span>치과교정과 전문의</span><span class="cr-sep">|</span><span>치의학 박사</span></h2><p class="cred-en">Son Changhan, D.D.S., Ph.D., Board-Certified Orthodontist</p></div><div class="cred-badge" aria-label="서울대학교 치의학대학원 수석 졸업"><img src="/images/cred/laurel.svg" alt=""><div><small>서울대학교 치의학대학원</small><b>수석 졸업</b></div><img class="r" src="/images/cred/laurel.svg" alt=""></div></div><ul class="cred-main"><li><img src="/images/cred/mohw.svg" alt="">보건복지부 인증 치과교정과 전문의</li><li class="grp"><img src="/images/cred/snu.svg" alt=""><div><b>서울대학교</b><span>치의학대학원 졸업 (총장상)</span><span>치의학대학원 치과교정학 박사</span><span>치과병원 인턴 · 치과교정과 전공의 · 전임의 수료</span><span>통계학과 졸업</span></div></li><li><img src="/images/cred/kao.png" alt="">대한치과교정학회 인정의 · 정회원</li></ul><ul class="cred-sub"><li>현) 서울대학교치과병원 치과교정과 임상강사</li><li>현) 대한치과교정학회 교육위원회 위원</li><li>현) 대한치과교정학회 임상저널편집위원회 위원</li><li>AJODO · The Angle Orthodontist 등 SCIE급 국제학술지 논문 게재</li><li>APOC 2026 (싱가포르) Scientific Poster Competition 결선 진출</li></ul></div><a class="dm-more" href="/about/">논문·학회 활동 자세히 →</a></div><div class="dm-photo"><img src="/images/doctor-cutout.webp" alt="" loading="lazy"></div></div></dialog>
<section class="mf-sec mf-cases"><div class="mf-bar"><h2>치료 증례</h2><a href="/cases/">전체 보기 →</a></div><div class="ba-marquee"><div class="ba-track">{ba}{ba.replace('<a class="ba-item"','<a aria-hidden="true" tabindex="-1" class="ba-item"')}</div></div><p class="mf-note">치료 결과와 기간은 개인에 따라 다르며, 치근흡수·잇몸퇴축·충치·재발 등 부작용이 생길 수 있습니다.</p></section>
<section class="mf-sec mf-tour"><div class="mf-bar"><h2>공간 둘러보기</h2></div><figure class="mf-tour-img"><img src="/images/interior-01.webp" alt="서울클리어치과교정과 광명점 입구와 대기실" loading="lazy" decoding="async"><figcaption>인테리어 시안 이미지 · 개원 후 실제 사진으로 바뀝니다</figcaption></figure></section>
<section class="mf-sec mf-concerns"><h2>어떤 고민이 있으세요?</h2><div class="mf-tiles">{tiles}</div><a class="mf-more" href="/guide/"><span>다른 고민이<br>있다면?</span><i>→</i></a></section>
<section class="mf-sec mf-consult"><div class="mf-bar"><h2>상담 일기</h2><a href="/consultation/">전체 보기 →</a></div><ol>{rows}</ol></section>
<section class="mf-sec mf-visit" id="location"><h2>오시는 길</h2><p class="mf-addr"><strong>광명사거리역 3번 출구</strong><br>{OPENING_ADDRESS}</p><dl class="mf-hours">{''.join(f'<div><dt>{d}</dt><dd>{h}</dd></div>' for d,h in OPENING_HOURS)}</dl><div class="mf-map">{mf_map()}</div><div class="mf-visit-links"><a href="tel:{CLINIC_PHONE}">{CLINIC_PHONE}</a><a href="https://map.naver.com/p/search/{OPENING_MAP_QUERY.replace(' ', '%20')}" target="_blank" rel="noopener noreferrer">네이버 지도 길찾기 →</a><a href="/opening/">진료 안내·장비 →</a></div></section>
</div>'''
    return page('/','광명사거리역 교정치과',f'{SITE_NAME}. 광명사거리역 3번 출구, 교정과 전문의 손창한 원장이 진단부터 유지관리까지 직접 진료하는 교정 치과입니다.',content,{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':SITE_NAME,'inLanguage':'ko-KR','author':{'@id':BASE+'/#author'}})


FIRST_VISIT = [
    ('상담', '기본 X-ray와 입안 사진을 찍고 상담합니다.'),
    ('정밀 검사', '교정이 필요하면 X-ray, 얼굴 사진, 구강 스캔을 기록합니다.'),
    ('진단 설명', '다음 내원 때 진단과 치료 계획, 기간을 설명드립니다.'),
]


def first_visit(heading_tag='h2', more=False):
    arrow = '<i class="fv-line" aria-hidden="true"><svg viewBox="0 0 12 12" width="12" height="12"><path d="M2 1.5 L9.5 6 L2 10.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></i>'
    steps = ''.join(f'<li><div class="fv-head"><span class="fv-dot">{n}</span>{arrow if n < len(FIRST_VISIT) else ""}</div><strong>{E(t)}</strong><p>{E(d)}</p></li>' for n, (t, d) in enumerate(FIRST_VISIT, 1))
    link = '<a class="big-more" href="/opening/#first-visit">첫 방문 안내 →</a>' if more else ''
    bring = '' if more else '<p class="first-visit-bring"><strong>오실 때</strong> 복용 중인 약을 알려주시고, 다른 치과에서 찍은 X-ray나 이전 교정 기록이 있다면 가져와 주세요. 아이는 보호자와 함께 와 주세요.</p>'
    return f'<div class="big-bar"><{heading_tag} class="big-heading">처음 오시면</{heading_tag}>{link}</div><div class="fv-flow"><ol>{steps}</ol></div>'


def mf_map():
    t, k = KAKAO_MAP['timestamp'], KAKAO_MAP['key']
    return f'''<div class="location-map"><button type="button" class="map-guard" onclick="this.parentNode.classList.add('is-active')">지도를 누르면 확대·이동할 수 있습니다</button><div id="daumRoughmapContainer{t}" class="root_daum_roughmap root_daum_roughmap_landing"></div><script charset="UTF-8" class="daum_roughmap_loader_script" src="https://t1.kakaocdn.net/kakaomapweb/roughmap/loader/prod/roughmapLoader.js"></script><script charset="UTF-8">new daum.roughmap.Lander({{"timestamp":"{t}","key":"{k}","mapWidth":"680","mapHeight":"380"}}).render();</script></div>'''


def location_block(heading_tag='h2'):
    q = OPENING_MAP_QUERY.replace(' ', '%20')
    t, k = KAKAO_MAP['timestamp'], KAKAO_MAP['key']
    return f'''<div class="location-layout"><div class="location-map"><button type="button" class="map-guard" onclick="this.parentNode.classList.add('is-active')">지도를 누르면 확대·이동할 수 있습니다</button><div id="daumRoughmapContainer{t}" class="root_daum_roughmap root_daum_roughmap_landing"></div><script charset="UTF-8" class="daum_roughmap_loader_script" src="https://t1.kakaocdn.net/kakaomapweb/roughmap/loader/prod/roughmapLoader.js"></script><script charset="UTF-8">new daum.roughmap.Lander({{"timestamp":"{t}","key":"{k}","mapWidth":"640","mapHeight":"360"}}).render();</script></div><div class="location-info"><{heading_tag} class="big-heading">오시는 길</{heading_tag}><p class="location-address">{OPENING_ADDRESS}</p><p class="location-walk">{OPENING_WALK}</p><div class="hero-actions"><a class="primary-link" href="https://map.naver.com/p/search/{q}" target="_blank" rel="noopener noreferrer">네이버 지도로 길찾기</a><a class="secondary-link" href="https://map.kakao.com/?q={q}" target="_blank" rel="noopener noreferrer">카카오맵</a></div></div></div>'''


def equipment_block():
    def card(e):
        key, name, head, desc, spec = e
        st = f'<p class="eq-spec">{spec}</p>' if spec else ''
        if key == 'scan':
            return f'<div class="eq-card eq-it"><div class="eq-ct-copy"><small>{name}</small><strong>{head}</strong><p>{desc}</p>{st}</div><img class="eq-it-img" src="/images/equip-itero.webp" alt="iTero Lumina 구강 스캐너" loading="lazy" decoding="async"></div>'
        if key == 'ct':
            return f'<div class="eq-card eq-ct"><div class="eq-ct-copy"><small>{name}</small><strong>{head}</strong><p>{desc}</p>{st}</div><img src="/images/equip-ct.webp" alt="RAYQuantum CT 장비" loading="lazy" decoding="async"></div>'
        img, alt = ('webceph', '측면 두부 방사선 사진 위에 턱과 치아, 옆모습 선을 그린 분석 화면') if 'WebCeph' in name else ('boneage', '성장기 아이의 손과 손목 뼈, 성장판 위치를 표시한 그림')
        return f'<div class="eq-card eq-x"><div class="eq-ct-copy"><small>{name}</small><strong>{head}</strong><p>{desc}</p>{st}</div><img src="/images/equip-{img}.webp" alt="{alt}" loading="lazy" decoding="async"></div>'
    cards = ''.join(card(e) for e in EQUIPMENT)
    return f'<section class="content-width big-section doc-page" id="equipment"><h2 class="big-heading">진단 장비</h2><div class="eq-grid4">{cards}</div></section>'


def opening():
    def _hr(d, h):
        t, _, note = h.partition(' (')
        note = note.rstrip(')')
        b = ' hr-b' if ('야간' in h or d.startswith('토')) else ''
        return f'<div class="hr-row{b}"><span class="hr-d">{d}</span><span class="hr-t">{t}' + (f'<small>{note}</small>' if note else '') + '</span></div>'
    hours = '<div class="hrs">' + ''.join(_hr(d, h) for d, h in OPENING_HOURS) + '</div>'
    areas = ''.join(f'<div><span>{a}</span><h3>{t}</h3><p>{d}</p></div>' for a, t, d in CARE_AREAS)
    content = f'''<section class="gal-head"><div class="content-width"><h1>진료 안내</h1><p>진료 시간, 오시는 길, 첫 방문 순서와 진단 장비를 안내합니다.</p></div></section><section class="content-width credentials-section opening-facts-section doc-page" id="hours"><h2 class="big-heading">진료 시간</h2><dl class="profile-facts"><div><dt>진료 시간</dt><dd>{hours}</dd></div><div><dt>예약</dt><dd>전화 {CLINIC_PHONE} · <a href="{NAVER_BOOKING}">네이버 예약</a></dd></div><div><dt>주차</dt><dd>{PARKING}</dd></div></dl></section><section class="content-width location-section opening-location" id="location">{location_block()}</section><section class="content-width big-section doc-page" id="first-visit">{first_visit()}</section>{equipment_block()}<section class="content-width care-areas doc-page big-section-last" id="care"><h2 class="big-heading">진료 분야</h2><div class="care-grid">{areas}</div></section>'''
    return page('/opening/','진료 안내',f'{SITE_NAME} 진료 시간, 예약 방법, 주차, 첫 방문 안내와 오시는 길. 광명사거리역 3번 출구 도보 1분.',content,{'@type':'WebPage','url':BASE+'/opening/','name':'진료 안내','inLanguage':'ko-KR','about':{'@id':BASE+'/#author'}})


FACTS_AS_OF = '2026년 12월'
EQUIPMENT = [
    ('ct', 'Ray CT', '저선량 CT', '매복치아, 안면 골격 분석, 얼굴 균형(E-line) 분석 등의 목적으로 사용합니다.', 'RAYQuantum SC 5D · 촬영 범위 16×10cm · 150μm 고해상도 · 측면 두부(세팔로) 촬영 겸용'),
    ('scan', 'iTero Lumina 구강 스캐너', '본뜨기 대신 디지털 스캔', '불편한 본뜨기 대신 디지털로 치열을 기록하고, 치료 후 모습을 미리 확인합니다.', 'iTero Lumina · Multi-Direct Capture · 이전 모델 대비 3배 넓은 시야, 2배 빠른 스캔'),
    ('ai', 'WebCeph AI 분석', '옆모습 X-ray를 AI로 계측합니다.', '측면 두부 방사선 사진에서 계측점을 찾아 치아와 턱의 위치, 옆모습 균형을 수치로 보여드립니다. 원장이 결과를 확인한 뒤 진단에 반영합니다.', ''),
    ('bone', 'VUNO Med-BoneAge', '손 X-ray로 뼈 나이를 확인합니다.', '성장기 아이의 손 X-ray로 뼈 나이를 측정해 남은 성장을 그래프로 설명드립니다. 아이 교정을 지금 시작할지, 더 지켜볼지 판단하는 근거가 됩니다.', ''),
]
EQUIP_ICONS = {
    'scan': '<svg viewBox="0 0 32 32"><rect x="12" y="3" width="8" height="18" rx="3"/><path d="M14 21v6a2 2 0 0 0 4 0v-6M12 8h8"/></svg>',
    'ai': '<svg viewBox="0 0 32 32"><path d="M5 27h22M9 23V14M15 23V8M21 23v-6M27 23V11"/></svg>',
    'bone': '<svg viewBox="0 0 32 32"><path d="M10 28v-9l-3-5a1.6 1.6 0 0 1 2.8-1.6L12 15V6a1.6 1.6 0 0 1 3.2 0v8V4.5a1.6 1.6 0 0 1 3.2 0V14V6a1.6 1.6 0 0 1 3.2 0v9V9a1.6 1.6 0 0 1 3.2 0v11c0 4.5-2.5 8-7 8z"/></svg>',
}
PAPERS = [
    ('제1저자', 'Son CH, An JS, Yi WJ, Ahn SJ.', 'Bone mineral density and anatomic limitations of miniscrew placement at buccal interradicular sites: A quantitative computed tomography study.', 'American Journal of Orthodontics and Dentofacial Orthopedics', '2025', 'https://pubmed.ncbi.nlm.nih.gov/40029233/', 'https://doi.org/10.1016/j.ajodo.2025.01.014', '박사 학위 연구'),
    ('공저자', 'An JS, Son CH, Ahn SJ.', 'In situ evaluation of oral pathogen adhesion to orthodontic bracket materials: a split-mouth design with balanced allocation.', 'The Angle Orthodontist', '2026', 'https://pubmed.ncbi.nlm.nih.gov/42730540/', 'https://doi.org/10.2319/042426-385.1', ''),
    ('제1저자', '손창한, 안석준.', '하악 측절치 결손과 하악 제1대구치 유착을 보이는 환자에서 자가치아이식을 이용한 치험례', '대한치과교정학회 임상저널 15권 3호, 250–259', '2025', 'https://scholar.kyobobook.co.kr/article/detail/4050071572106', '', '증례 보고'),
]


def about(n_consult, n_case):
    hours = '<br>'.join(f'{d} {h}' for d, h in OPENING_HOURS)
    def paper(p):
        role, authors, title, journal, year, url, doi, note = p
        links = f'<a href="{url}" target="_blank" rel="noopener noreferrer">원문</a>' + (f' · <a href="{doi}" target="_blank" rel="noopener noreferrer">DOI</a>' if doi else '')
        return f'<li><span class="fx-tag">{role}</span>{E(authors)} <cite>{E(title)}</cite> <em>{E(journal)}</em>, {year}.{(" " + note + ".") if note else ""} {links}</li>'
    papers = ''.join(paper(p) for p in PAPERS)
    rows = [
        ('위치', f'{OPENING_ADDRESS} — {OPENING_WALK} (<a href="https://map.naver.com/p/search/{OPENING_MAP_QUERY.replace(" ", "%20")}" target="_blank" rel="noopener noreferrer">네이버 지도</a>)'),
        ('주차', PARKING),
        ('개원·진료', '2027년 3월 8일 개원 · 치아교정 중심 진료 (스케일링·구강검진·미백·턱관절 치료·간단한 충치 치료·실런트 포함)'),
        ('진료시간', hours),
        ('대표원장', '손창한 — 보건복지부 인증 치과교정과 전문의 · 대한치과교정학회 인정의 (<a href="/doctor/">주치의 손창한</a>)'),
        ('학력·수련', '서울대학교 통계학과 졸업<br>서울대학교 치의학대학원 수석 졸업 (서울대학교 총장상)<br>서울대학교 치의학대학원 치과교정학 박사<br>서울대학교치과병원 인턴 수료<br>서울대학교치과병원 치과교정과 전공의(레지던트)·전임의(펠로우) 수료'),
        ('논문', f'<ul class="fx-papers">{papers}</ul>'),
        ('학회 활동', '대한치과교정학회 교육위원회 위원, 임상저널편집위원회 위원, 정회원<br><br>APOC 2026(15th Asian Pacific Orthodontic Congress, 싱가포르) Scientific Poster Competition 결선 진출 — <cite>Non-surgical Orthodontic Treatment of Open Bite Using Two Types of Absolute Anchorage: A Case Report</cite><br><br>2024 TAO APOC Taipei(제37회 대만교정학회 연차대회·제14회 APOC, 2024.12.03–05) 전자포스터 R007 발표 — <cite>Differences in Bone Mineral Density at Buccal Interradicular Sites: A Quantitative Computed Tomography Study</cite>'),
        ('진단 장비', '저선량 CT — RAYQuantum SC 5D (촬영 범위 16×10cm, 세팔로 겸용)<br>구강 스캐너 — iTero Lumina<br>측면 두부 방사선 AI 계측 — WebCeph<br>골연령 분석 — VUNO Med-BoneAge'),
        ('네트워크', f'<a href="https://seoulclear.com" target="_blank" rel="noopener noreferrer">서울클리어치과 치아교정 네트워크</a> 전국 {len(NETWORK_BRANCHES)}곳 · 모든 대표원장이 서울대학교 치의학과 졸업, 서울대학교치과병원 교정과 정규 수련'),
        ('공개 자료', f'<a href="/consultation/">상담 일기 {n_consult}편</a> · <a href="/cases/">치료 증례 {n_case}건</a> · <a href="/guide/">교정 고민</a>'),
        ('연락처', f'{LEGAL_NAME} · 대표전화 {CLINIC_PHONE} · 사업자등록번호 {BIZ_NO} · 대표 손창한'),
    ]
    dl = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)
    content = f'''<section class="gal-head"><div class="content-width"><h1>치과 기본 정보 <small class="fx-asof">({FACTS_AS_OF} 기준)</small></h1><p>{INTRO_OFFICIAL}</p></div></section>
<section class="content-width doc-page fx-page"><dl class="fx-list">{dl}</dl><p class="case-note">논문과 학회 기록은 대표원장의 연구·발표 이력이며, 개별 환자의 치료 결과를 보장하지 않습니다. 내용이 바뀌면 기준 날짜와 함께 고칩니다.</p></section>'''
    person = {'@type': 'Person', '@id': BASE + '/#author', 'name': '손창한', 'alternateName': 'Chang-Han Son', 'jobTitle': '대표원장, 치과교정과 전문의',
              'alumniOf': {'@type': 'CollegeOrUniversity', 'name': '서울대학교 치의학대학원'},
              'hasCredential': [{'@type': 'EducationalOccupationalCredential', 'credentialCategory': '전문의', 'name': '보건복지부 인증 치과교정과 전문의'}, {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'degree', 'name': '치의학박사 (치과교정학)'}],
              'memberOf': {'@type': 'Organization', 'name': '대한치과교정학회'},
              'sameAs': ['https://pubmed.ncbi.nlm.nih.gov/?term=Son+Chang-Han%5BAuthor%5D'],
              'subjectOf': [{'@type': 'ScholarlyArticle', 'headline': p[2], 'isPartOf': p[3], 'datePublished': p[4], 'url': p[5]} for p in PAPERS]}
    clinic = {'@type': 'Dentist', 'name': SITE_NAME, 'url': BASE + '/', 'telephone': CLINIC_PHONE, 'medicalSpecialty': 'Orthodontic',
              'address': {'@type': 'PostalAddress', 'streetAddress': '광명로 896, 해솔빌딩 6층', 'addressLocality': '광명시', 'addressRegion': '경기도', 'addressCountry': 'KR'},
              'founder': {'@id': BASE + '/#author'}, 'parentOrganization': {'@type': 'Organization', 'name': '서울클리어치과 치아교정 네트워크', 'url': 'https://seoulclear.com'}}
    data = {'@type': 'AboutPage', 'url': BASE + '/about/', 'name': '치과 기본 정보', 'inLanguage': 'ko-KR', 'dateModified': '2026-12-21', 'mainEntity': [clinic, person]}
    return page('/about/', '치과 기본 정보', f'{SITE_NAME} 위치, 개원, 진료시간과 대표원장 손창한의 자격·논문·학회 활동을 {FACTS_AS_OF} 기준으로 정리했습니다.', content, data)


def medical_info():
    content = '''<section class="gal-head"><div class="content-width"><h1>의료정보 이용 안내</h1><p>이 사이트의 글이 어떻게 만들어지고, 어떻게 읽으시면 좋은지 안내합니다.</p></div></section>
<section class="content-width big-section doc-page medical-info"><h2 class="big-heading">누가 쓰고 검토하나요</h2><p>상담 일기, 치료 증례, 교정 고민 안내는 치과교정과 전문의 손창한이 직접 쓰고 검토합니다. 교정 고민 안내에는 최종 확인 시점을 함께 적고, 내용이 바뀌면 날짜를 고칩니다.</p>
<h2 class="big-heading">어떤 근거로 쓰나요</h2><p>교정학 교과서와 학술 문헌, 학회 권고, 진료 경험을 바탕으로 씁니다. 근거가 분명하지 않은 내용은 단정하지 않고, 개인에 따라 달라질 수 있는 부분은 그렇다고 적습니다.</p>
<h2 class="big-heading">일반 정보이며 진단을 대신하지 않습니다</h2><p>이 사이트의 글은 이해를 돕기 위한 일반적인 정보입니다. 치료가 필요한지, 어떤 방법이 맞는지, 기간과 비용은 직접 검사한 뒤에 정해집니다.</p>
<h2 class="big-heading">치료 증례에 대해</h2><p>치료 증례에서 개인을 알아볼 수 있는 정보는 가렸으며, 같은 결과를 보장하지 않습니다. 교정치료는 치근흡수, 잇몸퇴축, 충치, 재발 등의 부작용이 생길 수 있습니다.</p>
<h2 class="big-heading">틀린 내용을 발견하셨다면</h2><p>잘못된 정보나 바뀐 내용을 발견하시면 <a href="https://pf.kakao.com/_dvxkeX/chat" target="_blank" rel="noopener noreferrer">카카오톡</a>으로 알려주세요. 확인 후 고치겠습니다. 개인 진료 기록이나 사진은 공개된 곳에 올리지 말아 주세요.</p>
<p class="case-note">최종 확인 2026년 12월</p></section>'''
    data = {'@type': 'WebPage', 'url': BASE + '/medical-info/', 'name': '의료정보 이용 안내', 'inLanguage': 'ko-KR', 'dateModified': '2026-12-15'}
    return page('/medical-info/', '의료정보 이용 안내', f'{SITE_NAME} 사이트의 글을 누가 쓰고 검토하는지, 근거와 이용 시 유의할 점을 안내합니다.', content, data)


def doctor():
    content = '''<section class="gal-head"><div class="content-width"><h1>주치의 손창한</h1><p class="doc-intro">손창한 원장은 서울대학교 치의학대학원을 수석 졸업하고, 서울대학교치과병원에서 치과교정과 전문의 수련을 마쳤습니다. 매년 배출되는 치과의사 가운데 <strong>0.5%<sup><a href="#note-1">1</a></sup></strong>만 거치는 과정입니다.</p></div></section><section class="content-width doctor-layout doc-page" id="philosophy"><div class="doctor-portrait"><img src="/images/profile-outdoor.jpg" alt="교정과 전문의 손창한" decoding="async"></div><div><h2 class="big-heading">먼저 당신을 이해하고,<br>함께 답을 찾습니다.</h2><div class="doctor-letter"><p>비슷한 치열이라도 교정을 고민하는 이유는 저마다 다릅니다. 먼저 당신을 이해하고, 그 이해를 바탕으로 진단합니다.</p><p>시작할 때는 충분히 이해하고,<br>마칠 때는 서로 납득할 수 있는 것.</p><p>그리고 몇 년 뒤 정기검진에서<br>웃으며 다시 만날 수 있는 것.</p><p>저에게는, 그것이 좋은 교정입니다.</p></div></div></section><section class="content-width credentials-section doc-page" id="profile"><h2 class="big-heading">약력</h2><div class="doc-cred"><div class="cred"><div class="cred-top"><div class="cred-name"><h2><b>손창한</b><span class="cr-role">대표원장</span><span class="cr-sep">|</span><span>치과교정과 전문의</span><span class="cr-sep">|</span><span>치의학 박사</span></h2><p class="cred-en">Son Changhan, D.D.S., Ph.D., Board-Certified Orthodontist</p></div><div class="cred-badge" aria-label="서울대학교 치의학대학원 수석 졸업"><img src="/images/cred/laurel.svg" alt=""><div><small>서울대학교 치의학대학원</small><b>수석 졸업</b></div><img class="r" src="/images/cred/laurel.svg" alt=""></div></div><ul class="cred-main"><li><img src="/images/cred/mohw.svg" alt="">보건복지부 인증 치과교정과 전문의</li><li class="grp"><img src="/images/cred/snu.svg" alt=""><div><b>서울대학교</b><span>치의학대학원 졸업 (총장상)</span><span>치의학대학원 치과교정학 박사</span><span>치과병원 인턴 · 치과교정과 전공의 · 전임의 수료</span><span>통계학과 졸업</span></div></li><li><img src="/images/cred/kao.png" alt="">대한치과교정학회 인정의 · 정회원</li></ul><ul class="cred-sub"><li>현) 서울대학교치과병원 치과교정과 임상강사</li><li>현) 대한치과교정학회 교육위원회 위원</li><li>현) 대한치과교정학회 임상저널편집위원회 위원</li><li>AJODO · The Angle Orthodontist 등 SCIE급 국제학술지 논문 게재</li><li>APOC 2026 (싱가포르) Scientific Poster Competition 결선 진출</li></ul></div><a class="dm-more" href="/about/">논문·학회 활동 자세히 →</a></div><p class="doc-note" id="note-1"><sup>1</sup> 매년 전국 11개 치과대학에서 배출되는 치과의사는 약 800명입니다. 그 가운데 서울대학교치과병원 치과교정과에서 수련받을 수 있는 교정과 전문의는 전국에서 단 4명입니다.</p></section><section class="principles doc-page" id="principles"><div class="content-width"><h2 class="big-heading">진료의 원칙</h2><div class="principle-grid"><div><span>01</span><h3>모든 판단에는 이유가 있습니다.</h3><p>발치와 비발치, 장치의 선택, 치료의 방향까지. 충분한 근거 위에서 판단하고 그 이유를 설명합니다.</p></div><div><span>02</span><h3>치료는 함께 결정합니다.</h3><p>충분한 설명을 바탕으로 치료의 방향을 함께 고민합니다. 환자가 무엇을 궁금해하는지 놓치지 않습니다.</p></div><div><span>03</span><h3>장치를 떼는 날이 끝이 아닙니다.</h3><p>장치를 제거한 뒤에도 유지와 변화를 함께 살핍니다.</p></div></div></div></section>'''
    return page('/doctor/','주치의 손창한','교정과 전문의 손창한의 진료 철학과 약력. 서울대학교 치의학대학원 수석 졸업, 서울대학교치과병원 치과교정과 전문의 수련, 치의학박사.',content,{'@type':'ProfilePage','url':BASE+'/doctor/','name':'주치의 손창한','mainEntity':{'@id':BASE+'/#author'}})


def _guide_maps():
    import guide_pages
    names = {f'/guide/{g["slug"]}/': g['menu'] + ' 가이드' for g in guide_pages.GUIDES}
    by_post = {}
    for key in ('start', 'consults'):
        for g in guide_pages.GUIDES:
            for i in g[key]:
                by_post.setdefault(i, f'/guide/{g["slug"]}/')
    by_post.update({i: f'/guide/{slug}/' for i, slug in guide_pages.PRIMARY.items()})
    return names, by_post


def related_block(row, consultations):
    groups = json.loads((_ROOT/'scripts/consultation_groups.json').read_text())
    mine = set(groups.get(row['id'], '').split())
    picks = [r for r in consultations if r['id'] != row['id'] and mine & set(groups.get(r['id'], '').split())][:4]
    GUIDE_NAMES, by_post = _guide_maps()
    guide = by_post.get(row['id'])
    if not picks and not guide: return ''
    items = ''.join(f'<li><a href="/{E(r["path"])}">{E(r["title"])}</a></li>' for r in picks)
    g = f'<p class="related-guide"><a href="{guide}">{E(GUIDE_NAMES[guide])} →</a></p>' if guide else ''
    return f'<aside class="related-posts" data-related><h2>함께 읽으면 좋은 글</h2>{g}<ul>{items}</ul></aside>'


def faq_ld(row):
    if not row['title'].rstrip().endswith('?'): return ''
    data = {'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':row['title'],'acceptedAnswer':{'@type':'Answer','text':row['summary']}}]}
    return '<script type="application/ld+json" data-faq>'+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+'</script>'


def decorate_article(text, active, row=None, consultations=None):
    # Safe shell-only changes: keep all original clinical prose and images intact.
    text = text.replace(BASE+'/#about',BASE+'/doctor/').replace('href="/#about"','href="/doctor/"').replace('href="../index.html#about"','href="/doctor/"')
    if '/site.css' not in text: text = text.replace('</head>','<link rel="stylesheet" href="/site.css"></head>')
    text = re.sub(r'<a class="skip-link".*?</a>', '', text, flags=re.S)
    text = re.sub(r'<header\b[^>]*>.*?</header>', '', text, count=1, flags=re.S)
    # Remove shell pieces injected by earlier builds so repeated rebuilds stay idempotent.
    text = re.sub(r'<div[^>]*class="side-emblems"[^>]*>.*?</div>', '', text, flags=re.S)
    text = re.sub(r'<div class="m-cta">.*?</div>', '', text, flags=re.S)
    text = re.sub(r'<a class="talk-card".*?</a>', '', text, flags=re.S)
    text = re.sub(r'<nav[^>]*class="bottom-bar"[^>]*>.*?</nav>', '', text, flags=re.S)
    text = re.sub(r'<footer[^>]*class="site-footer"[^>]*>.*?</footer>', '', text, flags=re.S)
    text = re.sub(r'<p class="eyebrow">[^<]*손창한의 기록</p>', '<p class="eyebrow">'+('치료 증례' if active == '/cases/' else '상담 일기')+'</p>', text)
    text = text.replace('</body>', footer()+'</body>', 1)
    text = re.sub(r'<div[^>]*class="fab"[^>]*>.*?</div>', '', text, flags=re.S)
    text = re.sub(r'<script>\(function\(\)\{var n=document\.querySelectorAll\("\.site-nav a"\).*?</script>', '', text, flags=re.S)
    text = re.sub(r'<body[^>]*>', '<body class="article-page">'+navigation(active), text, count=1)
    text = re.sub(r'<aside[^>]*class="related-posts"[^>]*>.*?</aside>', '', text, flags=re.S)
    text = re.sub(r'<script[^>]*\bdata-faq\b[^>]*>.*?</script>', '', text, flags=re.S)
    text = re.sub(r'<script[^>]*\bdata-clarity\b[^>]*>.*?</script>', '', text, flags=re.S)
    text = text.replace('</head>', CLARITY + '</head>', 1)
    if row is not None and row.get('category') == 'consultation':
        text = text.replace('</head>', faq_ld(row)+'</head>', 1)
        block = related_block(row, consultations or [])
        if block and '</article>' in text: text = text.replace('</article>', block+'</article>', 1)
        elif block:
            from bs4 import BeautifulSoup as _BS
            doc = _BS(text, 'html.parser'); wrap = doc.select_one('.wrap')
            if wrap: wrap.append(_BS(block, 'html.parser')); text = str(doc)
    if 'id="main-content"' not in text:
        text = text.replace('<main>','<main id="main-content">',1) if '<main>' in text else text.replace('<div class="wrap">','<div class="wrap" id="main-content" role="main">',1)
    return text


def build(root, consultations, cases, case_titles, *, include_homepage=True):
    (root/'doctor').mkdir(exist_ok=True)
    if include_homepage:
        (root/'index.html').write_text(home(consultations,cases,case_titles))
    (root/'doctor/index.html').write_text(doctor())
    (root/'opening').mkdir(exist_ok=True)
    (root/'opening/index.html').write_text(opening())
    (root/'medical-info').mkdir(exist_ok=True)
    (root/'medical-info/index.html').write_text(medical_info())
    (root/'about').mkdir(exist_ok=True)
    (root/'about/index.html').write_text(about(len(consultations), len(cases)))
    for kind, rows, directory in [('consultation',consultations,'consultation'),('case',cases,'cases')]:
        for number in range(1,2):
            destination=root/directory/('index.html' if number==1 else f'page/{number}/index.html')
            destination.parent.mkdir(parents=True,exist_ok=True)
            destination.write_text(archive(kind,rows,case_titles,number))
    for row in consultations+cases:
        path = root/row['path']
        if path.exists(): path.write_text(decorate_article(path.read_text(), '/cases/' if row['category']=='case' else '/consultation/', row, consultations))
    import guide_pages
    guide_pages.build(root, consultations+cases, case_titles, page, E, BASE)
    import case_pages
    case_pages.build(root, cases, case_titles)
