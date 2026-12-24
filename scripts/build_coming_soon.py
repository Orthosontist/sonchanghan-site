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
      'else if(a.classList.contains("rec-c")){ev="blog_click";var k=a.querySelector("strong");p.blog_menu=k?k.textContent.trim():""}'
      'else if(a.classList.contains("rec-all")&&/blog\\.naver/.test(h)){ev="blog_click";p.blog_menu="블로그 홈"}'
      'else if(/map\\.naver|naver\\.me/.test(h)){ev="map_click"}'
      'else if(/^tel:/.test(h)){ev="phone_click"}'
      'if(ev)gtag("event",ev,p)},true)})();</script>')
CAT_DIARY = 'https://blog.naver.com/PostList.naver?blogId=ckdtgks&from=postList&categoryNo=21'

s = BeautifulSoup((ROOT/'index.html').read_text(), 'html.parser')
for sel in ['.site-nav', '.mega-menu', '.talk-card', '.mf-cases', '.side-emblems ~ script', 'script[data-clarity]']:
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
rec.replace_with(BeautifulSoup(f'''<section class="mf-sec rec"><h2>원장이 직접 쓰는 블로그✍️</h2><p class="rec-lead">진료실에서 나눈 이야기와 치료 과정,<br>개원을 준비하는 하루하루를 적고 있습니다.</p><div class="rec-grid">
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
# visit: intro + hours as text; phone (개통 후 추가) / internal links dropped
for el in s.select('.mf-hours'): el.decompose()
_visit.select_one('.mf-visit-links').insert_after(BeautifulSoup('<h3 class="mf-hh">진료시간</h3><dl class="mf-hours">' + ''.join(f'<div><dt>{d}</dt><dd>{h}</dd></div>' for d, h in HOURS) + '</dl>', 'html.parser'))
# 대중교통 (2026-12-24 카카오맵 정류장 기준, 개원 직전 재확인)
TRANSIT = [('지하철', '7호선 광명사거리역 3번 출구 (철산역에서 한 정거장)'),
           ('하안동·소하동', '2 · 22 · 101번'),
           ('개봉역', '1 · 11 · 22 · 39번'),
           ('목동·오목교', '6637 · 6638번'),
           ('여의도', '11-1 · 301 · 320 · 530번')]
PARKING = '건물 지하 주차장(자주식·기계식) 무료'
TRANSIT_NOTE = '버스는 광명시장, 한진아파트, 광명사거리역 1번·8번출구 정류장에서 내리시면 됩니다.'
_visit.select_one('.mf-visit-links').insert_after(BeautifulSoup('<h3 class="mf-hh">교통·주차</h3><dl class="mf-hours mf-transit">' + ''.join(f'<div><dt>{d}</dt><dd>{h}</dd></div>' for d, h in TRANSIT) + f'</dl><p class="mf-tnote">{TRANSIT_NOTE}</p><dl class="mf-hours mf-transit"><div><dt>주차</dt><dd>{PARKING}</dd></div></dl>', 'html.parser'))
_brand(s)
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
def _privacy_link(doc):
    f = doc.select_one('.site-footer > div')
    if f and not f.select_one('.ft-privacy'):
        f.append(BeautifulSoup('<p class="ft-privacy"><a href="/privacy/"><b>개인정보처리방침</b></a></p>', 'html.parser'))
ft = s.select_one('.site-footer')
for a in ft.select(':scope > a'):
    if a['href'].startswith('/'): a.decompose()
for p in ft.select('p'):
    if '대표전화' in p.text: p.decompose()
ft.select_one('strong').string = LEGAL_NAME
# 공식 소개 문단: 하단 정식 명칭 바로 아래 (AI·검색이 치과 정보와 함께 읽도록)
ft.select_one('strong').insert_after(BeautifulSoup(f'<p class="ft-intro">{INTRO_SHORT}</p>', 'html.parser'))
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

css = '''<style>
.site-footer p.ft-intro{font-size:14px!important;line-height:1.7;color:#6b7782;margin:6px 0 10px;word-break:keep-all;max-width:560px}
.mf-intro{font-size:var(--t4);line-height:1.75;color:#4a525c;margin:14px 0 0;word-break:keep-all}
.mf-transit div{grid-template-columns:120px 1fr!important}.mf-tnote{font-size:var(--t5);color:#6b7782;margin:6px 0 0;word-break:keep-all}.mf-tnote+.mf-transit{margin-top:12px!important}
.mf-hh{font-size:var(--t3);font-weight:700;margin:28px 0 6px}
.mf-visit .mf-hours{border:0;margin:0}.mf-visit .mf-hours div{border:0;padding:5px 0;grid-template-columns:104px 1fr;font-size:var(--t4)!important}
.dm-site{margin:20px 0 0;font-size:16px}.dm-site a{color:#1c2833;text-decoration:underline;text-underline-offset:4px;text-decoration-color:#c5cbd1}
:root{--t1:36px;--t2:28px;--t3:18px;--t4:16px;--t5:13px}
@media(min-width:520px){.cs-open-badge{display:inline-block}}
@media(min-width:720px){:root{--t1:46px;--t2:32px;--t3:19px;--t4:16px;--t5:13px}}
.site-footer,.site-footer p{font-size:var(--t4)}.site-footer strong{font-size:var(--t3)}.ft-network{font-size:var(--t5)!important}
.mf-tour figcaption,.mf-visit-links a{font-size:var(--t4)}
.site-header .site-header-inner{display:flex!important;padding-bottom:12px!important;flex-direction:row!important;align-items:center!important;justify-content:space-between!important;flex-wrap:nowrap}
.cs-open-badge{display:none;font-size:var(--t5);font-weight:700;color:#2f7290;background:#e3eff4;padding:6px 12px;border-radius:99px;white-space:nowrap}
.mf-hero .mf-sub{margin-bottom:22px!important;word-break:keep-all!important;font-size:var(--t4)!important}
.rec h2,.lc h2{margin-bottom:10px}
.fqs h2{margin-bottom:8px}.fq{border-bottom:1px solid #eef0f2}.fq summary{list-style:none;display:flex;justify-content:space-between;align-items:center;gap:12px;padding:16px 0;font-size:var(--t4);font-weight:600;color:#1c2833;cursor:pointer}.fq summary::-webkit-details-marker{display:none}.fq summary i{position:relative;flex:none;width:12px;height:12px}.fq summary i::before,.fq summary i::after{content:'';position:absolute;left:0;top:5px;width:12px;height:2px;background:#8b939c;transition:transform .2s}.fq summary i::after{transform:rotate(90deg)}.fq[open] summary i::after{transform:rotate(0)}.fq p{margin:0 0 18px;font-size:var(--t4);line-height:1.7;color:#4a535d;word-break:keep-all}
.dm-more2{margin-top:28px}.dm-more2 summary{list-style:none;display:flex;justify-content:space-between;align-items:center;padding:14px 0;font-size:16px;font-weight:700;cursor:pointer;color:#1c2833}.dm-more2 summary::-webkit-details-marker{display:none}.dm-more2 summary i{position:relative;width:14px;height:14px}.dm-more2 summary i::before,.dm-more2 summary i::after{content:'';position:absolute;left:0;top:6px;width:14px;height:2px;background:#1c2833}.dm-more2 summary i::after{transform:rotate(90deg)}.dm-more2 .dm-sec{margin-top:8px}
/* 시부이: 강조색은 카운트다운 하나에만 */
.cb-branch{background:none!important;color:#6b747e!important;border:1px solid #d3d8dd!important}
.lc-eyebrow{color:#6b747e!important}
.mf-hero h1 strong{background:none!important;color:#13283a!important;padding:0!important;font-weight:800!important}
.rec-c{background:#f4f6f8!important;color:#1c2833!important;box-shadow:none!important}
.rec-c *{color:inherit!important}.rec-c .rec-k,.rec-c small{color:#8b939c!important}
.rec-all,.mf-visit a{color:#1c2833!important;text-decoration:underline;text-underline-offset:4px;text-decoration-color:#c5cbd1}
.pg-tr{background:#121a2299!important}
.pg-steps li.done::before{background:#c9cfd5!important}
.pg-steps li.on{color:#1c2833!important}
.pg-steps li.on::before{background:#1c2833!important}
.cs-open-badge{background:none!important;color:#6b747e!important;border:1px solid #d3d8dd}
.mf-hero h1 strong{box-shadow:none!important}

/* 시젠: 테두리·그림자 빼고 여백으로 구분 */
.site-header{border-bottom:0!important;box-shadow:none!important}
.cb-branch{border:0!important;padding-left:0!important}
.cd{box-shadow:none!important}
.mf-map,.location-map{border:0!important;box-shadow:none!important}
html body footer.site-footer,html body .site-footer{border-top:0!important;background:#fff!important;background-image:none!important;margin-top:40px}
/* brand color: clear blue #64A8C0 (logo) — only filled accent = countdown */
.cd{background:#64A8C0!important;color:#13283a!important}.cd::after{background:radial-gradient(#ffffff55,#fff0 70%)!important}.cd-l small{opacity:.8}.rec-c::after{display:none}.rec-c:nth-child(1){background:#f0f6f9!important}.rec-c:nth-child(2){background:#e3eff4!important}.rec-c:nth-child(3){background:#d5e8ee!important}.rec-c .rec-k,.rec-c small{color:#5b6670!important}

.mf-sec,.rec,.mf-visit,.mf-tour,.lc{margin-top:28px!important}
.rec-c+.rec-c{margin-top:0!important}.rec-grid{gap:14px!important;align-items:stretch}
.lc-grid{gap:28px 14px!important}
.cs-open-badge{border:0!important}

.lc-eyebrow{display:inline-block;margin:0 0 10px;font-size:var(--t5);font-weight:700;color:#2f7290;letter-spacing:.02em}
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
s.head.append(BeautifulSoup(NAVER_VERIFY + GA, 'html.parser'))
s.body.append(BeautifulSoup('''<script>(function(){var e=document.querySelector('.cd');if(!e)return;var t=new Date(e.dataset.open).getTime(),q=function(k){return e.querySelector('[data-k='+k+']')};function f(){var d=Math.max(0,t-Date.now()),s=Math.floor(d/1e3);q('d').textContent=Math.floor(s/86400);q('h').textContent=String(Math.floor(s%86400/3600)).padStart(2,'0');q('m').textContent=String(Math.floor(s%3600/60)).padStart(2,'0');q('s').textContent=String(s%60).padStart(2,'0')}f();setInterval(f,1000)})();</script>''', 'html.parser'))

# doctor modal: papers & talks folded (yugen)
_secs = s.select('#doc-modal .dm-sec')
if _secs:
    _det = BeautifulSoup('<details class="dm-more2"><summary>논문 · 학회 발표 보기<i></i></summary></details>', 'html.parser').details
    _secs[0].insert_before(_det)
    for _x in _secs: _det.append(_x.extract())
s.select_one('#doc-modal .dm-body').append(BeautifulSoup(f'<p class="dm-site"><a href="{PERSONAL}/" target="_blank" rel="noopener">손창한 원장 홈페이지 →</a></p>', 'html.parser'))
# FAQ (AI visibility): collapsed Q&A at the bottom + FAQPage JSON-LD
FAQ_HTML = '<section class="mf-sec fqs"><h2>자주 묻는 질문</h2><details class="fq"><summary>주차할 수 있나요?<i aria-hidden="true"></i></summary><p>건물 지하 주차장(자주식·기계식)을 무료로 이용하실 수 있습니다.</p></details><details class="fq"><summary>퇴근 후나 토요일에도 진료하나요?<i aria-hidden="true"></i></summary><p>네. 월요일과 수요일은 밤 9시까지 진료해서 퇴근 후에 오실 수 있습니다. 토요일은 오전 9시부터 오후 2시 30분까지 진료합니다.</p></details><details class="fq"><summary>진료시간은 어떻게 되나요?<i aria-hidden="true"></i></summary><p>월·수 14:00–21:00(야간진료), 화·금 10:00–19:00(점심시간 13:00–14:00), 토 09:00–14:30(점심시간 없음)입니다. 목요일·일요일·공휴일은 휴진합니다.</p></details><details class="fq"><summary>어디에 있나요?<i aria-hidden="true"></i></summary><p>광명사거리역(7호선) 3번 출구 바로 앞, 경기도 광명시 광명로 896 해솔빌딩 6층입니다. 1층에 투썸플레이스가 있는 건물입니다.</p></details><details class="fq"><summary>어떤 진료를 하나요?<i aria-hidden="true"></i></summary><p>치아교정을 중심으로 진료합니다. 성장기 아이부터 성인·시니어 교정까지, 브라켓교정과 투명교정(인비절라인 등), 수술교정과 비수술교정을 진료합니다. 스케일링, 구강검진, 미백, 턱관절 치료, 간단한 충치 치료, 실런트도 함께 합니다.</p></details><details class="fq"><summary>교정 중에 스케일링이나 충치 치료도 받을 수 있나요?<i aria-hidden="true"></i></summary><p>네. 교정 중에도 스케일링과 간단한 충치 치료를 같은 치과에서 받으실 수 있습니다.</p></details><details class="fq"><summary>성인도 교정할 수 있나요?<i aria-hidden="true"></i></summary><p>나이보다 잇몸과 잇몸뼈 상태가 더 중요합니다. 검사로 잇몸과 뼈 상태를 확인한 뒤 가능 여부와 방법을 정합니다.</p></details><details class="fq"><summary>아이 교정 상담은 언제 받는 게 좋나요?<i aria-hidden="true"></i></summary><p>미국교정학회는 만 7세 무렵 첫 교정 검진을 권장합니다. 이 시기에 검진하면 성장을 이용한 치료가 필요한지 미리 확인할 수 있습니다.</p></details><details class="fq"><summary>예약은 어떻게 하나요?<i aria-hidden="true"></i></summary><p>개원이 가까워지면 이 홈페이지와 네이버에서 예약 방법을 안내합니다.</p></details><details class="fq"><summary>언제 개원하나요?<i aria-hidden="true"></i></summary><p>2027년 3월 8일(월) 오전 9시에 진료를 시작합니다.</p></details><details class="fq"><summary>어느 원장이 진료하나요?<i aria-hidden="true"></i></summary><p>손창한 대표원장이 진료합니다. 보건복지부 인증 치과교정과 전문의이며, 서울대학교 치의학대학원을 졸업하고 서울대학교치과병원에서 인턴·치과교정과 전공의·전임의 과정을 마쳤습니다.</p></details><details class="fq"><summary>서울클리어치과 치아교정 네트워크는 무엇인가요?<i aria-hidden="true"></i></summary><p>서울클리어치과교정과의원 광명점은 전국 14곳의 서울클리어치과 치아교정 네트워크 지점입니다. 모든 대표원장이 서울대학교 치의학과를 졸업하고 서울대학교치과병원 교정과에서 정규 수련을 받았습니다.</p></details><script>(function(){var L=[].slice.call(document.querySelectorAll(".fq")),R=matchMedia("(prefers-reduced-motion: reduce)").matches;function sh(d){var p=d.querySelector("p");d.open=true;if(R)return;var h=p.scrollHeight;p.style.overflow="hidden";p.animate([{height:"0px",opacity:0},{height:h+"px",opacity:1}],{duration:280,easing:"ease-out"}).onfinish=function(){p.style.overflow=""}}function hd(d){var p=d.querySelector("p");if(R||!d.open){d.open=false;return}var h=p.scrollHeight;p.style.overflow="hidden";p.animate([{height:h+"px",opacity:1},{height:"0px",opacity:0}],{duration:220,easing:"ease-in"}).onfinish=function(){d.open=false;p.style.overflow=""}}L.forEach(function(d){d.querySelector("summary").addEventListener("click",function(e){e.preventDefault();if(d.open){hd(d)}else{L.forEach(function(o){if(o!==d&&o.open)hd(o)});sh(d)}})})})()</script></section>'
FAQ_LD = '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": "주차할 수 있나요?", "acceptedAnswer": {"@type": "Answer", "text": "건물 지하 주차장(자주식·기계식)을 무료로 이용하실 수 있습니다."}}, {"@type": "Question", "name": "퇴근 후나 토요일에도 진료하나요?", "acceptedAnswer": {"@type": "Answer", "text": "네. 월요일과 수요일은 밤 9시까지 진료해서 퇴근 후에 오실 수 있습니다. 토요일은 오전 9시부터 오후 2시 30분까지 진료합니다."}}, {"@type": "Question", "name": "진료시간은 어떻게 되나요?", "acceptedAnswer": {"@type": "Answer", "text": "월·수 14:00–21:00(야간진료), 화·금 10:00–19:00(점심시간 13:00–14:00), 토 09:00–14:30(점심시간 없음)입니다. 목요일·일요일·공휴일은 휴진합니다."}}, {"@type": "Question", "name": "어디에 있나요?", "acceptedAnswer": {"@type": "Answer", "text": "광명사거리역(7호선) 3번 출구 바로 앞, 경기도 광명시 광명로 896 해솔빌딩 6층입니다. 1층에 투썸플레이스가 있는 건물입니다."}}, {"@type": "Question", "name": "어떤 진료를 하나요?", "acceptedAnswer": {"@type": "Answer", "text": "치아교정을 중심으로 진료합니다. 성장기 아이부터 성인·시니어 교정까지, 브라켓교정과 투명교정(인비절라인 등), 수술교정과 비수술교정을 진료합니다. 스케일링, 구강검진, 미백, 턱관절 치료, 간단한 충치 치료, 실런트도 함께 합니다."}}, {"@type": "Question", "name": "교정 중에 스케일링이나 충치 치료도 받을 수 있나요?", "acceptedAnswer": {"@type": "Answer", "text": "네. 교정 중에도 스케일링과 간단한 충치 치료를 같은 치과에서 받으실 수 있습니다."}}, {"@type": "Question", "name": "성인도 교정할 수 있나요?", "acceptedAnswer": {"@type": "Answer", "text": "나이보다 잇몸과 잇몸뼈 상태가 더 중요합니다. 검사로 잇몸과 뼈 상태를 확인한 뒤 가능 여부와 방법을 정합니다."}}, {"@type": "Question", "name": "아이 교정 상담은 언제 받는 게 좋나요?", "acceptedAnswer": {"@type": "Answer", "text": "미국교정학회는 만 7세 무렵 첫 교정 검진을 권장합니다. 이 시기에 검진하면 성장을 이용한 치료가 필요한지 미리 확인할 수 있습니다."}}, {"@type": "Question", "name": "예약은 어떻게 하나요?", "acceptedAnswer": {"@type": "Answer", "text": "개원이 가까워지면 이 홈페이지와 네이버에서 예약 방법을 안내합니다."}}, {"@type": "Question", "name": "언제 개원하나요?", "acceptedAnswer": {"@type": "Answer", "text": "2027년 3월 8일(월) 오전 9시에 진료를 시작합니다."}}, {"@type": "Question", "name": "어느 원장이 진료하나요?", "acceptedAnswer": {"@type": "Answer", "text": "손창한 대표원장이 진료합니다. 보건복지부 인증 치과교정과 전문의이며, 서울대학교 치의학대학원을 졸업하고 서울대학교치과병원에서 인턴·치과교정과 전공의·전임의 과정을 마쳤습니다."}}, {"@type": "Question", "name": "서울클리어치과 치아교정 네트워크는 무엇인가요?", "acceptedAnswer": {"@type": "Answer", "text": "서울클리어치과교정과의원 광명점은 전국 14곳의 서울클리어치과 치아교정 네트워크 지점입니다. 모든 대표원장이 서울대학교 치의학과를 졸업하고 서울대학교치과병원 교정과에서 정규 수련을 받았습니다."}}]}</script>'
_tour_el = s.select_one('.mf-tour') or s.select('.mf-sec')[-1]
_tour_el.insert_after(BeautifulSoup(FAQ_HTML, 'html.parser'))
s.head.append(BeautifulSoup(FAQ_LD, 'html.parser'))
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
for ref in set(re.findall(r'(?:src|href)="/(images/[^"]+)"', html + ''.join(case_pages.values()))) | set(re.findall(r'url\(/?(images/[^)]+)\)', (ROOT/'site.css').read_text())):
    src = ROOT/ref
    if src.exists():
        (OUT/ref).parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, OUT/ref)
print('ok', len(html))
