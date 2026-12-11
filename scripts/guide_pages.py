"""Topic guide (pillar) pages: one page per patient concern that ties together
the criteria, related consultation diaries and representative cases.

Copy rules: no fees, no superlatives, hedge outcomes, and point to an
individual examination for the final decision.
"""
import json

GUIDES = [
    {
        'slug': 'surgery',
        'menu': '주걱턱·안면비대칭',
        'title': '주걱턱·안면비대칭, 수술이 필요한지부터 봅니다',
        'lead': '수술을 할지 말지는 겉으로 보이는 정도보다 원인이 뼈인지, 치아인지, 성장이 끝났는지에 따라 정해집니다. 같은 주걱턱이라도 교정만으로 충분한 경우가 있고, 교정만으로는 한계가 분명한 경우가 있습니다.',
        'description': '주걱턱과 안면비대칭에서 수술교정이 필요한지 판단하는 기준, 수술교정의 순서와 관련 상담 일기, 치료 증례를 정리했습니다.',
        'criteria': [
            ('원인이 뼈인가, 치아인가', '턱뼈의 크기나 좌우 길이 차이가 원인이면 교정만으로 뼈의 모양을 바꿀 수 없습니다. 앞니가 걸려 턱을 내밀어 무는 경우처럼 치아가 원인이면 교정으로 해결할 수 있습니다.'),
            ('성장이 끝났는가', '턱이 자라는 동안에는 성장을 이용한 치료를 먼저 고려합니다. 수술교정은 보통 성장이 끝난 뒤에 계획합니다.'),
            ('교정만으로 어디까지 가능한가', '치아를 기울여 물림을 맞추는 교정은 가능하지만, 그만큼 앞니 각도나 옆모습이 희생될 수 있습니다. 이 한계를 진단 자료로 함께 확인합니다.'),
            ('무엇을 바꾸고 싶은가', '물림만 개선하고 싶은지, 옆모습과 얼굴 대칭까지 바꾸고 싶은지에 따라 같은 진단에서도 선택이 달라집니다. 두 방법의 장단점을 설명드리고 함께 정합니다.'),
        ],
        'start': ['224254639310', '224508277104'],
        'consults': ['224403787474', '224416606882', '224397969906', '224477407880'],
        'cases': ['224491607359', '224379790553'],
        'next_note': '수술은 구강악안면외과에서, 수술 전후 교정은 교정과에서 맡아 함께 계획합니다.',
    },
    {
        'slug': 'impacted',
        'menu': '나오지 않는 영구치',
        'title': '나오지 않는 영구치, 기다릴지 당길지부터 봅니다',
        'lead': '영구치가 나올 시기가 지났는데 보이지 않는다면 X-ray로 치아의 위치와 방향을 먼저 확인합니다. 더 기다려도 되는 경우가 있고, 장애물을 제거하거나 교정 장치로 당겨야 하는 경우가 있습니다.',
        'description': '나오지 않는 영구치(매복치)에서 더 기다릴지, 견인 치료가 필요한지 판단하는 기준과 관련 상담 일기, 치료 증례를 정리했습니다.',
        'criteria': [
            ('나올 시기가 얼마나 지났는가', '반대쪽 같은 치아가 나온 지 오래되었거나 또래보다 많이 늦다면 검사가 필요합니다. 앞니는 한쪽이 나온 뒤 약 6개월이 하나의 기준입니다.'),
            ('치아가 어느 방향을 향하는가', '바른 방향으로 내려오고 있으면 경과를 볼 수 있지만, 옆으로 누워 있거나 방향이 틀어져 있으면 스스로 나오기 어렵습니다.'),
            ('나올 공간이 있는가', '공간이 부족하면 치아가 나오지 못하거나 다른 위치로 나옵니다. 교정으로 공간을 먼저 만들어야 할 수 있습니다.'),
            ('길을 막는 것이 있는가', '과잉치, 물혹, 오래 남은 유치가 길을 막고 있다면 이를 먼저 해결한 뒤 영구치가 나오는지 살핍니다.'),
        ],
        'start': ['224500458877', '224477407880'],
        'consults': ['224413505279', '224366709586'],
        'cases': ['224367766837', '224298737298'],
        'next_note': '매복치의 정확한 위치가 치료 계획에 중요할 때는 필요한 범위에서 치과용 CT를 고려합니다.',
    },
    {
        'slug': 'kids',
        'menu': '아이 교정 시기',
        'title': '아이 교정, 지금 할지 기다릴지부터 봅니다',
        'lead': '아이 교정은 장치보다 시기가 중요합니다. 첫 검진에서 바로 치료가 필요하다고 판단되는 경우도 있지만, 성장을 지켜보다 적절한 때 시작하는 경우가 더 많습니다.',
        'description': '아이의 첫 교정 검진 시기, 일찍 치료하는 것이 좋은 경우와 기다려도 되는 경우, 관련 상담 일기와 치료 증례를 정리했습니다.',
        'criteria': [
            ('첫 검진 시기', '영구 앞니와 첫 번째 큰어금니가 나오는 만 6~7세 무렵, 초등학교에 들어갈 즈음 첫 검진을 권합니다. 미국교정학회(AAO)도 만 7세 무렵 첫 검진을 권합니다.'),
            ('일찍 보는 것이 좋은 경우', '앞니가 거꾸로 물리거나 아래턱이 나와 보이는 경우, 어금니가 한쪽으로 엇갈려 물리는 경우는 턱이 자라는 동안 쓸 수 있는 방법이 있어 일찍 진단받는 것이 좋습니다.'),
            ('습관과 호흡', '손가락 빨기, 혀 내밀기, 입으로 숨쉬기처럼 치열과 턱 성장에 영향을 줄 수 있는 습관이 있는지 함께 봅니다.'),
            ('기다려도 되는 경우', '가벼운 덧니나 틈은 영구치가 다 나온 뒤 치료해도 되는 경우가 많습니다. 이때는 정기 검진으로 변화를 지켜봅니다.'),
        ],
        'start': ['224413505279', '224500458877'],
        'consults': ['224454821249', '224428301901', '224383899601'],
        'cases': ['224342451500', '224367766837'],
        'next_note': '검진 결과 지금 치료가 필요하지 않다고 판단되면, 다음 검진 시기를 함께 정합니다.',
    },
]


def build(root, rows, case_titles, page, E, BASE):
    by_id = {r['id']: r for r in rows}

    def consult_links(ids):
        items = ''
        for i in ids:
            r = by_id.get(i)
            if not r:
                continue
            items += f'<li><a href="/{E(r["path"])}"><span class="big-list-title">{E(r["title"])}</span><span class="consult-meta">{"치료 증례" if r["category"] == "case" else "상담 일기"}</span></a></li>'
        return f'<ol class="big-list">{items}</ol>' if items else ''

    def case_cards(ids):
        items = ''
        for i in ids:
            r = by_id.get(i)
            if not r:
                continue
            label, short = case_titles.get(i, ('치료 증례', r['title']))
            img = f'/images/case-grid/{i}.webp'
            has = (root / img.lstrip('/')).exists()
            pic = f'<img src="{img}" alt="{E(short)} 치료 전 사진" loading="lazy" decoding="async">' if has else f'<span class="gal-ph-label">{E(label)}</span>'
            face = f'/images/case-grid/{i}-face.webp'
            if has and (root / face.lstrip('/')).exists():
                pic += f'<img class="gal-alt" src="{face}" alt="{E(short)} 치료 전 얼굴 사진" loading="lazy" decoding="async">'
            m = r.get('duration_months')
            dur = ''
            if m:
                y, mo = divmod(int(m), 12)
                dur = '치료 기간 ' + ('약 ' if r.get('duration_approximate') else '') + ((f'{y}년 ' if y else '') + (f'{mo}개월' if mo else '')).strip()
            items += f'<a class="gal-item" href="/{E(r["path"])}"><div class="gal-img{" has-img" if has else ""}">{pic}</div><h2>{E(short)}</h2><p>{E(" · ".join(x for x in [label, dur] if x))}</p></a>'
        return f'<div class="gal-grid guide-cases">{items}</div>' if items else ''

    cards = ''
    for g in GUIDES:
        path = f'/guide/{g["slug"]}/'
        crit = ''.join(f'<div><span>{n:02}</span><h3>{E(h)}</h3><p>{E(t)}</p></div>' for n, (h, t) in enumerate(g['criteria'], 1))
        others = ''.join(f'<a href="/guide/{o["slug"]}/">{E(o["menu"])} →</a>' for o in GUIDES if o is not g)
        content = f'''<section class="gal-head"><div class="content-width"><p class="guide-crumb"><a href="/">홈</a> / <a href="/guide/">진료 가이드</a></p><h1>{E(g["title"])}</h1><p>{E(g["lead"])}</p><p class="guide-byline">글 · <a href="/doctor/">교정과 전문의 손창한</a></p></div></section>
<section class="principles doc-page guide-criteria"><div class="content-width"><h2 class="big-heading">먼저 확인할 것</h2><div class="principle-grid guide-grid">{crit}</div><p class="case-note">{E(g["next_note"])}</p></div></section>
<section class="content-width big-section"><div class="big-bar"><h2 class="big-heading">처음 읽는다면</h2></div>{consult_links(g["start"])}</section>
<section class="content-width big-section"><div class="big-bar"><h2 class="big-heading">함께 읽으면 좋은 글</h2><a class="big-more" href="/consultation/">상담 일기 전체 →</a></div>{consult_links(g["consults"])}</section>
<section class="content-width big-section"><div class="big-bar"><h2 class="big-heading">치료 증례</h2><a class="big-more" href="/cases/">증례 전체 →</a></div>{case_cards(g["cases"])}<p class="case-note">서울대학교치과병원에서 진료한 증례입니다. 치료 결과와 기간은 개인에 따라 다르며, 치근흡수·잇몸퇴축·충치·재발 등 부작용이 생길 수 있습니다.</p></section>
<section class="content-width big-section big-section-last guide-next"><h2 class="big-heading">내 경우는 어떨까요?</h2><p>이 글은 판단 기준을 설명한 것이고, 실제 치료 여부와 방법은 검사 결과를 보고 정합니다. 개원 후에는 첫 방문에서 기본 검사와 상담을 하고, 필요하면 정밀 검사 뒤 다음 내원 때 진단 결과를 설명드립니다.</p><div class="hero-actions"><a class="primary-link" href="/opening/">개원 안내</a><a class="secondary-link" href="https://pf.kakao.com/_dvxkeX/chat" target="_blank" rel="noopener noreferrer">카카오톡 문의</a></div><p class="guide-others">다른 가이드 · {others}</p></section>'''
        data = {'@type': 'MedicalWebPage', 'url': BASE + path, 'name': g['title'], 'description': g['description'], 'inLanguage': 'ko-KR', 'author': {'@id': BASE + '/#author'}, 'reviewedBy': {'@id': BASE + '/#author'},
                'breadcrumb': {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '홈', 'item': BASE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': '진료 가이드', 'item': BASE + '/guide/'}, {'@type': 'ListItem', 'position': 3, 'name': g['menu'], 'item': BASE + path}]}}
        (root / 'guide' / g['slug']).mkdir(parents=True, exist_ok=True)
        (root / 'guide' / g['slug'] / 'index.html').write_text(page(path, g['title'], g['description'], content, data))
        cards += f'<a class="big-case" href="{path}"><span class="big-case-no">{E(g["menu"])}</span><h3>{E(g["title"])}</h3><span class="big-case-go">가이드 읽기 →</span></a>'
    content = f'''<section class="gal-head"><div class="content-width"><h1>진료 가이드</h1><p>자주 받는 고민마다 판단 기준을 먼저 정리하고, 관련 상담 일기와 치료 증례를 한곳에 모았습니다.</p></div></section><section class="content-width big-section big-section-last"><div class="big-case-grid">{cards}</div></section>'''
    (root / 'guide').mkdir(exist_ok=True)
    (root / 'guide' / 'index.html').write_text(page('/guide/', '진료 가이드', '주걱턱·안면비대칭, 나오지 않는 영구치, 아이 교정 시기에 대한 판단 기준과 관련 글을 정리한 진료 가이드입니다.', content, {'@type': 'CollectionPage', 'url': BASE + '/guide/', 'name': '진료 가이드', 'inLanguage': 'ko-KR'}))
    return ['/guide/'] + [f'/guide/{g["slug"]}/' for g in GUIDES]
