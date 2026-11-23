import sys
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font
from xlhelper import Book, BORDER, C_HEAD, C_INPUT, C_PRIMARY, CENTER, DATE, SYSTEM, f, fill
OUT = sys.argv[1]
N = 13; W = [10, 9, 14, 22, 18, 26, 28, 7, 22, 11, 8, 10, 14]
b = Book('テスト仕様書')
def std(t, widths=W, n=N):
    ws = b.sheet(t, widths); return ws, b.header(ws, t, n)

ws = b.sheet('表紙', W)
ws.merge_cells('A8:M8'); ws['A8'] = SYSTEM; ws['A8'].font = f(16, True, C_PRIMARY); ws['A8'].alignment = CENTER
ws.merge_cells('A10:M10'); ws['A10'] = 'テスト仕様書 兼 結果報告書'; ws['A10'].font = f(26, True); ws['A10'].alignment = CENTER
ws.row_dimensions[10].height = 46
for i, (k, v) in enumerate([('版', '1.0'), ('作成日', DATE), ('作成者', None)]):
    r = 16 + i
    ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=6); ws.merge_cells(start_row=r, start_column=7, end_row=r, end_column=9)
    ws.cell(r, 5, k).font = f(10, True, 'FFFFFF'); ws.cell(r, 5).fill = fill(C_PRIMARY); ws.cell(r, 5).alignment = CENTER
    for c in range(5, 10): ws.cell(r, c).border = BORDER
    ws.cell(r, 7, v).font = f(10)
ws.cell(18, 7).fill = fill(C_INPUT)

ws, r = std('テスト方針')
r = b.title(ws, r, 'テスト方針', N)
r, _ = b.table(ws, r, ['レベル', 'ツール', '対象', '方針', 'シート'], [
    ['単体（フロント）', 'Jest + Angular Testing Library', 'コンポーネント・サービス・状態管理', '実装の詳細ではなく、ユーザーから見た振る舞いをテストする（ラベル・ロールで要素を取得）', '単体_フロント'],
    ['単体（API）', 'JUnit 5 + MockMvc / DataJpaTest', 'Controller・入力チェック・セキュリティ設定・検索条件', '正常系・異常系・認可・CSRF・ヘッダーを確認', '単体_API'],
    ['インフラ', 'Jest + CDK assertions', 'CloudFormation テンプレート', 'セキュリティ要件（非公開・SSH なし・OIDC 制限）を自動で担保', 'インフラ'],
    ['結合（手動）', 'ブラウザ / DevTools', 'AWS 上の動作', 'デプロイ後に画面・ヘッダー・起動停止を確認', '結合_手動'],
], spans=[2, 2, 2, 5, 2])
r = b.title(ws, r, '結果の記入ルール', N, 2)
r, _ = b.table(ws, r, ['結果', '意味'], [['OK', '期待結果どおり'], ['NG', '期待結果と異なる（備考に内容を記入）'], ['未実施', 'まだ実施していない'], ['保留', '前提条件が揃わず実施できない']], spans=[2, 11], center_cols=(0,))
r = b.text(ws, r, '自動テストは CI（GitHub Actions）で実行される。「結果」列はプルダウンで選択する。黄色のセルは記入欄。', N, color='6B6B6B')

HEAD = ['No', 'テストID', '対象', '観点', '前提条件', '手順', '期待結果', '種別', 'テストコード', '実施日', '結果', '実施者', '備考']
sheets = {}
def cases(title, rows):
    ws, r = std(title)
    r = b.title(ws, r, title.replace('_', '　'), N)
    start = r + 1
    data = []
    for i, c in enumerate(rows):
        data.append([i + 1, *c])
    r, _ = b.table(ws, r, HEAD, data, center_cols=(0, 1, 7, 9, 10, 11))
    end = start + len(rows) - 1
    dv = DataValidation(type='list', formula1='"OK,NG,未実施,保留"', allow_blank=False)
    ws.add_data_validation(dv); dv.add(f'K{start}:K{end}')
    green, red, gray = fill('E2F0D9'), fill('F8D7D5'), fill('EDEDED')
    ws.conditional_formatting.add(f'K{start}:K{end}', CellIsRule(operator='equal', formula=['"OK"'], fill=green))
    ws.conditional_formatting.add(f'K{start}:K{end}', CellIsRule(operator='equal', formula=['"NG"'], fill=red))
    ws.conditional_formatting.add(f'K{start}:K{end}', CellIsRule(operator='equal', formula=['"未実施"'], fill=gray))
    for rr in range(start, end + 1):
        if ws.cell(rr, 11).value != 'OK':
            for c in (10, 12):  # 実施日・実施者は記入欄
                ws.cell(rr, c).fill = fill(C_INPUT)
    ws.freeze_panes = ws.cell(start, 3)
    sheets[title] = (start, end)

A, M = '自動', '手動'
OKF = [DATE, 'OK', '自動テスト']
TODO = [None, '未実施', None]
spec = 'material-search.spec.ts'
cases('単体_フロント', [
    ['FT-01', 'SC-01 建材検索', 'キーワード検索', 'API がデータを返す', 'キーワードに「断熱」を入力し検索を押す', 'API が keyword=断熱 で呼ばれ、結果カードと「2 件」が表示される', A, spec, *OKF, ''],
    ['FT-02', 'SC-01 建材検索', 'XSS 対策', '建材名に <script> を含むデータ', '検索を押す', 'タグは文字列として表示され、script 要素は生成されない', A, spec, *OKF, ''],
    ['FT-03', 'SC-01 建材検索', '比較リストへの追加', '検索結果が表示されている', '「比較に追加」を押す', '比較リストが 1 / 3 になり、ボタンが「追加済み」で無効になる', A, spec, *OKF, ''],
    ['FT-04', 'SC-01 建材検索', '入力チェック', '-', '価格（下限）に -1 を入力し検索を押す', '「価格は0以上で入力してください」を表示し、API を呼ばない', A, spec, *OKF, ''],
    ['FT-05', 'SC-01 建材検索', 'API エラー', 'API が 500 を返す', '検索を押す', '「検索に失敗しました」を表示（内部情報は出さない）', A, spec, *OKF, ''],
    ['FT-06', 'SC-01 建材検索', 'API 停止中', 'API が 502 を返す', '検索を押す', '「デモ環境のAPIは現在停止中です」を表示', A, spec, *OKF, ''],
    ['FT-07', 'CompareStore', '追加', '比較リストが空', 'add を呼ぶ', 'true を返し件数が 1 になる', A, 'compare.store.spec.ts', *OKF, ''],
    ['FT-08', 'CompareStore', '重複不可', '同じ建材を追加済み', '同じ建材で add を呼ぶ', 'false を返し件数は 1 のまま', A, 'compare.store.spec.ts', *OKF, ''],
    ['FT-09', 'CompareStore', '上限 3 件', '3 件追加済み', '4 件目を add', 'false を返し件数は 3 のまま', A, 'compare.store.spec.ts', *OKF, ''],
    ['FT-10', 'CompareStore', '削除', '2 件追加済み', '1 件目を remove', '残りは 2 件目のみ', A, 'compare.store.spec.ts', *OKF, ''],
    ['FT-11', 'MaterialService', 'クエリ生成', '-', 'minPrice=null を含む条件で search', 'null / undefined の条件はクエリに含まれない', A, 'material.service.spec.ts', *OKF, ''],
])
ctl, repo = 'MaterialControllerTest', 'MaterialRepositoryTest'
note = 'ローカルで mvn test 実行後に更新'
cases('単体_API', [
    ['BT-01', 'API-01', '認証不要で検索', '未ログイン', 'GET /api/materials?keyword=断熱', '200 と検索結果 JSON', A, ctl, *TODO, note],
    ['BT-02', 'API-01', '入力チェック', '-', 'keyword に 51 文字を指定', '400', A, ctl, *TODO, note],
    ['BT-03', 'セキュリティ', 'CSRF', '-', 'CSRF トークンなしで POST /api/favorites', '403', A, ctl, *TODO, note],
    ['BT-04', 'セキュリティ', 'セキュリティヘッダー', '-', 'GET /api/materials', 'X-Frame-Options: DENY、X-Content-Type-Options: nosniff、CSP が付与される', A, ctl, *TODO, note],
    ['BT-05', '検索条件', 'ワイルドカードのエスケープ', '初期データ投入済み', 'keyword=% で検索', '0 件（全件ヒットしない）', A, repo, *TODO, note],
    ['BT-06', 'API-01', '価格範囲の整合性', '-', 'minPrice=5000, maxPrice=1000', '400', A, ctl, *TODO, note],
    ['BT-07', 'API-02', '存在しない ID', '-', 'GET /api/materials/999', '404。detail は汎用メッセージで trace を含まない', A, ctl, *TODO, note],
    ['BT-08', 'セキュリティ', '認可', '未ログイン', 'CSRF トークン付きで POST /api/favorites', '401', A, ctl, *TODO, note],
    ['BT-09', '検索条件', '部分一致', '初期データ投入済み', 'keyword=せっこう', '3 件。全件の名前に「せっこう」を含む', A, repo, *TODO, note],
    ['BT-10', '検索条件', '価格範囲', '初期データ投入済み', 'minPrice=3000, maxPrice=5000', '全件の価格が 3000〜5000', A, repo, *TODO, note],
])
st = 'material-compare-stack.test.ts'
cases('インフラ', [
    ['IT-01', 'S3', '非公開・HTTPS 強制', '-', 'テンプレートを生成', 'パブリックアクセスを全てブロック、HTTP アクセスを Deny', A, st, *OKF, ''],
    ['IT-02', 'セキュリティグループ', '公開範囲', '-', 'テンプレートを生成', '0.0.0.0/0 と SSH(22) がなく、8080 は CloudFront のプレフィックスリストのみ', A, st, *OKF, ''],
    ['IT-03', 'EC2', 'IMDSv2・暗号化', '-', 'テンプレートを生成', 'HttpTokens=required、EBS 暗号化', A, st, *OKF, ''],
    ['IT-04', 'IAM', 'OIDC の制限', '-', 'テンプレートを生成', '指定リポジトリの main ブランチのみ AssumeRole 可能', A, st, *OKF, ''],
    ['IT-05', 'VPC', 'コスト', '-', 'テンプレートを生成', 'NAT Gateway が 0 個', A, st, *OKF, ''],
    ['IT-06', 'CloudFront', 'HTTPS・ヘッダー', '-', 'テンプレートを生成', 'HTTPS リダイレクト、/api/* は HTTPS のみ、X-Frame-Options: DENY', A, st, *OKF, ''],
    ['IT-07', 'Budgets', '予算アラート', 'alertEmail 指定', 'テンプレートを生成', '予算が 1 つ作成される', A, st, *OKF, ''],
])
cases('結合_手動', [
    ['MT-01', '全体', '公開 URL で表示', 'デプロイ済み・EC2 起動中', 'SiteUrl をブラウザで開き検索する', '画面が表示され、検索結果が表示される', M, '-', *TODO, ''],
    ['MT-02', 'CloudFront', 'SPA のルーティング', '同上', '/compare を直接開く', '比較画面が表示される（404 にならない）', M, '-', *TODO, ''],
    ['MT-03', 'CloudFront', 'HTTP → HTTPS', '-', 'http:// で開く', 'https:// にリダイレクトされる', M, '-', *TODO, ''],
    ['MT-04', 'セキュリティ', 'レスポンスヘッダー', '-', 'DevTools の Network で index.html を確認', 'CSP、HSTS、X-Frame-Options が付いている。Console に CSP 違反がない', M, '-', *TODO, ''],
    ['MT-05', 'EC2', '直接アクセス不可', 'EC2 起動中', 'EC2 の IP:8080 にブラウザでアクセス', '接続できない（CloudFront 経由のみ）', M, '-', *TODO, ''],
    ['MT-06', '運用', '停止中の表示', 'EC2 停止中', '検索を押す', '「デモ環境のAPIは現在停止中です」が表示される', M, '-', *TODO, ''],
    ['MT-07', '運用', '起動', 'EC2 停止中', 'Actions で「Start environment」を実行', 'ワークフローが成功し、検索できるようになる', M, '-', *TODO, ''],
    ['MT-08', '運用', '自動停止', 'EC2 起動中', '翌日 0:00 JST 以降に状態を確認', 'EC2 が停止している', M, '-', *TODO, ''],
    ['MT-09', 'CD', '自動デプロイ', 'EC2 起動中', 'main に push する', 'Deploy が成功し、変更が画面と API に反映される', M, '-', *TODO, ''],
    ['MT-10', '画面', 'スマホ幅', '-', 'DevTools で幅 375px にする', '検索条件が上、結果が下の 1 列で崩れずに表示される', M, '-', *TODO, ''],
])

# ----- 結果サマリ（数式で自動集計）
ws, r = std('結果サマリ', [10, 22, 12, 12, 12, 12, 12, 14, 14, 10, 10, 10, 10], N)
r = b.title(ws, r, 'テスト結果サマリ（各シートの「結果」列から自動集計）', N)
r = b.text(ws, r, '消化率＝（OK＋NG）÷ 総件数、合格率＝OK ÷（OK＋NG）', N, color='6B6B6B')
heads = ['No', 'テスト区分', '総件数', 'OK', 'NG', '未実施', '保留', '消化率', '合格率']
for i, h in enumerate(heads):
    c = ws.cell(r, i + 1, h); c.font = f(10, True); c.fill = fill(C_HEAD); c.alignment = CENTER; c.border = BORDER
first = r + 1
for i, (name, (s, e)) in enumerate(sheets.items()):
    rr = first + i
    ref = lambda col: f"'{name}'!{col}{s}:{col}{e}"
    vals = [i + 1, name, f'=COUNTA({ref("B")})', f'=COUNTIF({ref("K")},"OK")', f'=COUNTIF({ref("K")},"NG")',
            f'=COUNTIF({ref("K")},"未実施")', f'=COUNTIF({ref("K")},"保留")',
            f'=IFERROR((D{rr}+E{rr})/C{rr},0)', f'=IFERROR(D{rr}/(D{rr}+E{rr}),0)']
    for j, v in enumerate(vals):
        c = ws.cell(rr, j + 1, v); c.font = f(10); c.border = BORDER
        if j != 1: c.alignment = CENTER
    ws.cell(rr, 2).hyperlink = f"#'{name}'!A1"; ws.cell(rr, 2).font = Font(name='Meiryo UI', size=10, color='1F4E5F', underline='single')
last = first + len(sheets) - 1
tot = last + 1
ws.cell(tot, 2, '合計').font = f(10, True)
for j, col in enumerate('CDEFG'):
    ws.cell(tot, 3 + j, f'=SUM({col}{first}:{col}{last})')
ws.cell(tot, 8, f'=IFERROR((D{tot}+E{tot})/C{tot},0)')
ws.cell(tot, 9, f'=IFERROR(D{tot}/(D{tot}+E{tot}),0)')
for j in range(1, 10):
    c = ws.cell(tot, j); c.border = BORDER; c.fill = fill('F5F3EF'); c.font = f(10, True)
    if j > 2: c.alignment = CENTER
for rr in range(first, tot + 1):
    ws.cell(rr, 8).number_format = '0.0%'; ws.cell(rr, 9).number_format = '0.0%'
    ws.row_dimensions[rr].height = 20
b.text(ws, tot + 2, f'※ {DATE} 時点：フロントエンド・インフラの自動テストは実行済み（全件 OK）。API の単体テストはローカルで mvn test を実行後に結果を記入する。結合テストは AWS へのデプロイ後に実施する。', N, color='6B6B6B')

b.wb.move_sheet('結果サマリ', offset=2 - b.wb.sheetnames.index('結果サマリ'))
b.save(OUT); print(b.wb.sheetnames)
