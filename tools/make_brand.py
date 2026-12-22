#!/usr/bin/env python3
"""Generates the brand assets: hex pattern, favicon, default logo, 4 logo proposals,
the logo showcase page and the default Open Graph image.

    pip install fonttools brotli pillow
    python3 tools/make_brand.py && python3 build.py

Text in the logos is converted to vector paths, so the SVGs need no fonts.
"""
import io
import math
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "src" / "assets" / "fonts"
BRAND = ROOT / "src" / "assets" / "brand"
IMGS = ROOT / "src" / "assets" / "img"
LOGOS = ROOT / "src" / "assets" / "logos"
for d in (BRAND, IMGS, LOGOS):
    d.mkdir(parents=True, exist_ok=True)

INK, INK2, MINT, MINT_D, ORANGE = "#00282d", "#0a4f57", "#4be8c4", "#17b995", "#f5622c"

_cache = {}


def font(name, wght, italic=False):
    key = (name, wght, italic)
    if key not in _cache:
        f = TTFont(FONTS / name)
        f = instancer.instantiateVariableFont(f, {"wght": wght})
        _cache[key] = f
    return _cache[key]


def text_path(fname, wght, text, size, x=0, y=0, tracking=0.0, italic=False):
    """Return (svg path d, advance width) for text laid out on a baseline at (x, y)."""
    f = font(fname, wght, italic)
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    upm = f["head"].unitsPerEm
    s = size / upm
    cx = x
    parts = []
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None:
            continue
        pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}")
        tp = TransformPen(pen, (s, 0, 0, -s, cx, y))
        gs[g].draw(tp)
        parts.append(pen.getCommands())
        cx += hmtx[g][0] * s + tracking * size
    return " ".join(p for p in parts if p), cx - x


def hexagon(cx, cy, r, rot=-90):
    pts = []
    for i in range(6):
        a = math.radians(rot + 60 * i)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return "M" + " L".join(f"{px:.2f} {py:.2f}" for px, py in pts) + " Z"


# ---------------------------------------------------------------- patterns

def hex_pattern():
    r = 24
    w, h = math.sqrt(3) * r, 3 * r
    centers = [(0, 0), (w, 0), (w / 2, 1.5 * r), (0, 3 * r), (w, 3 * r), (-w / 2, 1.5 * r), (w * 1.5, 1.5 * r)]
    d = " ".join(hexagon(cx, cy, r) for cx, cy in centers)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * 6:.2f}" height="{h * 3:.2f}" viewBox="0 0 {w:.2f} {h:.2f}">'
           f'<path d="{d}" fill="none" stroke="{MINT}" stroke-opacity=".18" stroke-width="1.1"/></svg>')
    (IMGS / "hex-pattern.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- logo marks
# Every mark is drawn in a 48x48 box. `c` = dict(text, accent, accent2).

def mark_hexbars(c):
    x = 24
    bars = "".join(f'<rect x="{bx}" y="{by}" width="6" height="{bh}" rx="1.5" fill="{col}"/>'
                   for bx, by, bh, col in ((14.5, 26, 10, c["accent"]), (21, 20, 16, c["accent"]), (27.5, 13.5, 22.5, c["accent2"])))
    return f'<path d="{hexagon(x, 24, 22)}" fill="none" stroke="{c["text"]}" stroke-width="2.6" stroke-linejoin="round"/>{bars}'


def mark_vtile(c):
    return (f'<rect x="1" y="1" width="46" height="46" rx="11" fill="{c["tile"]}"/>'
            f'<path d="M12 14 L22.5 36 L36 11" fill="none" stroke="{c["tile_fg"]}" stroke-width="5.4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M30 11 H36.5 V17.5" fill="none" stroke="{c["accent2"]}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>')


def mark_rings(c):
    return (f'<circle cx="17" cy="24" r="14" fill="{c["accent"]}" fill-opacity=".92"/>'
            f'<circle cx="31" cy="24" r="14" fill="{c["accent2"]}" fill-opacity=".92" style="mix-blend-mode:multiply"/>')


def mark_serif_s(c, ):
    d, wd = text_path("source-serif-4-latin-wght-italic.woff2", 700, "S", 34, 0, 0)
    tx = 24 - wd / 2
    d, wd = text_path("source-serif-4-latin-wght-italic.woff2", 700, "S", 34, tx, 34)
    return (f'<circle cx="24" cy="24" r="22" fill="none" stroke="{c["text"]}" stroke-width="2.2"/>'
            f'<path d="{d}" fill="{c["accent2"]}"/><circle cx="38.500" cy="9.500" r="3" fill="{c["accent"]}"/>')


def wordmark(kind, c):
    """returns (svg fragment, width, subtitle?)"""
    serif, sans = "source-serif-4-latin-wght-normal.woff2", "inter-latin-wght-normal.woff2"
    if kind == 1:
        d, w = text_path(serif, 700, "Sinver", 36, 0, 0, tracking=-0.005)
        sub, sw = text_path(sans, 600, "CONSULTORÍA PROFESIONAL", 8.6, 0, 0, tracking=0.17)
        return d, w, sub, sw
    if kind == 2:
        d, w = text_path(sans, 700, "SINVER", 27, 0, 0, tracking=0.22)
        sub, sw = text_path(sans, 500, "CONSULTORÍA PROFESIONAL", 8.2, 0, 0, tracking=0.2)
        return d, w, sub, sw
    if kind == 3:
        d, w = text_path(sans, 800, "sinver", 36, 0, 0, tracking=-0.03)
        sub, sw = text_path(sans, 500, "consultoría profesional", 9.4, 0, 0, tracking=0.06)
        return d, w, sub, sw
    d, w = text_path("source-serif-4-latin-wght-italic.woff2", 600, "Sinver", 38, 0, 0, tracking=0)
    sub, sw = text_path(sans, 500, "CONSULTORÍA PROFESIONAL", 8.2, 0, 0, tracking=0.18)
    return d, w, sub, sw


def build_logo(kind, variant):
    light = variant == "light"  # light logo = for dark backgrounds
    c = {
        "text": "#ffffff" if light else INK,
        "accent": MINT if light else MINT_D,
        "accent2": ORANGE,
        "tile": MINT if light else INK,
        "tile_fg": INK if light else "#ffffff",
    }
    if kind == 1:
        mark, base = mark_hexbars(c), 31
    elif kind == 2:
        mark, base = mark_vtile(c), 33
        c["accent2"] = ORANGE
    elif kind == 3:
        c["accent"], c["accent2"] = (MINT, ORANGE) if light else (INK2, ORANGE)
        mark, base = mark_rings(c), 33
    else:
        mark, base = mark_serif_s(c), 31
    d, w, sub, sw = wordmark(kind, c)
    gap = 14
    x0 = 48 + gap
    sub_col = "#9fb9bc" if light else "#5b7075"
    word_col = c["text"]
    height = 56
    total_w = x0 + max(w, sw) + 4
    if kind == 3:
        word_y, sub_y = 30, 45
    elif kind == 2:
        word_y, sub_y = 30, 45
    else:
        word_y, sub_y = 32, 46
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w:.1f} {height}" width="{total_w * 40 / height:.0f}" height="40" role="img" aria-label="Sinver">'
           f'<g transform="translate(0 4)">{mark}</g>'
           f'<g transform="translate({x0} {word_y})"><path d="{d}" fill="{word_col}"/></g>'
           f'<g transform="translate({x0} {sub_y})"><path d="{sub}" fill="{sub_col}"/></g></svg>')
    return svg


def favicon():
    c = {"text": MINT, "accent": MINT, "accent2": ORANGE}
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="10" fill="{INK}"/>'
           f'<g transform="translate(24 24) scale(.8) translate(-24 -24)">{mark_rings(c)}</g></svg>')
    (BRAND / "favicon.svg").write_text(svg, encoding="utf-8")


NAMES = {
    1: ("Hexágono · barras ascendentes", "Hex Growth", "Refuerza el motivo de hexágonos del sitio. Las barras sugieren crecimiento financiero y la serif aporta autoridad y cercanía. "),
    2: ("Monograma V · flecha de crecimiento", "V Ascend", "Un azulejo con una V (de Sinver) cuyo trazo derecho se convierte en flecha ascendente. Tipografía sans en mayúsculas espaciadas: más corporativa y tecnológica."),
    3: ("Anillos entrelazados", "Rings", "Dos círculos que se solapan: el cliente y el asesor, trabajando juntos. Minúsculas en sans gruesa: moderno, amable y muy legible en tamaños pequeños. Es la opción por defecto del sitio."),
    4: ("Monograma serif · guiño al logo original", "Serif S", "Una S cursiva dentro de un círculo y un wordmark cursivo que recuerda al logotipo manuscrito actual de Sinver. La más elegante y tradicional."),
}


def main():
    hex_pattern()
    favicon()
    cards = ""
    for k in (1, 2, 3, 4):
        for v in ("light", "dark"):
            (LOGOS / f"logo-option-{k}-{v}.svg").write_text(build_logo(k, v), encoding="utf-8")
        title, short, desc = NAMES[k]
        cards += f"""
    <article class="opt">
      <h2><span>{k}</span> {short}</h2><p class="t">{title}</p>
      <div class="pair">
        <div class="bg dark"><img src="logo-option-{k}-light.svg" alt="Logo {k}, versión para fondo oscuro"></div>
        <div class="bg light"><img src="logo-option-{k}-dark.svg" alt="Logo {k}, versión para fondo claro"></div>
      </div>
      <div class="small">
        <div class="bg dark mini"><img src="logo-option-{k}-light.svg" alt="" height="26"></div>
        <div class="bg light mini"><img src="logo-option-{k}-dark.svg" alt="" height="26"></div>
      </div>
      <p class="d">{desc}</p>
    </article>"""
    page = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Sinver · Propuestas de logotipo</title>
<style>
body{{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:#eef1ef;color:#00282d}}
header{{padding:48px 24px 8px;max-width:1100px;margin:auto}} h1{{font-size:2rem;margin:0 0 8px}} header p{{color:#5b7075;max-width:46em}}
.grid{{max-width:1100px;margin:0 auto;padding:16px 24px 60px;display:grid;grid-template-columns:repeat(auto-fit,minmax(480px,1fr));gap:24px}}
.opt{{background:#fff;border-radius:18px;padding:24px;border:1px solid #dfe5e3}} .opt h2{{margin:0;font-size:1.3rem;display:flex;gap:10px;align-items:center}}
.opt h2 span{{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:#00282d;color:#4be8c4;font-size:.9rem}}
.t{{color:#5b7075;margin:.3em 0 1em}} .pair{{display:grid;grid-template-columns:1fr 1fr;gap:10px}} .bg{{display:grid;place-items:center;border-radius:12px;padding:30px 12px}}
.bg.dark{{background:#00282d}} .bg.light{{background:#f6f7f4;border:1px solid #dfe5e3}} .bg img{{max-width:100%;height:auto;max-height:64px}}
.small{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px}} .mini{{padding:14px}} .mini img{{height:26px;width:auto}} .d{{margin:14px 0 0;color:#335;line-height:1.55;font-size:.95rem}}
@media(max-width:560px){{.grid{{grid-template-columns:1fr}}.pair,.small{{grid-template-columns:1fr}}}}
</style></head><body>
<header><h1>Sinver · Propuestas de logotipo</h1>
<p>Cuatro conceptos para una consultoría de servicios financieros. Cada uno incluye versión para fondo oscuro y para fondo claro, y su tamaño reducido. Todos son vectoriales (SVG) y el texto está convertido a trazados.</p></header>
<section class="grid">{cards}
</section></body></html>"""
    (LOGOS / "index.html").write_text(page, encoding="utf-8")

    # default logo = option 3 (Rings)
    (BRAND / "logo-light.svg").write_text(build_logo(3, "light"), encoding="utf-8")
    (BRAND / "logo-dark.svg").write_text(build_logo(3, "dark"), encoding="utf-8")
    og_image()
    print("brand assets generated")


def og_image():
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)
    r = 46
    w, h = math.sqrt(3) * r, 1.5 * r
    for row in range(-1, int(H / h) + 2):
        for col in range(-1, int(W / w) + 2):
            cx = col * w + (w / 2 if row % 2 else 0)
            cy = row * h
            pts = [(cx + r * math.cos(math.radians(-90 + 60 * i)), cy + r * math.sin(math.radians(-90 + 60 * i))) for i in range(6)]
            if cx > W * .38:
                d.polygon(pts, outline=(18, 78, 84))
    f = font("source-serif-4-latin-wght-normal.woff2", 700)
    buf = io.BytesIO()
    f.save(buf)
    buf.seek(0)
    big = ImageFont.truetype(buf, 84)
    f2 = font("inter-latin-wght-normal.woff2", 500)
    buf2 = io.BytesIO()
    f2.save(buf2)
    buf2.seek(0)
    small = ImageFont.truetype(buf2, 30)
    d.text((80, 190), "Sinver", font=ImageFont.truetype(io.BytesIO(buf.getvalue()), 150), fill=(255, 255, 255))
    d.text((84, 370), "Gestoría y asesoría en Sevilla", font=ImageFont.truetype(io.BytesIO(buf.getvalue()), 56), fill=(75, 232, 196))
    d.text((84, 450), "Te ayudamos a tomar la mejor decisión", font=small, fill=(210, 226, 224))
    d.rectangle((84, 520, 204, 526), fill=(245, 98, 44))
    im.save(IMGS / "og-default.jpg", quality=88)


if __name__ == "__main__":
    main()
