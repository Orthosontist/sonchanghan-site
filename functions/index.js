// 홈("/")의 상담 일기 마지막 자리를 네이버 블로그의 가장 최근 상담일기로 바꾼다.
// 대상: HTML 안의 <a data-latest="고정 글 번호들">. 블로그를 못 읽으면 원래 페이지를 그대로 보낸다.
const RSS = 'https://rss.blog.naver.com/ckdtgks.xml';
const unesc = t => t.replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#0?39;/g, "'").replace(/&amp;/g, '&').trim();
const field = (item, name) => { const m = item.match(new RegExp(`<${name}[^>]*>([\\s\\S]*?)</${name}>`)); return m ? unesc(m[1]) : ''; };

export function parse(xml) {
  return (xml.match(/<item>[\s\S]*?<\/item>/g) || []).map(it => ({
    id: (field(it, 'link').match(/ckdtgks\/(\d+)/) || [])[1],
    title: field(it, 'title').replace(/\s*\|[^|]*$/, '').replace(/^(\s*\[[^\]]*\])+\s*/, '').trim(),
    date: Date.parse(field(it, 'pubDate')) || 0,
    category: field(it, 'category').replace(/\s/g, ''),
  })).filter(p => p.id && p.title && p.category.includes('상담일기')).sort((a, b) => b.date - a.date);
}

async function posts() {
  try {
    const r = await fetch(RSS, { cf: { cacheTtl: 3600, cacheEverything: true }, signal: AbortSignal.timeout(1500) });
    return r.ok ? parse(await r.text()) : [];
  } catch { return []; }
}

export async function onRequestGet({ request, next }) {
  const headers = new Headers(request.headers);
  headers.delete('if-none-match'); headers.delete('if-modified-since');
  const [res, list] = await Promise.all([next(new Request(request, { headers })), posts()]);
  if (!list.length || res.status !== 200) return res;
  let latest;
  const out = new HTMLRewriter()
    .on('a[data-latest]', { element(el) {
      const fixed = el.getAttribute('data-latest').split(',');
      latest = list.find(p => !fixed.includes(p.id));
      // 이미 같은 글이면 그대로 둔다 (개원후 홈피는 홈피 안의 글 페이지로 연결)
      if (latest && el.getAttribute('data-id') === latest.id) latest = null;
      if (latest) { el.setAttribute('href', 'https://blog.naver.com/ckdtgks/' + latest.id); el.setAttribute('target', '_blank'); el.setAttribute('rel', 'noopener'); }
    } })
    .on('a[data-latest] span', { element(el) { if (latest) el.setInnerContent(latest.title); } })
    .transform(res);
  const r = new Response(out.body, out);
  r.headers.delete('etag'); r.headers.delete('last-modified');
  return r;
}
