"""日本の設計書でよく使われる体裁（ヘッダー枠・罫線表・A4横）を作る共通ヘルパー"""
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from PIL import Image as PILImage

FONT = 'Meiryo UI'
SYSTEM = 'Material Compare（建材検索・比較システム）'
DATE = '2026/11/20'

C_PRIMARY = '1F4E5F'
C_HEAD = 'DCE8EC'
C_SUB = 'F5F3EF'
C_INPUT = 'FFF2CC'
thin = Side(style='thin', color='8A8478')
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def f(size=10, bold=False, color='2B2B2B', italic=False):
    return Font(name=FONT, size=size, bold=bold, color=color, italic=italic)


def fill(c):
    return PatternFill('solid', start_color=c, end_color=c)


WRAP = Alignment(wrap_text=True, vertical='top')
CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)


class Book:
    def __init__(self, doc_name):
        self.wb = Workbook()
        self.wb.remove(self.wb.active)
        self.doc = doc_name

    def sheet(self, title, widths=None, landscape=True):
        ws = self.wb.create_sheet(title)
        ws.sheet_view.showGridLines = False
        ws.sheet_view.zoomScale = 90
        ws.page_setup.orientation = 'landscape' if landscape else 'portrait'
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_options.horizontalCentered = True
        ws.oddFooter.center.text = '&P / &N'
        for i, w in enumerate(widths or [], start=1):
            ws.column_dimensions[get_column_letter(i)].width = w
        return ws

    def header(self, ws, sheet_title, ncols):
        """1-2行目: 帳票ヘッダー（システム名 / ドキュメント名 / シート名 / 作成者 / 作成日）"""
        last = get_column_letter(ncols)
        ws.merge_cells(f'B1:{get_column_letter(max(2, ncols - 4))}1')
        ws.merge_cells(f'B2:{get_column_letter(max(2, ncols - 4))}2')
        ws['A1'], ws['B1'] = 'システム名', SYSTEM
        ws['A2'], ws['B2'] = 'シート', f'{self.doc}　／　{sheet_title}'
        lc = get_column_letter(ncols - 3)
        vc = get_column_letter(ncols - 2)
        lc2 = get_column_letter(ncols - 1)
        vc2 = last
        ws[f'{lc}1'], ws[f'{vc}1'] = '作成者', None
        ws[f'{lc}2'], ws[f'{vc}2'] = '作成日', DATE
        ws[f'{lc2}1'], ws[f'{vc2}1'] = '版', '1.0'
        ws[f'{lc2}2'], ws[f'{vc2}2'] = '更新日', DATE
        for row in ws.iter_rows(min_row=1, max_row=2, max_col=ncols):
            for c in row:
                c.border = BORDER
                c.font = f(9)
                c.alignment = Alignment(vertical='center')
        for addr in ['A1', 'A2', f'{lc}1', f'{lc}2', f'{lc2}1', f'{lc2}2']:
            ws[addr].fill = fill(C_PRIMARY)
            ws[addr].font = f(9, True, 'FFFFFF')
            ws[addr].alignment = CENTER
        ws[f'{vc}1'].fill = fill(C_INPUT)  # 作成者は記入欄
        ws.row_dimensions[1].height = 20
        ws.row_dimensions[2].height = 20
        return 4  # 次に書く行

    def title(self, ws, row, text, ncols, level=1):
        ws.cell(row=row, column=1, value=text)
        c = ws.cell(row=row, column=1)
        if level == 1:
            c.font = f(13, True, C_PRIMARY)
            for col in range(1, ncols + 1):
                ws.cell(row=row, column=col).border = Border(bottom=Side(style='medium', color=C_PRIMARY))
            ws.row_dimensions[row].height = 24
        else:
            c.font = f(11, True, '2B2B2B')
            c.value = f'■ {text}'
        return row + 1

    def text(self, ws, row, text, ncols, height=None, bold=False, color='2B2B2B'):
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
        c = ws.cell(row=row, column=1, value=text)
        c.font = f(10, bold, color)
        c.alignment = WRAP
        if height:
            ws.row_dimensions[row].height = height
        else:
            lines = sum(max(1, len(line) // 95 + 1) for line in str(text).split('\n'))
            ws.row_dimensions[row].height = max(18, 15 * lines)
        return row + 1

    def table(self, ws, row, headers, rows, spans=None, heights=None, center_cols=()):
        """罫線付きの表。spans: 各列が何セル分を結合するか（列幅の調整用）"""
        spans = spans or [1] * len(headers)
        starts = []
        col = 1
        for s in spans:
            starts.append(col)
            col += s

        def put(r, values, head=False):
            for i, v in enumerate(values):
                c0 = starts[i]
                c1 = c0 + spans[i] - 1
                if spans[i] > 1:
                    ws.merge_cells(start_row=r, start_column=c0, end_row=r, end_column=c1)
                cell = ws.cell(row=r, column=c0, value=v)
                for cc in range(c0, c1 + 1):
                    ws.cell(row=r, column=cc).border = BORDER
                    if head:
                        ws.cell(row=r, column=cc).fill = fill(C_HEAD)
                if head:
                    cell.font = f(10, True)
                    cell.alignment = CENTER
                else:
                    cell.font = f(10)
                    cell.alignment = CENTER if i in center_cols else WRAP

        put(row, headers, head=True)
        ws.row_dimensions[row].height = 20
        r = row + 1
        for i, values in enumerate(rows):
            put(r, values)
            if heights and i < len(heights) and heights[i]:
                ws.row_dimensions[r].height = heights[i]
            else:
                # 文字数から行の高さを概算（結合幅に応じて）
                est = 1
                for j, v in enumerate(values):
                    width = sum(ws.column_dimensions[get_column_letter(starts[j] + k)].width or 9
                                for k in range(spans[j]))
                    # 全角1文字 ≒ 幅2 として、各行が何行に折り返されるかを合計
                    total = sum(-(-int(len(line) * 2.3) // max(int(width) - 1, 1)) or 1
                                for line in str(v if v is not None else '').split('\n'))
                    est = max(est, total)
                ws.row_dimensions[r].height = max(18, 15 * est)
            r += 1
        return r + 1, starts

    def image(self, ws, row, path, width_px=900, col='A'):
        img = XLImage(path)
        w, h = PILImage.open(path).size
        scale = width_px / w
        img.width, img.height = int(w * scale), int(h * scale)
        ws.add_image(img, f'{col}{row}')
        rows = int(img.height / 20) + 2  # 既定の行の高さ ≒ 20px
        return row + rows

    def save(self, path):
        self.wb.save(path)
