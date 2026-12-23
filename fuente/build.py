"""Genera index.html (un solo archivo) con carta.json y plantilla.html. Uso: python3 build.py"""
import base64, json, math, re, unicodedata
from html import escape as e
from pathlib import Path
from urllib.parse import quote

D = Path(__file__).parent
carta = json.loads((D / "carta.json").read_text("utf-8"))
URL = "https://987348-debug.github.io/carta-debug.github.io/"  # dirección pública; el QR apunta aquí
IG = "https://www.instagram.com/barrestauratemonasterioderueda/"
MAPA = "https://www.google.com/maps/search/?api=1&query=" + quote("Bar Restaurante Monasterio de Rueda, Calle Joaquín Costa 17, 50780 Sástago")

# (días en español, en inglés, días según schema.org, turnos). Un cierre tras medianoche se escribe tal cual.
HORARIO = [
    ("Lunes a jueves", "Monday to Thursday", ["Monday", "Tuesday", "Wednesday", "Thursday"], [("7:00", "16:00"), ("18:30", "22:00")]),
    ("Viernes", "Friday", ["Friday"], [("7:00", "0:00")]),
    ("Sábado", "Saturday", ["Saturday"], [("8:00", "2:00")]),
    ("Domingo", "Sunday", ["Sunday"], [("8:00", "22:00")]),
]

def data(f, tipo):
    p = D / f
    return f"data:{tipo};base64," + base64.b64encode(p.read_bytes()).decode()


def slug(s):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def tr(es, en, tag="span", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-en="{e(en)}">{e(es)}</{tag}>'


icono = lambda d: f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true">{d}</svg>'


def plato(s, p):
    num = f'<span class="num">{p["num"]}</span>' if "num" in p else ""
    precio = f'<span class="dots"></span><span class="pr">{p["p"]} €</span>' if "p" in p else ""
    h = f'<h3>{num}{tr(p["n"], p["n_en"])}{precio}</h3>'
    if "d" in p:
        h += tr(p["d"], p["d_en"], "p")
    for es, c, en in p.get("v", []):
        h += f'<p class="var">{tr(es, en)}<span class="dots"></span><span class="pr">{c} €</span></p>'
    foto = f'<img src="{data("fotos/mini/" + p["foto"], "image/webp")}" width="96" height="64" alt="{e(p["n"])}">' if "foto" in p else ""
    return f'<li id="{s["id"]}-{slug(p["n"])}"{" class=con-foto" if foto else ""}>{h}{foto}</li>'


def roseton():
    """Rosetón visto desde dentro: piedra oscura y vidrio iluminado. El centro repite el motivo del logo."""
    pt = lambda r, a: f"{r * math.sin(a):.1f} {-r * math.cos(a):.1f}"
    N, o = 16, []
    o.append('<circle r="498" fill="#0b5355"/>')
    for r, c, w in [(494, "#4fa39e", 2), (480, "#07393b", 10), (472, "#4fa39e", 1.5), (402, "#4fa39e", 1.5)]:
        o.append(f'<circle r="{r}" fill="none" stroke="{c}" stroke-width="{w}"/>')
    # anillo exterior de cuadrifolios
    for i in range(32):
        a = math.tau * (i + .5) / 32
        hojas = "".join(f'<circle cx="{13 * math.cos(b):.1f}" cy="{13 * math.sin(b):.1f}" r="14"/>' for b in (0, math.pi / 2, math.pi, 3 * math.pi / 2))
        x, y = pt(437, a).split()
        g = f'transform="translate({x} {y}) rotate({math.degrees(a):.2f})"'
        o.append(f'<g {g} fill="#58aaa4" stroke="#58aaa4" stroke-width="3">{hojas}</g><g {g} fill="{["#17908b", "#0f7a79"][i % 2]}">{hojas}</g>')
    # luces radiales con arco de medio punto y arco lobulado interior
    for i in range(N):
        a0, a1 = math.tau * i / N, math.tau * (i + 1) / N
        def luz(w, r1, r2):
            d1, d2 = math.asin(w / r1), math.asin(w / r2)
            R = r2 * math.sin((a1 - a0) / 2 - d2)
            return f'M{pt(r1, a0 + d1)}L{pt(r2, a0 + d2)}A{R:.1f} {R:.1f} 0 0 1 {pt(r2, a1 - d2)}L{pt(r1, a1 - d1)}A{r1} {r1} 0 0 0 {pt(r1, a0 + d1)}z'
        o.append(f'<path d="{luz(7, 186, 332)}" fill="url(#v)" stroke="#6fbab4" stroke-width="2.500"/>')
        m = (a0 + a1) / 2
        o.append(f'<path d="M{pt(186, m)}L{pt(296, m)}" stroke="#0b5355" stroke-width="5"/>')
        x, y = pt(326, m).split()
        o.append(f'<circle cx="{x}" cy="{y}" r="27" fill="none" stroke="#0b5355" stroke-width="5"/>')
        x, y = pt(386, a0).split()
        o.append(f'<circle cx="{x}" cy="{y}" r="9" fill="#2aa39c" stroke="#6fbab4" stroke-width="2"/>')
    # óculo central
    o.append('<circle r="174" fill="#0b5355" stroke="#6fbab4" stroke-width="2"/><circle r="156" fill="url(#c)" stroke="#6fbab4" stroke-width="2.500"/>')
    for i in range(8):
        x, y = pt(77, math.tau * i / 8).split()
        o.append(f'<circle cx="{x}" cy="{y}" r="75" fill="none" stroke="#0b5355" stroke-width="6"/>')
    o.append('<circle r="26" fill="#fff3cf" stroke="#0b5355" stroke-width="7"/>')
    grad = ('<defs><radialGradient id="v" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="390"><stop offset=".47" stop-color="#ffd98a"/><stop offset=".66" stop-color="#8fd0b4"/><stop offset="1" stop-color="#15918c"/></radialGradient>'
            '<radialGradient id="c" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="156"><stop offset="0" stop-color="#fff0c2"/><stop offset="1" stop-color="#f3bf55"/></radialGradient></defs>')
    return f'<svg class="rose" viewBox="-500 -500 1000 1000" aria-hidden="true">{grad}{"".join(o)}</svg>'


def noria():
    """Ilustración de la noria del monasterio, con el acueducto y el Ebro."""
    cx, cy, o = 450, 420, []
    xy = lambda r, a: (r * math.sin(a), -r * math.cos(a))
    linea = lambda r0, a0, r1, a1: "M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*xy(r0, a0), *xy(r1, a1))
    o.append('<defs><linearGradient id="cielo" x2="0" y2="1"><stop stop-color="#0a5f61"/><stop offset=".55" stop-color="#4fa79c"/><stop offset=".8" stop-color="#f6d48c"/></linearGradient>'
             '<linearGradient id="rio" x2="0" y2="1"><stop stop-color="#3d9a93"/><stop offset="1" stop-color="#064a4c"/></linearGradient>'
             '<clipPath id="agua"><path d="M0 0H900V668H0z"/></clipPath></defs>')
    o.append('<path fill="url(#cielo)" d="M0 0H900V700H0z"/><circle cx="700" cy="560" r="62" fill="#fff0c2"/>')
    o.append('<path fill="#7fb9a4" d="M0 610C120 560 210 585 330 575S560 545 690 580 840 560 900 572V700H0z"/><path fill="#3f8d80" d="M0 645C150 610 300 640 470 625S760 600 900 628V700H0z"/>')
    # acueducto
    arcos = "".join(f"M{x} 700V400a48 48 0 0 1 96 0V700z" for x in (-60, 72))
    o.append(f'<path fill="#dcebe6" fill-rule="evenodd" d="M0 210H236V700H0z{arcos}"/><path fill="#a9cbc3" d="M0 210H236v16H0zM212 226h24V700h-24z"/>'
             '<path fill="#a9cbc3" d="M0 400a48 48 0 0 0-12-32V700H0zM72 400a48 48 0 0 1 48-48v14a36 36 0 0 0-34 36V700H72z"/>'
             '<g stroke="#a9cbc3" stroke-width="3">' + "".join(f'<path d="M{x} {y}h34"/>' for x, y in [(14, 262), (90, 250), (150, 290), (30, 312), (180, 340), (178, 430), (186, 520), (176, 610), (44, 440), (40, 560)]) + '</g>'
             '<path fill="#bfe6de" d="M0 196H236v14H0z"/>')
    # rueda: aro posterior, radios, aro delantero y cangilones
    def rueda(c, w):
        d = "".join(linea(40, a := math.tau * i / 16, 292, a) for i in range(16))
        b = "".join(linea(205, math.tau * i / 16, 290, math.tau * (i + s) / 16) for i in range(16) for s in (.5, -.5))
        return f'<g fill="none" stroke="{c}"><path d="{d}" stroke-width="{w}"/><path d="{b}" stroke-width="{w * .6}"/><circle r="292" stroke-width="{w * 1.5}"/><circle r="258" stroke-width="{w * .8}"/><circle r="205" stroke-width="{w * .9}"/></g>'
    cang = "".join(f'<g transform="translate({xy(300, a)[0]:.1f} {xy(300, a)[1]:.1f}) rotate({math.degrees(a):.1f})"><path fill="#a86a1c" d="M-15-17H15L11 17H-11z"/><path fill="#ffdf9c" d="M-15-17H-3L-4 17H-11z"/></g>' for a in (math.tau * i / 32 for i in range(32)))
    o.append(f'<g clip-path="url(#agua)"><g transform="translate({cx + 20} {cy - 6})">{rueda("#8a5516", 9)}</g><g transform="translate({cx} {cy})">{cang}{rueda("#f0b95a", 11)}</g></g>')
    # agua que cae al canal, pilar y eje
    o.append('<path fill="none" stroke="#d8f4ee" stroke-width="7" stroke-linecap="round" d="M262 172c-20 2-30 10-38 26M276 156c-30 0-50 14-64 40"/>')
    o.append(f'<path fill="#dcebe6" d="M{cx - 46} 720L{cx - 30} {cy}h60l16 300z"/><path fill="#a9cbc3" d="M{cx + 12} 720L{cx + 8} {cy}h22l16 300z"/><g stroke="#a9cbc3" stroke-width="3"><path d="M424 500h28M418 570h36M414 635h30"/></g>'
             f'<circle cx="{cx}" cy="{cy}" r="42" fill="#a86a1c"/><circle cx="{cx - 3}" cy="{cy - 3}" r="34" fill="#f0b95a"/><circle cx="{cx}" cy="{cy}" r="13" fill="#6d410d"/>')
    # río y cañas
    o.append('<path fill="url(#rio)" d="M0 664H900V900H0z"/><g fill="none" stroke="#a5dcd3" stroke-width="5" stroke-linecap="round"><path d="M250 690h150M520 684h170M330 722h90M560 730h210M90 740h170M420 772h240M150 806h210M600 818h170"/></g>'
             '<g fill="none" stroke="#f6d48c" stroke-width="6" stroke-linecap="round"><path d="M650 700h100M670 752h70M684 790h40"/></g>')
    canas = "".join(f'<path d="M{x} 900Q{x + d * .3:.0f} {900 - h * .6:.0f} {x + d} {900 - h}"/>' for x, h, d in [(690, 190, 14), (716, 250, 26), (742, 210, -12), (768, 290, 30), (796, 230, -20), (822, 310, 22), (850, 250, 34), (876, 200, -10), (20, 170, 16), (46, 120, -14), (70, 150, 24)])
    o.append(f'<g fill="none" stroke="#03383a" stroke-width="9" stroke-linecap="round">{canas}</g>')
    return f'<svg viewBox="0 0 900 900" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Ilustración de la noria del Monasterio de Rueda junto al Ebro">{"".join(o)}</svg>'


menu = [(s["id"], s["titulo"], s["titulo_en"]) for s in carta] + [("contacto", "Contacto", "Contact")]
jsonld = {
    "@context": "https://schema.org", "@type": "Restaurant", "name": "Bar Restaurante Monasterio de Rueda", "url": URL, "telephone": "+34876092545", "sameAs": [IG],
    "address": {"@type": "PostalAddress", "streetAddress": "Calle Joaquín Costa, 17", "postalCode": "50780", "addressLocality": "Sástago", "addressRegion": "Zaragoza", "addressCountry": "ES"},
    "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": d, "opens": a.zfill(5), "closes": c.zfill(5)} for _, _, d, ts in HORARIO for a, c in ts],
    "hasMenu": {"@type": "Menu", "hasMenuSection": [{"@type": "MenuSection", "name": s["titulo"], "hasMenuItem": [
        {"@type": "MenuItem", "name": p["n"], **({"description": p["d"]} if "d" in p else {}),
         "offers": [{"@type": "Offer", "price": c.replace(",", "."), "priceCurrency": "EUR"} for c in ([p["p"]] if "p" in p else [v[1] for v in p["v"]])]}
        for p in s["platos"]]} for s in carta]}}
favicon = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-50 -50 100 100"><circle r="50" fill="#075e60"/><g fill="none" stroke="#fff" stroke-width="4">' + "".join(
    f'<circle cx="{19 * math.sin(k * math.tau / 8):.1f}" cy="{19 * math.cos(k * math.tau / 8):.1f}" r="18"/>' for k in range(8)) + '</g></svg>'

valores = {
    "LOGO": (D / "logo.svg").read_text().replace("<svg ", '<svg role="img" aria-label="Restaurante Monasterio de Rueda, Sástago" ', 1),
    "ROSETON": roseton(), "IG": IG, "URL": URL, "MAPA": e(MAPA),
    "MARCELLUS": data("marcellus-latin-400-normal.woff2", "font/woff2"), "FIGTREE": data("figtree-latin-wght-normal.woff2", "font/woff2"),
    "ICONO": "data:image/svg+xml," + quote(favicon), "JSONLD": json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/"),
    "HORARIO": "".join(f'<tr><th scope="row" data-en="{en}">{es}</th><td>{"".join(f"<span>{a} – {c}</span>" for a, c in ts)}</td></tr>' for es, en, _, ts in HORARIO),
    "TURNOS": json.dumps({d[:3]: ts for _, _, ds, ts in HORARIO for d in ds}),
    "NAV": "".join(f'<a href="#{i}" data-en="{e(en)}">{e(es)}</a>' for i, es, en in menu),
    "SECCIONES": "".join(f'<section class="sec" id="{s["id"]}">{tr(s["titulo"], s["titulo_en"], "h2")}<ul class="platos">{"".join(plato(s, p) for p in s["platos"])}</ul></section>' for s in carta),
    "NORIA": noria(),
    "I_IG": icono('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.200"/><circle cx="17.200" cy="6.800" r=".6" fill="currentColor"/>'),
    "I_TEL": icono('<path d="M5 3.500h3.500l1.800 4.500-2.200 1.600a12 12 0 0 0 6.300 6.300l1.600-2.200 4.500 1.800V19a1.800 1.800 0 0 1-2 1.800A16.500 16.500 0 0 1 3.200 5.500 1.800 1.800 0 0 1 5 3.500z"/>'),
    "I_PIN": icono('<path d="M12 21.500s7-6.300 7-11.700a7 7 0 0 0-14 0c0 5.400 7 11.700 7 11.700z"/><circle cx="12" cy="9.800" r="2.500"/>'),
    "I_RELOJ": icono('<circle cx="12" cy="12" r="9"/><path d="M12 6.500V12l3.600 2.200"/>'),
    "I_LUPA": icono('<circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500L21 21"/>'),
}
html = re.sub(r"\{\{(\w+)\}\}", lambda m: valores[m[1]], (D / "plantilla.html").read_text("utf-8"))
(D / "index.html").write_text(html, "utf-8")
print(len(html) // 1024, "KB,", sum(len(s["platos"]) for s in carta), "platos")
