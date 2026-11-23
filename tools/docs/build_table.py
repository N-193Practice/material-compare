import sys
from xlhelper import Book, BORDER, C_INPUT, C_PRIMARY, CENTER, DATE, SYSTEM, f, fill
from openpyxl.styles import Font
IMG, OUT = sys.argv[1], sys.argv[2]
N = 12; W = [10, 16, 22, 14, 7, 7, 6, 6, 6, 12, 14, 30]
b = Book('テーブル定義書')
def std(t):
    ws = b.sheet(t, W); return ws, b.header(ws, t, N)

ws = b.sheet('表紙', W)
ws.merge_cells('A8:L8'); ws['A8'] = SYSTEM; ws['A8'].font = f(16, True, C_PRIMARY); ws['A8'].alignment = CENTER
ws.merge_cells('A10:L10'); ws['A10'] = 'テーブル定義書'; ws['A10'].font = f(28, True); ws['A10'].alignment = CENTER
ws.row_dimensions[10].height = 48
for i, (k, v) in enumerate([('版', '1.0'), ('作成日', DATE), ('作成者', None), ('DBMS', 'MySQL 8.4（文字コード utf8mb4）')]):
    r = 16 + i
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5); ws.merge_cells(start_row=r, start_column=6, end_row=r, end_column=10)
    ws.cell(r, 4, k).font = f(10, True, 'FFFFFF'); ws.cell(r, 4).fill = fill(C_PRIMARY); ws.cell(r, 4).alignment = CENTER
    ws.cell(r, 6, v).font = f(10)
    for c in range(4, 11): ws.cell(r, c).border = BORDER
ws.cell(18, 6).fill = fill(C_INPUT)

ws, r = std('改訂履歴')
r = b.title(ws, r, '改訂履歴', N)
b.table(ws, r, ['版', '日付', '改訂内容', '作成者'], [['1.0', DATE, '初版作成', None]] + [[None]*4 for _ in range(8)], spans=[1, 2, 7, 2], center_cols=(0, 1))

ws, r = std('ER図')
r = b.title(ws, r, 'ER図', N)
r = b.text(ws, r, '凡例：PK＝主キー、FK＝外部キー、UK＝一意キー。グレーのテーブル（users / favorites）はログイン・お気に入り機能で追加予定（Flyway V3）。', N, color='6B6B6B')
r = b.image(ws, r, f'{IMG}/er.png', 1050)

tables = {
 'manufacturers': ('メーカー', '建材のメーカー', '実装済', [
   ['id', 'ID', 'BIGINT', '', '○', '○', '', '', 'AUTO_INCREMENT', '', '主キー'],
   ['name', 'メーカー名', 'VARCHAR', '100', '○', '', '', '', '', '', '']], []),
 'categories': ('カテゴリ', '建材の分類（断熱材・石膏ボード 等）', '実装済', [
   ['id', 'ID', 'BIGINT', '', '○', '○', '', '', 'AUTO_INCREMENT', '', '主キー'],
   ['name', 'カテゴリ名', 'VARCHAR', '50', '○', '', '', '', '', '', '']], []),
 'materials': ('建材', '検索・比較の対象となる建材', '実装済', [
   ['id', 'ID', 'BIGINT', '', '○', '○', '', '', 'AUTO_INCREMENT', '', '主キー'],
   ['name', '建材名', 'VARCHAR', '200', '○', '', '', '', '', '', '部分一致検索の対象'],
   ['manufacturer_id', 'メーカーID', 'BIGINT', '', '○', '', '○', '', '', 'manufacturers.id', ''],
   ['category_id', 'カテゴリID', 'BIGINT', '', '○', '', '○', '', '', 'categories.id', ''],
   ['price', '参考単価', 'INT', '', '○', '', '', '', '', '', '単位：円'],
   ['thermal_conductivity', '熱伝導率', 'DECIMAL', '6,4', '', '', '', '', '', '', '単位：W/(m・K)。断熱材などで使用'],
   ['fire_resistance', '耐火性能', 'VARCHAR', '20', '', '', '', '', '', '', '不燃 / 準不燃 など'],
   ['description', '説明', 'VARCHAR', '1000', '', '', '', '', '', '', '']],
   [['idx_materials_category', 'category_id', '', 'カテゴリでの絞り込み'], ['idx_materials_price', 'price', '', '価格帯での絞り込み']]),
 'users': ('ユーザー', 'ログインユーザー', '予定', [
   ['id', 'ID', 'BIGINT', '', '○', '○', '', '', 'AUTO_INCREMENT', '', '主キー'],
   ['email', 'メールアドレス', 'VARCHAR', '255', '○', '', '', '○', '', '', 'ログインID'],
   ['password_hash', 'パスワードハッシュ', 'VARCHAR', '100', '○', '', '', '', '', '', 'BCrypt。平文は保存しない'],
   ['created_at', '作成日時', 'DATETIME', '', '○', '', '', '', 'CURRENT_TIMESTAMP', '', '']],
   [['uk_users_email', 'email', '○', 'メールアドレスの重複防止']]),
 'favorites': ('お気に入り', 'ユーザーが保存した建材', '予定', [
   ['user_id', 'ユーザーID', 'BIGINT', '', '○', '○', '○', '', '', 'users.id', '複合主キー'],
   ['material_id', '建材ID', 'BIGINT', '', '○', '○', '○', '', '', 'materials.id', '複合主キー'],
   ['created_at', '登録日時', 'DATETIME', '', '○', '', '', '', 'CURRENT_TIMESTAMP', '', '一覧の並び順に使用']], []),
}

ws, r = std('テーブル一覧')
r = b.title(ws, r, 'テーブル一覧', N)
start = r + 1
r, _ = b.table(ws, r, ['No', '物理名', '論理名', '概要', '状態'],
               [[i+1, k, v[0], v[1], v[2]] for i, (k, v) in enumerate(tables.items())], spans=[1, 2, 2, 5, 2], center_cols=(0, 4))
for i, k in enumerate(tables):
    c = ws.cell(start + i, 2); c.hyperlink = f"#'{k}'!A1"; c.font = Font(name='Meiryo UI', size=10, color='1F4E5F', underline='single')

for name, (logical, desc, state, cols, idx) in tables.items():
    ws, r = std(name)
    r = b.title(ws, r, f'テーブル定義　{name}（{logical}）', N)
    r, _ = b.table(ws, r, ['物理名', '論理名', '概要', '状態'], [[name, logical, desc, state]], spans=[2, 2, 6, 2], center_cols=(3,))
    r = b.title(ws, r, 'カラム定義', N, 2)
    r, _ = b.table(ws, r, ['No', '論理名', '物理名', '型', '桁', 'NOT NULL', 'PK', 'FK', 'UK', 'デフォルト', '参照先', '備考'],
                   [[i+1, c[1], c[0], c[2], c[3], c[4], c[5], c[6], c[7], c[8], c[9], c[10]] for i, c in enumerate(cols)],
                   center_cols=(0, 4, 5, 6, 7, 8))
    if idx:
        r = b.title(ws, r, 'インデックス', N, 2)
        r, _ = b.table(ws, r, ['No', 'インデックス名', 'カラム', 'ユニーク', '目的'],
                       [[i+1, *x] for i, x in enumerate(idx)], spans=[1, 2, 2, 2, 5], center_cols=(0, 3))
    if state == '予定':
        b.text(ws, r, '※ ログイン・お気に入り機能の実装時に Flyway（V3__create_users_favorites.sql）で追加する。', N, color='B3261E')

ws, r = std('初期データ')
r = b.title(ws, r, '初期データ（V2__seed_data.sql）', N)
r = b.text(ws, r, 'デモ用の架空データ。実在のメーカー名・製品名は使用しない。', N, color='6B6B6B')
seed = [('高性能グラスウール 16K 100mm',1,1,3200,0.038,'不燃','壁・天井用の一般的な断熱材'),('押出法ポリスチレンフォーム 3種 50mm',2,1,4500,0.028,None,'基礎・床下向け'),
('フェノールフォーム 45mm',2,1,6800,0.020,'準不燃','薄くても高断熱'),('ロックウール 24K 75mm',1,1,3900,0.038,'不燃','耐火・吸音性に優れる'),
('せっこうボード 12.5mm',3,2,650,None,'準不燃','内装下地の標準品'),('強化せっこうボード 15mm',3,2,1200,None,'不燃','耐火構造向け'),
('防水せっこうボード 12.5mm',3,2,980,None,'準不燃','水まわり向け'),('複合フローリング オーク 12mm',1,3,8800,None,None,'床暖房対応'),
('クッションフロア 1.8mm',2,3,2100,None,None,'水まわり向け、施工が容易'),('窯業系サイディング 16mm',3,4,5400,None,'準不燃','標準的な外壁材'),
('金属サイディング 15mm',1,4,7200,0.019,'不燃','断熱材一体型で軽量')]
r = b.title(ws, r, 'manufacturers / categories', N, 2)
r, _ = b.table(ws, r, ['id', 'メーカー名', 'id', 'カテゴリ名'], [[1,'サンプル建材工業',1,'断熱材'],[2,'テスト断熱株式会社',2,'石膏ボード'],[3,'デモボード製作所',3,'床材'],[None,None,4,'外壁材']], spans=[1, 3, 1, 3], center_cols=(0, 2))
r = b.title(ws, r, 'materials', N, 2)
start = r + 1
r, _ = b.table(ws, r, ['id', 'name', 'manufacturer_id', 'category_id', 'price', 'thermal_conductivity', 'fire_resistance', 'description'],
               [[i+1, *s] for i, s in enumerate(seed)], spans=[1, 2, 1, 1, 2, 2, 1, 2], center_cols=(0, 2, 3, 6))
for i in range(len(seed)):
    ws.cell(start+i, 6).number_format = '#,##0'
    ws.cell(start+i, 8).number_format = '0.000'
b.wb.move_sheet('ER図', offset=0)
b.save(OUT); print(b.wb.sheetnames)
