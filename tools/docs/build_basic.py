import sys
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation
from xlhelper import (Book, BORDER, C_INPUT, C_PRIMARY, C_SUB, CENTER, DATE, SYSTEM, WRAP, f, fill)

IMG = sys.argv[1]
OUT = sys.argv[2]
N = 12                     # 標準の列数
W = [11] * N               # 各列の幅
b = Book('基本設計書')


def std(title):
    ws = b.sheet(title, W)
    r = b.header(ws, title, N)
    return ws, r


# ---------------------------------------------------------------- 表紙
ws = b.sheet('表紙', W)
ws.merge_cells('A8:L8'); ws['A8'] = SYSTEM; ws['A8'].font = f(16, True, C_PRIMARY); ws['A8'].alignment = CENTER
ws.merge_cells('A10:L10'); ws['A10'] = '基本設計書'; ws['A10'].font = f(28, True); ws['A10'].alignment = CENTER
ws.row_dimensions[10].height = 48
for i, (k, v) in enumerate([('版', '1.0'), ('作成日', DATE), ('作成者', None), ('ステータス', '初版（一部機能は設計のみ・実装予定）')]):
    r = 16 + i
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
    ws.merge_cells(start_row=r, start_column=6, end_row=r, end_column=9)
    ws.cell(r, 4, k).font = f(10, True, 'FFFFFF'); ws.cell(r, 4).fill = fill(C_PRIMARY); ws.cell(r, 4).alignment = CENTER
    ws.cell(r, 6, v).font = f(10)
    for c in range(4, 10):
        ws.cell(r, c).border = BORDER
    ws.row_dimensions[r].height = 22
ws.cell(18, 6).fill = fill(C_INPUT)
ws.merge_cells('A24:L24')
ws['A24'] = '※ 黄色のセル（作成者など）は記入欄です。'
ws['A24'].font = f(9, color='6B6B6B'); ws['A24'].alignment = CENTER

# ---------------------------------------------------------------- 改訂履歴
ws, r = std('改訂履歴')
r = b.title(ws, r, '改訂履歴', N)
r, _ = b.table(ws, r, ['版', '日付', '改訂内容', '作成者'],
               [['1.0', DATE, '初版作成', None]] + [[None] * 4 for _ in range(8)],
               spans=[1, 2, 7, 2], center_cols=(0, 1, 3))

# ---------------------------------------------------------------- 目次（後で埋める）
toc_ws, toc_r = std('目次')

# ---------------------------------------------------------------- システム概要
ws, r = std('システム概要')
r = b.title(ws, r, '1. システム概要', N)
r = b.title(ws, r, '目的', N, 2)
r = b.text(ws, r, '建材を選ぶ際、設計者は各メーカーのカタログを1冊ずつ見比べている。本システムは、メーカーを横断して建材を検索・比較できるようにし、建材選定にかかる時間を短縮することを目的とする。', N)
r += 1
r = b.title(ws, r, '想定ユーザー', N, 2)
r, _ = b.table(ws, r, ['ペルソナ', '業務内容', '課題'], [
    ['設計事務所の設計者', '建物の仕様に合わせて建材を選定する', '複数メーカーのカタログを並べて比べるのに時間がかかる'],
    ['工務店の担当者', '案件ごとに採用する建材を整理・共有する', '採用候補の建材を案件ごとにまとめて管理したい'],
], spans=[3, 4, 5])
r = b.title(ws, r, '対象範囲', N, 2)
r, _ = b.table(ws, r, ['区分', '内容'], [
    ['対象', '建材の検索・絞り込み、最大3件の比較、建材詳細、ログイン、お気に入り'],
    ['対象外', '実在メーカーのデータ連携（デモ用の架空データを使用）、決済・発注機能'],
], spans=[2, 10])
r = b.title(ws, r, '技術スタック', N, 2)
r, _ = b.table(ws, r, ['領域', '採用技術', '選定理由'], [
    ['フロントエンド', 'Angular（Standalone Components / Signals / Reactive Forms）、TypeScript', '型安全で大規模開発向き。Signals により状態管理を簡潔に書ける'],
    ['バックエンド', 'Spring Boot 4.1（Java 25 LTS）、Spring Security 7、Spring Data JPA', '業務経験があり短期間で堅牢な API を作れる。3.5 系はサポート終了済みのため最新安定版を採用'],
    ['データベース', 'MySQL 8.4、Flyway', 'スキーマ変更をマイグレーションで管理し、環境間で再現できる'],
    ['テスト', 'Jest、Angular Testing Library、JUnit 5、MockMvc', 'ユーザーから見た振る舞いをテストする'],
    ['インフラ', 'AWS（CloudFront / S3 / EC2 / ECR / Secrets Manager）、AWS CDK（TypeScript）', 'インフラをコード化し、テストで安全性を担保する'],
    ['CI/CD', 'GitHub Actions（OIDC 連携）、Dependabot', 'アクセスキー不要でデプロイ。依存関係の脆弱性を自動検知'],
], spans=[2, 5, 5])
r = b.title(ws, r, 'システム構成図', N, 2)
r = b.image(ws, r, f'{IMG}/arch.png', 1000)

# ---------------------------------------------------------------- 機能要件
ws, r = std('機能要件')
r = b.title(ws, r, '2. 機能要件（ユーザーストーリー）', N)
stories = [
    ['US-01', '建材検索', '設計者として、キーワードで建材を検索したい。目的の建材をすぐ見つけるため', 'Must', '実装済', 'SC-01', 'API-01'],
    ['US-02', '絞り込み', '設計者として、価格帯・カテゴリで絞り込みたい。予算に合う候補だけを見るため', 'Must', '一部実装', 'SC-01', 'API-01'],
    ['US-03', '比較', '設計者として、最大3件の建材を横並びで比較したい。性能と価格の違いを一目で把握するため', 'Must', '実装済', 'SC-02', '-'],
    ['US-04', '建材詳細', '設計者として、建材の詳細情報を見たい', 'Should', '未実装', 'SC-03', 'API-02'],
    ['US-05', 'ログイン', '登録ユーザーとして、ログインしたい', 'Must', '未実装', 'SC-04', 'API-03'],
    ['US-06', 'お気に入り', '登録ユーザーとして、建材をお気に入りに保存したい。後で見返すため', 'Should', '未実装', 'SC-05', 'API-04, 05'],
]
start = r + 1
r, _ = b.table(ws, r, ['ID', '機能', 'ユーザーストーリー', '優先度', '状態', '画面', 'API'], stories,
               spans=[1, 1, 6, 1, 1, 1, 1], center_cols=(0, 3, 4, 5, 6))
dv = DataValidation(type='list', formula1='"実装済,一部実装,未実装"', allow_blank=True)
ws.add_data_validation(dv)
dv.add(f'J{start}:J{start + len(stories) - 1}')
r = b.text(ws, r, '※ 「状態」はプルダウンで更新できます。', N, color='6B6B6B')

# ---------------------------------------------------------------- 非機能要件
ws, r = std('非機能要件')
r = b.title(ws, r, '3. 非機能要件', N)
r, _ = b.table(ws, r, ['分類', '項目', '要件', '対応方針'], [
    ['性能', '応答時間', '検索 API は 500ms 以内に応答する（初期データ規模）', 'インデックス（category_id, price）、N+1 回避（EntityGraph）'],
    ['性能', '画面表示', '初回表示のバンドルサイズ 1MB 未満', '画面単位の遅延読み込み（loadComponent）、ビルド時のサイズ上限チェック'],
    ['可用性', '稼働時間', 'デモ用途のため必要な時だけ稼働（常時稼働は求めない）', 'EC2 を GitHub Actions から起動・停止。毎日 0:00 に自動停止'],
    ['セキュリティ', '脆弱性対策', 'OWASP Top 10 を考慮する', '「セキュリティ設計」シート参照'],
    ['保守性', '品質', '主要コンポーネント・API・インフラにテストを用意し CI で自動実行する', 'Jest / JUnit / CDK assertions、GitHub Actions'],
    ['保守性', '設計判断の記録', '技術選定の理由を残す', 'ADR（docs/adr）に記録'],
    ['運用', 'コスト', '待機中の費用を月 $10 以内に抑える', '「インフラ構成」シートのコスト試算、予算アラート'],
    ['互換性', '対応ブラウザ', '最新の Chrome / Edge / Safari', '-'],
], spans=[1, 2, 4, 5], center_cols=(0,))

# ---------------------------------------------------------------- 画面一覧
ws, r = std('画面一覧')
r = b.title(ws, r, '4. 画面一覧', N)
r, _ = b.table(ws, r, ['画面ID', '画面名', 'URL', '認証', '概要', '状態'], [
    ['SC-01', '建材検索', '/', '不要', 'キーワード・価格で建材を検索し、比較リストに追加する', '実装済'],
    ['SC-02', '建材比較', '/compare', '不要', '比較リストの建材（最大3件）を表形式で並べる', '実装済'],
    ['SC-03', '建材詳細', '/materials/:id', '不要', '建材の詳細情報を表示し、比較・お気に入りに追加する', 'デザインのみ'],
    ['SC-04', 'ログイン', '/login', '不要', 'メールアドレスとパスワードで認証する', 'デザインのみ'],
    ['SC-05', 'お気に入り', '/favorites', '必要', '保存した建材を一覧表示する', 'デザインのみ'],
], spans=[1, 2, 2, 1, 5, 1], center_cols=(0, 3, 5))
r = b.title(ws, r, '画面遷移図', N, 2)
r = b.image(ws, r, f'{IMG}/flow.png', 1000)

# ---------------------------------------------------------------- デザインガイド
ws, r = std('デザインガイド')
r = b.title(ws, r, '5. デザインガイド', N)
r = b.text(ws, r, 'コンセプト：「建築図面の落ち着き」。青焼き図面を思わせる深いティールを基調に、木材・真鍮を思わせるアクセントカラーで操作の要所を示す。情報量が多い建材データを読みやすくするため、背景は生成り色、情報はカード単位でまとめる。', N)
r += 1
r = b.title(ws, r, 'カラー', N, 2)
colors = [
    ('プライマリ', '#1F4E5F', 'ヘッダー、主要ボタン（検索・ログイン）', '--color-primary'),
    ('アクセント', '#C8892B', '比較する、お気に入り登録、件数バッジ', '--color-accent'),
    ('背景', '#F5F3EF', '画面の背景', '--color-bg'),
    ('サーフェス', '#FFFFFF', 'カード、パネル、表', '--color-surface'),
    ('ボーダー', '#DDD8CF', '枠線、区切り線', '--color-border'),
    ('テキスト', '#2B2B2B', '本文', '--color-text'),
    ('補助テキスト', '#6B6B6B', 'ラベル、補足説明', '--color-text-muted'),
    ('エラー', '#B3261E', '入力エラー、API エラー', '--color-error'),
]
start = r + 1
r, starts = b.table(ws, r, ['名称', '色見本', 'カラーコード', '用途', 'CSS 変数'],
                    [[n, None, c, u, v] for n, c, u, v in colors], spans=[2, 1, 2, 4, 3], center_cols=(1, 2))
for i, (_, c, _, _) in enumerate(colors):
    ws.cell(start + i, starts[1]).fill = fill(c[1:])
r = b.title(ws, r, 'タイポグラフィ・部品', N, 2)
r, _ = b.table(ws, r, ['要素', '仕様'], [
    ['フォント', 'Noto Sans JP / ヒラギノ角ゴ / Yu Gothic UI / メイリオ（OS 標準。外部フォントは読み込まない＝CSP を厳しく保つため）'],
    ['見出し', 'ページタイトル 1.6rem / 太字、カードタイトル 1rem / 太字'],
    ['本文', '1rem（16px）、行間 1.6'],
    ['ボタン', '角丸 8px。主要操作＝プライマリ塗り、副操作＝枠線、強調操作＝アクセント塗り。無効時は不透明度 50%'],
    ['カード', '角丸 10px、白背景、薄い影。カテゴリはチップ、性能値はグレーのボックスで表示'],
    ['入力欄', '角丸 8px。フォーカス時はプライマリ色の枠、エラー時は赤枠＋下にメッセージ'],
    ['レスポンシブ', '幅 760px 以下では検索条件を上、結果を下の1列レイアウトにする'],
], spans=[2, 10])

# ---------------------------------------------------------------- 画面設計（各画面）
def screen_sheet(sid, name, images, items, events, note=None):
    ws, r = std(f'{sid}_{name}')
    r = b.title(ws, r, f'画面設計　{sid}　{name}', N)
    if note:
        r = b.text(ws, r, note, N, color='B3261E', bold=True)
    for cap, path in images:
        r = b.title(ws, r, cap, N, 2)
        r = b.image(ws, r, f'{IMG}/{path}', 860)
    r = b.title(ws, r, '項目定義', N, 2)
    r, _ = b.table(ws, r, ['No', '項目名', '種別', '必須', '形式・桁', 'バリデーション / 表示ルール', '備考'],
                   [[i + 1, *it] for i, it in enumerate(items)], spans=[1, 2, 1, 1, 2, 3, 2], center_cols=(0, 2, 3))
    r = b.title(ws, r, 'イベント定義', N, 2)
    r, _ = b.table(ws, r, ['No', 'イベント', '処理内容', 'API', '遷移先'],
                   [[i + 1, *e] for i, e in enumerate(events)], spans=[1, 2, 6, 1, 2], center_cols=(0, 3))
    return ws


screen_sheet('SC-01', '建材検索', [
    ('画面イメージ（初期表示）', 'SC01_初期表示.png'),
    ('画面イメージ（検索結果・比較リストに追加後）', 'SC01_検索結果_比較追加.png'),
    ('画面イメージ（入力エラー）', 'SC01_入力エラー.png'),
    ('画面イメージ（API 停止中）', 'SC01_API停止中.png'),
], [
    ['キーワード', 'テキスト', '-', '全角/半角 50文字以内', '51文字以上は「キーワードは50文字以内で入力してください」', '建材名の部分一致'],
    ['価格（下限）', '数値', '-', '0以上の整数', '負数は「価格は0以上で入力してください」', '単位：円'],
    ['価格（上限）', '数値', '-', '0以上の整数', '下限 > 上限は API 側で 400', '単位：円'],
    ['検索ボタン', 'ボタン', '-', '-', '検索中は無効', ''],
    ['件数', 'ラベル', '-', '「n 件」', '検索後のみ表示', ''],
    ['建材カード', 'カード', '-', '-', 'カテゴリ・建材名・メーカー・熱伝導率・耐火性能・参考単価を表示。値がない項目は「-」', '建材名は自動エスケープで表示（XSS 対策）'],
    ['比較に追加', 'ボタン', '-', '-', '追加済み・比較リストが3件の場合は無効。追加済みは「追加済み」と表示', ''],
    ['比較リスト', 'ラベル', '-', '「比較リスト: n / 3」', '画面下部に固定表示。1件以上で「比較する」を表示', ''],
], [
    ['検索ボタン押下', '入力チェック → OK なら検索 API を呼び、結果をカードで表示。NG ならエラーメッセージを表示し API は呼ばない', 'API-01', '-'],
    ['比較に追加押下', '比較リスト（画面をまたいで保持）に追加。重複・4件目は追加しない', '-', '-'],
    ['比較する押下', '比較画面へ遷移', '-', 'SC-02'],
    ['API エラー', '502/503/504 は「デモ環境の API は停止中」、それ以外は汎用エラーメッセージを表示（内部情報は表示しない）', '-', '-'],
])

screen_sheet('SC-02', '建材比較', [('画面イメージ', 'SC02_比較.png')], [
    ['建材名', 'ラベル', '-', '-', 'カテゴリのチップとともに列見出しに表示', ''],
    ['外すボタン', 'ボタン', '-', '-', '押下で比較リストから削除', ''],
    ['メーカー', 'ラベル', '-', '-', '', ''],
    ['参考単価', 'ラベル', '-', '¥#,##0', '', ''],
    ['熱伝導率', 'ラベル', '-', 'W/(m・K)', '値がない場合「-」', '（予定）最も小さい値を強調表示'],
    ['耐火性能', 'ラベル', '-', '-', '値がない場合「-」', ''],
], [
    ['画面表示', '比較リストの内容を表示。0件の場合は「比較リストは空です」と「建材を探す」ボタンを表示', '-', '-'],
    ['外す押下', '該当の建材を比較リストから削除', '-', '-'],
    ['検索に戻る押下', '検索画面へ遷移（検索条件・比較リストは保持）', '-', 'SC-01'],
])

screen_sheet('SC-03', '建材詳細', [('デザイン案', 'SC03_建材詳細_デザイン案.png')], [
    ['製品画像', '画像', '-', '-', '画像がない場合はプレースホルダー', ''],
    ['建材名・メーカー・カテゴリ', 'ラベル', '-', '-', '', ''],
    ['参考単価', 'ラベル', '-', '¥#,##0', '', ''],
    ['性能（熱伝導率・耐火性能・説明）', '表', '-', '-', '値がない場合「-」', ''],
    ['比較に追加', 'ボタン', '-', '-', 'SC-01 と同じルール', ''],
    ['お気に入りに登録', 'ボタン', '-', '-', '登録済みは「お気に入り解除」', '要ログイン'],
], [
    ['画面表示', 'URL の ID で建材を取得して表示。存在しない ID は「指定された建材は見つかりません」', 'API-02', '-'],
    ['お気に入りに登録押下', 'ログイン済みなら登録。未ログインならログイン画面へ（ログイン後にこの画面へ戻る）', 'API-05', 'SC-04'],
], note='※ 未実装（デザイン案）')

screen_sheet('SC-04', 'ログイン', [('デザイン案', 'SC04_ログイン_デザイン案.png')], [
    ['メールアドレス', 'テキスト', '○', 'メール形式 255文字以内', '形式不正は「メールアドレスの形式が正しくありません」', ''],
    ['パスワード', 'パスワード', '○', '8文字以上', '入力値は画面に表示しない', ''],
    ['ログインボタン', 'ボタン', '-', '-', '送信中は無効', ''],
    ['エラーメッセージ', 'ラベル', '-', '-', '認証失敗時は「メールアドレスまたはパスワードが正しくありません」（どちらが誤りかは示さない）', 'アカウントの存在を推測させないため'],
], [
    ['ログイン押下', '認証 API を呼ぶ。成功時は JWT が HttpOnly Cookie で発行される', 'API-03', '元の画面 or SC-05'],
], note='※ 未実装（デザイン案）')

screen_sheet('SC-05', 'お気に入り', [('デザイン案', 'SC05_お気に入り_デザイン案.png')], [
    ['お気に入り一覧', 'リスト', '-', '-', '登録日の新しい順。0件の場合は案内メッセージ', ''],
    ['比較に追加', 'ボタン', '-', '-', 'SC-01 と同じルール', ''],
    ['削除', 'ボタン', '-', '-', '押下で即時削除', ''],
], [
    ['画面表示', 'お気に入り一覧を取得。未ログイン（401）ならログイン画面へ', 'API-04', 'SC-04'],
    ['削除押下', 'お気に入りから削除', 'API-06', '-'],
], note='※ 未実装（デザイン案）')

# ---------------------------------------------------------------- API一覧
ws, r = std('API一覧')
r = b.title(ws, r, '6. API 一覧', N)
r, _ = b.table(ws, r, ['API ID', 'メソッド', 'パス', '概要', '認証', 'CSRF', '状態'], [
    ['API-01', 'GET', '/api/materials', '建材を検索する', '不要', '-', '実装済'],
    ['API-02', 'GET', '/api/materials/{id}', '建材の詳細を取得する', '不要', '-', '実装済'],
    ['API-03', 'POST', '/api/auth/login', 'ログイン（JWT を HttpOnly Cookie で発行）', '不要', '必要', '未実装'],
    ['API-04', 'GET', '/api/favorites', 'お気に入り一覧を取得する', '必要', '-', '未実装'],
    ['API-05', 'POST', '/api/favorites', 'お気に入りに登録する', '必要', '必要', '未実装'],
    ['API-06', 'DELETE', '/api/favorites/{materialId}', 'お気に入りから削除する', '必要', '必要', '未実装'],
], spans=[1, 1, 3, 4, 1, 1, 1], center_cols=(0, 1, 4, 5, 6))
r = b.text(ws, r, '共通仕様：JSON（UTF-8）。エラーは RFC 9457（application/problem+json）形式で、スタックトレース等の内部情報は返さない。詳細な定義は docs/04_api.yaml（OpenAPI）を正とする。', N)

# ---------------------------------------------------------------- API詳細
ws, r = std('API詳細')
r = b.title(ws, r, '7. API 詳細', N)
r = b.title(ws, r, 'API-01　GET /api/materials（建材検索）', N, 2)
r, _ = b.table(ws, r, ['区分', '項目', '型', '必須', '制約', '説明'], [
    ['リクエスト', 'keyword', 'string', '-', '50文字以内', '建材名の部分一致（%, _ はエスケープ）'],
    ['リクエスト', 'categoryId', 'integer', '-', '', 'カテゴリ ID'],
    ['リクエスト', 'minPrice', 'integer', '-', '0以上', '価格の下限'],
    ['リクエスト', 'maxPrice', 'integer', '-', '0以上、minPrice 以上', '価格の上限'],
    ['リクエスト', 'page', 'integer', '-', '0以上（既定 0）', 'ページ番号'],
    ['リクエスト', 'size', 'integer', '-', '1〜100（既定 20）', '1ページの件数'],
    ['レスポンス', 'content[]', 'Material[]', '○', '', '建材の配列（id, name, manufacturerName, categoryName, price, thermalConductivity, fireResistance, description）'],
    ['レスポンス', 'totalElements', 'integer', '○', '', '総件数'],
    ['レスポンス', 'totalPages / number / size', 'integer', '○', '', 'ページ情報'],
], spans=[2, 2, 1, 1, 2, 4], center_cols=(0, 3))
r, _ = b.table(ws, r, ['ステータス', '条件', 'レスポンス例'], [
    ['200', '正常', '{"content":[{"id":1,"name":"高性能グラスウール 16K 100mm",...}],"totalElements":1,...}'],
    ['400', '入力値が制約違反', '{"status":400,"title":"Bad Request","detail":"Invalid request content."}'],
], spans=[2, 3, 7], center_cols=(0,))
r = b.title(ws, r, 'API-02　GET /api/materials/{id}（建材詳細）', N, 2)
r, _ = b.table(ws, r, ['ステータス', '条件', 'レスポンス'], [
    ['200', '正常', 'Material（API-01 の content の要素と同じ）'],
    ['404', '存在しない ID', '{"status":404,"detail":"指定された建材は見つかりません"}'],
], spans=[2, 3, 7], center_cols=(0,))
r = b.title(ws, r, 'API-03　POST /api/auth/login（予定）', N, 2)
r, _ = b.table(ws, r, ['ステータス', '条件', 'レスポンス'], [
    ['204', '認証成功', 'Set-Cookie: access_token=<JWT>; HttpOnly; Secure; SameSite=Lax; Path=/'],
    ['401', '認証失敗', 'メールアドレス・パスワードのどちらが誤りかは返さない'],
    ['403', 'CSRF トークン不正', '-'],
], spans=[2, 3, 7], center_cols=(0,))

# ---------------------------------------------------------------- メッセージ一覧
ws, r = std('メッセージ一覧')
r = b.title(ws, r, '8. メッセージ一覧', N)
r, _ = b.table(ws, r, ['ID', '種別', 'メッセージ', '表示条件', '画面'], [
    ['MSG-E01', 'エラー', 'キーワードは50文字以内で入力してください', 'キーワードが51文字以上', 'SC-01'],
    ['MSG-E02', 'エラー', '価格は0以上で入力してください', '価格に負数を入力', 'SC-01'],
    ['MSG-E03', 'エラー', '検索に失敗しました。時間をおいて再度お試しください。', 'API が 502/503/504 以外のエラー', 'SC-01'],
    ['MSG-I01', 'お知らせ', 'デモ環境のAPIは現在停止中です（コスト削減のため必要な時だけ起動しています）。', 'API が 502/503/504', 'SC-01'],
    ['MSG-I02', 'お知らせ', '条件に合う建材が見つかりませんでした', '検索結果 0 件', 'SC-01'],
    ['MSG-I03', 'お知らせ', '比較リストは空です', '比較リスト 0 件', 'SC-02'],
    ['MSG-E04', 'エラー', '指定された建材は見つかりません', '存在しない ID（404）', 'SC-03'],
    ['MSG-E05', 'エラー', 'メールアドレスまたはパスワードが正しくありません', '認証失敗（401）', 'SC-04'],
], spans=[1, 1, 5, 4, 1], center_cols=(0, 1, 4))

# ---------------------------------------------------------------- セキュリティ設計
ws, r = std('セキュリティ設計')
r = b.title(ws, r, '9. セキュリティ設計（OWASP Top 10 2021 を基準）', N)
r, _ = b.table(ws, r, ['脅威', '対策', '実装箇所', 'テスト', '状態'], [
    ['XSS（A03）', 'Angular のテンプレート補間で自動エスケープ。innerHTML / bypassSecurityTrust は使わない。CSP で script-src を自ドメインに限定', 'material-search.html、CloudFront 応答ヘッダー', 'FT-02', '対応済'],
    ['SQL インジェクション（A03）', 'JPA Criteria API のバインドパラメータのみ使用。LIKE のワイルドカード（% _）もエスケープ', 'MaterialSpecifications', 'BT-05', '対応済'],
    ['CSRF（A01）', 'Spring Security csrf.spa()（XSRF-TOKEN Cookie + X-XSRF-TOKEN ヘッダ検証）＋ Angular withXsrfConfiguration', 'SecurityConfig、app.config.ts', 'BT-03', '対応済'],
    ['入力値検証', 'フロント（Reactive Forms）とサーバー（Bean Validation）の両方で検証。サーバー側を正とする', 'MaterialSearchRequest', 'FT-04, BT-02', '対応済'],
    ['情報漏えい（A05）', 'エラーは ProblemDetail で汎用メッセージのみ返す。スタックトレースを返さない。エンティティを直接返さず DTO で返す', 'GlobalExceptionHandler', 'BT-04', '対応済'],
    ['クリックジャッキング', 'X-Frame-Options: DENY、frame-ancestors none', 'SecurityConfig、CloudFront', 'BT-04, IT-06', '対応済'],
    ['認証情報の保護（A02/A07）', 'パスワードは BCrypt。JWT は HttpOnly + Secure + SameSite Cookie に保存（JS から読めない）', 'SecurityConfig（AuthController 予定）', '-', '予定'],
    ['クラウド認証情報', 'GitHub Actions → AWS は OIDC の一時認証。アクセスキーを発行しない。ロールは main ブランチ限定・最小権限', 'infra（CDK）', 'IT-04', '対応済'],
    ['サーバーへの侵入', 'SSH ポートを開けず SSM で操作。8080 番は CloudFront からのみ許可。IMDSv2 必須', 'infra（CDK）', 'IT-02, IT-03', '対応済'],
    ['通信・保存データ', 'HTTPS 強制 + HSTS。S3・EBS は暗号化。S3 は非公開（OAC 経由のみ）', 'infra（CDK）', 'IT-01', '対応済'],
    ['秘密情報の管理', 'DB パスワードは Secrets Manager / 環境変数。.env は Git 管理外', 'application.yml、infra', '-', '対応済'],
    ['脆弱な依存関係（A06）', 'Dependabot で週次チェック、CI で npm audit、ECR の push 時スキャン', '.github、infra', 'CI', '対応済'],
    ['コンテナ', 'アプリを root 以外のユーザーで実行', 'Dockerfile', '-', '対応済'],
], spans=[2, 5, 2, 2, 1], center_cols=(3, 4))

# ---------------------------------------------------------------- インフラ構成
ws, r = std('インフラ構成')
r = b.title(ws, r, '10. インフラ構成', N)
r = b.image(ws, r, f'{IMG}/arch.png', 1000)
r = b.title(ws, r, 'AWS リソース一覧', N, 2)
r, _ = b.table(ws, r, ['サービス', 'リソース', '設定', '目的'], [
    ['CloudFront', 'ディストリビューション', 'HTTPS リダイレクト、/api/* は EC2 へ（キャッシュなし）、セキュリティヘッダー付与', '配信・入口の一本化'],
    ['S3', 'サイト用バケット', '非公開、暗号化、HTTPS のみ、OAC', 'Angular のビルド成果物'],
    ['EC2', 't4g.small（ARM）', 'Amazon Linux 2023、EBS 20GB 暗号化、IMDSv2、Elastic IP', 'API + MySQL（Docker Compose）'],
    ['VPC', 'パブリックサブネット×1', 'NAT Gateway なし（コスト削減）', 'ネットワーク'],
    ['ECR', 'API リポジトリ', 'push 時スキャン、最新10世代を保持', 'コンテナイメージ'],
    ['Secrets Manager', 'DB パスワード', '自動生成', '秘密情報'],
    ['IAM', 'GitHub Actions 用ロール', 'OIDC、main ブランチ限定、最小権限', 'CI/CD'],
    ['Budgets', '月次予算', '実績 80%・予測 100% でメール通知', 'コスト監視'],
], spans=[2, 2, 5, 3])
r = b.title(ws, r, 'コスト試算（東京リージョン・2026年11月時点の目安・税別）', N, 2)
r = b.text(ws, r, '青字のセルを変更すると再計算されます。単価は AWS の公開料金をもとにした目安です。正確な金額は AWS Pricing Calculator で確認してください。', N, color='6B6B6B')
cost_head = r
heads = ['項目', '単価（USD）', '単位', '数量', '月額（USD）', '備考']
spans = [3, 2, 2, 1, 2, 2]
rows = [
    ['月の起動時間', None, '時間', 30, None, '面接・デモで使う時間'],
    ['EC2 t4g.small', 0.0216, '時間', '=H{start}', '=D{r}*H{r}', '起動中のみ課金'],
    ['パブリック IPv4（Elastic IP）', 0.005, '時間', 730, '=D{r}*H{r}', '停止中も課金'],
    ['EBS gp3', 0.096, 'GB・月', 20, '=D{r}*H{r}', '停止中も課金'],
    ['Secrets Manager', 0.40, 'シークレット・月', 1, '=D{r}*H{r}', ''],
    ['S3 / CloudFront / ECR', 0, '-', 1, '=D{r}*H{r}', '少量のため 0 とみなす'],
]
start = r + 1
filled = []
for i, row in enumerate(rows):
    rr = start + i
    filled.append([str(v).format(start=start, r=rr) if isinstance(v, str) and '{' in v else v for v in row])
r, starts = b.table(ws, r, heads, filled, spans=spans, center_cols=(2, 3))
end = start + len(rows) - 1
# 合計行
tot = r - 1
ws.merge_cells(start_row=tot, start_column=1, end_row=tot, end_column=8)
ws.cell(tot, 1, '合計（月額）').font = f(10, True)
ws.cell(tot, 1).alignment = Alignment(horizontal='right')
ws.merge_cells(start_row=tot, start_column=9, end_row=tot, end_column=10)
ws.cell(tot, 9, f'=SUM(I{start + 1}:I{end})')
ws.merge_cells(start_row=tot + 1, start_column=1, end_row=tot + 1, end_column=8)
ws.cell(tot + 1, 1, '合計（月額・円換算）').font = f(10, True)
ws.cell(tot + 1, 1).alignment = Alignment(horizontal='right')
ws.merge_cells(start_row=tot + 1, start_column=9, end_row=tot + 1, end_column=10)
ws.cell(tot + 1, 9, f'=I{tot}*L{tot + 2}')
ws.merge_cells(start_row=tot + 2, start_column=1, end_row=tot + 2, end_column=10)
ws.cell(tot + 2, 1, '為替レート（円/USD）※想定値').alignment = Alignment(horizontal='right')
ws.cell(tot + 2, 1).font = f(9, color='6B6B6B')
ws.cell(tot + 2, 12, 150)
for rr in (tot, tot + 1, tot + 2):
    for c in range(1, 13):
        ws.cell(rr, c).border = BORDER
    ws.cell(rr, 9).font = f(11, True)
ws.cell(tot + 2, 12).font = f(10, color='0000FF')
ws.cell(tot + 2, 12).fill = fill(C_INPUT)
ws.cell(tot, 9).number_format = '$#,##0.00'
ws.cell(tot + 1, 9).number_format = '¥#,##0'
for i in range(len(rows)):
    rr = start + i
    ws.cell(rr, 4).number_format = '$0.0000'
    ws.cell(rr, 9).number_format = '$#,##0.00'
    for c in (4, 8):  # 単価・数量の入力値は青字
        if not (isinstance(ws.cell(rr, c).value, str) and ws.cell(rr, c).value.startswith('=')) and ws.cell(rr, c).value is not None:
            ws.cell(rr, c).font = f(10, color='0000FF')
ws.cell(start, 8, 30)  # 起動時間（H列）
ws.cell(start, 8).fill = fill(C_INPUT)
ws.cell(start, 8).font = f(10, True, '0000FF')
ws.cell(start, 4).value = None
ws.cell(start, 9).value = None
r = tot + 4
r = b.title(ws, r, '運用手順', N, 2)
r, _ = b.table(ws, r, ['作業', '手順'], [
    ['起動', 'GitHub の Actions タブ →「Start environment」→ Run workflow。API が応答するまで自動で待機（約3〜5分）'],
    ['停止', '「Stop environment」を実行。実行しなくても毎日 0:00 JST に自動停止'],
    ['デプロイ', 'main ブランチに push すると自動実行（テスト → フロント配置 → API イメージ更新 → 起動中なら入れ替え）'],
    ['初回構築', 'infra で npx cdk deploy → 出力値を GitHub の Variables に登録（docs/07_infrastructure.md 参照）'],
    ['削除', 'npx cdk destroy'],
], spans=[2, 10])

# ---------------------------------------------------------------- CI/CD
ws, r = std('CI_CD')
r = b.title(ws, r, '11. CI/CD', N)
r, _ = b.table(ws, r, ['ワークフロー', 'トリガー', 'ジョブ', '内容'], [
    ['ci.yml', 'プルリクエスト / deploy から呼び出し', 'frontend', 'npm ci → Jest（カバレッジ）→ ビルド → npm audit'],
    ['ci.yml', '同上', 'backend', 'mvn verify（JUnit / MockMvc / DataJpaTest）'],
    ['ci.yml', '同上', 'infra', 'tsc 型チェック → CDK テスト（Jest）'],
    ['deploy.yml', 'main への push / 手動', 'frontend', 'ビルド → S3 へ同期（JS/CSS は長期キャッシュ、index.html は no-cache）→ CloudFront 無効化'],
    ['deploy.yml', '同上', 'backend', 'arm64 イメージをビルドして ECR へ push → EC2 起動中なら SSM で deploy.sh 実行'],
    ['env-start.yml', '手動', 'start', 'EC2 起動 → ステータス OK まで待機 → API の応答確認'],
    ['env-stop.yml', '手動 / 毎日 0:00 JST', 'stop', 'EC2 停止'],
], spans=[2, 3, 1, 6])

# ---------------------------------------------------------------- 目次を作成
ws = toc_ws
r = b.title(ws, toc_r, '目次', N)
toc = [s for s in b.wb.sheetnames if s not in ('表紙', '目次')]
rows = [[i + 1, name, None] for i, name in enumerate(toc)]
start = r + 1
r, _ = b.table(ws, r, ['No', 'シート名', '概要'], rows, spans=[1, 4, 7], center_cols=(0,))
summary = {
    '改訂履歴': '版ごとの変更内容', 'システム概要': '目的・ユーザー・技術スタック・構成図', '機能要件': 'ユーザーストーリーと実装状況',
    '非機能要件': '性能・可用性・セキュリティ・保守性', '画面一覧': '画面一覧と画面遷移図', 'デザインガイド': 'カラー・フォント・部品のルール',
    'API一覧': 'エンドポイント一覧', 'API詳細': 'リクエスト・レスポンス定義', 'メッセージ一覧': '画面に表示するメッセージ',
    'セキュリティ設計': '脅威ごとの対策とテストの対応', 'インフラ構成': 'AWS 構成・コスト試算・運用手順', 'CI_CD': 'GitHub Actions のワークフロー',
}
for i, name in enumerate(toc):
    c = ws.cell(start + i, 2)
    c.hyperlink = f"#'{name}'!A1"
    c.font = Font(name='Meiryo UI', size=10, color='1F4E5F', underline='single')
    ws.cell(start + i, 6, summary.get(name, '画面イメージ・項目定義・イベント定義' if name.startswith('SC-') else ''))

b.wb.move_sheet('目次', offset=1 - b.wb.sheetnames.index('目次'))
b.save(OUT)
print('saved', OUT, b.wb.sheetnames)
