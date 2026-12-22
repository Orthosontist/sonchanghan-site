"""Render case before/after photo pairs from PPT originals (tools/align/orig) using
alignment params: tools/align/init.json (automatic) overridden by tools/align/adjust.json
(values set by hand in /tools/align/). Output: images/case-ba/{id}-{k}-{b|a}.webp"""
import json, math
from pathlib import Path
import cv2, numpy as np
ROOT = Path(__file__).resolve().parent.parent
O = ROOT/'tools/align/orig'
OUT = ROOT/'images/case-ba'

def affine(x, y, sc, rot, w0, h0, W, ox, oy, kp):
    f = W*sc/w0                      # displayed width = W*sc
    cx, cy = w0*f/2, h0*f/2
    t = math.radians(rot); c, s = math.cos(t), math.sin(t)
    # image px -> canvas
    A = np.array([[c*f, -s*f, -c*cx + s*cy + cx + x], [s*f, c*f, -s*cx - c*cy + cy + y]])
    # canvas -> out
    A[:, :2] *= kp; A[0, 2] = (A[0, 2] - ox)*kp; A[1, 2] = (A[1, 2] - oy)*kp
    return A

def render(key, p, outw):
    cid, k = key.split(':'); src = p.get('src', k)
    B = cv2.imread(str(O/f'{cid}-{src}-b.jpg')); A = cv2.imread(str(O/f'{cid}-{src}-a.jpg'))
    W = p['W']; asp = p.get('asp', 1.5); cw = p['cw']; ch = cw/asp
    ox, oy = p['cx'] - cw/2, p['cy'] - ch/2; kp = outw/cw; size = (outw, int(round(outw/asp)))
    res = []
    for img, x, y, sc, rot in ((B, p.get('bx', 0), p.get('by', 0), p.get('bs', 1), p.get('br', 0)),
                               (A, p['ax'], p['ay'], p['s'], p.get('ar', 0))):
        M = affine(x, y, sc, rot, img.shape[1], img.shape[0], W, ox, oy, kp)
        res.append(cv2.warpAffine(img, M, size, flags=cv2.INTER_AREA if kp*sc < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
    return res

def main():
    init = json.loads((ROOT/'tools/align/init.json').read_text())
    adj_p = ROOT/'tools/align/adjust.json'
    adj = json.loads(adj_p.read_text()) if adj_p.exists() else {}
    for key, p in init.items():
        p = {**p, **adj.get(key, {})}
        cid, k = key.split(':')
        outw = 1800 if k == 'pano' else 1200
        b, a = render(key, p, outw)
        for t, im in (('b', b), ('a', a)):
            cv2.imwrite(str(OUT/f'{cid}-{k}-{t}.webp'), im, [cv2.IMWRITE_WEBP_QUALITY, 86])
    # legacy single pair ({id}-b/-a.webp) used by gallery thumbs and the home marquee
    summ = json.loads((ROOT/'content/case_summary.json').read_text())
    for cid, d in summ.items():
        ks = [ph['k'] for ph in d.get('photos', [])]
        pick = 'io' if 'io' in ks else next((k for k in ks if k not in ('face', 'prof')), None)
        if pick:
            for t in 'ba':
                (OUT/f'{cid}-{t}.webp').write_bytes((OUT/f'{cid}-{pick}-{t}.webp').read_bytes())
    print('rendered', len(init))

if __name__ == '__main__':
    main()
