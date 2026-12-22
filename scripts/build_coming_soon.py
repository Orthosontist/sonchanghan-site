"""Build the pre-opening page (clinic-live branch) from the full home page.
Usage: python3 scripts/build_coming_soon.py <out_dir>
Same layout as the clinic home; cases marquee removed, nav/booking removed,
countdown added, records (상담 일기·치료 증례·개원 일기) section added."""
import re, shutil, sys
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1])
OPEN_AT = '2027-03-08T09:00:00+09:00'   # 개원 일시 (확정되면 수정)
OPEN_LABEL = '3월 8일 개원'
PERSONAL = 'https://drsonchanghan.com'
BLOG = 'https://blog.naver.com/ckdtgks'
# 네이버 블로그 카테고리 주소
CAT_CONSULT = 'https://blog.naver.com/PostList.naver?blogId=ckdtgks&from=postList&categoryNo=15'
CAT_CASES = 'https://blog.naver.com/PostList.naver?blogId=ckdtgks&from=postList&categoryNo=20'
NAVER_VERIFY = ('<meta name="naver-site-verification" content="d9e45db5972881e3cb7b0c9acb448e6ab2b5d44b">'
                '<meta name="google-site-verification" content="ktSUqbYjz_Q_yDZkvAcou-wnkS4qIbIwVmAgq5QKFhI">')
CAT_DIARY = 'https://blog.naver.com/PostList.naver?blogId=ckdtgks&from=postList&categoryNo=21'

s = BeautifulSoup((ROOT/'index.html').read_text(), 'html.parser')
for sel in ['.site-nav', '.mega-menu', '.talk-card', '.mf-cases', '.side-emblems ~ script', 'script[data-clarity]']:
    for el in s.select(sel): el.decompose()
for sc in s.select('header ~ script'):
    if 'mega-grid' in (sc.string or ''): sc.decompose()
hdr = s.select_one('.site-header-inner')
hdr.append(BeautifulSoup(f'<span class="cs-open-badge">{OPEN_LABEL}</span>', 'html.parser'))

# countdown under hero copy
sub = s.select_one('.mf-sub')
sub.insert_after(BeautifulSoup(f'''<div class="cd" data-open="{OPEN_AT}"><div class="cd-l"><span class="cd-dot"></span><span>개원까지</span><small>2027. 3. 8 (월)</small></div><div class="cd-n"><b data-k="d">--</b><em>일</em><b data-k="h">--</b><i>:</i><b data-k="m">--</b><i>:</i><b data-k="s">--</b></div></div>''', 'html.parser'))

for el in s.select('.mf-concerns'): el.decompose()

# records section replaces consult list
rec = s.select_one('.mf-consult')
rec.replace_with(BeautifulSoup(f'''<section class="mf-sec rec"><h2>원장이 직접 쓰는 블로그 놀러가기😄</h2><p class="rec-lead">진료실에서 나눈 이야기와 치료 과정,<br>개원을 준비하는 하루하루를 적고 있습니다.</p><div class="rec-grid">
<a class="rec-c" href="{CAT_CONSULT}" target="_blank" rel="noopener"><span class="rec-k">Q&amp;A</span><strong>상담 일기</strong><small>자주 받는 질문에 직접 답합니다</small><i>→</i></a>
<a class="rec-c" href="{CAT_CASES}" target="_blank" rel="noopener"><span class="rec-k">Cases</span><strong>치료 증례</strong><small>직접 진단하고 치료한 기록</small><i>→</i></a>
<a class="rec-c" href="{CAT_DIARY}" target="_blank" rel="noopener"><span class="rec-k">Diary</span><strong>개원 일기</strong><small>광명에서 치과를 준비하는 과정</small><i>→</i></a>
</div><a class="rec-all" href="{BLOG}" target="_blank" rel="noopener">네이버 블로그 바로가기 →</a></section>''', 'html.parser'))

# cases section: 6 picks from the built gallery, compare-by-drag cards
CASE_PICKS = ['224449557010', '224420749586', '224406063417', '224363724085', '224512337746', '224491607359']
_gal = BeautifulSoup((ROOT/'cases/index.html').read_text(), 'html.parser')
_cards = ''.join(str(_gal.select_one(f'a.gal-item[href="/cases/{cid}/"]')) for cid in CASE_PICKS)
_cases = BeautifulSoup(f'''<section class="mf-sec lc"><h2>치료 증례🦷</h2><p class="rec-lead">손창한 대표원장이 직접 진단 · 치료한 증례입니다.<br>사진을 좌우로 끌어 치료 전후를 비교해 보세요.</p>
<div class="gal-grid lc-grid">{_cards}</div><a class="rec-all" href="/cases/">증례 전체 보기 →</a>
<p class="gal-note lc-note">치료 전후 사진은 동일 환자의 기록으로 동의를 받아 게시했습니다. 치료 결과와 기간은 개인에 따라 다르며, 치근흡수·잇몸퇴축·충치·재발 등 부작용이 생길 수 있습니다.</p></section>''', 'html.parser').select_one('section')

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
for h in s.select('.mf-visit h2'): h.string = '오시는 길📍'
# order: hero -> cases -> blog -> visit -> tour
_mf = s.select_one('.mf'); _rec = s.select_one('.rec'); _visit = s.select_one('.mf-visit'); _tour = s.select_one('.mf-tour')
for el in (_rec, _visit, _tour): el.extract()
_hero = s.select_one('.mf-hero'); _dlg = s.select_one('#doc-modal')
(_dlg or _hero).insert_after(_cases); _cases.insert_after(_rec); _rec.insert_after(_visit); _visit.insert_after(_tour)
# visit: drop hours / phone / internal links
for el in s.select('.mf-hours'): el.decompose()
for a in s.select('.mf-visit-links a'):
    if not a['href'].startswith('https://map.naver'): a.decompose()
sys.path.insert(0, str(ROOT/'scripts'))
from site_pages import PAPERS
def _paper(p):
    role, authors, title, journal, year, url, doi, note = p
    link = f'<a href="{doi or url}" target="_blank" rel="noopener">{"DOI" if doi else "원문"} ↗</a>'
    return f'<li><span class="dm-tag">{role}</span><b>{title}</b><small>{journal}, {year} · {link}</small></li>'
CONF = [('2026', 'APOC 2026 싱가포르 · Scientific Poster Competition 결선 진출', 'Non-surgical Orthodontic Treatment of Open Bite Using Two Types of Absolute Anchorage: A Case Report'),
        ('2024', '2024 TAO · APOC 타이베이 · 전자포스터 발표', 'Differences in Bone Mineral Density at Buccal Interradicular Sites: A Quantitative Computed Tomography Study')]
extra = ('<div class="dm-sec"><h4>논문</h4><ul class="dm-pubs">' + ''.join(_paper(p) for p in PAPERS) + '</ul></div>'
         '<div class="dm-sec"><h4>학회 발표</h4><ul class="dm-pubs">' + ''.join(f'<li><span class="dm-tag">{y}</span><b>{t}</b><small>{d}</small></li>' for y, d, t in CONF) + '</ul></div>')
for a in s.select('.dm-more'): a.replace_with(BeautifulSoup(extra, 'html.parser'))
ft = s.select_one('.site-footer')
for a in ft.select(':scope > a'):
    if a['href'].startswith('/'): a.decompose()
for p in ft.select('p'):
    if '대표전화' in p.text: p.decompose()
ft.select_one('strong').string = '서울클리어치과교정과의원'
for a in s.select('a[href="/"]'): a['href'] = '/'

# meta
s.title.string = '서울클리어치과교정과 광명 · 2027년 3월 8일 개원 예정'
for m in s.select('meta[name=description], meta[property="og:description"]'): m['content'] = '광명사거리역 3번 출구 해솔빌딩 6층. 치과교정과 전문의 손창한 원장이 2027년 3월 개원합니다.'
for m in s.select('link[rel=canonical]'): m['href'] = 'https://seoulclear-gm.com/'
for m in s.select('meta[property="og:url"]'): m['content'] = 'https://seoulclear-gm.com/'
for m in s.select('meta[property="og:title"]'): m['content'] = s.title.string
ld = s.select_one('script[type="application/ld+json"]')
ld.string = '{"@context":"https://schema.org","@type":"Dentist","name":"서울클리어치과교정과의원","url":"https://seoulclear-gm.com/","image":"https://seoulclear-gm.com/images/interior-01.webp","medicalSpecialty":"Orthodontic","address":{"@type":"PostalAddress","streetAddress":"광명로 896 해솔빌딩 6층","addressLocality":"광명시","addressRegion":"경기도","addressCountry":"KR"},"founder":{"@type":"Person","name":"손창한","jobTitle":"치과교정과 전문의","url":"https://drsonchanghan.com/","sameAs":["https://blog.naver.com/ckdtgks"]}}'

css = '''<style>
:root{--t1:36px;--t2:28px;--t3:18px;--t4:16px;--t5:13px}
@media(min-width:520px){.cs-open-badge{display:inline-block}}
@media(min-width:720px){:root{--t1:46px;--t2:32px;--t3:19px;--t4:16px;--t5:13px}}
.site-footer,.site-footer p{font-size:var(--t4)}.site-footer strong{font-size:var(--t3)}.ft-network{font-size:var(--t5)!important}
.mf-tour figcaption,.mf-visit-links a{font-size:var(--t4)}
.site-header .site-header-inner{display:flex!important;padding-bottom:12px!important;flex-direction:row!important;align-items:center!important;justify-content:space-between!important;flex-wrap:nowrap}
.cs-open-badge{display:none;font-size:var(--t5);font-weight:700;color:#2f7290;background:#e3eff4;padding:6px 12px;border-radius:99px;white-space:nowrap}
.mf-hero .mf-sub{margin-bottom:22px!important;word-break:keep-all!important;font-size:var(--t4)!important}
.rec h2,.lc h2{margin-bottom:10px}
.lc-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px 12px;margin-top:4px}
@media(min-width:720px){.lc-grid{grid-template-columns:repeat(3,1fr);gap:24px 16px}}
.lc .gal-item{text-decoration:none;color:inherit}.lc .gal-item h2{font-size:var(--t4)!important;font-weight:700!important;letter-spacing:-.01em;margin:10px 0 2px!important;line-height:1.4;word-break:keep-all}
.lc .gal-item p{font-size:var(--t5);color:#6b747e;margin:0}.lc .gal-img{aspect-ratio:3/2}
.lc-note{font-size:var(--t5)!important;color:#8b939c;line-height:1.6;margin:14px 0 0}
.cd{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 30px;padding:16px 20px;border-radius:20px;background:linear-gradient(100deg,#1d3a4e,#2f7290 55%,#4c9fbd);color:#fff;box-shadow:0 14px 30px -16px #24465caa;position:relative;overflow:hidden}
.cd::after{content:"";position:absolute;right:-40px;top:-60px;width:180px;height:180px;border-radius:50%;background:radial-gradient(#ffffff26,#fff0 70%);pointer-events:none}
.cd-l{display:grid;gap:2px;font-size:var(--t4);font-weight:600;line-height:1.3}
.cd-l small{font-size:var(--t5);font-weight:500;opacity:.75}
.cd-dot{display:none}
.cd-n{display:flex;align-items:baseline;gap:3px;font-variant-numeric:tabular-nums;white-space:nowrap}
.cd-n b{font-size:var(--t2);font-weight:800;letter-spacing:-.02em;line-height:1}
.cd-n em{font-style:normal;font-size:var(--t4);font-weight:600;margin:0 8px 0 2px;opacity:.85}
.cd-n i{font-style:normal;font-size:var(--t3);opacity:.5;margin:0 1px;animation:cdb 1s steps(2) infinite}
@keyframes cdb{50%{opacity:.15}}
.pg-lead{font-size:var(--t4);color:#5b6470;margin:-4px 0 14px;line-height:1.6}
.pg-cmp{position:relative;border-radius:20px;overflow:hidden;aspect-ratio:4/3;background:#ddd;user-select:none;touch-action:pan-y}
.pg-cmp img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.pg-b{clip-path:inset(0 calc(100% - var(--x)) 0 0)}
.pg-h{position:absolute;top:0;bottom:0;left:var(--x);width:2px;margin-left:-1px;background:#fff;box-shadow:0 0 12px #0006;pointer-events:none}
.pg-h::after{content:"‹ ›";position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:44px;height:44px;border-radius:50%;background:#fff;color:#24465c;font-style:normal;font-weight:800;font-size:var(--t3);display:flex;align-items:center;justify-content:center;box-shadow:0 4px 14px #0004;letter-spacing:2px}
.pg-cmp input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:ew-resize;margin:0}
.pg-tag{position:absolute;top:12px;font-size:var(--t5);font-weight:700;color:#fff;background:#121a2299;padding:5px 10px;border-radius:99px;pointer-events:none;backdrop-filter:blur(4px)}
.pg-tl{left:12px}.pg-tr{right:12px;background:linear-gradient(100deg,#24465c,#2f7290)}
.pg-steps{list-style:none;margin:16px 0 0;padding:0;display:grid;grid-template-columns:repeat(5,1fr);gap:4px;counter-reset:s}
.pg-steps li{position:relative;padding-top:14px;font-size:var(--t5);color:#8b939c;text-align:center;line-height:1.35;word-break:keep-all}
.pg-steps li::before{content:"";position:absolute;top:0;left:0;right:0;height:5px;border-radius:9px;background:#e4e9ed}
.pg-steps li.done::before{background:#9cc6d6}.pg-steps li.on{color:#1d3a4e;font-weight:700}
.pg-steps li.on::before{background:linear-gradient(90deg,#2f7290,#4c9fbd);animation:pgp 1.6s ease-in-out infinite alternate}
@keyframes pgp{from{opacity:.55}to{opacity:1}}
.pg-log{display:flex;gap:10px;overflow-x:auto;margin-top:18px;padding-bottom:4px;scroll-snap-type:x mandatory}
.pg-i{flex:0 0 64%;margin:0;scroll-snap-align:start;border-radius:16px;overflow:hidden;background:#fff;box-shadow:0 1px 2px #0000000a}
.pg-i img{width:100%;aspect-ratio:4/3;object-fit:cover}
.pg-i figcaption{padding:10px 14px 12px;font-size:var(--t4);color:#3a424c}.pg-i b{display:block;font-size:var(--t5);color:#2f7290;margin-bottom:2px}
@media(min-width:720px){.pg-i{flex-basis:40%}}
.rec-lead{font-size:var(--t4);color:#5b6470;margin:4px 0 16px;line-height:1.6}
.rec-grid{display:grid;gap:10px}
.rec-c{position:relative;display:block;padding:20px 54px 20px 22px;border-radius:18px;text-decoration:none;overflow:hidden;transition:transform .2s}
.rec-c:active{transform:scale(.99)}
.rec-c::after{content:"";position:absolute;right:-30px;bottom:-50px;width:140px;height:140px;border-radius:50%;background:radial-gradient(#ffffff40,#fff0 70%);pointer-events:none}
.rec-k{display:block;font-size:var(--t5);font-weight:700;letter-spacing:.08em;text-transform:uppercase;margin-bottom:4px;opacity:.8}
.rec-c strong{display:block;font-size:var(--t3);margin-bottom:2px}.rec-c small{font-size:var(--t4);opacity:.85}
.rec-c i{position:absolute;right:20px;top:50%;transform:translateY(-50%);font-style:normal;font-size:var(--t3);opacity:.7}
.rec-c:nth-child(1){background:linear-gradient(120deg,#e6f1f6,#cfe5ee);color:#1d3a4e}
.rec-c:nth-child(2){background:linear-gradient(120deg,#5a9fbb,#3d8aa6);color:#fff}
.rec-c:nth-child(3){background:linear-gradient(120deg,#24465c,#16303f);color:#fff}
.rec-all{display:inline-block;margin-top:16px;font-size:var(--t4);font-weight:600;color:#2f7290;text-decoration:none}
.dm-sec{margin-top:28px;padding-top:24px;border-top:1px solid #e4e7ec}
.dm-sec h4{margin:0 0 12px;font-size:var(--t3)}
.dm-pubs{list-style:none;margin:0;padding:0;display:grid;gap:14px}
.dm-pubs li{display:grid;gap:4px;font-size:var(--t4);line-height:1.5}
.dm-pubs b{font-weight:600;color:#1d2731}
.dm-pubs small{font-size:var(--t5);color:#6b747e}.dm-pubs a{color:#2f7290;font-weight:600}
.dm-tag{justify-self:start;font-size:var(--t5);font-weight:700;color:#2f7290;background:#e3eff4;border-radius:99px;padding:2px 9px}
@media(min-width:720px){.rec-grid{grid-template-columns:repeat(3,1fr)}.rec-c{padding:22px 22px 52px}.rec-c i{top:auto;bottom:18px;transform:none}}
</style>'''
s.head.append(BeautifulSoup(css, 'html.parser'))
for m in s.select('meta[name$=site-verification]'): m.decompose()
s.head.append(BeautifulSoup(NAVER_VERIFY, 'html.parser'))
s.body.append(BeautifulSoup('''<script>(function(){var e=document.querySelector('.cd');if(!e)return;var t=new Date(e.dataset.open).getTime(),q=function(k){return e.querySelector('[data-k='+k+']')};function f(){var d=Math.max(0,t-Date.now()),s=Math.floor(d/1e3);q('d').textContent=Math.floor(s/86400);q('h').textContent=String(Math.floor(s%86400/3600)).padStart(2,'0');q('m').textContent=String(Math.floor(s%3600/60)).padStart(2,'0');q('s').textContent=String(s%60).padStart(2,'0')}f();setInterval(f,1000)})();</script>''', 'html.parser'))

s.body.append(BeautifulSoup('<script src="/ba.js" defer></script>', 'html.parser'))
html = str(s)
html = re.sub(r'\s*<!--.*?-->', '', html, flags=re.S)

LIVE = 'https://seoulclear-gm.com'
def clean_page(path):
    p = BeautifulSoup(path.read_text(), 'html.parser')
    for sel in ['.site-nav', '.mega-menu', '.talk-card', 'script[data-clarity]']:
        for el in p.select(sel): el.decompose()
    for sc in p.select('script'):
        if 'mega-grid' in (sc.string or ''): sc.decompose()
    p.select_one('.site-header-inner').append(BeautifulSoup(f'<span class="cs-open-badge">{OPEN_LABEL}</span>', 'html.parser'))
    f = p.select_one('.site-footer')
    for a in f.select(':scope > a'):
        if a['href'].startswith('/'): a.decompose()
    for q in f.select('p'):
        if '대표전화' in q.text: q.decompose()
    f.select_one('strong').string = '서울클리어치과교정과의원'
    p.head.append(BeautifulSoup('<style>.site-header .site-header-inner{display:flex!important;padding-bottom:12px!important;flex-direction:row!important;align-items:center!important;justify-content:space-between!important}.cs-open-badge{display:none;font-size:13px;font-weight:700;color:#2f7290;background:#e3eff4;padding:6px 12px;border-radius:99px;white-space:nowrap}@media(min-width:520px){.cs-open-badge{display:inline-block}}</style>', 'html.parser'))
    for m in p.select('meta[name$=site-verification]'): m.decompose()
    p.head.append(BeautifulSoup(NAVER_VERIFY, 'html.parser'))
    out = str(p).replace(PERSONAL, LIVE)
    return re.sub(r'\s*<!--.*?-->', '', out, flags=re.S)
case_pages = {'cases/index.html': clean_page(ROOT/'cases/index.html')}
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
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{LIVE}{u}</loc></url>' for u in urls) + '</urlset>')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {LIVE}/sitemap.xml\n')
shutil.copy(ROOT/'site.css', OUT/'site.css')
for ref in set(re.findall(r'(?:src|href)="/(images/[^"]+)"', html + ''.join(case_pages.values()))) | set(re.findall(r'url\(/?(images/[^)]+)\)', (ROOT/'site.css').read_text())):
    src = ROOT/ref
    if src.exists():
        (OUT/ref).parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, OUT/ref)
print('ok', len(html))
