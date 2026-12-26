#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор 6 предновогодних PDF-изданий (Desktop A4 + Mobile 9:16) по стандарту editorial-pdf-publisher:
1. 01_ORENBURG_EXPEDITION_FOLDER_A4.pdf
2. 01_ORENBURG_EXPEDITION_FOLDER_MOBILE.pdf
3. 02_PENZA_EXPEDITION_FOLDER_A4.pdf
4. 02_PENZA_EXPEDITION_FOLDER_MOBILE.pdf
5. 03_GIFT_BOOKLET_ORENBURG_KARETNIKOVY_A4.pdf
6. 04_GIFT_BOOKLET_PENZA_SHUSTRUI_A4.pdf

100% оффлайн Base64-шрифты (Georgia + Inter + JetBrains Mono), 0 эмодзи (только SVG),
0 упоминаний внутренних псевдонимов, 0 белых швов (Archival Vellum #FAF6EE),
автопроверка через pdf_qa_compiler.py (overflow == 0, white_seam == 0, 1:1 pages).
"""
import asyncio
import base64
import json
import re
import sys
from pathlib import Path

ROOT = Path(r"c:\Karetnikov_Lineage")
OUT_DIR = ROOT / "exports" / "new_year_2026_expedition"
HTML_DIR = OUT_DIR / "_html"
PREVIEW_DIR = OUT_DIR / "_previews"
FONTS_WOFF_DIR = Path(r"C:\Users\User\.gemini\config\skills\audit-dashboard-generator\templates\fonts")
WIN_FONTS = Path(r"C:\Windows\Fonts")
VAULT_PATH = ROOT / "data" / "vault" / "lineage_graph.json"

sys.path.insert(0, r"C:\Users\User\.gemini\config\skills\editorial-pdf-publisher\scripts")
from pdf_qa_compiler import compile_and_audit_pdf

BG_HEX = "#FAF6EE"
BG_RGB = (250, 246, 238)


def b64_file(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def build_font_css() -> str:
    rules = []
    # Serif: Georgia (full Cyrillic, museum archival elegance)
    for fname, weight, style in [
        ("georgia.ttf", 400, "normal"),
        ("georgiab.ttf", 700, "normal"),
        ("georgiai.ttf", 400, "italic"),
        ("georgiaz.ttf", 700, "italic"),
    ]:
        p = WIN_FONTS / fname
        if p.exists():
            rules.append(
                f"@font-face{{font-family:'ArchivalSerif';src:url(data:font/ttf;base64,{b64_file(p)}) format('truetype');"
                f"font-weight:{weight};font-style:{style};font-display:block;}}"
            )
    # Sans: Inter Cyrillic WOFF2
    for fname, weight in [
        ("inter-cyrillic-400-normal.woff2", 400),
        ("inter-cyrillic-500-normal.woff2", 500),
        ("inter-cyrillic-600-normal.woff2", 600),
    ]:
        p = FONTS_WOFF_DIR / fname
        if p.exists():
            rules.append(
                f"@font-face{{font-family:'ArchivalSans';src:url(data:font/woff2;base64,{b64_file(p)}) format('woff2');"
                f"font-weight:{weight};font-style:normal;font-display:block;}}"
            )
    # Mono: JetBrains Mono Cyrillic WOFF2
    for fname, weight in [
        ("jetbrains-mono-cyrillic-400-normal.woff2", 400),
        ("jetbrains-mono-cyrillic-500-normal.woff2", 500),
        ("jetbrains-mono-cyrillic-600-normal.woff2", 600),
    ]:
        p = FONTS_WOFF_DIR / fname
        if p.exists():
            rules.append(
                f"@font-face{{font-family:'ArchivalMono';src:url(data:font/woff2;base64,{b64_file(p)}) format('woff2');"
                f"font-weight:{weight};font-style:normal;font-display:block;}}"
            )
    return "\n".join(rules)


def ru_typo(text: str) -> str:
    """Связывает короткие предлоги, союзы, частицы и длинное тире неразрывным пробелом."""
    if not text:
        return ""
    # Replace hyphen dashes around spaces
    s = re.sub(r" — ", "\u00A0— ", text)
    # Attach 1-2 letter Russian prepositions/conjunctions to next word
    s = re.sub(r"(?<!\w)(в|во|и|к|ко|о|об|с|со|у|а|но|на|по|из|от|до|за|не|ни|же|ли|бы|с\.|д\.|г\.|р\.|ул\.|пер\.|п\.|оп\.|ф\.|лл\.) ", "\\1\u00A0", s, flags=re.IGNORECASE)
    # Attach numbers to units/years
    s = re.sub(r"(\d) (г\.|гг\.|км|ч|мин|₽|руб\.|стр\.|лет|года|дн\.|мес\.)", "\\1\u00A0\\2", s)
    return s


def img_data_uri(rel_path: str) -> str:
    p = ROOT / rel_path
    if not p.exists():
        return ""
    ext = p.suffix.lower()
    mime = "image/jpeg" if ext in (".jpg", ".jpeg") else ("image/svg+xml" if ext == ".svg" else "image/png")
    return f"data:{mime};base64,{b64_file(p)}"


SVG_ICONS = {
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" class="ic"><path d="M12 2L4 5v6.1C4 16.1 7.4 20.8 12 22c4.6-1.2 8-5.9 8-10.9V5l-8-3z"/></svg>',
    "compass": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" class="ic"><circle cx="12" cy="12" r="9"/><polygon points="16 8 14 14 8 16 10 10 16 8"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" class="ic"><path d="M12 21s7-6.5 7-12a7 7 0 1 0-14 0c0 5.5 7 12 7 12z"/><circle cx="12" cy="9" r="2.3"/></svg>',
    "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="ic"><polyline points="20 6 9 17 4 12"/></svg>',
    "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" class="ic"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
    "camera": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" class="ic"><path d="M4 7h4l2-3h4l2 3h4a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2z"/><circle cx="12" cy="14" r="3.8"/></svg>',
    "mic": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" class="ic"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v3"/></svg>',
    "car": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" class="ic"><path d="M5 17h14v-5l-2-5H7l-2 5v5z"/><circle cx="7.5" cy="17" r="2"/><circle cx="16.5" cy="17" r="2"/></svg>',
}


def build_base_css(font_css: str, mode: str, primary: str, accent: str, soft_bg: str) -> str:
    w, h = (794, 1123) if mode == "desktop" else (540, 960)
    pad_t, pad_r, pad_b, pad_l = (40, 46, 38, 46) if mode == "desktop" else (30, 28, 28, 28)
    content_cls = "page-content" if mode == "desktop" else "mobile-content"
    return f"""
{font_css}
@page {{ size: {w}px {h}px; margin: 0; background: {BG_HEX}; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 100%;
  margin: 0;
  padding: 0;
  background: {BG_HEX} !important;
  color: #1A1715;
  font-family: 'ArchivalSans', -apple-system, sans-serif;
  -webkit-font-smoothing: antialiased;
}}
.pdf-page {{
  width: {w + (2 if mode == 'desktop' else 0)}px;
  height: {h}px;
  position: relative;
  overflow: hidden;
  background: {BG_HEX} !important;
  box-shadow: 0 0 0 8px {BG_HEX};
  padding: {pad_t}px {pad_r}px {pad_b}px {pad_l}px;
  display: flex;
  flex-direction: column;
  break-after: page;
  --f-scale: 1;
  --s-scale: 1;
}}
.pdf-page:last-child {{ break-after: auto; }}
.page-frame {{
  position: absolute;
  inset: 14px;
  border: 1px solid rgba(140, 109, 50, 0.34);
  pointer-events: none;
}}
.page-frame-inner {{
  position: absolute;
  inset: 18px;
  border: 0.5px solid rgba(140, 109, 50, 0.18);
  pointer-events: none;
}}
.page-header {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(140, 109, 50, 0.32);
  padding-bottom: 6px;
  margin-bottom: 12px;
  font-family: 'ArchivalMono', monospace;
  font-size: 8.5px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #6E645A;
  flex-shrink: 0;
}}
.page-footer {{
  margin-top: auto;
  padding-top: 6px;
  border-top: 1px solid rgba(140, 109, 50, 0.28);
  display: flex;
  justify-content: space-between;
  font-family: 'ArchivalMono', monospace;
  font-size: 8.5px;
  letter-spacing: 0.06em;
  color: #6E645A;
  flex-shrink: 0;
}}
.{content_cls} {{
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: calc(9px * var(--s-scale));
  overflow: hidden;
}}
.ic {{ width: 15px; height: 15px; display: inline-block; vertical-align: -2px; stroke: {primary}; flex-shrink: 0; }}
.cover-eyebrow {{
  font-family: 'ArchivalMono', monospace;
  font-size: calc(10px * var(--f-scale));
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: {accent};
  text-align: center;
  margin-top: calc(14px * var(--s-scale));
}}
.cover-title {{
  font-family: 'ArchivalSerif', Georgia, serif;
  font-size: calc({40 if mode == 'desktop' else 30}px * var(--f-scale));
  line-height: 1.13;
  font-weight: 700;
  color: {primary};
  text-align: center;
  hyphens: none;
  text-wrap: balance;
}}
.cover-sub {{
  font-family: 'ArchivalSerif', Georgia, serif;
  font-style: italic;
  font-size: calc({15.5 if mode == 'desktop' else 14.2}px * var(--f-scale));
  line-height: 1.44;
  color: #4A423B;
  text-align: center;
  max-width: 92%;
  margin: 0 auto;
}}
.cover-ornament {{
  width: 140px;
  height: 2px;
  background: linear-gradient(90deg, transparent, {accent}, transparent);
  margin: calc(10px * var(--s-scale)) auto;
}}
.cover-img-wrap {{
  text-align: center;
  margin: calc(14px * var(--s-scale)) auto;
}}
.cover-img {{
  max-height: {410 if mode == 'desktop' else 310}px;
  max-width: 86%;
  border-radius: 12px;
  border: 2px solid rgba(140, 109, 50, 0.55);
  box-shadow: 0 8px 24px rgba(74, 66, 59, 0.14);
  object-fit: cover;
}}
.cover-meta-box {{
  background: #FFFFFF;
  border: 1px solid rgba(140, 109, 50, 0.4);
  border-radius: 10px;
  padding: calc(12px * var(--s-scale)) calc(16px * var(--s-scale));
  display: grid;
  grid-template-columns: {'1fr 1fr' if mode == 'desktop' else '1fr'};
  gap: calc(8px * var(--s-scale)) 16px;
  font-size: calc(11.5px * var(--f-scale));
  line-height: 1.4;
}}
.cover-meta-lbl {{
  font-family: 'ArchivalMono', monospace;
  font-size: 8.5px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: {accent};
  display: block;
}}
.sec-eyebrow {{
  font-family: 'ArchivalMono', monospace;
  font-size: calc(9px * var(--f-scale));
  letter-spacing: 0.11em;
  text-transform: uppercase;
  color: {accent};
  margin-bottom: 2px;
}}
.sec-title {{
  font-family: 'ArchivalSerif', Georgia, serif;
  font-size: calc({22 if mode == 'desktop' else 20}px * var(--f-scale));
  line-height: 1.18;
  color: {primary};
  font-weight: 700;
  border-bottom: 1.5px solid {accent};
  padding-bottom: 4px;
  margin-bottom: calc(4px * var(--s-scale));
  hyphens: none;
}}
.ch-subtitle {{
  font-family: 'ArchivalSerif', Georgia, serif;
  font-style: italic;
  font-size: calc(13px * var(--f-scale));
  color: #4A423B;
  margin-bottom: calc(4px * var(--s-scale));
}}
.quote-box {{
  background: {soft_bg};
  border-left: 3.5px solid {accent};
  padding: calc(9px * var(--s-scale)) calc(14px * var(--s-scale));
  border-radius: 0 8px 8px 0;
  font-family: 'ArchivalSerif', Georgia, serif;
  font-style: italic;
  font-size: calc({12.2 if mode == 'desktop' else 13.5}px * var(--f-scale));
  line-height: 1.45;
  color: #362E27;
}}
.body-p {{
  font-size: calc({11.6 if mode == 'desktop' else 13.2}px * var(--f-scale));
  line-height: 1.5;
  color: #241F1B;
  text-wrap: pretty;
  orphans: 3;
  widows: 3;
}}
.body-ul {{
  padding-left: 16px;
  font-size: calc({11.3 if mode == 'desktop' else 12.8}px * var(--f-scale));
  line-height: 1.46;
  color: #241F1B;
}}
.body-ul li {{ margin-bottom: calc(3.5px * var(--s-scale)); }}
.card {{
  background: #FFFFFF;
  border: 1px solid rgba(140, 109, 50, 0.34);
  border-radius: 9px;
  padding: calc(9px * var(--s-scale)) calc(12px * var(--s-scale));
}}
.card-accent {{
  border-left: 3.5px solid {primary};
}}
.card-title {{
  font-family: 'ArchivalSerif', Georgia, serif;
  font-size: calc({13 if mode == 'desktop' else 14}px * var(--f-scale));
  font-weight: 700;
  color: {primary};
  margin-bottom: calc(3px * var(--s-scale));
  display: flex;
  align-items: center;
  gap: 6px;
}}
.card-meta {{
  font-family: 'ArchivalMono', monospace;
  font-size: calc(8.5px * var(--f-scale));
  color: #6E645A;
  margin-bottom: calc(3px * var(--s-scale));
}}
.card-body {{
  font-size: calc({10.8 if mode == 'desktop' else 12.4}px * var(--f-scale));
  line-height: 1.44;
  color: #2E2722;
}}
.grid-2 {{
  display: grid;
  grid-template-columns: {'1fr 1fr' if mode == 'desktop' else '1fr'};
  gap: calc(9px * var(--s-scale));
}}
.tbl {{
  width: 100%;
  border-collapse: collapse;
  font-size: calc({10.3 if mode == 'desktop' else 11.4}px * var(--f-scale));
  line-height: 1.38;
  background: #FFFFFF;
  border: 1px solid rgba(140, 109, 50, 0.35);
}}
.tbl th {{
  background: {soft_bg};
  color: {primary};
  font-weight: 700;
  text-align: left;
  padding: calc(6px * var(--s-scale)) 8px;
  border-bottom: 1.5px solid {accent};
  font-size: calc(9.5px * var(--f-scale));
}}
.tbl td {{
  padding: calc(5.5px * var(--s-scale)) 8px;
  border-bottom: 0.7px solid rgba(140, 109, 50, 0.22);
  vertical-align: top;
}}
.tbl tr:last-child td {{ border-bottom: none; }}
.badge {{
  display: inline-block;
  font-family: 'ArchivalMono', monospace;
  font-size: calc(8px * var(--f-scale));
  font-weight: 600;
  padding: 1.5px 5px;
  border-radius: 4px;
  border: 1px solid rgba(140, 109, 50, 0.4);
  background: {soft_bg};
  color: {primary};
}}
.write-box {{
  border: 1.2px dashed rgba(140, 109, 50, 0.65);
  border-radius: 9px;
  background: #FFFEFB;
  padding: calc(8px * var(--s-scale)) 12px;
}}
.write-line {{
  border-bottom: 0.8px solid rgba(140, 109, 50, 0.45);
  height: calc({25 if mode == 'desktop' else 26}px * var(--s-scale));
}}
.write-label {{
  font-size: calc(10.5px * var(--f-scale));
  font-weight: 600;
  color: {primary};
  margin-bottom: 2px;
}}
.check-item {{
  display: flex;
  gap: 8px;
  align-items: flex-start;
  font-size: calc({11 if mode == 'desktop' else 12.6}px * var(--f-scale));
  line-height: 1.42;
  padding: calc(3px * var(--s-scale)) 0;
}}
.check-sq {{
  width: 12px;
  height: 12px;
  min-width: 12px;
  border: 1.4px solid {primary};
  border-radius: 2px;
  margin-top: 3px;
  background: #FFFFFF;
}}
.pill-row {{
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}}
.pill-chip {{
  font-size: calc(10.2px * var(--f-scale));
  padding: 3px 8px;
  border-radius: 999px;
  background: #FFFFFF;
  border: 1px solid rgba(140, 109, 50, 0.42);
  color: #2E2722;
}}
.svg-diagram-box {{
  background: #FFFFFF;
  border: 1px solid rgba(140, 109, 50, 0.4);
  border-radius: 10px;
  padding: calc(8px * var(--s-scale));
  text-align: center;
}}
.callout-warn {{
  background: #FEF7ED;
  border: 1px solid #C28538;
  border-left: 3.5px solid #B45309;
  border-radius: 0 8px 8px 0;
  padding: calc(8px * var(--s-scale)) 12px;
  font-size: calc({10.6 if mode == 'desktop' else 12}px * var(--f-scale));
  line-height: 1.42;
  color: #4A2C0A;
}}
.spacer {{ flex: 1; }}
"""


def make_page(content_html: str, header_left: str, header_right: str, footer_left: str, page_no: int, total: int, mode: str) -> str:
    cls = "page-content" if mode == "desktop" else "mobile-content"
    return f"""
<section class="pdf-page">
  <div class="page-frame"></div>
  <div class="page-frame-inner"></div>
  <div class="page-header">
    <span>{ru_typo(header_left)}</span>
    <span>{ru_typo(header_right)}</span>
  </div>
  <div class="{cls}">
    {content_html}
  </div>
  <div class="page-footer">
    <span>{ru_typo(footer_left)}</span>
    <span>Стр. {page_no} из {total}</span>
  </div>
</section>
"""


def wrap_doc(pages_html: list[str], title: str, css: str, h_left: str, h_right: str, f_left: str, mode: str) -> str:
    total = len(pages_html)
    rendered = []
    for i, ph in enumerate(pages_html, 1):
        rendered.append(make_page(ph, h_left, h_right, f_left, i, total, mode))
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8"/>
<title>{title}</title>
<style>{css}</style>
</head>
<body>
{''.join(rendered)}
</body>
</html>
"""


def svg_orenburg_tree(fill_blank: bool = True) -> str:
    blank = ".........................." if fill_blank else "уточняется"
    return f"""
<svg viewBox="0 0 680 305" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="ArchivalSans, sans-serif">
  <rect x="0" y="0" width="680" height="305" fill="#FFFEFB" rx="6"/>
  <!-- Gen V -->
  <rect x="20" y="14" width="305" height="58" rx="7" fill="#FAF5EA" stroke="#7A1C1C" stroke-width="1.3" stroke-dasharray="4 3"/>
  <text x="32" y="31" font-size="9" font-weight="700" fill="#8C6D32">V КОЛЕНО • #16</text>
  <text x="32" y="47" font-size="11.5" font-weight="700" fill="#1A1715">Каретников Иван [{blank[:15]}]</text>
  <text x="32" y="61" font-size="9" fill="#4A423B">Дмитриевич (1885) или Евсевиевич?</text>

  <rect x="355" y="14" width="305" height="58" rx="7" fill="#FAF5EA" stroke="#7A1C1C" stroke-width="1.3" stroke-dasharray="4 3"/>
  <text x="367" y="31" font-size="9" font-weight="700" fill="#8C6D32">V КОЛЕНО • #18</text>
  <text x="367" y="47" font-size="11.5" font-weight="700" fill="#1A1715">Анисим [{blank[:18]}]</text>
  <text x="367" y="61" font-size="9" fill="#4A423B">Логинов? Романов? (Отец Агриппины)</text>

  <!-- Lines V -> IV -->
  <path d="M172 72 V98" stroke="#8C6D32" stroke-width="1.5"/>
  <path d="M507 72 V98" stroke="#8C6D32" stroke-width="1.5"/>

  <!-- Gen IV -->
  <rect x="20" y="98" width="305" height="60" rx="7" fill="#FFFFFF" stroke="#7A1C1C" stroke-width="1.6"/>
  <text x="32" y="115" font-size="9" font-weight="700" fill="#7A1C1C">IV КОЛЕНО • #8 • ПРАДЕД</text>
  <text x="32" y="132" font-size="12" font-weight="700" fill="#1A1715">Каретников Григорий Иванович</text>
  <text x="32" y="147" font-size="9" fill="#4A423B">Даты: {blank[:12]} — {blank[:12]}</text>

  <rect x="355" y="98" width="305" height="60" rx="7" fill="#FFFFFF" stroke="#7A1C1C" stroke-width="1.6"/>
  <text x="367" y="115" font-size="9" font-weight="700" fill="#7A1C1C">IV КОЛЕНО • #9 • ПРАБАБУШКА</text>
  <text x="367" y="132" font-size="12" font-weight="700" fill="#1A1715">Агриппина Анисимовна (1905–1991)</text>
  <text x="367" y="147" font-size="9" fill="#4A423B">Девичья фамилия: {blank[:18]}</text>

  <!-- Marriage line -->
  <path d="M325 128 H355" stroke="#7A1C1C" stroke-width="1.8"/>
  <path d="M340 128 V178" stroke="#7A1C1C" stroke-width="1.6"/>
  <path d="M90 178 H590" stroke="#7A1C1C" stroke-width="1.4"/>
  <path d="M90 178 V192 M255 178 V192 M425 178 V192 M590 178 V192" stroke="#7A1C1C" stroke-width="1.4"/>

  <!-- Gen III: 4 brothers -->
  <rect x="14" y="192" width="152" height="58" rx="6" fill="#FFFFFF" stroke="#8C6D32" stroke-width="1.4"/>
  <text x="22" y="207" font-size="8.5" font-weight="700" fill="#8C6D32">#401 • ПЛЕШАНОВО</text>
  <text x="22" y="222" font-size="10.5" font-weight="700" fill="#1A1715">Николай Григор.</text>
  <text x="22" y="236" font-size="8.5" fill="#4A423B">Василий, Валерий, Ольга</text>

  <rect x="179" y="192" width="152" height="58" rx="6" fill="#FFFFFF" stroke="#8C6D32" stroke-width="1.4"/>
  <text x="187" y="207" font-size="8.5" font-weight="700" fill="#8C6D32">#402 • САМАРА (1961)</text>
  <text x="187" y="222" font-size="10.5" font-weight="700" fill="#1A1715">Пётр Григор.</text>
  <text x="187" y="236" font-size="8.5" fill="#4A423B">Даты: ________</text>

  <rect x="349" y="192" width="152" height="58" rx="6" fill="#FAF0EE" stroke="#7A1C1C" stroke-width="2"/>
  <text x="357" y="207" font-size="8.5" font-weight="700" fill="#7A1C1C">#4 • ДЕД • САМАРА</text>
  <text x="357" y="222" font-size="10.5" font-weight="700" fill="#1A1715">Валентин Григор.</text>
  <text x="357" y="236" font-size="8.5" fill="#4A423B">1936/1937 — 2000/2001</text>

  <rect x="514" y="192" width="152" height="58" rx="6" fill="#FFFFFF" stroke="#8C6D32" stroke-width="1.4" stroke-dasharray="3 2"/>
  <text x="522" y="207" font-size="8.5" font-weight="700" fill="#8C6D32">#403 • КЗ / КГ</text>
  <text x="522" y="222" font-size="10.5" font-weight="700" fill="#1A1715">Иван Григор.</text>
  <text x="522" y="236" font-size="8.5" fill="#4A423B">Чалдовар? ________</text>

  <!-- Line to II & I -->
  <path d="M425 250 V264" stroke="#7A1C1C" stroke-width="1.6"/>
  <rect x="275" y="264" width="300" height="32" rx="6" fill="#7A1C1C"/>
  <text x="425" y="284" text-anchor="middle" font-size="10.5" font-weight="700" fill="#FFFFFF">Иван (1969–2025) → Дмитрий (р. 1994, г. Самара)</text>
</svg>"""


def svg_penza_tree(fill_blank: bool = True) -> str:
    dash = "____________" if fill_blank else "уточняется"
    return f"""
<svg viewBox="0 0 680 320" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="ArchivalSans, sans-serif">
  <rect x="0" y="0" width="680" height="320" fill="#FFFEFB" rx="6"/>
  <!-- Gen V -->
  <rect x="14" y="12" width="156" height="58" rx="6" fill="#F2F8F5" stroke="#146C43" stroke-width="1.3" stroke-dasharray="4 3"/>
  <text x="22" y="27" font-size="8.3" font-weight="700" fill="#146C43">V • #24 • ЗУБКОВЫ</text>
  <text x="22" y="42" font-size="10" font-weight="700" fill="#1A1715">Отец Василия</text>
  <text x="22" y="56" font-size="8.3" fill="#4A423B">Фёдор? Степан? Иван?</text>

  <rect x="180" y="12" width="158" height="58" rx="6" fill="#EDF2F8" stroke="#1E3A5F" stroke-width="1.3"/>
  <text x="188" y="27" font-size="8.3" font-weight="700" fill="#1E3A5F">V • #26–#27 • САБАНОВЫ</text>
  <text x="188" y="42" font-size="9.7" font-weight="700" fill="#1A1715">Осип + Матрёна (105 лет)</text>
  <text x="188" y="56" font-size="8.1" fill="#4A423B">Никитович? ~1876–1981</text>

  <rect x="348" y="12" width="156" height="58" rx="6" fill="#EEF4FD" stroke="#1D4ED8" stroke-width="1.3"/>
  <text x="356" y="27" font-size="8.3" font-weight="700" fill="#1D4ED8">V • #28–#29 • КУМАНИНЫ</text>
  <text x="356" y="42" font-size="9.7" font-weight="700" fill="#1A1715">Степан + Алёна (повитуха)</text>
  <text x="356" y="56" font-size="8.1" fill="#4A423B">Отч.: {dash[:10]}</text>

  <rect x="514" y="12" width="152" height="58" rx="6" fill="#EEF4FD" stroke="#1D4ED8" stroke-width="1.3" stroke-dasharray="4 3"/>
  <text x="522" y="27" font-size="8.3" font-weight="700" fill="#1D4ED8">V • #30 • СТ. ШУСТРУЙ</text>
  <text x="522" y="42" font-size="10" font-weight="700" fill="#1A1715">Григорий [{dash[:8]}]</text>
  <text x="522" y="56" font-size="8.1" fill="#4A423B">Отец бабушки Дуни</text>

  <!-- Lines V -> IV -->
  <path d="M92 70 V98 M259 70 V98 M426 70 V98 M590 70 V98" stroke="#8C6D32" stroke-width="1.3"/>

  <!-- Gen IV -->
  <rect x="14" y="98" width="156" height="60" rx="6" fill="#FFFFFF" stroke="#146C43" stroke-width="1.6"/>
  <text x="22" y="113" font-size="8.3" font-weight="700" fill="#146C43">IV • #12 • ПРАДЕД</text>
  <text x="22" y="129" font-size="10.4" font-weight="700" fill="#1A1715">Зубков Василий</text>
  <text x="22" y="144" font-size="8.3" fill="#4A423B">Отч.: {dash[:10]}</text>

  <rect x="180" y="98" width="158" height="60" rx="6" fill="#FFFFFF" stroke="#1E3A5F" stroke-width="1.6"/>
  <text x="188" y="113" font-size="8.3" font-weight="700" fill="#1E3A5F">IV • #13 • ПРАБАБУШКА</text>
  <text x="188" y="129" font-size="10.1" font-weight="700" fill="#1A1715">Сабанова Анна Осип.</text>
  <text x="188" y="144" font-size="8.3" fill="#4A423B">«бабушка Анютка»</text>

  <rect x="348" y="98" width="156" height="60" rx="6" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="1.6"/>
  <text x="356" y="113" font-size="8.3" font-weight="700" fill="#1D4ED8">IV • #14 • ПРАДЕД</text>
  <text x="356" y="129" font-size="10.1" font-weight="700" fill="#1A1715">Куманин Сергей Степ.</text>
  <text x="356" y="144" font-size="8.3" fill="#4A423B">6 детей в семье</text>

  <rect x="514" y="98" width="152" height="60" rx="6" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="1.6"/>
  <text x="522" y="113" font-size="8.3" font-weight="700" fill="#1D4ED8">IV • #15 • ПРАБАБУШКА</text>
  <text x="522" y="129" font-size="10.1" font-weight="700" fill="#1A1715">Евдокия Григорьевна</text>
  <text x="522" y="144" font-size="8.3" fill="#4A423B">Дев.: {dash[:10]}</text>

  <!-- Marriages IV -> III -->
  <path d="M170 128 H180 M175 128 V186" stroke="#146C43" stroke-width="1.6"/>
  <path d="M504 128 H514 M509 128 V186" stroke="#1D4ED8" stroke-width="1.6"/>

  <!-- Gen III -->
  <rect x="56" y="186" width="238" height="58" rx="7" fill="#EDF7F1" stroke="#146C43" stroke-width="2"/>
  <text x="68" y="203" font-size="8.5" font-weight="700" fill="#146C43">III • #6 • ДЕД (СВЯЗЬ 40-ГО ДНЯ)</text>
  <text x="68" y="220" font-size="11.5" font-weight="700" fill="#1A1715">Зубков Владимир Васильевич</text>
  <text x="68" y="234" font-size="9" fill="#4A423B">04.03.1943 — 04.07.1981 (38 лет)</text>

  <rect x="382" y="186" width="246" height="58" rx="7" fill="#EEF4FD" stroke="#1D4ED8" stroke-width="2"/>
  <text x="394" y="203" font-size="8.5" font-weight="700" fill="#1D4ED8">III • #7 • БАБУШКА (СЁСТРЫ ЗИНА, ТОНЯ)</text>
  <text x="394" y="220" font-size="11.2" font-weight="700" fill="#1A1715">Зубкова (Куманина) Валентина</text>
  <text x="394" y="234" font-size="9" fill="#4A423B">09.04.1942 — 07.03.1986 (43 года)</text>

  <path d="M294 215 H382 M338 215 V266" stroke="#8C6D32" stroke-width="1.8"/>
  <rect x="135" y="266" width="410" height="40" rx="7" fill="#146C43"/>
  <text x="340" y="284" text-anchor="middle" font-size="10.8" font-weight="700" fill="#FFFFFF">Светлана (р. 19.06.1969, Самара) и Владимир (Москва)</text>
  <text x="340" y="298" text-anchor="middle" font-size="9" fill="#E6F4EC">→ Дмитрий Иванович Каретников (р. 14.09.1994, г. Самара)</text>
</svg>"""


def md_chapter_to_blocks(md_text: str) -> str:
    """Преобразует очищенную главу в аккуратный HTML для подарочного буклета."""
    out = []
    in_ul = False
    for raw in md_text.splitlines():
        line = raw.strip()
        if not line:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            continue
        if line.startswith("# ") or line.startswith("## "):
            continue
        if line == "---":
            continue
        if line.startswith("> "):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            q = re.sub(r"\*([^*]+)\*", r"\1", line[2:])
            out.append(f'<div class="quote-box">{ru_typo(q)}</div>')
            continue
        if line.startswith("### "):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            title = re.sub(r"^\d+\.\s*", "", line[4:])
            out.append(f'<div class="sec-eyebrow" style="margin-top:6px;">{ru_typo(title)}</div>')
            continue
        if re.match(r"^[-*]\s+", line) or re.match(r"^\d+\.\s+", line):
            if not in_ul:
                out.append('<ul class="body-ul">')
                in_ul = True
            item = re.sub(r"^([-*]|\d+\.)\s+", "", line)
            item = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", item)
            item = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", item)
            item = item.replace("`", "")
            out.append(f"<li>{ru_typo(item)}</li>")
            continue
        if in_ul:
            out.append("</ul>")
            in_ul = False
        p = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", line)
        p = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", p)
        p = p.replace("`", "")
        out.append(f'<p class="body-p">{ru_typo(p)}</p>')
    if in_ul:
        out.append("</ul>")
    return "\n".join(out)


def build_orenburg_folder(font_css: str, mode: str, exp_data: dict, arms_uri: str) -> str:
    css = build_base_css(font_css, mode, "#7A1C1C", "#8C6D32", "#FAF3E8")
    orenburg = exp_data["orenburg"]
    qs = orenburg["questions"]

    p1 = f"""
      <div class="cover-eyebrow">Полевая экспедиционная папка • Декабрь 2026 — Январь 2027</div>
      <div class="cover-ornament"></div>
      <h1 class="cover-title">Оренбург:<br/>Плешаново, Подольск,<br/>Ивановка и Владимировка</h1>
      <p class="cover-sub">{ru_typo('Рабочий комплект для очной встречи с дядей Василием Николаевичем Каретниковым и полевой сверки архивов IV–VI колен')}</p>
      <div class="cover-img-wrap">
        {'<img src="' + arms_uri + '" class="cover-img" alt="Гербовая композиция рода Каретниковых"/>' if arms_uri else ''}
      </div>
      <div class="cover-meta-box">
        <div><span class="cover-meta-lbl">Составитель</span>Дмитрий Иванович Каретников</div>
        <div><span class="cover-meta-lbl">Главный адресат встречи</span>Василий Николаевич Каретников (с. Плешаново)</div>
        <div><span class="cover-meta-lbl">Ключевой архивный фокус</span>#16 Иван, #8 Григорий, #9 Агриппина</div>
        <div><span class="cover-meta-lbl">Дореволюционный уезд</span>Каликинская вол., Оренбургский уезд (исправлено 26.12.2026)</div>
      </div>
      <div class="quote-box" style="text-align:center;">{ru_typo('Внутри: схема ветви под ручку, 7 вопросов, таблица архивных кандидатов, проверенные адреса и зимний маршрут из Самары.')}</div>
    """

    p2 = f"""
      <div class="sec-eyebrow">Схема ветви для заполнения на столе</div>
      <h2 class="sec-title">Род Каретниковых (Оренбуржье → Самара)</h2>
      <p class="body-p">{ru_typo('Разложите этот лист на столе во время разговора: пустые линии позволяют сразу вписать отчества, даты и девичью фамилию прабабушки Агриппины.')}</p>
      <div class="svg-diagram-box">{svg_orenburg_tree(fill_blank=True)}</div>
      <div class="callout-warn">
        <strong>Важная поправка разведки 26.12.2026:</strong> {ru_typo('До 1917 года д. Владимировка (Шаталовка), с. Залесово и с. Ивановка входили в Каликинскую волость Оренбургского уезда Оренбургской губернии (а не Бузулукского уезда Самарской губ. — к Бузулукскому относились меннонитские Плешаново и Подольск). Приход Владимировки — Казанско-Богородицкая церковь с. Ивановка.')}
      </div>
      <div class="card card-accent">
        <div class="card-title">{SVG_ICONS['compass']} Главная исследовательская развилка (#16)</div>
        <div class="card-body">{ru_typo('Ветвь А (Саранск — с. Тепловка): Иван Дмитриевич Каретников (р. 21.02.1885) + Марина Капрова — цепочка уходит к XVIII веку. Ветвь Б (автохтонная Владимировка): Иван Евсевиевич или Кириллович — потомки Евсевия Кирилловича (ок. 1853 г.р., X ревизия 1858 г.).')}</div>
      </div>
      <div class="card">
        <div class="card-title">{SVG_ICONS['shield']} Как пользоваться схемой за столом</div>
        <div class="card-body">{ru_typo('Начните снизу вверх от знакомых имён — Николая, Петра, Валентина и Ивана Григорьевичей. Прямо ручкой впишите даты, места рождения и девичью фамилию прабабушки Агриппины, а на полях отметьте номера фотографий, которые покажет дядя Василий Николаевич.')}</div>
      </div>
    """

    def q_card(i, q):
        return f"""
        <div class="card">
          <div class="card-meta">ВОПРОС {i} • {q['slot_label']} • {q['who']}</div>
          <div class="card-title" style="font-size:calc(12.2px * var(--f-scale));">{ru_typo(q['question'])}</div>
          <div class="card-body"><strong>Подсказка:</strong> {ru_typo(q['hints'])}</div>
          <div class="write-line"></div>
          <div class="write-line"></div>
        </div>"""

    p3 = f"""
      <div class="sec-eyebrow">Опросник для встречи в Плешаново (часть 1)</div>
      <h2 class="sec-title">Ключевые вопросы 1–4</h2>
      {''.join(q_card(i+1, q) for i, q in enumerate(qs[:4]))}
    """

    p4 = f"""
      <div class="sec-eyebrow">Опросник и архивные кандидаты (часть 2)</div>
      <h2 class="sec-title">Вопросы 5–7 и таблица кандидатов</h2>
      {''.join(q_card(i+5, q) for i, q in enumerate(qs[4:]))}
      <table class="tbl">
        <thead><tr><th>Кандидат (д. Владимировка / р-н)</th><th>Дата / Источник</th><th>Статус</th><th>Что проверить</th></tr></thead>
        <tbody>
          <tr><td><strong>Каретников Прокопий Иванович</strong></td><td>р. 07.07.1895, familio.org</td><td><span class="badge">КАНДИДАТ</span></td><td>Не старший ли брат Григория (#8)?</td></tr>
          <tr><td><strong>Каретников Фёдор Иванович</strong></td><td>р. 18.03.1923, infourok.ru</td><td><span class="badge">КАНДИДАТ</span></td><td>Предс. Залесовского с/с, отд. № 6 совхоза им. Свердлова</td></tr>
          <tr><td><strong>Каретников Алексей Маркелович</strong></td><td>р. 1895, ст. л-т, poisk.re</td><td><span class="badge">КАНДИДАТ</span></td><td>Из какого двора д. Владимировка / Ивановки?</td></tr>
          <tr><td><strong>Каретников Лука Мартынович</strong></td><td>1899–05.06.1944, dsvf.ru</td><td><span class="badge">ДОК. ВОВ</span></td><td>50 сд, погиб в Румынии (Поприкань)</td></tr>
          <tr><td><strong>Каретников Дмитрий Иванович</strong></td><td>упом. 1913 г.</td><td><span class="badge">ГИПОТЕЗА</span></td><td>В открытом вебе 0 совпадений — сверить в ОГАОО</td></tr>
        </tbody>
      </table>
    """

    p5 = f"""
      <div class="sec-eyebrow">Логистика, контакты и точки осмотра</div>
      <h2 class="sec-title">Адреса, храмы и зимний маршрут</h2>
      <div class="grid-2">
        <div class="card card-accent">
          <div class="card-title">{SVG_ICONS['pin']} Проверенные адреса (исправлено!)</div>
          <ul class="body-ul">
            <li><strong>Архивный отдел администрации:</strong> с. Плешаново, проспект Гагарина, д. 24. Тел.: 8 (35345) 3-15-84. Email: arhiv_gvardia@mail.ru</li>
            <li><strong>Отдел ЗАГС:</strong> с. Плешаново, ул. Мира, д. 7. Тел.: 8 (35345) 3-23-13 / 3-25-50</li>
            <li><strong>Подольский краеведческий музей:</strong> с. Подольск, ул. Центральная, 54. Тел.: +7 (35345) 3-71-72 (Пн–Пт 08:30–16:30, обед 12:30–14:30)</li>
            <li><strong>ЦРБ (библиотека):</strong> с. Плешаново, ул. Советская, 2. Тел.: 8 (35345) 3-12-47 (Вс 10:00–15:00)</li>
          </ul>
        </div>
        <div class="card card-accent">
          <div class="card-title">{SVG_ICONS['car']} Зимний маршрут из Самары</div>
          <ul class="body-ul">
            <li><strong>Расстояние:</strong> ~265–270 км (зимой закладывать 4,5–5,5 ч).</li>
            <li><strong>Дорога:</strong> прямой путь через Грачёвку (возможны перемёты); спокойнее — через Бузулук.</li>
            <li><strong>Топливо:</strong> полный бак в Самаре! В Плешаново — круглосуточная АЗС Башнефть № 56-053 (ул. Липовая, 31/1).</li>
            <li><strong>Кольцо по сёлам (40–60 км):</strong> Плешаново → Подольск (20 км) → Ивановка (13 км) → Залесово (8 км) → Владимировка.</li>
          </ul>
        </div>
      </div>
      <div class="card">
        <div class="card-title">{SVG_ICONS['shield']} Храмы и мемориалы для фотофиксации</div>
        <ul class="body-ul">
          <li><strong>с. Ивановка:</strong> действующий Храм Казанской иконы Божией Матери (пер. Швейный, д. 7) — исторический приход Владимировки! Сфотографировать стенды мемориала ВОВ (1971 г.).</li>
          <li><strong>с. Залесово:</strong> сфотографировать 22 доски мемориала ВОВ (ул. Советская, 1968 г.) — в открытом вебе полного списка фамилий нет!</li>
          <li><strong>с. Плешаново:</strong> Церковь Богоявления Господня (ул. Дружбы, 44/1). Праздничный график конца декабря/января уточнять по телефону заранее.</li>
        </ul>
      </div>
      <div class="card">
        <div class="card-title">{SVG_ICONS['book']} Онлайн-доступы перед выездом</div>
        <div class="card-body">{ru_typo('ЭЧЗ ОГАОО (бесплатно): aoo.orb.ru/ogaoo/ • Описи Ф-173 и Ф-389: archive.orb.ru • Поиск по архивам Яндекса: ya.ru/archive (пройти капчу вручную) • Пошлина ЗАГС 2026: 350 ₽ за архивную справку (в день обращения — напрямую в ЗАГС Самары, ул. Ленинская, 168).')}</div>
      </div>
    """

    p6 = f"""
      <div class="sec-eyebrow">Полевой протокол фиксации</div>
      <h2 class="sec-title">Чек-лист пересъёмки и лист заметок</h2>
      <div class="grid-2">
        <div class="card">
          <div class="card-title">{SVG_ICONS['camera']} Правила фото старого альбома</div>
          <div class="check-item"><div class="check-sq"></div><div>Дневной свет у окна, без вспышки и бликов</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Держать телефон строго параллельно листу</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Обязательно снимать обратную сторону с подписями</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Каждый лист рукописного древа снять целиком и крупно фрагментами</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Снять мемориалы ВОВ в Ивановке и Залесово</div></div>
        </div>
        <div class="card">
          <div class="card-title">{SVG_ICONS['mic']} Запись живой речи</div>
          <div class="check-item"><div class="check-sq"></div><div>Включить диктофон или кнопку «Надиктовать» в портале</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Проговорить в начале дату, место и имена собеседников</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Уточнить, кто из родных хранит письма от Ивана Григорьевича</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Записать телефоны потомков для продолжения переписки</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Вручить подарочный мини-том «Летопись рода Каретниковых»</div></div>
        </div>
      </div>
      <div class="write-box">
        <div class="write-label">Полевые заметки, новые имена, телефоны и даты (заполнить от руки)</div>
        {''.join('<div class="write-line"></div>' for _ in range(14))}
      </div>
    """

    pages = [p1, p2, p3, p4, p5, p6] if mode == "desktop" else [
        p1,
        f'<div class="sec-eyebrow">Схема ветви</div><h2 class="sec-title">Род Каретниковых</h2><p class="body-p">{ru_typo("Покажите схему дяде Василию Николаевичу и уточните пустые поля по #16, #8 и #9.")}</p><div class="svg-diagram-box">{svg_orenburg_tree(True)}</div><div class="callout-warn"><strong>Поправка 26.12.2026:</strong> {ru_typo("Владимировка, Залесово и Ивановка до 1917 г. — Каликинская волость Оренбургского уезда (приход: Казанско-Богородицкая ц. с. Ивановка).")}</div><div class="card card-accent"><div class="card-title">{SVG_ICONS["compass"]} Развилка #16</div><div class="card-body">{ru_typo("Ветвь А (Тепловка Саранского у.): Иван Дмитриевич (1885) + Марина Капрова. Ветвь Б (Владимировка): Иван Евсевиевич или Кириллович.")}</div></div><div class="card"><div class="card-title">Как заполнять</div><div class="card-body">{ru_typo("Начните от имён четырёх братьев (Николай, Пётр, Валентин, Иван), затем поднимитесь к Григорию, Агриппине и Ивану #16.")}</div></div>',
        f'<div class="sec-eyebrow">Опросник • 1 из 3</div><h2 class="sec-title">Вопросы 1–2</h2>{q_card(1, qs[0])}{q_card(2, qs[1])}<div class="card card-accent"><div class="card-title">Подсказка по фамилиям</div><div class="card-body">{ru_typo("Запишите любые упоминания семей Логиновых и Романовых — даже через тёток, крёстных и соседей по улице.")}</div></div>',
        f'<div class="sec-eyebrow">Опросник • 2 из 3</div><h2 class="sec-title">Вопросы 3–4</h2>{q_card(3, qs[2])}{q_card(4, qs[3])}',
        f'<div class="sec-eyebrow">Опросник • 3 из 3</div><h2 class="sec-title">Вопросы 5–7</h2>{q_card(5, qs[4])}{q_card(6, qs[5])}{q_card(7, qs[6])}',
        f'<div class="sec-eyebrow">Архивные кандидаты</div><h2 class="sec-title">Кого назвать в разговоре</h2><div class="card card-accent"><div class="card-title">Прокопий Иванович (р. 07.07.1895)</div><div class="card-body">д. Владимировка, familio.org. Вероятный старший брат Григория (#8)!</div></div><div class="card card-accent"><div class="card-title">Фёдор Иванович (р. 18.03.1923)</div><div class="card-body">Предс. Залесовского с/с, управляющий отд. № 6 совхоза им. Свердлова (infourok.ru).</div></div><div class="card"><div class="card-title">Алексей Маркелович (р. 1895)</div><div class="card-body">Ст. лейтенант, Ивановский р-н (poisk.re).</div></div><div class="card"><div class="card-title">Лука Мартынович (1899–1944)</div><div class="card-body">50 сд, погиб в Румынии (dsvf.ru).</div></div><div class="card"><div class="card-title">Дмитрий Иванович (упом. 1913 г.)</div><div class="card-body">В открытом вебе 0 совпадений — сверить в ОГАОО.</div></div><div class="callout-warn">{ru_typo("Помните правило архивов: до метрической или семейной сверки все находки держим в статусе «кандидат».")}</div>',
        f'<div class="sec-eyebrow">Контакты района</div><h2 class="sec-title">Проверенные адреса</h2><div class="card card-accent"><div class="card-title">Архивный отдел администрации</div><div class="card-body">с. Плешаново, проспект Гагарина, д. 24<br/>Тел.: 8 (35345) 3-15-84<br/>Email: arhiv_gvardia@mail.ru<br/>Пн–Пт 09:00–18:00 (обед 13:00–14:00)</div></div><div class="card card-accent"><div class="card-title">Отдел ЗАГС</div><div class="card-body">с. Плешаново, ул. Мира, д. 7<br/>Тел.: 8 (35345) 3-23-13 / 3-25-50</div></div><div class="card"><div class="card-title">Подольский краеведческий музей</div><div class="card-body">с. Подольск, ул. Центральная, 54<br/>Тел.: +7 (35345) 3-71-72 (Пн–Пт 08:30–16:30, обед 12:30–14:30)</div></div><div class="card"><div class="card-title">Библиотека (ЦРБ)</div><div class="card-body">с. Плешаново, ул. Советская, 2<br/>Тел.: 8 (35345) 3-12-47 (Вс 10:00–15:00)</div></div><div class="callout-warn">{ru_typo("Праздничный график конца декабря и января заранее уточняйте по телефону!")}</div><div class="card"><div class="card-title">Школьный музей (Плешаново)</div><div class="card-body">СОШ № 1, ул. Ленина, 121 (уточнить визит заранее).</div></div>',
        f'<div class="sec-eyebrow">Зимний маршрут</div><h2 class="sec-title">Дорога и храмы</h2><div class="card card-accent"><div class="card-title">{SVG_ICONS["car"]} Самара → Плешаново</div><div class="card-body">~265–270 км (зимой 4,5–5,5 ч). Через Грачёвку возможны перемёты; безопаснее через Бузулук. Полный бак в Самаре! В Плешаново: АЗС Башнефть № 56-053 (ул. Липовая, 31/1).</div></div><div class="card"><div class="card-title">{SVG_ICONS["pin"]} Кольцо по сёлам (40–60 км)</div><div class="card-body">Плешаново → Подольск (20 км) → Ивановка (13 км) → Залесово (8 км) → Владимировка (5–10 км).</div></div><div class="card"><div class="card-title">{SVG_ICONS["shield"]} Храмы и мемориалы</div><div class="card-body">Казанско-Богородицкий храм с. Ивановка (пер. Швейный, 7); 22 доски мемориала с. Залесово (ул. Советская); мемориал с. Ивановка (1971 г.).</div></div><div class="card"><div class="card-title">{SVG_ICONS["book"]} Онлайн до выезда</div><div class="card-body">ЭЧЗ ОГАОО (бесплатно): aoo.orb.ru/ogaoo/<br/>Описи: archive.orb.ru<br/>Яндекс.Архивы: ya.ru/archive</div></div><div class="card"><div class="card-title">Безопасность зимой</div><div class="card-body">{ru_typo("Положите термос, тёплую обувь, пауэрбанк и проверьте прогноз на метель перед выездом по степному участку.")}</div></div>',
        f'<div class="sec-eyebrow">Памятка в карман</div><h2 class="sec-title">Чек-лист на встречу</h2><div class="card"><div class="check-item"><div class="check-sq"></div><div>Сфотографировать все листы древа целиком и фрагментами</div></div><div class="check-item"><div class="check-sq"></div><div>Снимать обратные стороны старых фото с подписями</div></div><div class="check-item"><div class="check-sq"></div><div>Записать голосовые ответы на вопросы 1–7</div></div><div class="check-item"><div class="check-sq"></div><div>Снять мемориалы ВОВ в Ивановке и Залесово</div></div><div class="check-item"><div class="check-sq"></div><div>Вручить подарочный буклет семье</div></div><div class="check-item"><div class="check-sq"></div><div>Онлайн: ya.ru/archive и aoo.orb.ru/ogaoo/</div></div></div><div class="write-box"><div class="write-label">Быстрые заметки</div>{"".join("<div class=\"write-line\"></div>" for _ in range(11))}</div>',
    ]

    return wrap_doc(
        pages,
        "Полевая папка: Оренбург и Плешаново",
        css,
        "Полевая папка • Оренбург",
        "Декабрь 2026 — Январь 2027",
        "Семейный архив Каретниковых • Для личной поездки",
        mode,
    )


def build_penza_folder(font_css: str, mode: str, exp_data: dict, kumanin_uri: str) -> str:
    css = build_base_css(font_css, mode, "#146C43", "#8C6D32", "#EDF5F0")
    penza = exp_data["penza"]
    qs = penza["questions"]

    p1 = f"""
      <div class="cover-eyebrow">Полевая экспедиционная папка • Декабрь 2026 — Январь 2027</div>
      <div class="cover-ornament"></div>
      <h1 class="cover-title">Пенза:<br/>Нижний Ломов,<br/>Новый и Старый Шуструй</h1>
      <p class="cover-sub">{ru_typo('Рабочий комплект для поездки к бабушкам Зинаиде Сергеевне и Антонине Сергеевне Куманиным и семье Дмитрия Котельникова')}</p>
      <div class="cover-img-wrap">
        {'<img src="' + kumanin_uri + '" class="cover-img" alt="Архивный герб Куманиных (иллюстративный мотив)"/>' if kumanin_uri else ''}
      </div>
      <div class="cover-meta-box">
        <div><span class="cover-meta-lbl">Составитель</span>Дмитрий Иванович Каретников</div>
        <div><span class="cover-meta-lbl">Главные адресаты</span>Зинаида (#701), Антонина (#702), Дмитрий Котельников</div>
        <div><span class="cover-meta-lbl">Ключевые пробелы</span>#12 Василий, #15 Евдокия, #26 Осип, #28–#29</div>
        <div><span class="cover-meta-lbl">Прорыв разведки 26.12.2026</span>Сабанов Осип Никитович в переписи 1917 г.!</div>
      </div>
      <div class="quote-box" style="text-align:center;">{ru_typo('Внутри: схема трёх родов под ручку, 6 золотых вопросов, шпаргалка фамилий Старого Шуструя, проверенные контакты и зимний маршрут по М-5.')}</div>
    """

    p2 = f"""
      <div class="sec-eyebrow">Схема ветви для заполнения на столе</div>
      <h2 class="sec-title">Роды Зубковых, Сабановых и Куманиных</h2>
      <p class="body-p">{ru_typo('Покажите этот лист бабушкам: на схеме хорошо видно, где именно не хватает отчества, девичьей фамилии или года рождения.')}</p>
      <div class="svg-diagram-box">{svg_penza_tree(fill_blank=True)}</div>
      <div class="callout-warn">
        <strong>Два главных открытия разведки 26.12.2026:</strong> {ru_typo('1) В выписках из переписи 1917 г. (ГАПО Ф. 158 Оп. 3 Д. 4014) по Новому Шуструю прямо записан Сабанов Осип Никитович (проверить против гипотезы «Осип Иванович»). 2) В с. Старый Шуструй стояла Михайло-Архангельская церковь (1805–1815 гг., руины ещё НЕ сфотографированы на sobory.ru!).')}
      </div>
      <div class="card card-accent">
        <div class="card-title">{SVG_ICONS['book']} Шпаргалка фамилий с. Старый Шуструй (для #15 Евдокии Григорьевны)</div>
        <div class="pill-row">
          <span class="pill-chip"><strong>Котельниковы</strong> (много дворов в 1917!)</span>
          <span class="pill-chip">Лыковы</span>
          <span class="pill-chip">Рязанцевы</span>
          <span class="pill-chip">Каурцевы</span>
          <span class="pill-chip">Чепурновы</span>
          <span class="pill-chip">Сустатовы (XVII в.)</span>
          <span class="pill-chip">Мещериновы (XVII в.)</span>
          <span class="pill-chip">Григоровы (XVII в.)</span>
          <span class="pill-chip">Стяшковы (XVII в.)</span>
        </div>
      </div>
      <div class="card">
        <div class="card-title">{SVG_ICONS['shield']} Порядок беседы за чаем</div>
        <div class="card-body">{ru_typo('Сначала подарите новогодний буклет и покажите схему — старшему поколению приятно увидеть уже собранные имена. Затем мягко пройдите по 6 вопросам, записывая ответы прямо на карточках или на диктофон.')}</div>
      </div>
    """

    def q_card(i, q):
        return f"""
        <div class="card">
          <div class="card-meta">ВОПРОС {i} • {q['slot_label']} • {q['who']}</div>
          <div class="card-title" style="font-size:calc(12px * var(--f-scale));">{ru_typo(q['question'])}</div>
          <div class="card-body"><strong>Подсказка:</strong> {ru_typo(q['hints'])}</div>
          <div class="write-line"></div>
          <div class="write-line"></div>
        </div>"""

    p3 = f"""
      <div class="sec-eyebrow">Опросник в Новом Шуструе (часть 1)</div>
      <h2 class="sec-title">Золотые вопросы 1–3</h2>
      {''.join(q_card(i+1, q) for i, q in enumerate(qs[:3]))}
      <div class="card card-accent">
        <div class="card-title">Обратите внимание на совпадение фамилии Котельниковых</div>
        <div class="card-body">{ru_typo('Котельниковы — крупнейший коренной род с. Старый Шуструй в 1917 г., и именно фамилию Котельникова носит в замужестве Зинаида Сергеевна (#701). Обязательно спросить, было ли давнее родство по материнской линии Евдокии Григорьевны!')}</div>
      </div>
    """

    p4 = f"""
      <div class="sec-eyebrow">Опросник и архивные кандидаты (часть 2)</div>
      <h2 class="sec-title">Вопросы 4–6 и кандидаты</h2>
      {''.join(q_card(i+4, q) for i, q in enumerate(qs[3:]))}
      <table class="tbl">
        <thead><tr><th>Кандидат (Новый Шуструй)</th><th>Источник / Даты</th><th>Статус</th><th>Что проверить</th></tr></thead>
        <tbody>
          <tr><td><strong>Зубков Василий Фёдорович</strong></td><td>ГАПО Д. 4014, двор № 1</td><td><span class="badge">92/100</span></td><td>Сын Фёдора Петровича и Вассы Сабановой</td></tr>
          <tr><td><strong>Зубков Василий Иванович</strong></td><td>ЦАМО, р. 1907 г.</td><td><span class="badge">88/100</span></td><td>Возраст 36 лет к рождению деда (1943)</td></tr>
          <tr><td><strong>Зубков Василий Степанович</strong></td><td>ГАПО Д. 4014, двор № 10/22</td><td><span class="badge">86/100</span></td><td>Ветвь Степана Ефимовича</td></tr>
          <tr><td><strong>Зубков Алексей Васильевич</strong></td><td>1924–1993, moypolk.ru</td><td><span class="badge">НОВЫЙ</span></td><td>Не старший ли брат деда Владимира?</td></tr>
          <tr><td><strong>Сабанов Осип Никитович</strong></td><td>ГАПО Д. 4014, vgd.ru</td><td><span class="badge">ПРОРЫВ</span></td><td>Проверить как #26 (против «Осип Иванович»)</td></tr>
          <tr><td><strong>Зубков-Шуструйский Вас. Ник.</strong></td><td>1893–1938, дьякон, Самара</td><td><span class="badge">ГИПОТЕЗА</span></td><td>openlist.wiki, связь Шуструй ↔ Куйбышев</td></tr>
        </tbody>
      </table>
    """

    p5 = f"""
      <div class="sec-eyebrow">Логистика, контакты и ЗАГС</div>
      <h2 class="sec-title">Адреса Нижнего Ломова и маршрут</h2>
      <div class="grid-2">
        <div class="card card-accent">
          <div class="card-title">{SVG_ICONS['pin']} Проверенные адреса (исправлено!)</div>
          <ul class="body-ul">
            <li><strong>Архивный отдел и ЗАГС (одно здание):</strong> г. Нижний Ломов, ул. Розы Люксембург, д. 16</li>
            <li><strong>Архив:</strong> 8 (84154) 4-50-53; nlomovarchiv@yandex.ru</li>
            <li><strong>ЗАГС:</strong> +7 (84154) 4-39-57, 2-11-53 (Вт–Сб)</li>
            <li><strong>Краеведческий музей:</strong> ул. Московская, 59; +7 (84154) 4-46-56 (Вт–Пт 09–17, Сб 09–16, Вс 09–14, Пн вых.)</li>
            <li><strong>ГАПО (Пенза):</strong> arhivpnz.ru; УЭЧЗ ais.arhivpnz.ru (96 ₽/сут., 672 ₽/нед.)</li>
          </ul>
        </div>
        <div class="card card-accent">
          <div class="card-title">{SVG_ICONS['car']} Зимний маршрут по М-5 «Урал»</div>
          <ul class="body-ul">
            <li><strong>Самара → Нижний Ломов:</strong> 525–530 км (зимой 8–9,5 ч с фурами на подъёмах).</li>
            <li><strong>Опорные точки:</strong> Сызрань (~175 км) → обход Пензы (~405 км) → Нижний Ломов (~525 км).</li>
            <li><strong>Финальный отрезок:</strong> Новый Шуструй ~20–25 км от Нижнего Ломова; Старый Шуструй ещё ~1 км.</li>
            <li><strong>АЗС:</strong> Роснефть, Татнефть, Лукойл, Газпром нефть. Экстренный номер: 112.</li>
          </ul>
        </div>
      </div>
      <div class="card">
        <div class="card-title">{SVG_ICONS['shield']} Храмы для осмотра и фотофиксации</div>
        <ul class="body-ul">
          <li><strong>с. Новый Шуструй:</strong> здание каменной Никольской церкви (1885–1889 гг., закрыта в 1930–1934 гг., сохранилось) — именно здесь служил прапрадед Осип Сабанов (#26).</li>
          <li><strong>с. Старый Шуструй:</strong> руины Михайло-Архангельской (Архангельской) церкви (1805–1815 гг., приделы Вознесения и свт. Николая). На sobory.ru до сих пор числится <strong>несфотографированной</strong>!</li>
        </ul>
      </div>
      <div class="callout-warn">
        <strong>До поездки (28–30 декабря, напрямую в ЗАГС Самары, ул. Ленинская, 168):</strong> {ru_typo('заказать справку о смерти ф. № 12 с «иными сведениями» на 105-летнюю Матрёну Кузьминичну Сабанову (окно 15.05–05.06.1981) и ф. № 1/4 о рождении Владимира Васильевича Зубкова (04.03.1943). Госпошлина в 2026 г. — 350 ₽ за справку!')}
      </div>
      <div class="card">
        <div class="card-title">{SVG_ICONS['book']} Что взять из документов для ЗАГС</div>
        <div class="card-body">{ru_typo('Паспорт Дмитрия Ивановича, свидетельство о рождении (14.09.1994), свидетельство о рождении Светланы Владимировны (19.06.1969), свидетельство о браке родителей. Для получения в день обращения — идти именно в отдел ЗАГС, а не в МФЦ (в МФЦ срок до 5–6 рабочих дней).')}</div>
      </div>
    """

    p6 = f"""
      <div class="sec-eyebrow">Полевой протокол фиксации</div>
      <h2 class="sec-title">Чек-лист поездки и лист заметок</h2>
      <div class="grid-2">
        <div class="card">
          <div class="card-title">{SVG_ICONS['camera']} Что снять и сохранить</div>
          <div class="check-item"><div class="check-sq"></div><div>Старые семейные фото (обязательно с подписями на обороте!)</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Мемориал / обелиск ВОВ в Новом Шуструе (Зубковы, Куманины, Сабановы)</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Здание Никольской церкви в Новом Шуструе</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Руины Михайло-Архангельской церкви в Старом Шуструе</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Записать на диктофон рассказы о повитухе Алёнушке и бабушке Матрёне</div></div>
        </div>
        <div class="card">
          <div class="card-title">{SVG_ICONS['check']} Главные подарки и шаги</div>
          <div class="check-item"><div class="check-sq"></div><div>Вручить подарочный мини-том «Летопись Нового Шуструя»</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Сверить все 6 имён детей Сергея Степановича и Евдокии Григорьевны</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Взять контакт Анны Николаевны Куманиной (Самара)</div></div>
          <div class="check-item"><div class="check-sq"></div><div>По желанию — предложить аутосомный ДНК-тест сёстрам Куманиным</div></div>
          <div class="check-item"><div class="check-sq"></div><div>Отправить письмо в архив: nlomovarchiv@yandex.ru</div></div>
        </div>
      </div>
      <div class="write-box">
        <div class="write-label">Полевые заметки, новые имена, даты и фамилии (заполнить от руки)</div>
        {''.join('<div class="write-line"></div>' for _ in range(14))}
      </div>
    """

    pages = [p1, p2, p3, p4, p5, p6] if mode == "desktop" else [
        p1,
        f'<div class="sec-eyebrow">Схема ветви</div><h2 class="sec-title">Зубковы • Сабановы • Куманины</h2><p class="body-p">{ru_typo("Покажите схему бабушкам: пустые линии легко заполнить прямо в ходе беседы.")}</p><div class="svg-diagram-box">{svg_penza_tree(True)}</div><div class="callout-warn"><strong>Прорыв 26.12.2026:</strong> {ru_typo("В ГАПО Д. 4014 найден Сабанов Осип Никитович. В Старом Шуструе была Михайло-Архангельская церковь (1805–1815).")}</div><div class="card card-accent"><div class="card-title">{SVG_ICONS["shield"]} Коренная загадка #15</div><div class="card-body">{ru_typo("Узнайте девичью фамилию «бабушки Дуни» (Евдокии Григорьевны) из с. Старый Шуструй и кем был её отец Григорий.")}</div></div><div class="card"><div class="card-title">Ориентир по возрасту</div><div class="card-body">{ru_typo("Матрёна Кузьминична Сабанова (~1876–1981) — наш главный мост сразу в XIX век!")}</div></div>',
        f'<div class="sec-eyebrow">Опросник • 1 из 3</div><h2 class="sec-title">Вопросы 1–2</h2>{q_card(1, qs[0])}{q_card(2, qs[1])}',
        f'<div class="sec-eyebrow">Опросник • 2 из 3</div><h2 class="sec-title">Вопросы 3–4</h2>{q_card(3, qs[2])}{q_card(4, qs[3])}',
        f'<div class="sec-eyebrow">Опросник • 3 из 3</div><h2 class="sec-title">Вопросы 5–6</h2>{q_card(5, qs[4])}{q_card(6, qs[5])}',
        f'<div class="sec-eyebrow">Подсказки из архивов</div><h2 class="sec-title">Фамилии и кандидаты</h2><div class="card card-accent"><div class="card-title">Старый Шуструй (для #15)</div><div class="pill-row"><span class="pill-chip"><strong>Котельниковы</strong></span><span class="pill-chip">Лыковы</span><span class="pill-chip">Рязанцевы</span><span class="pill-chip">Каурцевы</span><span class="pill-chip">Чепурновы</span><span class="pill-chip">Сустатовы</span><span class="pill-chip">Мещериновы</span><span class="pill-chip">Григоровы</span><span class="pill-chip">Стяшковы</span></div></div><div class="card"><div class="card-title">Василий Зубков (#12)</div><div class="card-body">1) Василий Фёдорович (92/100)<br/>2) Василий Иванович (1907, 88/100)<br/>3) Василий Степанович (86/100)<br/>4) Алексей Васильевич (1924–1993) — брат деда?</div></div><div class="card"><div class="card-title">Осип Сабанов (#26)</div><div class="card-body">В переписи 1917 г. — Осип Никитович (сверять против Осипа Ивановича). Рядом записан Никита Максимович.</div></div><div class="card"><div class="card-title">Самарский след (гипотеза)</div><div class="card-body">Зубков-Шуструйский Василий Николаевич (1893–1938), дьякон в г. Куйбышеве (openlist.wiki).</div></div><div class="callout-warn">{ru_typo("По фамилии Котельниковы отметьте совпадение с замужней фамилией Зинаиды Сергеевны (#701)! Уточните, есть ли давнее родство с семьёй «бабушки Дуни».")}</div>',
        f'<div class="sec-eyebrow">Контакты</div><h2 class="sec-title">г. Нижний Ломов</h2><div class="card card-accent"><div class="card-title">Архив и ЗАГС (одно здание)</div><div class="card-body">ул. Розы Люксембург, д. 16<br/>Архив: 8 (84154) 4-50-53, nlomovarchiv@yandex.ru<br/>ЗАГС: +7 (84154) 4-39-57, 2-11-53 (Вт–Сб)</div></div><div class="card"><div class="card-title">Краеведческий музей</div><div class="card-body">ул. Московская, 59<br/>+7 (84154) 4-46-56 (Вт–Пт 09–17, Сб 09–16, Вс 09–14, Пн вых.)</div></div><div class="card"><div class="card-title">ГАПО (Пенза) онлайн</div><div class="card-body">arhivpnz.ru • УЭЧЗ ais.arhivpnz.ru<br/>96 ₽/сут., 672 ₽/нед.</div></div><div class="callout-warn">{ru_typo("Госпошлина за справку ЗАГС в 2026 г. — 350 ₽. В день обращения — напрямую в отдел ЗАГС г. Самары (ул. Ленинская, 168).")}</div><div class="card"><div class="card-title">Что взять в ЗАГС</div><div class="card-body">{ru_typo("Паспорт, св-во о рождении (14.09.1994), св-во мамы Светланы (19.06.1969), св-во о браке родителей.")}</div></div>',
        f'<div class="sec-eyebrow">Зимний маршрут</div><h2 class="sec-title">М-5 и храмы Шуструя</h2><div class="card card-accent"><div class="card-title">{SVG_ICONS["car"]} Самара → Новый Шуструй</div><div class="card-body">525–530 км до Нижнего Ломова (зимой 8–9,5 ч). Сызрань ~175 км → обход Пензы ~405 км. До Нового Шуструя ещё 20–25 км, до Старого ~1 км. Экстренный номер: 112.</div></div><div class="card"><div class="card-title">{SVG_ICONS["shield"]} Храмы для фото</div><div class="card-body">Новый Шуструй: здание Никольской церкви (1885–1889, закрыта 1930–1934 гг.).<br/>Старый Шуструй: руины Михайло-Архангельской церкви (1805–1815, не сфотографирована на sobory.ru!).</div></div><div class="card"><div class="card-title">{SVG_ICONS["camera"]} Совет по съёмке</div><div class="card-body">Лучший свет для старых альбомов и фасадов церквей — с 10:00 до 14:30. Всегда снимайте оборот фотографии!</div></div><div class="card"><div class="card-title">Сетевые АЗС и подготовка</div><div class="card-body">Роснефть, Татнефть, Лукойл, Газпром нефть. Зимой закладывайте запас времени из-за фур на подъёмах М-5. В машину: термос, тёплая обувь, зарядка и пауэрбанк.</div></div>',
        f'<div class="sec-eyebrow">Памятка</div><h2 class="sec-title">Чек-лист в Новом Шуструе</h2><div class="card"><div class="check-item"><div class="check-sq"></div><div>Вручить подарочный буклет семье</div></div><div class="check-item"><div class="check-sq"></div><div>Переснять старые фото с подписями на обороте</div></div><div class="check-item"><div class="check-sq"></div><div>Записать на диктофон рассказы бабушек</div></div><div class="check-item"><div class="check-sq"></div><div>Снять мемориал ВОВ и оба храма Шуструя</div></div><div class="check-item"><div class="check-sq"></div><div>Уточнить 6 детей Куманиных и контакты Самары</div></div></div><div class="write-box"><div class="write-label">Быстрые заметки</div>{"".join("<div class=\"write-line\"></div>" for _ in range(11))}</div>',
    ]

    return wrap_doc(
        pages,
        "Полевая папка: Пенза и Новый Шуструй",
        css,
        "Полевая папка • Пенза / Шуструй",
        "Декабрь 2026 — Январь 2027",
        "Семейный архив Каретниковых • Зубковых • Сабановых • Куманиных",
        mode,
    )


def get_chapter_md(vault: dict, cid: str) -> str:
    for c in vault.get("chronicle_chapters", []):
        if c["id"] == cid:
            return c.get("body_md", "")
    return ""


def build_gift_orenburg(font_css: str, vault: dict, arms_uri: str) -> str:
    css = build_base_css(font_css, "desktop", "#7A1C1C", "#8C6D32", "#FAF3E8")
    p1 = f"""
      <div class="cover-eyebrow">Памятное семейное издание • К Новому 2027 году</div>
      <div class="cover-ornament"></div>
      <h1 class="cover-title">Летопись рода<br/>Каретниковых</h1>
      <p class="cover-sub">{ru_typo('Оренбургская степь, Плешаново, Подольск и Самара (XIX–XXI века)')}</p>
      <div class="cover-img-wrap">
        {'<img src="' + arms_uri + '" class="cover-img" alt="Гербовая композиция рода Каретниковых"/>' if arms_uri else ''}
      </div>
      <div class="cover-meta-box">
        <div><span class="cover-meta-lbl">Подарок семье в с. Плешаново и г. Тольятти</span>С глубоким уважением и теплом — родне от Дмитрия Ивановича Каретникова</div>
        <div><span class="cover-meta-lbl">Издание</span>Новогодний выпуск • Декабрь 2026 г.</div>
      </div>
      <div class="quote-box" style="text-align:center;">{ru_typo('«Семья сильна, пока живы имена тех, кто стоял у её истока.»')}</div>
    """
    p2 = f"""
      <div class="sec-eyebrow">Новогоднее обращение</div>
      <h2 class="sec-title">Дорогие родные!</h2>
      <div class="quote-box">{ru_typo('«Семья сильна, пока живы имена тех, кто стоял у её истока. Эту небольшую книгу я собрал в подарок к Новому 2027 году, чтобы память о наших дедах и прадедах оставалась на столе — рядом с семейным альбомом.»')}</div>
      <p class="body-p">{ru_typo('За последний год нам удалось собрать вместе сведения о четырёх линиях нашей большой семьи — оренбургских Каретниковых, кондурчинских Юхиных и пензенских Зубковых, Сабановых и Куманиных. Особое место в этом труде занимает оренбургское гнездо: с. Плешаново, с. Подольск, с. Ивановка и д. Владимировка.')}</p>
      <p class="body-p">{ru_typo('Низкий поклон старшей ветви — семье Николая Григорьевича Каретникова и лично Василию Николаевичу в с. Плешаново, который бережно собирал и хранил наше фамильное древо. Пусть этот новогодний буклет станет началом новой главы: вместе мы допишем недостающие имена, переснимем старые фотографии и передадим эту летопись детям и внукам.')}</p>
      <div class="svg-diagram-box">{svg_orenburg_tree(fill_blank=False)}</div>
      <div class="card card-accent">
        <div class="card-title">Что уже собрано в этой книге</div>
        <div class="card-body">{ru_typo('На страницах далее — главы о прадеде Григории и прабабушке Агриппине, дедушке Валентине Григорьевиче, отце Иване Валентиновиче, оренбургской ветви Николая Григорьевича и живая страница для ваших записей от руки.')}</div>
      </div>
      <p class="body-p" style="text-align:right; font-style:italic; color:#4A423B;">С теплом и уважением,<br/>Дмитрий Иванович Каретников, г. Самара, декабрь 2026 г.</p>
    """
    p3 = f"""
      <div class="sec-eyebrow">Глава VIII–IX • Прадед и прабабушка</div>
      <h2 class="sec-title">Григорий Иванович и Агриппина Анисимовна Каретниковы</h2>
      {md_chapter_to_blocks(get_chapter_md(vault, 'CH08'))}
    """
    p4 = f"""
      <div class="sec-eyebrow">Глава IV • Дедушка</div>
      <h2 class="sec-title">Валентин Григорьевич Каретников (1936/1937 — 2000/2001)</h2>
      {md_chapter_to_blocks(get_chapter_md(vault, 'CH04'))}
    """
    p5 = f"""
      <div class="sec-eyebrow">Глава II • Отец</div>
      <h2 class="sec-title">Иван Валентинович Каретников (03.01.1969 — 05.01.2025)</h2>
      {md_chapter_to_blocks(get_chapter_md(vault, 'CH02'))}
    """
    p6 = f"""
      <div class="sec-eyebrow">Глава C401 • Оренбургская ветвь</div>
      <h2 class="sec-title">Николай Григорьевич Каретников и его семья</h2>
      {md_chapter_to_blocks(get_chapter_md(vault, 'C401_CH'))}
    """
    p7 = f"""
      <div class="sec-eyebrow">Страница истории края</div>
      <h2 class="sec-title">Владимировка, Ивановка, Подольск и Плешаново</h2>
      <p class="body-p">{ru_typo('Наши родовые места на западе Оренбуржья сложились из нескольких исторических волн переселения XIX века. По уточнённым архивным данным, д. Владимировка (Шаталовка тож), с. Залесово и с. Ивановка до 1917 года входили в Каликинскую волость Оренбургского уезда Оренбургской губернии, а соседние Плешаново (осн. 1890) и Подольск (осн. 1891–1892) возникли как переселенческие колонии Бузулукского уезда.')}</p>
      <div class="grid-2">
        <div class="card card-accent">
          <div class="card-title">Два исторических прихода</div>
          <div class="card-body">{ru_typo('Жители д. Владимировки исторически были приписаны к Казанско-Богородицкой церкви с. Ивановка (действует и сегодня). В с. Залесово стояла Михаило-Архангельская церковь (1869 г., перестроена в 1913 г.).')}</div>
        </div>
        <div class="card card-accent">
          <div class="card-title">Братское единство</div>
          <div class="card-body">{ru_typo('Переезд Валентина, Петра и матери Агриппины Анисимовны в Куйбышев в 1961 году разделил ветвь географически, но сохранил тепло между Самарой, Тольятти и Плешаново.')}</div>
        </div>
      </div>
      <div class="card">
        <div class="card-title">Самарские линии рядом с вами</div>
        <ul class="body-ul">
          <li><strong>Потомки Валентина Григорьевича (#4):</strong> сыновья Владимир (скончался), Виталий (сын Андрей, внуки Михаил и Матвей) и Иван (1969–2025; дочь Александра Юрлова и внук Артём, сын Дмитрий).</li>
          <li><strong>Потомки Клавдии Петровны Юхиной (#5):</strong> старший сын Валерий Николаевич Наумов (скончался).</li>
          <li><strong>Онлайн-версия семейного архива:</strong> доступна с телефона и компьютера по семейному паролю (адрес и пароль Дмитрий передаст лично на встрече).</li>
        </ul>
      </div>
      <div class="card card-accent">
        <div class="card-title">Краткая хронология оренбургского узла</div>
        <ul class="body-ul">
          <li><strong>1858 г. (X ревизия):</strong> ранняя фиксация рода Каретниковых в д. Владимировка (Евсевий Кириллович).</li>
          <li><strong>1890–1892 гг.:</strong> основание переселенческих колоний Плешаново и Подольск.</li>
          <li><strong>1961 г.:</strong> переезд Валентина, Петра и матери Агриппины Анисимовны в г. Куйбышев (Самару).</li>
          <li><strong>2026–2027 гг.:</strong> объединение семейных архивов Самары, Плешаново и Тольятти.</li>
        </ul>
      </div>
    """
    p8 = f"""
      <div class="sec-eyebrow">Живая страница книги</div>
      <h2 class="sec-title">Впишите память рода от руки</h2>
      <p class="body-p">{ru_typo('Мы специально оставили эту страницу свободной. Запишите сюда имена, даты, воспоминания о родителях и братьях, домашние истории или названия любимых мест — всё это бережно войдёт в следующее издание Книги Рода.')}</p>
      <div class="write-box">
        <div class="write-label">Кто заполнил (имя, дата): ______________________________________________________</div>
        {''.join('<div class="write-line"></div>' for _ in range(18))}
      </div>
    """
    return wrap_doc(
        [p1, p2, p3, p4, p5, p6, p7, p8],
        "Летопись рода Каретниковых — Подарочный выпуск",
        css,
        "Летопись рода Каретниковых",
        "Новогодний выпуск • 2027",
        "Подарочное семейное издание • Самара — Плешаново",
        "desktop",
    )


def build_gift_penza(font_css: str, vault: dict, kumanin_uri: str) -> str:
    css = build_base_css(font_css, "desktop", "#146C43", "#8C6D32", "#EDF5F0")
    p1 = f"""
      <div class="cover-eyebrow">Памятное семейное издание • К Новому 2027 году</div>
      <div class="cover-ornament"></div>
      <h1 class="cover-title">Летопись<br/>Нового Шуструя</h1>
      <p class="cover-sub">{ru_typo('Роды Зубковых, Куманиных и Сабановых • От Ломовской черты до наших дней')}</p>
      <div class="cover-img-wrap">
        {'<img src="' + kumanin_uri + '" class="cover-img" alt="Архивный герб Куманиных (иллюстративный мотив)"/>' if kumanin_uri else ''}
      </div>
      <div class="cover-meta-box">
        <div><span class="cover-meta-lbl">Подарок дорогим родным в с. Новый Шуструй и г. Нижний Ломов</span>От Светланы Владимировны и Дмитрия Ивановича Каретниковых</div>
        <div><span class="cover-meta-lbl">Издание</span>Новогодний выпуск • Декабрь 2026 г.</div>
      </div>
      <div class="quote-box" style="text-align:center;">{ru_typo('«Семья жива, пока в доме звучат имена тех, кто был до нас.»')}</div>
    """
    p2 = f"""
      <div class="sec-eyebrow">Новогоднее обращение</div>
      <h2 class="sec-title">Дорогие наши родные!</h2>
      <div class="quote-box">{ru_typo('«Новый и Старый Шуструй — это земля удивительной силы: столетние бабушки, добрые повитухи, церковные служители и верные своей земле семьи. Эту книгу мы дарим вам к Новому 2027 году с благодарностью за живую память.»')}</div>
      <p class="body-p">{ru_typo('Благодаря воспоминаниям Светланы Владимировны и теплу нашей пензенской родни мы смогли восстановить имена, даты и судьбы пяти поколений — Зубковых, Сабановых и Куманиных. Особенно дороги нам живые голоса Зинаиды Сергеевны и Антонины Сергеевны, сохранивших память о XIX веке.')}</p>
      <div class="svg-diagram-box">{svg_penza_tree(fill_blank=False)}</div>
      <div class="card card-accent">
        <div class="card-title">Четыре эпохи на одной земле</div>
        <div class="card-body">{ru_typo('Старый Шуструй основан в 1630–1650-е гг., Новый Шуструй впервые упомянут в 1710 г. В переписи 1917 года здесь жили десятки крепких дворов Зубковых, Куманиных и Сабановых.')}</div>
      </div>
      <p class="body-p" style="text-align:right; font-style:italic; color:#4A423B;">С любовью и благодарностью,<br/>Светлана Владимировна и Дмитрий Иванович Каретниковы, г. Самара, декабрь 2026 г.</p>
    """
    p3 = f"""
      <div class="sec-eyebrow">Глава XXVII • 105 лет века</div>
      <h2 class="sec-title">Матрёна Кузьминична Сабанова (~1876 — май 1981)</h2>
      {md_chapter_to_blocks(get_chapter_md(vault, 'CH27'))}
    """
    p4 = f"""
      <div class="sec-eyebrow">Глава XXIX • Бабушка Алёнушка</div>
      <h2 class="sec-title">Алёна (Елена) Куманина — повитуха и целительница</h2>
      {md_chapter_to_blocks(get_chapter_md(vault, 'CH29'))}
    """
    p5 = f"""
      <div class="sec-eyebrow">Глава VI • Дедушка</div>
      <h2 class="sec-title">Владимир Васильевич Зубков (04.03.1943 — 04.07.1981)</h2>
      {md_chapter_to_blocks(get_chapter_md(vault, 'CH06'))}
    """
    p6 = f"""
      <div class="sec-eyebrow">Глава VII • Бабушка</div>
      <h2 class="sec-title">Валентина Сергеевна Зубкова (Куманина, 1942–1986)</h2>
      {md_chapter_to_blocks(get_chapter_md(vault, 'CH07'))}
    """
    p7 = f"""
      <div class="sec-eyebrow">Глава III и глава C701–C702</div>
      <h2 class="sec-title">Светлана, Зинаида и Антонина — хранительницы памяти</h2>
      {md_chapter_to_blocks(get_chapter_md(vault, 'C701_CH'))}
      <div class="card card-accent">
        <div class="card-title">Шуструй в глубине веков (из архивных находок)</div>
        <div class="card-body">{ru_typo('Село Старый Шуструй основано в 1630–1650-е гг. на землях Ломовской засечной черты (стояла каменная Михайло-Архангельская церковь, 1805–1815 гг.). Новый Шуструй впервые упомянут в 1710 году (каменная Никольская церковь построена в 1885–1889 гг.). В XVII веке здесь уже несли службу Куманины, а к переписи 1917 года жили десятки крепких семей Зубковых, Куманиных и Сабановых.')}</div>
      </div>
    """
    p8 = f"""
      <div class="sec-eyebrow">Живая страница книги</div>
      <h2 class="sec-title">Впишите память рода от руки</h2>
      <p class="body-p">{ru_typo('Напишите здесь имена и даты, которые важно сохранить для детей и внуков: отчества старших, девичьи фамилии, воспоминания о доме, о бабушке Матрёне, о бабушке Алёнушке и всех родных Нового и Старого Шуструя.')}</p>
      <div class="write-box">
        <div class="write-label">Кто заполнил (имя, дата): ______________________________________________________</div>
        {''.join('<div class="write-line"></div>' for _ in range(18))}
      </div>
    """
    return wrap_doc(
        [p1, p2, p3, p4, p5, p6, p7, p8],
        "Летопись Нового Шуструя — Подарочный выпуск",
        css,
        "Летопись Нового Шуструя",
        "Новогодний выпуск • 2027",
        "Подарочное семейное издание • Самара — Новый Шуструй",
        "desktop",
    )


async def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    font_css = build_font_css()
    vault = json.loads(VAULT_PATH.read_text(encoding="utf-8"))
    exp_data = vault["expedition_checklists"]

    arms_uri = img_data_uri("public/images/heraldry/group07_master_arms/01_great_coat_of_arms_count_karetnikov_v2_no_unicorn.jpg")
    if not arms_uri:
        # fallback find exact file name
        hits = list((ROOT / "public/images/heraldry/group07_master_arms").glob("01_*v2*.jpg"))
        if hits:
            arms_uri = img_data_uri(str(hits[0].relative_to(ROOT)))
    kumanin_uri = img_data_uri("public/images/heraldry/group05_kumanin/01b_kumanin_coat_of_arms_painted_parchment.jpg")

    jobs = [
        ("01_ORENBURG_EXPEDITION_FOLDER_A4", build_orenburg_folder(font_css, "desktop", exp_data, arms_uri), "desktop"),
        ("01_ORENBURG_EXPEDITION_FOLDER_MOBILE", build_orenburg_folder(font_css, "mobile", exp_data, arms_uri), "mobile"),
        ("02_PENZA_EXPEDITION_FOLDER_A4", build_penza_folder(font_css, "desktop", exp_data, kumanin_uri), "desktop"),
        ("02_PENZA_EXPEDITION_FOLDER_MOBILE", build_penza_folder(font_css, "mobile", exp_data, kumanin_uri), "mobile"),
        ("03_GIFT_BOOKLET_ORENBURG_KARETNIKOVY_A4", build_gift_orenburg(font_css, vault, arms_uri), "desktop"),
        ("04_GIFT_BOOKLET_PENZA_SHUSTRUI_A4", build_gift_penza(font_css, vault, kumanin_uri), "desktop"),
    ]

    summary = []
    for name, html, mode in jobs:
        html_file = HTML_DIR / f"{name}.html"
        pdf_file = OUT_DIR / f"{name}.pdf"
        prev_sub = PREVIEW_DIR / name
        html_file.write_text(html, encoding="utf-8")
        print(f"\n=== Compiling {name} ({mode}) ===")
        rc = await compile_and_audit_pdf(
            str(html_file),
            str(pdf_file),
            mode=mode,
            preview_dir=str(prev_sub),
            expected_bg_rgb=BG_RGB,
        )
        summary.append((name, rc, pdf_file.stat().st_size if pdf_file.exists() else 0))

    print("\n================ PDF BUILD SUMMARY ================")
    for name, rc, sz in summary:
        print(f"  {name}: {'PASS' if rc == 0 else 'WARN/FAIL'} | {sz // 1024} KB")


if __name__ == "__main__":
    asyncio.run(main())
