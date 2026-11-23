# 設計書（Excel）・画面キャプチャの生成スクリプト

```bash
# 1. 画面キャプチャ（frontend をビルドしてから）
cd frontend && npx ng build && cd ..
python3 tools/docs/shots.py frontend/dist/frontend/browser docs/images
python3 tools/docs/mock.py frontend/src/styles.scss docs/images      # 未実装画面のデザイン案

# 2. 図（Graphviz）
for n in er flow arch; do dot -Tpng -Gdpi=110 docs/diagrams/$n.dot -o docs/images/$n.png; done

# 3. Excel
cd tools/docs
python3 build_basic.py ../../docs/images ../../docs/excel/基本設計書.xlsx
python3 build_table.py ../../docs/images ../../docs/excel/テーブル定義書.xlsx
python3 build_test.py ../../docs/excel/テスト仕様書.xlsx
```
必要なもの: Python 3（openpyxl, Pillow, playwright）, Chrome, Graphviz, 日本語フォント
