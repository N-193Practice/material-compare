import sys, pathlib
from playwright.sync_api import sync_playwright
css = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'); OUT = sys.argv[2]
extra = """
.app-header{background:var(--color-primary);color:#fff}.header-inner{display:flex;justify-content:space-between;align-items:center;height:60px}
.logo{display:flex;align-items:center;gap:10px;color:#fff;font-weight:700;font-size:1.1rem}
.logo-mark{width:22px;height:22px;border:3px solid var(--color-accent);border-radius:4px;transform:rotate(45deg) scale(.8)}
.nav{display:flex;gap:4px}.nav a{color:rgb(255 255 255/80%);text-decoration:none;padding:8px 14px;border-radius:8px;font-size:.9rem}
.nav a.active{background:rgb(255 255 255/16%);color:#fff;font-weight:600}
.draft{position:fixed;right:16px;bottom:16px;background:#c8892b;color:#fff;font-weight:700;padding:6px 14px;border-radius:6px;font-size:.85rem}
.grid2{display:grid;grid-template-columns:1.1fr 1fr;gap:24px}.p{padding:24px}
.ph{background:repeating-linear-gradient(45deg,#e9e5dd,#e9e5dd 12px,#f1eee8 12px,#f1eee8 24px);border-radius:8px;height:300px;display:flex;align-items:center;justify-content:center;color:#8a8478;font-weight:600}
table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:10px 0;border-bottom:1px solid var(--color-border)}th{width:40%;color:var(--color-text-muted);font-size:.85rem}
.price{font-size:1.6rem;font-weight:700;margin:8px 0}.row{display:flex;gap:10px;margin-top:16px}
.login{max-width:420px;margin:56px auto}.stack{display:grid;gap:16px}
.list{list-style:none;padding:0;margin:0}.list li{display:flex;align-items:center;gap:16px;padding:16px;border-bottom:1px solid var(--color-border)}
.list .grow{flex:1}.muted{color:var(--color-text-muted);font-size:.85rem;margin:0}
.btn-text{background:none;border:none;color:var(--color-text-muted);font:inherit;font-size:.85rem}
.star{color:#c8892b;font-size:1.2rem}
"""
def header(active, user=False):
    nav = ''.join(f'<a class="{"active" if n==active else ""}">{n}</a>' for n in ['建材検索','比較','お気に入り'])
    nav += '<a>ログアウト</a>' if user else '<a>ログイン</a>'
    return f'<header class="app-header"><div class="container header-inner"><span class="logo"><span class="logo-mark"></span>Material Compare</span><nav class="nav">{nav}</nav></div></header>'

pages = {
'SC03_建材詳細_デザイン案': header('建材検索') + """<main class="container">
<p style="margin:24px 0 0"><a>← 検索結果に戻る</a></p>
<div class="grid2" style="margin-top:16px"><div class="ph">製品画像</div>
<div class="panel p"><span class="chip">断熱材</span><h1 style="margin:10px 0 2px;font-size:1.5rem">フェノールフォーム 45mm</h1>
<p class="muted">テスト断熱株式会社</p><p class="price">¥6,800 <span class="muted" style="display:inline">参考単価</span></p>
<table><tr><th>熱伝導率</th><td>0.020 W/(m・K)</td></tr><tr><th>耐火性能</th><td>準不燃</td></tr><tr><th>説明</th><td>薄くても高断熱</td></tr></table>
<div class="row"><button class="btn btn-outline">比較に追加</button><button class="btn btn-accent">☆ お気に入りに登録</button></div>
<p class="muted" style="margin-top:10px">※ お気に入り登録にはログインが必要です</p></div></div></main>""",
'SC04_ログイン_デザイン案': header('') + """<main class="container"><div class="panel p login">
<h1 style="margin:0 0 4px;font-size:1.4rem">ログイン</h1><p class="muted" style="margin-bottom:20px">お気に入り機能を使うにはログインしてください</p>
<form class="stack"><label class="field">メールアドレス<input value="demo@example.com"></label>
<label class="field">パスワード<input type="password" value="password123"></label>
<p class="alert alert-error" style="margin:0">メールアドレスまたはパスワードが正しくありません</p>
<button class="btn btn-primary btn-block" type="button">ログイン</button></form>
<p class="muted" style="margin-top:16px">デモ用アカウント: demo@example.com</p></div></main>""",
'SC05_お気に入り_デザイン案': header('お気に入り', True) + """<main class="container"><h1 class="page-title">お気に入り</h1>
<p class="page-lead">保存した建材の一覧です。比較リストにまとめて追加できます。</p>
<div class="panel"><ul class="list">
<li><span class="star">★</span><div class="grow"><span class="chip">断熱材</span><p style="margin:4px 0 0;font-weight:600">高性能グラスウール 16K 100mm</p><p class="muted">サンプル建材工業 ・ ¥3,200</p></div><button class="btn btn-outline">比較に追加</button><button class="btn-text">削除</button></li>
<li><span class="star">★</span><div class="grow"><span class="chip">断熱材</span><p style="margin:4px 0 0;font-weight:600">フェノールフォーム 45mm</p><p class="muted">テスト断熱株式会社 ・ ¥6,800</p></div><button class="btn btn-outline">比較に追加</button><button class="btn-text">削除</button></li>
<li><span class="star">★</span><div class="grow"><span class="chip">外壁材</span><p style="margin:4px 0 0;font-weight:600">金属サイディング 15mm</p><p class="muted">サンプル建材工業 ・ ¥7,200</p></div><button class="btn btn-outline">比較に追加</button><button class="btn-text">削除</button></li>
</ul></div></main>""",
}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width':1280,'height':800})
    for name, body in pages.items():
        pg.set_content(f'<html lang="ja"><head><meta charset="utf-8"><style>{css}{extra}</style></head><body>{body}<div class="draft">デザイン案（未実装）</div></body></html>')
        pg.wait_for_timeout(200); pg.screenshot(path=f'{OUT}/{name}.png')
    b.close()
print('ok')
