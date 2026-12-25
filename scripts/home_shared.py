"""정식 홈과 개원 안내 페이지가 함께 쓰는 부분. 여기를 고치면 두 곳에 같이 반영된다.
apply(root): 다 만들어진 index.html 에 공통 섹션을 넣는다 (rebuild_site.py 마지막에 실행)."""
from bs4 import BeautifulSoup
from site_pages import PAPERS, LEGAL_NAME, INTRO_OFFICIAL

HOURS = [('월·수', '14:00–21:00'), ('화·금', '10:00–19:00 (점심 13:00–14:00)'), ('토', '09:00–14:30'), ('목·일·공휴일', '휴무')]
CASE_PICKS = ['224449557010', '224420749586', '224406063417', '224363724085', '224512337746', '224491607359']
TRANSIT = [('지하철', '7호선 광명사거리역 3번 출구 (철산역에서 한 정거장)'),
           ('하안동·소하동', '2 · 22 · 101번'),
           ('개봉역', '1 · 11 · 22 · 39번'),
           ('목동·오목교', '6637 · 6638번'),
           ('여의도', '11-1 · 301 · 320 · 530번')]
PARKING = '건물 지하 주차장(자주식·기계식) 무료'
TRANSIT_NOTE = '버스는 광명시장, 한진아파트, 광명사거리역 1번·8번출구 정류장에서 내리시면 됩니다.'
def _paper(p):
    role, authors, title, journal, year, url, doi, note = p
    link = f'<a href="{doi or url}" target="_blank" rel="noopener">{"DOI" if doi else "원문"} ↗</a>'
    return f'<li><span class="dm-tag">{role}</span><b>{title}</b><small>{journal}, {year} · {link}</small></li>'
CONF = [('2026', 'APOC 2026 싱가포르 · Scientific Poster Competition 결선 진출', 'Non-surgical Orthodontic Treatment of Open Bite Using Two Types of Absolute Anchorage: A Case Report'),
        ('2024', '2024 TAO · APOC 타이베이 · 전자포스터 발표', 'Differences in Bone Mineral Density at Buccal Interradicular Sites: A Quantitative Computed Tomography Study')]
extra = ('<div class="dm-sec"><h4>논문</h4><ul class="dm-pubs">' + ''.join(_paper(p) for p in PAPERS) + '</ul></div>'
         '<div class="dm-sec"><h4>학회 발표</h4><ul class="dm-pubs">' + ''.join(f'<li><span class="dm-tag">{y}</span><b>{t}</b><small>{d}</small></li>' for y, d, t in CONF) + '</ul></div>')

FAQ_HTML = '<section class="mf-sec fqs"><h2>자주 묻는 질문</h2><details class="fq"><summary>주차할 수 있나요?<i aria-hidden="true"></i></summary><p>건물 지하 주차장(자주식·기계식)을 무료로 이용하실 수 있습니다.</p></details><details class="fq"><summary>퇴근 후나 토요일에도 진료하나요?<i aria-hidden="true"></i></summary><p>네. 월요일과 수요일은 밤 9시까지 진료해서 퇴근 후에 오실 수 있습니다. 토요일은 오전 9시부터 오후 2시 30분까지 진료합니다.</p></details><details class="fq"><summary>진료시간은 어떻게 되나요?<i aria-hidden="true"></i></summary><p>월·수 14:00–21:00(야간진료), 화·금 10:00–19:00(점심시간 13:00–14:00), 토 09:00–14:30(점심시간 없음)입니다. 목요일·일요일·공휴일은 휴진합니다.</p></details><details class="fq"><summary>어디에 있나요?<i aria-hidden="true"></i></summary><p>광명사거리역(7호선) 3번 출구 바로 앞, 경기도 광명시 광명로 896 해솔빌딩 6층입니다. 1층에 투썸플레이스가 있는 건물입니다.</p></details><details class="fq"><summary>어떤 진료를 하나요?<i aria-hidden="true"></i></summary><p>치아교정을 중심으로 진료합니다. 성장기 아이부터 성인·시니어 교정까지, 브라켓교정과 투명교정(인비절라인 등), 수술교정과 비수술교정을 진료합니다. 스케일링, 구강검진, 미백, 턱관절 치료, 간단한 충치 치료, 실런트도 함께 합니다.</p></details><details class="fq"><summary>교정 중에 스케일링이나 충치 치료도 받을 수 있나요?<i aria-hidden="true"></i></summary><p>네. 교정 중에도 스케일링과 간단한 충치 치료를 같은 치과에서 받으실 수 있습니다.</p></details><details class="fq"><summary>성인도 교정할 수 있나요?<i aria-hidden="true"></i></summary><p>나이보다 잇몸과 잇몸뼈 상태가 더 중요합니다. 검사로 잇몸과 뼈 상태를 확인한 뒤 가능 여부와 방법을 정합니다.</p></details><details class="fq"><summary>아이 교정 상담은 언제 받는 게 좋나요?<i aria-hidden="true"></i></summary><p>미국교정학회는 만 7세 무렵 첫 교정 검진을 권장합니다. 이 시기에 검진하면 성장을 이용한 치료가 필요한지 미리 확인할 수 있습니다.</p></details><details class="fq"><summary>예약은 어떻게 하나요?<i aria-hidden="true"></i></summary><p>개원이 가까워지면 이 홈페이지와 네이버에서 예약 방법을 안내합니다.</p></details><details class="fq"><summary>언제 개원하나요?<i aria-hidden="true"></i></summary><p>2027년 3월 8일(월) 오전 9시에 진료를 시작합니다.</p></details><details class="fq"><summary>어느 원장이 진료하나요?<i aria-hidden="true"></i></summary><p>손창한 대표원장이 진료합니다. 보건복지부 인증 치과교정과 전문의이며, 서울대학교 치의학대학원을 졸업하고 서울대학교치과병원에서 인턴·치과교정과 전공의·전임의 과정을 마쳤습니다.</p></details><details class="fq"><summary>서울클리어치과 치아교정 네트워크는 무엇인가요?<i aria-hidden="true"></i></summary><p>서울클리어치과교정과의원 광명점은 전국 14곳의 서울클리어치과 치아교정 네트워크 지점입니다. 모든 대표원장이 서울대학교 치의학과를 졸업하고 서울대학교치과병원 교정과에서 정규 수련을 받았습니다.</p></details><script>(function(){var L=[].slice.call(document.querySelectorAll(".fq")),R=matchMedia("(prefers-reduced-motion: reduce)").matches;function sh(d){var p=d.querySelector("p");d.open=true;if(R)return;var h=p.scrollHeight;p.style.overflow="hidden";p.animate([{height:"0px",opacity:0},{height:h+"px",opacity:1}],{duration:280,easing:"ease-out"}).onfinish=function(){p.style.overflow=""}}function hd(d){var p=d.querySelector("p");if(R||!d.open){d.open=false;return}var h=p.scrollHeight;p.style.overflow="hidden";p.animate([{height:h+"px",opacity:1},{height:"0px",opacity:0}],{duration:220,easing:"ease-in"}).onfinish=function(){d.open=false;p.style.overflow=""}}L.forEach(function(d){d.querySelector("summary").addEventListener("click",function(e){e.preventDefault();if(d.open){hd(d)}else{L.forEach(function(o){if(o!==d&&o.open)hd(o)});sh(d)}})})})()</script></section>'
FAQ_LD = '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": "주차할 수 있나요?", "acceptedAnswer": {"@type": "Answer", "text": "건물 지하 주차장(자주식·기계식)을 무료로 이용하실 수 있습니다."}}, {"@type": "Question", "name": "퇴근 후나 토요일에도 진료하나요?", "acceptedAnswer": {"@type": "Answer", "text": "네. 월요일과 수요일은 밤 9시까지 진료해서 퇴근 후에 오실 수 있습니다. 토요일은 오전 9시부터 오후 2시 30분까지 진료합니다."}}, {"@type": "Question", "name": "진료시간은 어떻게 되나요?", "acceptedAnswer": {"@type": "Answer", "text": "월·수 14:00–21:00(야간진료), 화·금 10:00–19:00(점심시간 13:00–14:00), 토 09:00–14:30(점심시간 없음)입니다. 목요일·일요일·공휴일은 휴진합니다."}}, {"@type": "Question", "name": "어디에 있나요?", "acceptedAnswer": {"@type": "Answer", "text": "광명사거리역(7호선) 3번 출구 바로 앞, 경기도 광명시 광명로 896 해솔빌딩 6층입니다. 1층에 투썸플레이스가 있는 건물입니다."}}, {"@type": "Question", "name": "어떤 진료를 하나요?", "acceptedAnswer": {"@type": "Answer", "text": "치아교정을 중심으로 진료합니다. 성장기 아이부터 성인·시니어 교정까지, 브라켓교정과 투명교정(인비절라인 등), 수술교정과 비수술교정을 진료합니다. 스케일링, 구강검진, 미백, 턱관절 치료, 간단한 충치 치료, 실런트도 함께 합니다."}}, {"@type": "Question", "name": "교정 중에 스케일링이나 충치 치료도 받을 수 있나요?", "acceptedAnswer": {"@type": "Answer", "text": "네. 교정 중에도 스케일링과 간단한 충치 치료를 같은 치과에서 받으실 수 있습니다."}}, {"@type": "Question", "name": "성인도 교정할 수 있나요?", "acceptedAnswer": {"@type": "Answer", "text": "나이보다 잇몸과 잇몸뼈 상태가 더 중요합니다. 검사로 잇몸과 뼈 상태를 확인한 뒤 가능 여부와 방법을 정합니다."}}, {"@type": "Question", "name": "아이 교정 상담은 언제 받는 게 좋나요?", "acceptedAnswer": {"@type": "Answer", "text": "미국교정학회는 만 7세 무렵 첫 교정 검진을 권장합니다. 이 시기에 검진하면 성장을 이용한 치료가 필요한지 미리 확인할 수 있습니다."}}, {"@type": "Question", "name": "예약은 어떻게 하나요?", "acceptedAnswer": {"@type": "Answer", "text": "개원이 가까워지면 이 홈페이지와 네이버에서 예약 방법을 안내합니다."}}, {"@type": "Question", "name": "언제 개원하나요?", "acceptedAnswer": {"@type": "Answer", "text": "2027년 3월 8일(월) 오전 9시에 진료를 시작합니다."}}, {"@type": "Question", "name": "어느 원장이 진료하나요?", "acceptedAnswer": {"@type": "Answer", "text": "손창한 대표원장이 진료합니다. 보건복지부 인증 치과교정과 전문의이며, 서울대학교 치의학대학원을 졸업하고 서울대학교치과병원에서 인턴·치과교정과 전공의·전임의 과정을 마쳤습니다."}}, {"@type": "Question", "name": "서울클리어치과 치아교정 네트워크는 무엇인가요?", "acceptedAnswer": {"@type": "Answer", "text": "서울클리어치과교정과의원 광명점은 전국 14곳의 서울클리어치과 치아교정 네트워크 지점입니다. 모든 대표원장이 서울대학교 치의학과를 졸업하고 서울대학교치과병원 교정과에서 정규 수련을 받았습니다."}}]}</script>'
MARK = '<svg class="mk" viewBox="0 0 100 20" preserveAspectRatio="none" aria-hidden="true"><path d="M3 11 C30 8 60 14 97 9"/></svg>'


def B(x): return BeautifulSoup(x, 'html.parser')


def _rows(rows): return ''.join(f'<div><dt>{d}</dt><dd>{h}</dd></div>' for d, h in rows)


def apply(root):
    path = root/'index.html'; s = B(path.read_text())
    s.select_one('.mf-hero h1 strong').append(B(MARK))
    gal = B((root/'cases/index.html').read_text())
    cards = ''.join(str(gal.select_one(f'a.gal-item[href="/cases/{c}/"]')) for c in CASE_PICKS)
    s.select_one('.mf-cases').replace_with(B(f'''<section class="mf-sec lc"><h2>치료 증례🦷</h2><p class="rec-lead">손창한 대표원장이 직접 진단 · 치료한 증례입니다.<br>사진을 좌우로 끌어 치료 전후를 비교해 보세요.</p>
<div class="gal-grid lc-grid">{cards}</div><a class="rec-all" href="/cases/">증례 전체 보기 →</a>
<p class="gal-note lc-note">치료 전후 사진은 동일 환자의 기록으로 동의를 받아 게시했습니다. 치료 결과와 기간은 개인에 따라 다르며, 치근흡수·잇몸퇴축·충치·재발 등 부작용이 생길 수 있습니다.</p></section>'''))
    v = s.select_one('.mf-visit'); v.select_one('h2').string = '오시는 길📍'
    for el in v.select('.mf-hours'): el.decompose()
    v.select_one('.mf-visit-links').insert_after(B(
        f'<h3 class="mf-hh">교통·주차</h3><dl class="mf-hours mf-transit">{_rows(TRANSIT)}</dl><p class="mf-tnote">{TRANSIT_NOTE}</p>'
        f'<dl class="mf-hours mf-transit"><div><dt>주차</dt><dd>{PARKING}</dd></div></dl>'
        f'<h3 class="mf-hh">진료시간</h3><dl class="mf-hours">{_rows(HOURS)}</dl>'))
    s.select('.mf-sec')[-1].insert_after(B(FAQ_HTML))
    for a in s.select('.dm-more'):
        a.replace_with(B('<details class="dm-more2"><summary>논문 · 학회 발표 보기<i></i></summary>' + extra + '</details>'))
    ft = s.select_one('.site-footer strong')
    ft.insert_after(B(f'<p class="ft-intro">{INTRO_OFFICIAL}</p>'))
    s.head.append(B(FAQ_LD)); s.body.append(B('<script src="/ba.js" defer></script>'))
    path.write_text(str(s))
