# /// script
# requires-python = ">=3.9"
# dependencies = ["reportlab", "textual>=0.60"]
# ///
"""アイソメ方眼＋横罫 兼用シート生成

縦線(主線)を濃く、斜め線(補助線)を薄く描く。用紙を半分に切って、
ヨコ持ち=アイソメ方眼 / タテ持ち=横罫ノート として使う。

  isogrid                 引数なし: TUIを起動
  isogrid -o out.pdf ...  引数あり: そのままPDFを生成(CLI)
"""
import argparse
import math
import sys

from reportlab.lib import pagesizes
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

DEFAULTS = dict(
    output="isogrid.pdf", paper="A4", layout="portrait", lines="vertical", pitch="5",
    vcolor="A9C6E4", vwidth="0.10", dcolor="DCE9F5", dwidth="0.08",
    accent_every="2", accent_color="8FB3DA", accent_width="0.13", cutmarks=True,
)


def num(v):
    """全角・句点なども許容して数値化 (例: '０。５' → 0.5)。"""
    t = str(v).strip().translate(str.maketrans("０１２３４５６７８９．。，、,", "0123456789....."))
    return float(t)


def rgb(h):
    h = h.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"色は RRGGBB で指定: {h!r}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def generate(o):
    """縦線(主線)を濃く、斜め線(補助線)を薄く描いたPDFを書き出す。"""
    size = getattr(pagesizes, o["paper"].upper(), None)
    if size is None:
        raise ValueError(f"未対応の用紙: {o['paper']}")
    PW, PH = size if o["layout"] == "portrait" else (size[1], size[0])  # 用紙の向き(ページ寸法)
    pitch = num(o["pitch"])
    if pitch <= 0:
        raise ValueError("ピッチは正の数")
    dx = pitch * mm
    side = dx / math.cos(math.radians(30))
    t = math.tan(math.radians(30))
    every = int(num(o["accent_every"]))

    c = canvas.Canvas(o["output"], pagesize=(PW, PH))
    c.setTitle("Isometric grid + ruled")

    # 切り取りマーク (ページ座標: 縦置きは横中央、横置きは縦中央で切る)
    if o["cutmarks"]:
        c.setStrokeColorRGB(0.5, 0.5, 0.5)
        c.setLineWidth(0.3)
        c.setDash(2, 2)
        if o["layout"] == "portrait":
            c.line(0, PH / 2, 6 * mm, PH / 2)
            c.line(PW - 6 * mm, PH / 2, PW, PH / 2)
        else:
            c.line(PW / 2, 0, PW / 2, 6 * mm)
            c.line(PW / 2, PH - 6 * mm, PW / 2, PH)
        c.setDash()

    # 格子: 描画座標系では主線(縦線)が縦。lines=horizontal なら座標系を90°回して紙面上で横線にする
    if o["lines"] == "horizontal":
        W, H = PH, PW
        c.translate(PW, 0)
        c.rotate(90)
    else:
        W, H = PW, PH
    cx, cy = W / 2, H / 2  # 原点を紙の中央に → 切断位置でも格子が連続

    c.setStrokeColorRGB(*rgb(o["dcolor"]))
    c.setLineWidth(num(o["dwidth"]) * mm)
    k = int((W * t + H) / side) + 3
    for s in (1, -1):
        for j in range(-k, k + 1):
            yb = cy + j * side
            c.line(cx - W, yb - s * W * t, cx + W, yb + s * W * t)

    n = int(W / dx / 2) + 2
    for i in range(-n, n + 1):
        acc = every > 0 and i % every == 0
        c.setStrokeColorRGB(*rgb(o["accent_color"] if acc else o["vcolor"]))
        c.setLineWidth(num(o["accent_width"] if acc else o["vwidth"]) * mm)
        c.line(cx + i * dx, 0, cx + i * dx, H)
    c.save()


def run_cli(argv):
    d = DEFAULTS
    p = argparse.ArgumentParser(prog="isogrid", description="アイソメ方眼＋横罫 兼用シート生成 (引数なしでTUI)")
    p.add_argument("-o", "--output", default=d["output"])
    p.add_argument("--paper", default=d["paper"], help="用紙 (A4, A3, B4 ...)")
    p.add_argument("--layout", choices=["portrait", "landscape"], default=d["layout"],
                   help="用紙の向き。portrait=縦置き(横中央で切る) / landscape=横置き(縦中央で切る)")
    p.add_argument("--lines", choices=["vertical", "horizontal"], default=d["lines"],
                   help="主線の向き(印刷した紙面上)。vertical=縦線 / horizontal=横線")
    p.add_argument("--pitch", default=d["pitch"], help="縦線ピッチ(mm)=横罫ピッチ")
    p.add_argument("--vcolor", default=d["vcolor"], help="縦線の色 RRGGBB")
    p.add_argument("--vwidth", default=d["vwidth"], help="縦線の太さ(mm)")
    p.add_argument("--dcolor", default=d["dcolor"], help="斜め線の色 RRGGBB")
    p.add_argument("--dwidth", default=d["dwidth"], help="斜め線の太さ(mm)")
    p.add_argument("--accent-every", default=d["accent_every"], help="N本ごとに縦線を強調 (0で無効)")
    p.add_argument("--accent-color", default=d["accent_color"], help="強調縦線の色 RRGGBB")
    p.add_argument("--accent-width", default=d["accent_width"], help="強調縦線の太さ(mm)")
    p.add_argument("--no-cutmarks", action="store_true", help="切り取りマークを描かない")
    a = vars(p.parse_args(argv))
    a["cutmarks"] = not a.pop("no_cutmarks")
    try:
        generate(a)
    except ValueError as e:
        p.error(str(e))
    print(f"saved: {a['output']} ({a['paper']} {a['layout']}, lines {a['lines']}, pitch {a['pitch']}mm)")


def run_tui():
    from textual.app import App, ComposeResult
    from textual.containers import Horizontal, VerticalScroll
    from textual.widgets import Button, Checkbox, Footer, Header, Input, Label, Select, Static

    FIELDS = [
        ("output", "出力ファイル"), ("paper", "用紙 (A4/A3/B4..)"), ("pitch", "縦線ピッチ mm（=横罫ピッチ）"),
        ("vcolor", "縦線の色 RRGGBB"), ("vwidth", "縦線の太さ mm"),
        ("dcolor", "斜め線の色 RRGGBB"), ("dwidth", "斜め線の太さ mm"),
        ("accent_every", "N本ごとに強調 (0=なし)"), ("accent_color", "強調線の色 RRGGBB"),
        ("accent_width", "強調線の太さ mm"),
    ]
    SWATCH = {"vcolor", "dcolor", "accent_color"}

    class IsoApp(App):
        TITLE = "isogrid"
        SUB_TITLE = "アイソメ方眼＋横罫ジェネレータ"
        CSS = """
        Horizontal { height: 3; }
        Label { width: 34; padding: 1 1; }
        Input { width: 24; }
        Select { width: 24; }
        .sw { width: 8; height: 3; margin-left: 1; }
        #status { padding: 1 2; }
        Button { margin: 1 2; }
        """
        BINDINGS = [("ctrl+g", "generate", "生成"), ("ctrl+q", "quit", "終了")]

        def compose(self) -> ComposeResult:
            yield Header()
            with VerticalScroll():
                with Horizontal():
                    yield Label("印刷向き")
                    yield Select([("縦置き（横中央で切る）", "portrait"), ("横置き（縦中央で切る）", "landscape")],
                                 value=DEFAULTS["layout"], allow_blank=False, id="layout")
                with Horizontal():
                    yield Label("主線の向き（紙面上）")
                    yield Select([("縦線", "vertical"), ("横線", "horizontal")],
                                 value=DEFAULTS["lines"], allow_blank=False, id="lines")
                for fid, label in FIELDS:
                    with Horizontal():
                        yield Label(label)
                        yield Input(DEFAULTS[fid], id=fid)
                        if fid in SWATCH:
                            yield Static("", classes="sw", id=f"sw_{fid}")
                with Horizontal():
                    yield Label("切り取りマーク")
                    yield Checkbox("描く", DEFAULTS["cutmarks"], id="cutmarks")
                yield Button("PDFを生成 (Ctrl+G)", variant="primary", id="go")
                yield Static("", id="status")
            yield Footer()

        def on_mount(self):
            for fid in SWATCH:
                self._swatch(fid)

        def _swatch(self, fid):
            try:
                h = self.query_one(f"#{fid}", Input).value.strip().lstrip("#")
                rgb(h)
                self.query_one(f"#sw_{fid}", Static).styles.background = f"#{h}"
            except Exception:
                pass

        def on_input_changed(self, ev):
            if ev.input.id in SWATCH:
                self._swatch(ev.input.id)

        STEPS = {"pitch": 0.5, "vwidth": 0.01, "dwidth": 0.01, "accent_width": 0.01, "accent_every": 1}

        def on_key(self, ev):
            """数値欄で ↑/↓ キーで増減 (小数点を打てない環境の代替)。"""
            w = self.focused
            if ev.key in ("decimal", "kp_decimal", "separator") and isinstance(w, Input):
                # kitty キーボードプロトコル端末では、テンキーの小数点が文字なしの
                # "decimal" キーとして届き Input に無視されるため、ここで "." を挿入する
                w.insert_text_at_cursor(".")
                ev.stop()
                return
            if ev.key in ("up", "down") and isinstance(w, Input) and w.id in self.STEPS:
                try:
                    v = num(w.value) + (self.STEPS[w.id] if ev.key == "up" else -self.STEPS[w.id])
                except ValueError:
                    return
                v = max(v, 0)
                w.value = str(int(v)) if w.id == "accent_every" else f"{v:.2f}".rstrip("0").rstrip(".") or "0"
                ev.stop()

        def on_button_pressed(self, ev):
            self.action_generate()

        def action_generate(self):
            o = {fid: self.query_one(f"#{fid}", Input).value for fid, _ in FIELDS}
            o["layout"] = self.query_one("#layout", Select).value
            o["lines"] = self.query_one("#lines", Select).value
            o["cutmarks"] = self.query_one("#cutmarks", Checkbox).value
            st = self.query_one("#status", Static)
            try:
                generate(o)
                st.update(f"[green]生成しました: {o['output']}[/]")
            except Exception as e:
                st.update(f"[red]エラー: {e}[/]")

    return IsoApp


def main():
    if len(sys.argv) > 1:
        run_cli(sys.argv[1:])
    else:
        run_tui()().run()


if __name__ == "__main__":
    main()
