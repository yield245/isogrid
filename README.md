# isogrid

ポンチ絵用の **アイソメ方眼 ＋ 横罫** 兼用シートを PDF で作るツール（TUI / CLI）。

A4 を半分に切って A5 を 2 枚取る想定で、片面印刷のみ。

- **ヨコ持ち**: 縦線＋±30°の斜め線 → アイソメ方眼としてポンチ絵を描く
- **タテ持ち**: 縦線が横罫になる → 罫線ノートとして使う

縦線(主線)を一般的なノート罫線くらいの薄さの水色、斜め線(補助線)をさらに薄くしてあるので、横罫として使うときに斜め線が邪魔になりません。
縦線ピッチ = 横罫ピッチ（既定 5 mm）で、三角形の一辺は自動計算されます（5 mm → 約 5.77 mm）。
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

Tab / Shift+Tab で項目移動、数値欄は ↑/↓ で増減（小数点が打てない環境向け。全角の `０。５` なども受け付けます）、`Ctrl+G`（または「PDFを生成」ボタン）で書き出し、`Ctrl+Q` で終了。
色欄には色見本が表示されます。

### オプション (CLI)

| オプション | 内容 | 既定 |
|---|---|---|
| `-o, --output` | 出力ファイル | `isogrid.pdf` |
| `--paper` | 用紙 (A4, A3, B4 ...) | `A4` |
| `--layout` | `portrait`=縦置き(横に切る) / `landscape`=横置き(縦に切る) | `portrait` |
| `--pitch` | 縦線ピッチ mm（=横罫ピッチ） | `5` |
| `--vcolor` / `--vwidth` | 縦線の色 (RRGGBB) / 太さ (mm) | `A9C6E4` / `0.10` |
| `--dcolor` / `--dwidth` | 斜め線の色 / 太さ (mm) | `DCE9F5` / `0.08` |
| `--accent-every` | N 本ごとに縦線を強調 (0 で無効) | `2` |
| `--accent-color` / `--accent-width` | 強調縦線の色 / 太さ (mm) | `8FB3DA` / `0.13` |
| `--no-cutmarks` | 切り取りマークを描かない | （描く） |

濃さは色で調整します（例: 灰色なら `--vcolor 888888 --dcolor dddddd`）。

## 印刷

**実寸（拡大縮小なし）** で印刷し、中央の切り取りマーク（紙の左右端）の位置で切ってください。
`landscape` は A4 を横に置き、縦中央（上下端のマーク）で切ります。罫線が横向きに揃うよう格子を 90° 回してあります。

## サンプル

`samples/` に既定設定で生成した PDF があります。
