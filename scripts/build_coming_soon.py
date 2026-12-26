"""Build the pre-opening page (clinic-live branch) from the full home page.
Usage: python3 scripts/build_coming_soon.py <out_dir>
공통 디자인·증례·오시는 길·FAQ·원장 소개는 정식 홈(home_shared.py, site.css)에서 그대로 물려받는다. 여기에는 개원 전 전용 내용만 둔다.
nav/booking removed,
countdown added, records (상담 일기·치료 증례·개원 일기) section added."""
import re, shutil, sys
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1])
OPEN_AT = '2027-03-08T09:00:00+09:00'   # 개원 일시 (확정되면 수정)
OPEN_LABEL = '3월 8일 개원'
PERSONAL = 'https://drsonchanghan.com'
NAME = '서울클리어치과교정과'               # 본문·제목 표기
LEGAL_NAME = '서울클리어치과교정과의원 광명점'  # 사업자 정식 명칭 (하단·개인정보처리방침)
# 공식 소개 한 문단 (모든 채널 동일하게 사용, 개원 후 마지막 문장 삭제)
INTRO_OFFICIAL = '서울클리어치과교정과의원 광명점은 광명사거리역 3번 출구 앞 해솔빌딩 6층에 있는 교정치과입니다. 서울대학교치과병원에서 수련한 치과교정과 전문의 손창한 대표원장이 성장기 아이부터 성인까지 치아교정을 진료하고, 스케일링·구강검진 등 기본 진료도 함께 합니다. 2027년 3월 8일 개원합니다.'
INTRO_SHORT = INTRO_OFFICIAL
INTRO = INTRO_OFFICIAL
HOURS = [('월·수', '14:00–21:00'), ('화·금', '10:00–19:00 (점심 13:00–14:00)'), ('토', '09:00–14:30'), ('목·일·공휴일', '휴무')]
def _brand(doc):
    for a in doc.select('.clinic-brand'): a['aria-label'] = NAME + ' 홈'
    for i in doc.select('.cb-logo'): i['alt'] = NAME
BLOG = 'https://blog.naver.com/ckdtgks'
# 네이버 블로그 카테고리 주소
CAT_CONSULT = 'https://blog.naver.com/PostList.naver?blogId=ckdtgks&from=postList&categoryNo=15'
CAT_CASES = 'https://blog.naver.com/PostList.naver?blogId=ckdtgks&from=postList&categoryNo=20'
NAVER_VERIFY = ('<meta name="naver-site-verification" content="d9e45db5972881e3cb7b0c9acb448e6ab2b5d44b">'
                '<meta name="google-site-verification" content="ktSUqbYjz_Q_yDZkvAcou-wnkS4qIbIwVmAgq5QKFhI">')
GA_ID = 'G-5HWXPPXWYS'
# GA4: loads only on the real domain (preview / pages.dev visits are not counted). Labeled click events.
GA = ('<script>(function(){if(!/(^|\\.)seoulclear-gm\\.com$/.test(location.hostname))return;'
      'var s=document.createElement("script");s.async=1;s.src="https://www.googletagmanager.com/gtag/js?id=' + GA_ID + '";document.head.appendChild(s);'
      'window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag("js",new Date());gtag("config","' + GA_ID + '");'
      'document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a");if(!a)return;var h=a.getAttribute("href")||"",ev=null,p={};'
      'if(a.classList.contains("gal-item")){ev="case_card_click";var t=a.querySelector("h2");p.case_title=t?t.textContent.trim():h;p.where=document.querySelector(".lc")?"home":"case_list"}'
      'else if(a.dataset.menu){ev="blog_click";p.blog_menu=a.dataset.menu;if(a.classList.contains("fd-a"))p.post_title=a.textContent.trim()}'
      'else if(a.classList.contains("rec-c")){ev="blog_click";var k=a.querySelector("strong");p.blog_menu=k?k.textContent.trim():""}'
      'else if(a.classList.contains("rec-all")&&/blog\\.naver/.test(h)){ev="blog_click";p.blog_menu="블로그 홈"}'
      'else if(/map\\.naver|naver\\.me/.test(h)){ev="map_click"}'
      'else if(/^tel:/.test(h)){ev="phone_click"}'
      'if(ev)gtag("event",ev,p)},true)})();</script>')
CAT_DIARY = 'https://blog.naver.com/PostList.naver?blogId=ckdtgks&from=postList&categoryNo=21'

s = BeautifulSoup((ROOT/'index.html').read_text(), 'html.parser')
for sel in ['.site-nav', '.mega-menu', '.talk-card', '.bottom-bar', '.side-emblems ~ script', 'script[data-clarity]']:
    for el in s.select(sel): el.decompose()
for sc in s.select('header ~ script'):
    if 'mega-grid' in (sc.string or ''): sc.decompose()
hdr = s.select_one('.site-header-inner')
hdr.append(BeautifulSoup(f'<span class="cs-open-badge">{OPEN_LABEL}</span>', 'html.parser'))

_hello = s.select_one('.mf-hero .mf-hello')
_hello.insert_before(BeautifulSoup('<p class="lc-eyebrow">광명사거리역 교정치과</p>', 'html.parser'))
# countdown under hero copy
sub = s.select_one('.mf-sub')
sub.insert_after(BeautifulSoup(f'''<div class="cd" data-open="{OPEN_AT}"><div class="cd-l"><span class="cd-dot"></span><span>개원까지</span><small>2027. 3. 8 (월)</small></div><div class="cd-n"><b data-k="d">--</b><em>일</em><b data-k="h">--</b><i>:</i><b data-k="m">--</b><i>:</i><b data-k="s">--</b></div></div>''', 'html.parser'))

for el in s.select('.mf-concerns'): el.decompose()

# records section replaces consult list
rec = s.select_one('.mf-consult')
# 블로그 폴더: 누르면 최신 글 제목 4개가 차례로 나온다. 글 목록은 journal/posts.json (제목은 접혀 있어도 HTML에 있음)
import json as _pj
sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_pages import consult_picks, latest_attr
_posts = _pj.loads((ROOT/'journal/posts.json').read_text())
# 개원 일기는 posts.json 에 없다. (제목, 주소)를 최신순으로 적으면 폴더로 바뀐다. 비어 있으면 바로가기 카드.
DIARY_POSTS = [
    ('NO.2 개원 입지, 닭강정 먹다 정한 건 아닙니다.', 'https://blog.naver.com/ckdtgks/224527303135'),
    ('NO.1 왜 개원을 하냐 물으신다면... (아무도 묻지 않았지만)', 'https://blog.naver.com/ckdtgks/224522330515'),
]
def _latest(cat): return [(p['title'], p['source']) for p in sorted(_posts, key=lambda p: p['date'], reverse=True) if p['category'] == cat][:4]
def _folder(n, key, title, desc, url, posts):
    if not posts:
        return f'<a class="rec-c fd-link fd-c{n}" href="{url}" target="_blank" rel="noopener"><span class="rec-k">{key}</span><strong>{title}</strong><small>{desc}</small><i>→</i></a>'
    li = ''.join(f'<li style="--k:{i}"><a class="fd-a"{x[0] if x else ""} data-menu="{title}" href="{u}" target="_blank" rel="noopener"><span>{t}</span></a></li>' for i, (t, u, *x) in enumerate(posts))
    return (f'<div class="fd fd-c{n}"><button type="button" class="fd-h" aria-expanded="false"><span class="rec-k">{key}</span><strong>{title}</strong><small>{desc}</small><i aria-hidden="true"></i></button>'
            f'<div class="fd-b"><ul>{li}</ul><a class="fd-all" data-menu="{title}" href="{url}" target="_blank" rel="noopener">{title} 전체 보기 →</a></div></div>')
_folders = (_folder(1, 'Q&amp;A', '상담 일기', '자주 받는 질문에 직접 답합니다', CAT_CONSULT, [(p['title'], p['source'], latest_attr(p)) for p in consult_picks(_posts)])
            + _folder(2, 'Cases', '치료 증례', '직접 진단하고 치료한 기록', CAT_CASES, _latest('case'))
            + _folder(3, 'Diary', '개원 일기', '광명에서 치과를 준비하는 과정', CAT_DIARY, DIARY_POSTS))
_fdjs = '<script>(function(){var L=[].slice.call(document.querySelectorAll(".fd"));function set(d,on){d.classList.toggle("on",on);d.querySelector(".fd-h").setAttribute("aria-expanded",on)}L.forEach(function(d){d.querySelector(".fd-h").addEventListener("click",function(){var on=!d.classList.contains("on");L.forEach(function(o){if(o!==d)set(o,false)});set(d,on)})})})();</script>'
rec.replace_with(BeautifulSoup(f'''<section class="mf-sec rec"><h2>원장이 직접 쓰는 블로그✍️</h2><p class="rec-lead">진료실에서 나눈 이야기와 치료 과정,<br>개원을 준비하는 하루하루를 적고 있습니다.</p><div class="fd-grid">{_folders}</div><a class="rec-all" href="{BLOG}" target="_blank" rel="noopener">네이버 블로그 바로가기 →</a>
{_fdjs}</section>''', 'html.parser'))

# space progress replaces the tour section
PROGRESS = [  # (날짜, 한 줄 설명, 사진) 최신이 마지막
    ('2026.12.22', '공사 전 · 비어 있는 6층', 'images/progress/2026-12-22.webp'),
]
STAGES = ['공사 전', '철거·설비', '내부 마감', '장비·가구', '완공']
STAGE_NOW = 0
_now = PROGRESS[-1]
_steps = ''.join(f'<li class="{"on" if i == STAGE_NOW else ("done" if i < STAGE_NOW else "")}">{t}</li>' for i, t in enumerate(STAGES))
_log = ''.join(f'<figure class="pg-i"><img src="/{img}" alt="{d} {t}" loading="lazy"><figcaption><b>{d}</b>{t}</figcaption></figure>' for d, t, img in reversed(PROGRESS))
_tour_new = BeautifulSoup(f'''<section class="mf-sec mf-tour pg"><div class="mf-bar"><h2>지금 우리 치과는🏗️</h2></div>
<p class="pg-lead">1월 5일 공사를 시작합니다.</p>
<div class="pg-cmp" style="--x:50%"><img src="/images/interior-01.webp" alt="완성 시안" class="pg-a"><img src="/{_now[2]}" alt="현재 모습" class="pg-b"><span class="pg-tag pg-tl">지금 · {_now[0]}</span><span class="pg-tag pg-tr">완성 시안</span><i class="pg-h" aria-hidden="true"></i><input type="range" min="0" max="100" value="50" aria-label="지금 모습과 완성 시안 비교" oninput="this.parentNode.style.setProperty('--x',this.value+'%')"></div>
<ol class="pg-steps">{_steps}</ol>
{("<div class=\"pg-log\">" + _log + "</div>") if len(PROGRESS) > 1 else ""}</section>''', 'html.parser')
s.select_one('.mf-tour').replace_with(_tour_new)
# order: hero -> cases -> blog -> visit -> tour
_mf = s.select_one('.mf'); _rec = s.select_one('.rec'); _visit = s.select_one('.mf-visit'); _tour = s.select_one('.mf-tour')
for el in (_rec, _visit, _tour): el.extract()
_hero = s.select_one('.mf-hero'); _dlg = s.select_one('#doc-modal')
_cases = s.select_one('.lc'); _cases.extract(); _faq = s.select_one('.fqs'); _faq.extract()
(_dlg or _hero).insert_after(_cases); _cases.insert_after(_rec); _rec.insert_after(_visit); _visit.insert_after(_tour); _tour.insert_after(_faq)
_brand(s)
for a in s.select('.mf-visit-links a'):
    if not a['href'].startswith('https://map.naver'): a.decompose()
def _privacy_link(doc):
    f = doc.select_one('.site-footer > div')
    if f and not f.select_one('.ft-privacy'):
        f.append(BeautifulSoup('<p class="ft-privacy"><a href="/privacy/"><b>개인정보처리방침</b></a></p>', 'html.parser'))
ft = s.select_one('.site-footer')
for a in ft.select(':scope > a'):
    if a['href'].startswith('/'): a.decompose()
for p in ft.select('p'):
    if '대표전화' in p.text: p.decompose()
_privacy_link(s)
for a in s.select('a[href="/"]'): a['href'] = '/'

# meta
s.title.string = '광명 교정치과 서울클리어치과교정과 · 2027년 3월 8일 개원'
for m in s.select('meta[name=description], meta[property="og:description"]'): m['content'] = INTRO
for m in s.select('link[rel=canonical]'): m['href'] = 'https://seoulclear-gm.com/'
for m in s.select('meta[property="og:url"]'): m['content'] = 'https://seoulclear-gm.com/'
for m in s.select('meta[property="og:title"]'): m['content'] = s.title.string
ld = s.select_one('script[type="application/ld+json"]')
import json as _json
ld.string = _json.dumps({"@context":"https://schema.org","@type":"Dentist","name":LEGAL_NAME,"alternateName":[NAME],
  "description":INTRO,
  "url":"https://seoulclear-gm.com/","image":"https://seoulclear-gm.com/images/interior-01.webp","telephone":"+82-2-2612-2828",
  "medicalSpecialty":"Orthodontic","areaServed":{"@type":"City","name":"광명시"},
  "hasMap":"https://map.naver.com/p/search/광명로%20896%20해솔빌딩",
  "address":{"@type":"PostalAddress","streetAddress":"광명로 896 해솔빌딩 6층","addressLocality":"광명시","addressRegion":"경기도","addressCountry":"KR"},
  "openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Wednesday"],"opens":"14:00","closes":"21:00"},
    {"@type":"OpeningHoursSpecification","dayOfWeek":["Tuesday","Friday"],"opens":"10:00","closes":"19:00"},
    {"@type":"OpeningHoursSpecification","dayOfWeek":"Saturday","opens":"09:00","closes":"14:30"}],
  "founder":{"@type":"Person","name":"손창한","jobTitle":"치과교정과 전문의","url":"https://drsonchanghan.com/","sameAs":["https://blog.naver.com/ckdtgks"]}}, ensure_ascii=False)

for m in s.select('meta[name$=site-verification]'): m.decompose()
s.head.append(BeautifulSoup(NAVER_VERIFY + GA, 'html.parser'))
s.body.append(BeautifulSoup('''<script>(function(){var e=document.querySelector('.cd');if(!e)return;var t=new Date(e.dataset.open).getTime(),q=function(k){return e.querySelector('[data-k='+k+']')};function f(){var d=Math.max(0,t-Date.now()),s=Math.floor(d/1e3);q('d').textContent=Math.floor(s/86400);q('h').textContent=String(Math.floor(s%86400/3600)).padStart(2,'0');q('m').textContent=String(Math.floor(s%3600/60)).padStart(2,'0');q('s').textContent=String(s%60).padStart(2,'0')}f();setInterval(f,1000)})();</script>''', 'html.parser'))

s.select_one('#doc-modal .dm-body').append(BeautifulSoup(f'<p class="dm-site"><a href="{PERSONAL}/" target="_blank" rel="noopener">손창한 원장 홈페이지 →</a></p>', 'html.parser'))
html = str(s)
html = re.sub(r'\s*<!--.*?-->', '', html, flags=re.S)

LIVE = 'https://seoulclear-gm.com'
def clean_page(path):
    p = BeautifulSoup(path.read_text(), 'html.parser')
    for sel in ['.site-nav', '.mega-menu', '.talk-card', '.bottom-bar', 'script[data-clarity]']:
        for el in p.select(sel): el.decompose()
    for sc in p.select('script'):
        if 'mega-grid' in (sc.string or ''): sc.decompose()
    p.select_one('.site-header-inner').append(BeautifulSoup(f'<span class="cs-open-badge">{OPEN_LABEL}</span>', 'html.parser'))
    f = p.select_one('.site-footer')
    for a in f.select(':scope > a'):
        if a['href'].startswith('/'): a.decompose()
    for q in f.select('p'):
        if '대표전화' in q.text: q.decompose()
    f.select_one('strong').string = LEGAL_NAME
    _brand(p)
    p.head.append(BeautifulSoup('<style>.site-header .site-header-inner{display:flex!important;padding-bottom:12px!important;flex-direction:row!important;align-items:center!important;justify-content:space-between!important}.cs-open-badge{display:none;font-size:13px;font-weight:700;color:#2f7290;background:#e3eff4;padding:6px 12px;border-radius:99px;white-space:nowrap}@media(min-width:520px){.cs-open-badge{display:inline-block}}</style>', 'html.parser'))
    for m in p.select('meta[name$=site-verification]'): m.decompose()
    p.head.append(BeautifulSoup(NAVER_VERIFY + GA, 'html.parser'))
    _privacy_link(p)
    if p.title and p.title.string:
        p.title.string = p.title.string.replace(' | 서울클리어치과교정과 광명점', ' · 광명 교정치과 ' + NAME)
        for m in p.select('meta[property="og:title"]'): m['content'] = p.title.string
    out = str(p).replace(PERSONAL, LIVE)
    return re.sub(r'\s*<!--.*?-->', '', out, flags=re.S)
case_pages = {'cases/index.html': clean_page(ROOT/'cases/index.html')}
PRIVACY = '''<article class="cs content-width pv-doc"><h1>개인정보처리방침</h1>
<p>서울클리어치과교정과의원 광명점(이하 "치과")은 이 홈페이지에서 이름, 연락처 등 개인을 직접 알아볼 수 있는 정보를 입력받지 않습니다. 다만 홈페이지 이용 현황을 파악하기 위해 아래와 같이 방문 기록을 자동으로 수집합니다.</p>
<h2>1. 자동으로 수집하는 정보</h2><p>방문 일시, 방문한 페이지와 누른 링크, 유입 경로(검색어·이전 사이트), 브라우저와 기기 종류, 대략적인 지역(시·도 수준), 쿠키 식별값</p>
<h2>2. 수집 방법과 이용 목적</h2><p>Google LLC가 제공하는 웹 분석 도구 Google Analytics를 통해 수집하며, 방문자 수와 많이 보는 콘텐츠를 파악해 홈페이지를 개선하는 데에만 이용합니다. 수집된 정보로 특정 개인을 식별하지 않습니다.</p>
<h2>3. 보유 기간</h2><p>Google Analytics에 수집일로부터 14개월 동안 보관된 뒤 자동 삭제됩니다.</p>
<h2>4. 처리 위탁 및 국외 이전</h2><p>수탁자: Google LLC (미국) · 위탁 업무: 홈페이지 방문 통계 분석 · 이전 방법: 홈페이지 방문 시 네트워크를 통해 전송 · 보유 기간: 위 3항과 같음</p>
<h2>5. 수집을 거부하는 방법</h2><p>브라우저 설정에서 쿠키 저장을 거부하거나, Google에서 제공하는 <a href="https://tools.google.com/dlpage/gaoptout?hl=ko" target="_blank" rel="noopener">Google 애널리틱스 차단 브라우저 부가기능</a>을 설치하면 수집되지 않습니다. 거부하셔도 홈페이지 이용에는 제한이 없습니다.</p>
<h2>6. 개인정보 보호책임자</h2><p>성명: 손창한 (대표원장) · 연락처: 02-2612-2828</p>
<h2>7. 시행일</h2><p>이 방침은 2026년 12월 23일부터 적용됩니다.</p></article>'''
_pv = BeautifulSoup(case_pages['cases/index.html'], 'html.parser')
_pv.select_one('main').clear(); _pv.select_one('main').append(BeautifulSoup(PRIVACY, 'html.parser'))
for sc in _pv.select('main ~ script, script[src="/ba.js"]'): sc.decompose()
_pv.title.string = '개인정보처리방침 · ' + LEGAL_NAME
for m in _pv.select('link[rel=canonical]'): m['href'] = LIVE + '/privacy/'
for m in _pv.select('meta[name=description], meta[property^="og:"], script[type="application/ld+json"]'): m.decompose()
_pv.head.append(BeautifulSoup('<style>.pv-doc{padding-top:32px;padding-bottom:56px;max-width:760px}.pv-doc h1{font-size:28px;margin:0 0 16px}.pv-doc h2{font-size:17px;margin:28px 0 6px}.pv-doc p{font-size:15px;line-height:1.75;color:#3a424c;margin:0;word-break:keep-all}.pv-doc a{color:#2f7290}</style>', 'html.parser'))
case_pages['privacy/index.html'] = str(_pv)
for d in sorted((ROOT/'cases').iterdir()):
    if d.is_dir() and (d/'index.html').exists(): case_pages[f'cases/{d.name}/index.html'] = clean_page(d/'index.html')
# keep only files the page references
keep = {'index.html', 'robots.txt'}
for d in list(OUT.iterdir()):
    if d.name in ('.git',) : continue
    shutil.rmtree(d) if d.is_dir() else d.unlink()
(OUT/'index.html').write_text(html)
for rel, page in case_pages.items():
    (OUT/rel).parent.mkdir(parents=True, exist_ok=True); (OUT/rel).write_text(page)
shutil.copy(ROOT/'ba.js', OUT/'ba.js')
urls = ['/'] + ['/' + r[:-len('index.html')] for r in case_pages]
import hashlib as _hl
CSS_VER = _hl.md5((ROOT/'site.css').read_bytes() + (ROOT/'ba.js').read_bytes()).hexdigest()[:8]
for _f in OUT.rglob('*.html'):
    _t = _f.read_text(); _t2 = _t.replace('href="/site.css"', f'href="/site.css?v={CSS_VER}"').replace('src="/ba.js"', f'src="/ba.js?v={CSS_VER}"')
    if _t2 != _t: _f.write_text(_t2)
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{LIVE}{u}</loc></url>' for u in urls) + '</urlset>')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {LIVE}/sitemap.xml\n')
shutil.copy(ROOT/'site.css', OUT/'site.css')
shutil.copytree(ROOT/'functions', OUT/'functions')
for ref in set(re.findall(r'(?:src|href)="/(images/[^"]+)"', html + ''.join(case_pages.values()))) | set(re.findall(r'url\(/?(images/[^)]+)\)', (ROOT/'site.css').read_text())):
    src = ROOT/ref
    if src.exists():
        (OUT/ref).parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, OUT/ref)
print('ok', len(html))
