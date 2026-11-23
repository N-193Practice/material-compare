import json, re, sys, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright

DIST = sys.argv[1]; OUT = sys.argv[2]
makers = {1: 'サンプル建材工業', 2: 'テスト断熱株式会社', 3: 'デモボード製作所'}
cats = {1: '断熱材', 2: '石膏ボード', 3: '床材', 4: '外壁材'}
rows = [
 ('高性能グラスウール 16K 100mm',1,1,3200,0.038,'不燃'), ('押出法ポリスチレンフォーム 3種 50mm',2,1,4500,0.028,None),
 ('フェノールフォーム 45mm',2,1,6800,0.020,'準不燃'), ('ロックウール 24K 75mm',1,1,3900,0.038,'不燃'),
 ('せっこうボード 12.5mm',3,2,650,None,'準不燃'), ('強化せっこうボード 15mm',3,2,1200,None,'不燃'),
 ('防水せっこうボード 12.5mm',3,2,980,None,'準不燃'), ('複合フローリング オーク 12mm',1,3,8800,None,None),
 ('クッションフロア 1.8mm',2,3,2100,None,None), ('窯業系サイディング 16mm',3,4,5400,None,'準不燃'),
 ('金属サイディング 15mm',1,4,7200,0.019,'不燃')]
data = [dict(id=i+1,name=r[0],manufacturerName=makers[r[1]],categoryName=cats[r[2]],price=r[3],
             thermalConductivity=r[4],fireResistance=r[5],description='') for i,r in enumerate(rows)]

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(H, directory=DIST))
port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'
mode = {'stopped': False}

def api(route):
    if mode['stopped']:
        return route.fulfill(status=502, body='Bad Gateway')
    from urllib.parse import urlparse, parse_qs
    q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query).items()}
    res = [d for d in data if q.get('keyword','') in d['name']]
    if 'minPrice' in q: res = [d for d in res if d['price'] >= int(q['minPrice'])]
    if 'maxPrice' in q: res = [d for d in res if d['price'] <= int(q['maxPrice'])]
    route.fulfill(status=200, content_type='application/json',
                  body=json.dumps(dict(content=res,totalElements=len(res),totalPages=1,number=0,size=20)))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 800}, device_scale_factor=1)
    pg.route('**/api/**', api)
    pg.goto(BASE); pg.wait_for_selector('text=建材を探す')
    pg.screenshot(path=f'{OUT}/SC01_初期表示.png')
    pg.fill('input[formcontrolname=keyword]', '断熱'); pg.click('button[type=submit]')
    pg.wait_for_selector('text=件'); pg.screenshot(path=f'{OUT}/SC01_検索結果_キーワード.png')
    pg.fill('input[formcontrolname=keyword]', ''); pg.click('button[type=submit]'); pg.wait_for_timeout(300)
    btns = pg.locator('button:has-text("比較に追加")')
    for i in (0, 2, 10): btns.nth(i).click() if i < 2 else None
    pg.locator('li.card', has_text='フェノールフォーム').locator('button').click()
    pg.locator('li.card', has_text='金属サイディング').locator('button').click()
    pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(300)
    pg.screenshot(path=f'{OUT}/SC01_検索結果_比較追加.png', full_page=False)
    pg.click('a.btn-accent'); pg.wait_for_selector('text=建材を比較'); pg.wait_for_timeout(200)
    pg.screenshot(path=f'{OUT}/SC02_比較.png')
    # 入力エラー
    pg.click('nav >> text=建材検索'); pg.wait_for_selector('text=建材を探す')
    pg.fill('input[formcontrolname=minPrice]', '-1'); pg.click('button[type=submit]'); pg.wait_for_timeout(200)
    pg.screenshot(path=f'{OUT}/SC01_入力エラー.png')
    # API 停止中
    pg.fill('input[formcontrolname=minPrice]', ''); mode['stopped'] = True
    pg.click('button[type=submit]'); pg.wait_for_selector('.alert'); pg.wait_for_timeout(200)
    pg.screenshot(path=f'{OUT}/SC01_API停止中.png')
    b.close()
srv.shutdown()
print('ok')
