"""把練習庫 bundle.html 做成 iPhone / Android 可以「加入主畫面」的 PWA 網頁 App。

用法：
  python -X utf8 make_pwa.py <bundle.html> -o <輸出資料夾> [--name "Lick 練習庫"] [--piano <piano_bundle.html>] [--vocal <人聲練習.html>]

音程練習頁 (interval.html) 用同資料夾的 interval_player.html，不用帶參數，每次都會輸出。

--piano：再加一頁 piano.html (piano2lib.py 把同一批 Lick 轉成電鋼琴練習)。
--vocal：再加一頁 vocal.html (vocal2lib.py 的人聲練習，要先去掉 doctype/html/head/body)。
有第二頁時，每頁最上面都有「吉他 Lick ｜ 電鋼琴 ｜ 人聲練習」切換列 (吉他 ↔ 電鋼琴切換時停在同一段)。

輸出：index.html、manifest.webmanifest、sw.js (離線快取)、icon-180/192/512.png。
整個資料夾放到任何 HTTPS 網站 (iPhone 的麥克風只在 HTTPS 下能用)。
"""
import argparse, hashlib, json, os, sys

HEAD = """<!doctype html>
<html lang="zh-Hant"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="{short}">
<meta name="theme-color" content="#c8681c">
<meta name="robots" content="noindex,nofollow">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" href="icon-192.png">
</head><body>
"""
# 分頁切換列：(連結, 文字)；吉他 / 電鋼琴兩頁用同一批歌曲 id，切換時帶上網址的 #s001-8 (TAIL 的 script)
TABS = [('./', '🎸 吉他 Lick'), ('piano.html', '🎹 電鋼琴'), ('vocal.html', '🎤 人聲練習'), ('interval.html', '🎵 音程練習')]
# 音程練習頁是固定頁面 (沒有資料)，跟 make_pwa.py 放在同一個資料夾，每次都會一起輸出
INTERVAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'interval_player.html')
NAV_A = '<a href="{href}" style="{st}"{keep}>{txt}</a>'
NAV = """<nav style="display:flex;flex-wrap:wrap;gap:8px;max-width:1080px;margin:0 auto 12px;font:500 .95rem 'Noto Sans TC',system-ui,sans-serif">
{links}</nav>
"""
NAV_ON = 'padding:6px 14px;border-radius:999px;text-decoration:none;background:var(--accent);color:#fff;border:1px solid var(--accent)'
NAV_OFF = 'padding:6px 14px;border-radius:999px;text-decoration:none;color:var(--fg);border:1px solid var(--line);background:var(--panel)'
TAIL = """
<script>
document.querySelectorAll('nav a[data-keep]').forEach(a=>a.addEventListener('click',()=>{a.href=a.getAttribute('href').split('#')[0]+location.hash;}));
if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost'))
  navigator.serviceWorker.register('sw.js').catch(()=>{});
</script>
</body></html>
"""
SW = """// 離線快取：先用快取開 App，背景再抓新版 (下次開啟生效)
const CACHE='lick-{ver}';
const FILES=['./','index.html',{extra}'manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  if(u.origin===location.origin){
    e.respondWith(caches.match(r,{ignoreSearch:true}).then(hit=>{
      const net=fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(CACHE).then(c=>c.put(r,cp));}return res;}).catch(()=>hit);
      return hit||net;}));
  }else if(/fonts\\.(googleapis|gstatic)\\.com$/.test(u.hostname)){
    e.respondWith(caches.open(CACHE+'-fonts').then(c=>c.match(r).then(hit=>hit||fetch(r).then(res=>{c.put(r,res.clone());return res;}))));
  }
});
"""


def make_icon(size, path):
    from PIL import Image, ImageDraw, ImageFont
    s = size * 4  # 先畫大再縮小 (反鋸齒)
    im = Image.new('RGB', (s, s), (200, 104, 28))
    d = ImageDraw.Draw(im)
    # 彈片：圓 + 從圓的切點連到下方尖端
    import math
    cx, cy, r, tipy = s / 2, s * 0.40, s * 0.30, s * 0.88
    dist = tipy - cy
    ang = math.acos(r / dist)  # 切點與垂直方向的夾角
    p1 = (cx - r * math.sin(ang), cy + r * math.cos(ang))
    p2 = (cx + r * math.sin(ang), cy + r * math.cos(ang))
    cream = (255, 246, 234)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=cream)
    d.polygon([p1, p2, (cx, tipy)], fill=cream)
    top = cy - s * 0.26
    font = None
    for f in ('C:/Windows/Fonts/arialbd.ttf', '/System/Library/Fonts/Helvetica.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f):
            font = ImageFont.truetype(f, int(s * 0.17))
            break
    if font:
        d.text((cx, top + s * 0.26), 'Lick', fill=(200, 104, 28), font=font, anchor='mm')
    im.resize((size, size), Image.LANCZOS).save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('bundle')
    ap.add_argument('-o', '--out', required=True)
    ap.add_argument('--name', default='Lick 練習庫')
    ap.add_argument('--short', default='Lick 練習')
    ap.add_argument('--vocal', help='人聲練習頁 (vocal2lib.py 產生、去掉 doctype 的 html)')
    ap.add_argument('--piano', help='電鋼琴練習頁 (piano2lib.py 產生的 piano_bundle.html)')
    a = ap.parse_args()
    body = open(a.bundle, encoding='utf-8').read()
    if body.lstrip().lower().startswith('<!doctype'):
        sys.exit('bundle.html 已經是完整 HTML 文件，請給 gp2lick.py library 產生的 bundle.html')
    os.makedirs(a.out, exist_ok=True)
    tabs = [x for x in TABS if x[0] == './' or (x[0] == 'piano.html' and a.piano) or (x[0] == 'vocal.html' and a.vocal)
            or (x[0] == 'interval.html' and os.path.exists(INTERVAL))]

    def nav(href):
        if len(tabs) < 2:
            return ''
        return NAV.format(links=''.join(NAV_A.format(href=h, txt=n, st=NAV_ON if h == href else NAV_OFF,
                                                     keep=' data-keep' if h in ('./', 'piano.html') else '') for h, n in tabs))
    html = HEAD.format(short=a.short) + nav('./') + body + TAIL
    open(os.path.join(a.out, 'index.html'), 'w', encoding='utf-8', newline='\n').write(html)
    allhtml = html
    if a.vocal:
        vb = open(a.vocal, encoding='utf-8').read()
        if vb.lstrip().lower().startswith('<!doctype'):
            sys.exit('--vocal 要給去掉 doctype/html/head/body 的版本')
        vh = HEAD.format(short=a.short) + nav('vocal.html') + vb + TAIL
        open(os.path.join(a.out, 'vocal.html'), 'w', encoding='utf-8', newline='\n').write(vh)
        allhtml += vh
    extra = ''
    if a.piano:
        pb = open(a.piano, encoding='utf-8').read()
        if pb.lstrip().lower().startswith('<!doctype'):
            sys.exit('--piano 要給 piano2lib.py 產生的 piano_bundle.html (沒有 doctype)')
        ph = HEAD.format(short=a.short) + nav('piano.html') + pb + TAIL
        open(os.path.join(a.out, 'piano.html'), 'w', encoding='utf-8', newline='\n').write(ph)
        allhtml += ph
        extra += "'piano.html',"
    if a.vocal:
        extra += "'vocal.html',"
    if os.path.exists(INTERVAL):
        ih = HEAD.format(short=a.short) + nav('interval.html') + open(INTERVAL, encoding='utf-8').read() + TAIL
        open(os.path.join(a.out, 'interval.html'), 'w', encoding='utf-8', newline='\n').write(ih)
        allhtml += ih
        extra += "'interval.html',"
    ver = hashlib.sha1(allhtml.encode('utf-8')).hexdigest()[:10]
    open(os.path.join(a.out, 'sw.js'), 'w', encoding='utf-8', newline='\n').write(
        SW.replace('{ver}', ver).replace('{extra}', extra))
    man = {'name': a.name, 'short_name': a.short, 'lang': 'zh-Hant', 'start_url': './', 'scope': './',
           'display': 'standalone', 'background_color': '#eef1f4', 'theme_color': '#c8681c',
           'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                     {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}
    open(os.path.join(a.out, 'manifest.webmanifest'), 'w', encoding='utf-8').write(json.dumps(man, ensure_ascii=False, indent=1))
    for n in (180, 192, 512):
        make_icon(n, os.path.join(a.out, f'icon-{n}.png'))
    print(f'PWA 輸出到 {a.out} (index.html {len(html.encode("utf-8")):,} bytes, 快取版本 {ver})')


if __name__ == '__main__':
    main()
