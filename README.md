# isogrid

ポンチ絵用の **アイソメ方眼 ＋ 横罫** 兼用シートを PDF で作るツール（TUI / CLI）。

A4 を半分に切って A5 を 2 枚取る想定で、片面印刷のみ。

- **ヨコ持ち**: 縦線＋±30°の斜め線 → アイソメ方眼としてポンチ絵を描く
- **タテ持ち**: 縦線が横罫になる → 罫線ノートとして使う

縦線(主線)を濃く、斜め線(補助線)をごく薄い水色にしてあるので、横罫として使うときに斜め線が邪魔になりません。
縦線ピッチ = 横罫ピッチ（既定 7 mm）で、三角形の一辺は自動計算されます（7 mm → 約 8.08 mm）。
格子は紙の中央を原点に1枚で連続して描くため、切断位置でも格子が揃います。

![preview](samples/preview.png)

## 使い方

[uv](https://docs.astral.sh/uv/) が入っていれば、インストール不要でリポジトリから直接起動できます。

```sh
# 引数なし: TUI を起動
uvx --from git+https://github.com/yield245/isogrid isogrid

# 引数あり: そのまま PDF を生成 (CLI)
uvx --from git+https://github.com/yield245/isogrid isogrid -o sheet.pdf
uvx --from git+https://github.com/yield245/isogrid isogrid --layout landscape --pitch 6 -o sheet.pdf
```

クローンして使う場合:

```sh
git clone https://github.com/yield245/isogrid && cd isogrid
uv run isogrid.py            # TUI
uv run isogrid.py -o a.pdf   # CLI
```

### TUI

Tab / 矢印で項目移動、`Ctrl+G`（または「PDFを生成」ボタン）で書き出し、`Ctrl+Q` で終了。
色欄には色見本が表示されます。

### オプション (CLI)

| オプション | 内容 | 既定 |
|---|---|---|
| `-o, --output` | 出力ファイル | `isogrid.pdf` |
| `--paper` | 用紙 (A4, A3, B4 ...) | `A4` |
| `--layout` | `portrait`=縦置き(横に切る) / `landscape`=横置き(縦に切る) | `portrait` |
| `--pitch` | 縦線ピッチ mm（=横罫ピッチ） | `7` |
| `--vcolor` / `--vwidth` | 縦線の色 (RRGGBB) / 太さ (pt) | `73ADE0` / `0.22` |
| `--dcolor` / `--dwidth` | 斜め線の色 / 太さ | `CCE3F5` / `0.12` |
| `--accent-every` | N 本ごとに縦線を強調 (0 で無効) | `5` |
| `--accent-color` / `--accent-width` | 強調縦線の色 / 太さ | `4D8CCC` / `0.3` |
| `--no-cutmarks` | 切り取りマークを描かない | （描く） |

濃さは色で調整します（例: 灰色なら `--vcolor 888888 --dcolor dddddd`）。

## 印刷

**実寸（拡大縮小なし）** で印刷し、中央の切り取りマーク（紙の左右端）の位置で切ってください。
`landscape` は A4 を横に置き、縦中央（上下端のマーク）で切ります。罫線が横向きに揃うよう格子を 90° 回してあります。

## サンプル

`samples/` に既定設定で生成した PDF があります。
