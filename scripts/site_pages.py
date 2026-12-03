"""Shared four-page presentation; article content stays in the existing pipeline."""
import html
import json
import re

from pathlib import Path as _PathForRoot
_ROOT = _PathForRoot(__file__).resolve().parents[1]
BASE = 'https://drsonchanghan.com'
E = lambda value: html.escape(str(value), quote=True)
NAV = [('/', '홈'), ('/doctor/', '의사'), ('/consultation/', '상담 일기'), ('/cases/', '치료 증례'), ('/opening/', '개원 안내')]

# Clinic opening facts shared by the homepage section and /opening/.
OPENING_MONTH = '2027년 3월'
OPENING_PLACE = '광명사거리역(7호선) 3번 출구 · 해솔빌딩 6층'
# Change '현' to '전' when the fellowship ends (before the March 2027 opening).
CAREER_LINE = '현 서울대학교치과병원 치과교정과 임상강사'
OPENING_ADDRESS = '경기도 광명시 광명로 896, 해솔빌딩 6층'
OPENING_WALK = '광명사거리역(7호선) 3번 출구에서 도보 1분'
OPENING_MAP_QUERY = '광명로 896 해솔빌딩'
OPENING_HOURS = [('월 · 수', '14:00 – 20:00 (야간진료)'), ('화 · 금', '10:00 – 19:00'), ('토', '09:00 – 14:00 (점심시간 없음)'), ('휴진', '목요일 · 일요일 · 공휴일')]
CARE_AREAS = [
    ('6–12세', '소아 교정', '유치와 영구치가 섞여 있는 시기에 턱 성장 조절, 영구치가 나올 공간 확보, 구강 습관 개선을 위한 치료를 합니다. 검진 결과에 따라 바로 치료하거나 경과를 관찰합니다.'),
    ('12–19세', '청소년 교정', '영구치가 모두 난 뒤 치아 배열과 위아래 물림을 바로잡습니다. 발치 여부는 공간 부족량, 앞니 돌출 정도, 입술 위치를 보고 정합니다.'),
    ('20세 이상', '성인 교정 · 재교정', '치료 전에 잇몸과 치조골 상태를 확인합니다. 증상에 따라 전체 교정, 부분교정, 미니스크류를 이용한 교정을 합니다.'),
    ('전 연령', '투명 · 심미 교정', '투명교정 장치, 세라믹 브라켓, 설측 장치 중에서 치아 이동 양상과 생활 패턴에 맞는 장치를 선택합니다.'),
]
# Kakao Map embed ('지도 퍼가기') for 광명로 896, labelled 해솔빌딩 6층. Regenerate on map.kakao.com if the location changes.
KAKAO_MAP = {'timestamp': '1796307885299', 'key': '648zypwyhvb'}


CONSULT_GROUPS = [('kids', '어린이 교정'), ('diagnosis', '진단 · 치료 선택'), ('during', '교정 중 관리'), ('after', '교정 후 유지')]
CASE_GROUPS = [('full', '전체교정'), ('partial', '부분교정'), ('surgery', '수술교정'), ('growth', '성장기 교정')]
SUBMENU = {
    '/doctor/': [('/doctor/#philosophy', '진료 철학'), ('/doctor/#profile', '약력'), ('/doctor/#principles', '진료 원칙')],
    '/consultation/': [(f'/consultation/#{k}', v) for k, v in CONSULT_GROUPS],
    '/cases/': [(f'/cases/#{k}', v) for k, v in CASE_GROUPS],
    '/opening/': [('/opening/#hours', '진료 시간'), ('/opening/#location', '오시는 길'), ('/opening/#care', '진료 분야')],
}


def navigation(active):
    links = ''.join(f'<a href="{url}"' + (' aria-current="page"' if url == active else '') + f'>{label}</a>' for url, label in NAV)
    mega = ''.join('<div>' + ''.join(f'<a href="{u}">{t}</a>' for u, t in SUBMENU.get(url, [])) + '</div>' for url, _ in NAV)
    fab = '<div class="fab" aria-label="바로가기"><a href="/opening/#location" aria-label="오시는 길" title="오시는 길"><svg viewBox="0 0 24 24"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg></a><a href="/consult/" aria-label="온라인 상담" title="온라인 상담" class="fab-q"><span>?</span></a><a href="#main-content" aria-label="맨 위로" title="맨 위로"><svg viewBox="0 0 24 24"><path d="M6 15l6-6 6 6"/></svg></a></div>'
    # Side emblems (licensed SNU emblem). Rendered only when the approved file is present.
    emblem_file = next((f for f in ('snu-emblem.svg', 'snu-emblem.png') if (_ROOT/'images'/f).exists()), None)
    side = f'<div class="side-emblems" aria-hidden="true"><img src="/images/{emblem_file}" alt=""><img src="/images/{emblem_file}" alt=""></div>' if emblem_file else ''
    return side+'<a class="skip-link" href="#main-content">본문 바로가기</a><header class="site-header"><div class="site-header-inner"><a class="site-brand" href="/">손창한<span>치과교정과 전문의</span></a><nav class="site-nav" aria-label="주 메뉴">'+links+'</nav><div class="header-ctas"><a class="header-cta" href="/opening/#location">오시는 길</a><a class="header-cta" href="/consult/">온라인 상담</a></div></div><div class="mega-menu"><div class="mega-grid">'+mega+'</div></div></header><script>(function(){var n=document.querySelectorAll(".site-nav a"),c=document.querySelectorAll(".mega-grid>div"),g=document.querySelector(".mega-grid");function f(){if(!g)return;var b=g.getBoundingClientRect().left;var h=0;n.forEach(function(a,i){if(c[i]){c[i].style.left=(a.getBoundingClientRect().left-b)+"px";h=Math.max(h,c[i].scrollHeight)}});if(h)g.style.height=(h+44)+"px"}f();addEventListener("resize",f);document.querySelector(".site-header").addEventListener("mouseenter",f)})();</script>'+fab


def footer():
    return '<footer class="site-footer"><div><strong>Dr. Son Chang Han</strong><p>교정과 전문의 손창한의 진료 철학과 기록</p><p class="footer-opening">'+OPENING_MONTH+' 광명사거리역 3번 출구 개원 예정 · <a href="/opening/">개원 안내</a></p></div><a href="https://blog.naver.com/ckdtgks" target="_blank" rel="noopener noreferrer">네이버 블로그</a><a href="/admin/" rel="nofollow">관리자</a></footer>'


def person():
    return {'@type':'Person','@id':BASE+'/#author','name':'손창한','alternateName':'Son Chang Han','url':BASE+'/doctor/','jobTitle':'치과교정과 전문의 · 서울대학교치과병원 임상강사','sameAs':['https://blog.naver.com/ckdtgks'],'worksFor':{'@type':'Organization','name':'서울대학교치과병원'}}


def page(path, title, description, content, data):
    data = {'@context':'https://schema.org','@graph':[data,person()]}
    encoded = json.dumps(data,ensure_ascii=False).replace('</','<\\/')
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} | 손창한 교정과 전문의</title><meta name="description" content="{E(description)}"><meta name="author" content="손창한">
<link rel="canonical" href="{BASE+path}"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR"><meta property="og:title" content="{E(title)} | 손창한"><meta property="og:description" content="{E(description)}"><meta property="og:url" content="{BASE+path}">
<script type="application/ld+json">{encoded}</script>
<link rel="stylesheet" href="/site.css"></head><body class="site-page">{navigation('/cases/' if path.startswith('/cases/') else '/consultation/' if path.startswith('/consultation/') else path)}<main id="main-content">{content}</main>{footer()}</body></html>
'''


def tile(row, case_titles):
    from case_duration import markup as duration_markup
    is_case = row['category'] == 'case'
    label, title = case_titles.get(row['id'], ('치료 증례', row['title'])) if is_case else ('상담 일기', row['title'])
    if is_case:title=row['title']
    return f'<a class="record-card {"case-record" if is_case else "journal-record"}" href="/{E(row["path"])}"><div class="record-copy"><p class="record-meta">{E(label)} <time datetime="{E(row["date"])}">{E(row["date"][:10])}</time></p><h2>{E(title)}</h2>{duration_markup(row)}<p>{E(row["summary"])}</p><span class="read-link">{"증례" if is_case else "일기"} 읽기 →</span></div></a>'


SHOW_CASE_PHOTOS = False


def consultation_list(rows):
    import json as _json
    groups = _json.loads((_ROOT/'scripts/consultation_groups.json').read_text())
    names = dict(CONSULT_GROUPS)
    chips = '<button type="button" data-g="all" class="on">전체</button>' + ''.join(f'<button type="button" data-g="{k}">{v}</button>' for k, v in CONSULT_GROUPS)
    items = ''.join(f'<li data-g="{groups.get(r["id"], "other")}"><a href="/{E(r["path"])}"><span class="big-list-title">{E(r["title"])}</span><span class="consult-meta">{E(names.get(groups.get(r["id"], ""), ""))}<time datetime="{E(r["date"])}">{E(r["date"][:10].replace("-", "."))}</time></span></a></li>' for r in rows)
    return f'''<section class="gal-head"><div class="content-width"><h1>상담 일기</h1><p>진료실에서 자주 받는 질문에 먼저 짧게 답하고, 그 이유를 차근히 설명합니다.</p><div class="gal-chips" role="group" aria-label="상담 일기 분류">{chips}</div></div></section><section class="content-width gal-body"><p class="gal-total">상담 일기 <span class="gal-count">{len(rows)}</span></p><ol class="big-list consult-list">{items}</ol></section>'''+'<script>(function(){var b=document.querySelectorAll(".gal-chips button"),it=document.querySelectorAll("[data-g]:not(button)"),n=document.querySelector(".gal-count");function f(g){var c=0;b.forEach(function(y){y.classList.toggle("on",y.dataset.g===g)});it.forEach(function(i){var s=g==="all"||i.dataset.g===g;i.hidden=!s;if(s)c++});if(n)n.textContent=c}b.forEach(function(x){x.addEventListener("click",function(){history.replaceState(null,"",x.dataset.g==="all"?location.pathname:"#"+x.dataset.g);f(x.dataset.g)})});function h(){var g=location.hash.slice(1);f([].some.call(b,function(y){return y.dataset.g===g})?g:"all")}addEventListener("hashchange",h);h()})();</script>'


def case_gallery(rows, case_titles):
    from case_duration import markup as _dur
    from pathlib import Path as _P
    root = _P(__file__).resolve().parents[1]
    def group(label):
        for key, slug in (('수술교정', 'surgery'), ('부분교정', 'partial'), ('성장기', 'growth')):
            if key in label: return slug
        return 'full'
    chips = '<button type="button" data-g="all" class="on">전체</button>' + ''.join(f'<button type="button" data-g="{k}">{v}</button>' for k, v in CASE_GROUPS)
    items = ''
    for row in rows:
        label, short = case_titles.get(row['id'], ('치료 증례', row['title']))
        img = f'/images/case-grid/{row["id"]}.webp'
        # Case photos stay hidden until high-quality originals are supplied (set SHOW_CASE_PHOTOS = True).
        pic = f'<img src="{img}" alt="{E(short)} 치료 전 구강 사진" loading="lazy" decoding="async">' if SHOW_CASE_PHOTOS and (root/img.lstrip('/')).exists() else f'<span class="gal-ph-label">{E(label)}</span>'
        months = row.get('duration_months')
        dur = ''
        if months:
            y, m = divmod(int(months), 12)
            dur = ('약 ' if row.get('duration_approximate') else '') + (f'{y}년 ' if y else '') + (f'{m}개월' if m else '')
        meta = ' · '.join(x for x in [label if SHOW_CASE_PHOTOS else '', ('치료 기간 ' + dur.strip()) if dur.strip() else ''] if x)
        items += f'<a class="gal-item" data-g="{group(label)}" href="/{E(row["path"])}"><div class="gal-img">{pic}</div><h2>{E(short)}</h2><p>{E(meta)}</p></a>'
    script = '<script>(function(){var b=document.querySelectorAll(".gal-chips button"),it=document.querySelectorAll("[data-g]:not(button)"),n=document.querySelector(".gal-count");function f(g){var c=0;b.forEach(function(y){y.classList.toggle("on",y.dataset.g===g)});it.forEach(function(i){var s=g==="all"||i.dataset.g===g;i.hidden=!s;if(s)c++});if(n)n.textContent=c}b.forEach(function(x){x.addEventListener("click",function(){history.replaceState(null,"",x.dataset.g==="all"?location.pathname:"#"+x.dataset.g);f(x.dataset.g)})});function h(){var g=location.hash.slice(1);f([].some.call(b,function(y){return y.dataset.g===g})?g:"all")}addEventListener("hashchange",h);h()})();</script>'
    return f'''<section class="gal-head"><div class="content-width"><h1>치료 증례</h1><p>치료 결과와 기간은 개인에 따라 다르며, 치근흡수·잇몸퇴축·충치·재발 등 부작용이 생길 수 있습니다.</p><div class="gal-chips" role="group" aria-label="증례 분류">{chips}</div></div></section><section class="content-width gal-body"><p class="gal-total">전체 증례 <span class="gal-count">{len(rows)}</span></p><div class="gal-grid">{items}</div></section>{script}'''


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
    content = f'<section class="page-heading"><div class="content-width"><p class="eyebrow">{english}</p><h1>{label}</h1><p class="lead">{description}</p></div></section><div class="content-width archive-section"><p class="collection-count">전체 {len(rows)}편 · {page_number} / {page_count} 페이지</p><ol class="compact-record-list" start="{start_index+1}">'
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


def home(consultations, cases, case_titles):
    content = '''<section class="home-hero"><div class="content-width hero-layout"><div class="hero-copy"><p class="eyebrow hero-eyebrow">'''+OPENING_MONTH+''' 개원 예정</p><h1 class="opening-hero-title"><strong>서울대학교치과병원 교정과</strong>에서 하던 진료,<br>광명사거리에서 이어갑니다.</h1><p class="hero-career">교정과 전문의 손창한 · '''+CAREER_LINE+'''</p><p class="lead">대학병원에서 하던 대로 진단에 충분한 시간을 들이고, <br>치료 계획은 설명을 들으신 뒤 함께 정합니다. <br>상담부터 유지관리까지 직접 진료합니다.</p><p class="hero-location">'''+OPENING_ADDRESS+'''</p><div class="hero-actions"><a class="primary-link" href="/opening/">개원 안내</a><a class="secondary-link" href="/doctor/">의사 소개</a></div></div><div class="hero-portrait"><img src="/images/hero-photo.jpg" alt="교정과 전문의 손창한" fetchpriority="high"></div></div><div class="hero-bar"><div class="content-width hero-bar-grid"><div><small>개원</small><strong>'''+OPENING_MONTH+''' 예정</strong></div><div><small>위치</small><strong>광명사거리역 3번 출구 도보 1분</strong></div><div><small>진료 시간 (예정)</small><strong>월·수 야간진료 · 토요일 진료</strong></div><a class="read-link" href="/opening/#hours">진료 시간 자세히 →</a></div></div></section>'''+''''''
    from case_duration import markup as _dur
    cards = ''.join(f'<a class="big-case" href="/{E(row["path"])}"><span class="big-case-no">{i:02}</span><h3>{E(row["title"])}</h3>{_dur(row)}<span class="big-case-go">증례 보기 →</span></a>' for i, row in enumerate(cases[:3], 1))
    rows = ''.join(f'<li><a href="/{E(r["path"])}"><span class="big-list-title">{E(r["title"])}</span><time datetime="{E(r["date"])}">{E(r["date"][:10].replace("-", "."))}</time></a></li>' for r in consultations[:4])
    content += f'''<section class="big-statement"><div class="content-width"><p>치료를 시작할 때는 충분히 이해하고,<br>치료를 마칠 때는 서로 납득할 수 있는 것.</p><p class="big-statement-sub">그것이 제가 생각하는 \'좋은\' 교정 치료입니다.</p><a class="big-more" href="/doctor/">의사 소개 →</a></div></section>
<section class="content-width big-section location-section" id="location">{location_block()}</section>
<section class="content-width big-section"><div class="big-bar"><h2 class="big-heading">상담 일기</h2><a class="big-more" href="/consultation/">전체 보기 →</a></div><ol class="big-list">{rows}</ol></section>
<section class="content-width big-section big-section-last"><div class="big-bar"><h2 class="big-heading">치료 증례</h2><a class="big-more" href="/cases/">전체 보기 →</a></div><div class="big-case-grid">{cards}</div></section>'''
    return page('/','손창한 · 교정과 전문의',f'교정과 전문의 손창한, {OPENING_MONTH} 광명사거리역 3번 출구 앞 개원 예정. 진료 철학과 약력, 상담 일기와 치료 증례를 소개합니다.',content,{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':'손창한 | 교정과 전문의','inLanguage':'ko-KR','author':{'@id':BASE+'/#author'}})


def location_block(heading_tag='h2'):
    q = OPENING_MAP_QUERY.replace(' ', '%20')
    t, k = KAKAO_MAP['timestamp'], KAKAO_MAP['key']
    return f'''<div class="location-layout"><div class="location-map"><button type="button" class="map-guard" onclick="this.parentNode.classList.add('is-active')">지도를 누르면 확대·이동할 수 있습니다</button><div id="daumRoughmapContainer{t}" class="root_daum_roughmap root_daum_roughmap_landing"></div><script charset="UTF-8" class="daum_roughmap_loader_script" src="https://t1.kakaocdn.net/kakaomapweb/roughmap/loader/prod/roughmapLoader.js"></script><script charset="UTF-8">new daum.roughmap.Lander({{"timestamp":"{t}","key":"{k}","mapWidth":"640","mapHeight":"360"}}).render();</script></div><div class="location-info"><{heading_tag} class="big-heading">오시는 길</{heading_tag}><p class="location-address">{OPENING_ADDRESS}</p><p class="location-walk">{OPENING_WALK}</p><div class="hero-actions"><a class="primary-link" href="https://map.naver.com/p/search/{q}" target="_blank" rel="noopener noreferrer">네이버 지도로 길찾기</a><a class="secondary-link" href="https://map.kakao.com/?q={q}" target="_blank" rel="noopener noreferrer">카카오맵</a></div></div></div>'''


def opening():
    hours = '<br>'.join(f'<span class="hours-day">{d}</span> {h}' for d, h in OPENING_HOURS)
    areas = ''.join(f'<div><span>{a}</span><h3>{t}</h3><p>{d}</p></div>' for a, t, d in CARE_AREAS)
    content = f'''<section class="page-heading"><div class="content-width"><h1>개원 안내</h1><p class="lead">{OPENING_MONTH}, 광명사거리역 3번 출구 앞에 교정 진료만 하는 치과를 엽니다.<br>교정과 전문의 손창한이 직접 진료합니다.</p></div></section><section class="content-width credentials-section opening-facts-section"><h2>진료 안내</h2><dl class="profile-facts"><div><dt>개원</dt><dd>{OPENING_MONTH} 개원 예정</dd></div><div><dt>위치</dt><dd>{OPENING_ADDRESS}<br>{OPENING_WALK}</dd></div><div><dt>진료</dt><dd>치과교정과 전문의 손창한 원장 직접 진료</dd></div><div id="hours"><dt>진료 시간 (예정)</dt><dd>{hours}</dd></div><div><dt>예약</dt><dd>예약 방법과 전화번호는 개원 전에 이 페이지에서 안내해 드리겠습니다.</dd></div></dl></section><section class="content-width location-section opening-location" id="location">{location_block()}</section><section class="content-width care-areas" id="care"><h2>진료 분야</h2><p class="care-areas-lead">교정 진료만 합니다.</p><div class="care-grid">{areas}</div></section><section class="principles"><div class="content-width"><h2>진료 방식</h2><div class="principle-grid"><div><span>01</span><h3>치료 전 설명</h3><p>치료를 시작하기 전에 진단 결과, 치료 방법, 예상 기간과 비용, 부작용 가능성을 설명합니다.</p></div><div><span>02</span><h3>치료 계획 결정</h3><p>발치와 비발치처럼 선택지가 있으면 각 치료 계획을 비교해 설명하고, 환자와 상의해 정합니다.</p></div><div><span>03</span><h3>유지관리</h3><p>장치를 뗀 뒤에도 정기적으로 내원해 유지장치와 치열 상태를 확인합니다.</p></div></div></div></section><section class="content-width home-section opening-before"><div class="section-heading"><div><h2>상담 일기 · 치료 증례</h2></div><div><p>진료실에서 자주 받는 질문과 실제 치료 기록을 블로그에 정리하고 있습니다.</p><p><a class="read-link" href="/consultation/">상담 일기 보기 →</a><br><a class="read-link" href="/cases/">치료 증례 보기 →</a><br><a class="read-link" href="https://blog.naver.com/ckdtgks" target="_blank" rel="noopener noreferrer">네이버 블로그 →</a></p></div></div><p class="case-note">개원 일정과 세부 정보는 준비 상황에 따라 바뀔 수 있으며, 확정되는 대로 이 페이지에 안내하겠습니다.</p></section>'''
    return page('/opening/','개원 안내',f'교정과 전문의 손창한, {OPENING_MONTH} 광명사거리역 3번 출구 앞 교정 전문 치과 개원 예정. 위치와 진료 안내.',content,{'@type':'WebPage','url':BASE+'/opening/','name':'개원 안내','inLanguage':'ko-KR','about':{'@id':BASE+'/#author'}})


def consult():
    ages = ''.join(f'<option>{a}</option>' for a in ['선택해 주세요', '소아 (만 12세 이하)', '청소년', '성인'])
    cares = ''.join(f'<option>{c}</option>' for c in ['잘 모르겠어요', '소아 교정', '청소년 교정', '성인 교정 · 재교정', '투명 · 심미 교정', '부분교정', '수술교정'])
    content = f'''<section class="gal-head consult-head"><div class="content-width"><h1>온라인 상담</h1><p>남겨주신 내용을 확인하고 연락드립니다. 온라인 상담은 진료실 검사와 진단을 대신하지 않습니다.</p></div></section>
<section class="content-width consult-body"><form class="consult-form" name="consult" method="POST" action="/consult/thanks/" data-netlify="true" netlify-honeypot="company"><input type="hidden" name="form-name" value="consult"><p class="hp"><label>회사<input name="company" tabindex="-1" autocomplete="off"></label></p>
<label>이름<input name="name" required autocomplete="name"></label>
<label>연락처<input name="phone" required inputmode="tel" autocomplete="tel" placeholder="010-0000-0000"></label>
<label>환자 연령대<select name="age">{ages}</select></label>
<label>관심 진료<select name="care">{cares}</select></label>
<label class="full">상담 내용<textarea name="message" rows="6" placeholder="불편한 점이나 궁금한 점을 적어주세요."></textarea></label>
<div class="full consent"><p><b>개인정보 수집·이용 안내</b><br>수집 항목: 이름, 연락처, 연령대, 상담 내용 · 이용 목적: 상담 답변 연락 · 보유 기간: 상담 완료 후 1년 (이후 파기)<br>보관: 접수된 내용은 웹사이트 운영 서비스(Netlify, Inc., 미국)의 서버에 저장되며, 원장 본인만 열람합니다.<br>동의하지 않으셔도 되며, 이 경우 온라인 상담 신청은 할 수 없습니다.</p><label class="ck"><input type="checkbox" name="consent" value="동의" required> 개인정보 수집·이용에 동의합니다</label></div>
<div class="full"><button class="primary-link consult-submit" type="submit">상담 신청</button></div></form></section>'''
    return page('/consult/', '온라인 상담', '교정과 전문의 손창한에게 교정 상담을 신청할 수 있습니다.', content, {'@type':'ContactPage','url':BASE+'/consult/','name':'온라인 상담'})


def consult_thanks():
    content = '''<section class="gal-head"><div class="content-width"><h1>상담 신청이 접수되었습니다</h1><p>내용을 확인하고 남겨주신 연락처로 연락드리겠습니다.</p><a class="primary-link" href="/">홈으로</a></div></section>'''
    return page('/consult/thanks/', '상담 신청 완료', '온라인 상담 신청이 접수되었습니다.', content, {'@type':'WebPage','url':BASE+'/consult/thanks/','name':'상담 신청 완료'}).replace('<meta name="author" content="손창한">', '<meta name="author" content="손창한"><meta name="robots" content="noindex">', 1)


def doctor():
    content = '''<section class="page-heading"><div class="content-width"><p class="eyebrow">About the doctor</p><h1>교정과 전문의 손창한</h1><p class="lead">서울대학교치과병원 치과교정과 임상강사 · 치의학박사</p></div></section><section class="content-width doctor-layout" id="philosophy"><div class="doctor-portrait"><img src="/images/profile-outdoor.jpg" alt="교정과 전문의 손창한" decoding="async"></div><div><p class="eyebrow">Philosophy</p><h2>먼저 당신을 이해하고,<br>함께 답을 찾습니다.</h2><div class="doctor-letter"><p>비슷한 치열이라도 교정을 고민하는 이유는 저마다 다릅니다. 먼저 당신을 이해하고, 그 이해를 바탕으로 진단합니다.</p><p>치료를 시작할 때는 충분히 이해하고,<br>치료를 마칠 때는 서로 납득할 수 있는 것.</p><p>그리고 몇 년 뒤 정기검진에서<br>웃으며 다시 만날 수 있는 것.</p><p>저에게는, 그것이 좋은 교정입니다.</p></div></div></section><section class="content-width credentials-section" id="profile"><p class="eyebrow">Profile</p><h2>약력</h2><dl class="profile-facts"><div><dt>전문의</dt><dd>보건복지부 인증 치과교정과 전문의</dd></div><div><dt>현재</dt><dd>서울대학교치과병원 치과교정과 임상강사</dd></div><div><dt>수련</dt><dd>서울대학교치과병원 인턴<br>서울대학교치과병원 치과교정과 전공의 수료</dd></div><div><dt>학위</dt><dd>서울대학교 치의학대학원 치과교정학 박사</dd></div></dl></section><section class="principles" id="principles"><div class="content-width"><p class="eyebrow">Principles</p><h2>진료의 원칙</h2><div class="principle-grid"><div><span>01</span><h3>모든 판단에는 이유가 있습니다.</h3><p>발치와 비발치, 장치의 선택, 치료의 방향까지. 충분한 근거 위에서 판단하고 그 이유를 설명합니다.</p></div><div><span>02</span><h3>치료는 함께 결정합니다.</h3><p>충분한 설명을 바탕으로 치료의 방향을 함께 고민합니다. 환자가 무엇을 궁금해하는지 놓치지 않습니다.</p></div><div><span>03</span><h3>장치를 떼는 날이 끝이 아닙니다.</h3><p>장치를 제거한 뒤에도 유지와 변화를 함께 살핍니다.</p></div></div></div></section>'''
    return page('/doctor/','의사 소개','교정과 전문의 손창한의 진료 철학과 약력. 서울대학교치과병원 치과교정과 임상강사, 치의학박사.',content,{'@type':'ProfilePage','url':BASE+'/doctor/','name':'교정과 전문의 손창한 소개','mainEntity':{'@id':BASE+'/#author'}})


def decorate_article(text, active):
    # Safe shell-only changes: keep all original clinical prose and images intact.
    text = text.replace(BASE+'/#about',BASE+'/doctor/').replace('href="/#about"','href="/doctor/"').replace('href="../index.html#about"','href="/doctor/"')
    if '/site.css' not in text: text = text.replace('</head>','<link rel="stylesheet" href="/site.css"></head>')
    text = re.sub(r'<a class="skip-link".*?</a>', '', text, flags=re.S)
    text = re.sub(r'<header\b[^>]*>.*?</header>', '', text, count=1, flags=re.S)
    # Remove shell pieces injected by earlier builds so repeated rebuilds stay idempotent.
    text = re.sub(r'<div[^>]*class="side-emblems"[^>]*>.*?</div>', '', text, flags=re.S)
    text = re.sub(r'<div[^>]*class="fab"[^>]*>.*?</div>', '', text, flags=re.S)
    text = re.sub(r'<script>\(function\(\)\{var n=document\.querySelectorAll\("\.site-nav a"\).*?</script>', '', text, flags=re.S)
    text = re.sub(r'<body[^>]*>', '<body class="article-page">'+navigation(active), text, count=1)
    if 'id="main-content"' not in text:
        text = text.replace('<main>','<main id="main-content">',1) if '<main>' in text else text.replace('<div class="wrap">','<div class="wrap" id="main-content" role="main">',1)
    return text


def build(root, consultations, cases, case_titles, *, include_homepage=True):
    (root/'doctor').mkdir(exist_ok=True)
    if include_homepage:
        (root/'index.html').write_text(home(consultations,cases,case_titles))
    (root/'doctor/index.html').write_text(doctor())
    (root/'consult/thanks').mkdir(parents=True, exist_ok=True)
    (root/'consult/index.html').write_text(consult())
    (root/'consult/thanks/index.html').write_text(consult_thanks())
    (root/'opening').mkdir(exist_ok=True)
    (root/'opening/index.html').write_text(opening())
    for kind, rows, directory in [('consultation',consultations,'consultation'),('case',cases,'cases')]:
        for number in range(1,2):
            destination=root/directory/('index.html' if number==1 else f'page/{number}/index.html')
            destination.parent.mkdir(parents=True,exist_ok=True)
            destination.write_text(archive(kind,rows,case_titles,number))
    for row in consultations+cases:
        path = root/row['path']
        if path.exists(): path.write_text(decorate_article(path.read_text(), '/cases/' if row['category']=='case' else '/consultation/'))
