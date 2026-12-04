#!/usr/bin/env python3
"""Generate the README figures in assets/ (logo and the architecture diagram).

  python3 scripts/make_figures.py

One diagram per README language and per GitHub theme. Standard library only.
"""
from __future__ import annotations

from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans','PingFang SC','Hiragino Sans','Microsoft YaHei','Malgun Gothic','Noto Sans CJK SC',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono','DejaVu Sans Mono',monospace"

# One accent per model family.
CLAUDE, GEMINI, GPT = "#D97757", "#4C8DF6", "#10A37F"

THEMES = {
    "light": dict(text="#1f2328", muted="#59636e", panel="#f6f8fa", border="#d1d9e0",
                  card="#ffffff", line="#8c959f", chip="#eff2f5"),
    "dark": dict(text="#f0f6fc", muted="#9198a1", panel="#151b23", border="#3d444d",
                 card="#0d1117", line="#768390", chip="#212830"),
}

LABELS = {
    "en": dict(you="You", lead_machine="LEAD MACHINE", worker_machine="WORKER MACHINE",
               linked="linked environment", lead="Lead", lead_does="plans · verifies · delivers",
               run="Experiments · git · checks", advisor="Independent advisor",
               review="Review · Browser and surveys", impl="Implementation",
               scp="scp changed files"),
    "zh-CN": dict(you="你", lead_machine="总控机", worker_machine="协作机",
                  linked="关联环境", lead="总控", lead_does="定方案 · 核实 · 交付",
                  run="实验 · git · 检查", advisor="独立顾问",
                  review="审查 · 浏览器与调研", impl="实现",
                  scp="scp 传回改动文件"),
    "ja": dict(you="あなた", lead_machine="リードマシン", worker_machine="ワーカーマシン",
               linked="リンクされた環境", lead="リード", lead_does="計画 · 検証 · 納品",
               run="実験 · git · チェック", advisor="独立アドバイザー",
               review="レビュー · ブラウザと調査", impl="実装",
               scp="変更ファイルを scp"),
    "ko": dict(you="사용자", lead_machine="리드 머신", worker_machine="워커 머신",
               linked="연결된 환경", lead="리드", lead_does="계획 · 검증 · 전달",
               run="실험 · git · 검사", advisor="독립 자문",
               review="리뷰 · 브라우저와 조사", impl="구현",
               scp="변경 파일 scp 전송"),
    "es": dict(you="Tú", lead_machine="MÁQUINA LÍDER", worker_machine="MÁQUINA DE TRABAJO",
               linked="entorno vinculado", lead="Líder", lead_does="planifica · verifica · entrega",
               run="Experimentos · git · comprobaciones", advisor="Asesor independiente",
               review="Revisión · Navegador y estudios", impl="Implementación",
               scp="archivos por scp"),
}


def text(x, y, s, size, fill, weight=400, anchor="start", family=SANS, spacing=0):
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def chip(right, cy, s, t):
    """A small monospace tag, right-aligned at `right`, vertically centred on `cy`."""
    w = round(len(s) * 6.7 + 18)
    return (f'<rect x="{right - w}" y="{cy - 11}" width="{w}" height="22" rx="11" fill="{t["chip"]}"/>'
            + text(right - w / 2, cy + 4, s, 11, t["muted"], 500, "middle", MONO))


def card(x, y, w, h, accent, title, sub, t, tag=None, title_size=16):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>',
           f'<rect x="{x + 14}" y="{y + 16}" width="4" height="{h - 32}" rx="2" fill="{accent}"/>']
    if sub:
        out.append(text(x + 32, y + h / 2 - 4, title, title_size, t["text"], 600))
        out.append(text(x + 32, y + h / 2 + 17, sub, 12.5, t["muted"]))
    else:
        out.append(text(x + 32, y + h / 2 + 5, title, title_size, t["text"], 600))
    if tag:
        out.append(chip(x + w - 16, y + h / 2 + 13, tag, t))
    return "".join(out)


def diagram(lang: str, theme: str) -> str:
    L, t = LABELS[lang], THEMES[theme]
    line = t["line"]
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 414" width="1000" height="414" role="img" '
         f'aria-label="{escape(L["lead"])} → {escape(L["advisor"])}, {escape(L["review"])}, {escape(L["impl"])}">',
         f'<defs><marker id="a" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         f'<path d="M1 1.5 9 5 1 8.5" fill="none" stroke="{line}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker>'
         f'<marker id="g" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
         f'<path d="M1 1.5 9 5 1 8.5" fill="none" stroke="{GPT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>']

    # Machine panels.
    for x, w, name, os_tag in ((150, 320, L["lead_machine"], "Linux"),
                               (610, 380, L["worker_machine"], f'Windows · {L["linked"]}')):
        p.append(f'<rect x="{x}" y="20" width="{w}" height="374" rx="18" fill="{t["panel"]}" stroke="{t["border"]}"/>')
        p.append(text(x + 22, 51, name, 11.5, t["muted"], 700, spacing=1.2))
        p.append(text(x + w - 22, 51, os_tag, 11.5, t["muted"], 400, "end"))

    # Connectors (drawn before the cards so the cards sit on top of the line ends).
    stroke = f'fill="none" stroke="{line}" stroke-width="1.6" stroke-linecap="round"'
    p.append(f'<path d="M104 132H166" {stroke} marker-start="url(#a)" marker-end="url(#a)"/>')
    p.append(f'<path d="M310 186V290" {stroke}/>')
    p.append(f'<path d="M450 132H626" {stroke} marker-end="url(#a)"/>')
    for y in (222, 304):
        p.append(f'<path d="M450 132H496C566 132 556 {y} 626 {y}" {stroke} marker-end="url(#a)"/>')
    p.append(f'<path d="M630 338H456" fill="none" stroke="{GPT}" stroke-width="1.6" stroke-linecap="round" '
             f'stroke-dasharray="5 6" marker-end="url(#g)"/>')
    p.append(text(540, 359, L["scp"], 11.5, t["muted"], 400, "middle"))
    p.append(text(540, 121, "delegate_task", 11, t["muted"], 500, "middle", MONO))

    # You.
    p.append(f'<rect x="14" y="110" width="86" height="44" rx="22" fill="{t["card"]}" stroke="{t["border"]}"/>')
    p.append(text(57, 137, L["you"], 14, t["text"], 600, "middle"))

    # Lead machine.
    p.append(f'<rect x="170" y="78" width="280" height="108" rx="12" fill="{t["card"]}" stroke="{CLAUDE}" stroke-width="1.5"/>')
    p.append(f'<rect x="184" y="94" width="4" height="76" rx="2" fill="{CLAUDE}"/>')
    p.append(text(202, 117, L["lead"], 19, t["text"], 700))
    p.append(text(202, 139, "Claude · Claude Code", 12.5, t["muted"]))
    p.append(text(202, 163, L["lead_does"], 12.5, CLAUDE, 500))
    p.append(card(170, 290, 280, 76, line, L["run"], None, t, title_size=13))

    # Worker machine.
    p.append(card(630, 94, 340, 76, GEMINI, L["advisor"], "Gemini Carbon · Antigravity", t, "high"))
    p.append(card(630, 184, 340, 76, GPT, L["review"], "GPT Sol · Codex", t, "high / xhigh"))
    p.append(card(630, 274, 340, 92, GPT, L["impl"], "GPT Astra · Codex", t, "xhigh"))

    p.append("</svg>\n")
    return "".join(p)


def logo() -> str:
    line = "#8c959f"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 96" width="120" height="96" role="img" aria-label="logo">'
        f'<g fill="none" stroke="{line}" stroke-width="2.5" stroke-linecap="round">'
        '<path d="M30 48C60 48 56 18 88 18"/><path d="M30 48H88"/><path d="M30 48C60 48 56 78 88 78"/></g>'
        f'<circle cx="26" cy="48" r="15" fill="{CLAUDE}"/>'
        f'<circle cx="94" cy="18" r="9" fill="{GEMINI}"/>'
        f'<circle cx="94" cy="48" r="9" fill="{GPT}"/>'
        f'<circle cx="94" cy="78" r="9" fill="{GPT}"/>'
        "</svg>\n"
    )


def figures() -> dict[str, str]:
    files = {"logo.svg": logo()}
    for lang in LABELS:
        for theme in THEMES:
            files[f"architecture.{lang}.{theme}.svg"] = diagram(lang, theme)
    return files


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    for name, content in figures().items():
        (ASSETS / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"assets/{name}")


if __name__ == "__main__":
    main()
