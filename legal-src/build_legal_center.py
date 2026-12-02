"""Centro legal fluX One (estilo Ontop, con la estética del portal de developers).

Genera flux-web-final/legal/*.html a partir de fragmentos HTML convertidos con pandoc.
Uso: python3 build_legal_center.py <ruta flux-web-final>
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
SRC = Path(__file__).parent
OUT = ROOT / "legal"
OUT.mkdir(exist_ok=True)

MX_OPERATOR = "Trueque Digital, S.A. de C.V."
CO_OPERATOR = "FLUXONE COLOMBIA S.A.S. · NIT 901.253.464-8"

# slug, país, título, archivo fuente (None = enlace externo), fecha, descripción, href externo
DOCS = [
    ("mx-terminos", "mx", "Términos y Condiciones", "mx-terminos.html", "23 de septiembre de 2026",
     "Uso del sitio, de la plataforma y de los Servicios Tecnológicos de fluX One en México.", None),
    ("mx-aviso-privacidad", "mx", "Aviso de Privacidad Integral", "aviso.html", "5 de octubre de 2026",
     "Cómo Trueque trata los datos personales, derechos ARCO, transferencias y cookies.", None),
    ("mx-aviso-legal", "mx", "Aviso legal e identidad del operador", "mx-aviso-legal.html", "29 de octubre de 2026",
     "Quién opera fluX One en México y qué funciones corresponden a los proveedores financieros.", None),
    ("co-terminos", "co", "Términos y Condiciones del sitio", None, "4 de noviembre de 2026",
     "Uso del sitio y de la plataforma fluX One en Colombia.", "../terminos"),
    ("co-terminos-gateway", "co", "Términos y Condiciones · Modelo Gateway", "co-gateway.html", None,
     "Pasarela de pagos PSE: el recaudo se abona directamente en la cuenta del comercio.", None),
    ("co-terminos-agregador", "co", "Términos y Condiciones · Modelo Agregador", "co-agregador.html", None,
     "Agregación de pagos: el recaudo ingresa a la cuenta de FLUXONE y se dispersa al comercio.", None),
    ("co-pqrs", "co", "Política de PQRS", "co-pqrs.html", None,
     "Peticiones, quejas, reclamos y solicitudes: canales, plazos y procedimiento.", None),
    ("co-contracargos", "co", "Política de Contracargos y Disputas", "co-contracargos.html", "26 de octubre de 2026",
     "Gestión de contracargos, reversiones y disputas transaccionales en ambos modelos.", None),
    ("co-tratamiento-datos", "co", "Política de Tratamiento de Datos Personales", "co-datos.html", "17 de octubre de 2026",
     "Finalidades, autorización, derechos de los titulares, transmisión y transferencia de datos (Ley 1581 de 2012).", None),
    ("co-cookies", "co", "Política de Cookies", None, None, "Uso de cookies en el sitio de Colombia.", "../politica-cookies"),
    ("co-eliminacion-datos", "co", "Eliminación de datos", None, None, "Cómo solicitar la eliminación de sus datos.", "../eliminacion-datos"),
]
COUNTRY = {
    "mx": ("México", MX_OPERATOR, "https://flagcdn.com/w40/mx.png"),
    "co": ("Colombia", CO_OPERATOR, "https://flagcdn.com/w40/co.png"),
}


def slugify(text):
    t = re.sub(r"<[^>]+>", "", text).lower()
    t = re.sub(r"[^a-z0-9áéíóúñü]+", "-", t).strip("-")
    return t[:60] or "seccion"


ACRONYMS = {"pqrs": "PQRS", "la/ft/fpadm": "LA/FT/FPADM", "sagrilaft": "SAGRILAFT", "pse": "PSE", "ach": "ACH",
            "nit": "NIT", "api": "API", "fluxone": "FLUXONE", "sic": "SIC", "sfc": "SFC", "dian": "DIAN"}


def sentence_case(text):
    if not text.isupper():
        return text
    words = []
    for w in text.lower().split(" "):
        key = w.strip(",.;:()")
        words.append(w.replace(key, ACRONYMS[key]) if key in ACRONYMS else w)
    text = " ".join(words)
    m = re.match(r"^(anexo \d+\.\s*)(.*)$", text)
    if m:
        return "Anexo " + m.group(1)[6:] + m.group(2)[:1].upper() + m.group(2)[1:]
    return text[:1].upper() + text[1:]


def clean_fragment(frag):
    # quitar portada y tabla de contenido de Word: todo antes del primer h1 real
    frag = re.sub(r'<h1 class="TOC-Heading".*?</h1>', "", frag, flags=re.S)
    frag = re.sub(r"<p>_{5,}</p>\s*", "", frag)
    frag = re.sub(r"<p>Versión revisada[^<]*</p>\s*", "", frag)
    frag = re.sub(r'<h([1-6])[^>]*>\s*(<strong>\s*</strong>)?\s*</h\1>\s*', "", frag)
    m = re.search(r"<h1[\s>]", frag)
    if m:
        frag = frag[m.start():]
    frag = re.sub(r"<p>\s*(<strong>)?\s*\*{3}\s*(</strong>)?\s*</p>", "", frag)
    frag = re.sub(r'<span>\d+</span>', "", frag)

    # numerar h1 que vienen sin número (numeración automática de Word) y bajar niveles
    counter = 0
    used = set()

    def h1(m):
        nonlocal counter
        counter += 1
        inner = re.sub(r"</?strong>", "", m.group(2)).strip()
        inner = re.sub(r"\s+", " ", inner)
        inner = sentence_case(inner)
        if re.match(r"^anexo", inner, re.I):
            counter -= 1
        elif not re.match(r"^\d+[.)]", inner):
            inner = f"{counter}. {inner}"
        sid = slugify(inner)
        while sid in used:
            sid += "-2"
        used.add(sid)
        return f'<h2 id="{sid}">{inner}</h2>'

    def h2(m):
        inner = re.sub(r"\s+", " ", re.sub(r"</?strong>", "", m.group(2))).strip()
        return f"<h3>{inner}</h3>"

    frag = re.sub(r"<h2([^>]*)>(.*?)</h2>", h2, frag, flags=re.S)
    frag = re.sub(r"<h1([^>]*)>(.*?)</h1>", h1, frag, flags=re.S)
    frag = re.sub(r"<h3([^>]*)>", "<h4>", frag)  # niveles profundos
    # marcadores pendientes
    frag = re.sub(r"\[([^\]<]{3,160})\]", r'<mark class="legal-pending">[\1]</mark>', frag)
    return frag


CSS = """
  :root{--primary:#3CB8EB;--purple:#ab4b96;--bg:#000;--panel:rgba(255,255,255,.02);--border:rgba(255,255,255,.07);
    --text:rgba(255,255,255,.74);--muted:#A0AEC0;--white:#fff;--sidebar-w:260px;--font:'Plus Jakarta Sans',system-ui,sans-serif}
  *{box-sizing:border-box;margin:0;padding:0}
  html{scroll-behavior:smooth;scroll-padding-top:90px}
  body{font-family:var(--font);background:var(--bg);color:var(--text);-webkit-font-smoothing:antialiased}
  a{color:var(--primary);text-decoration:none}
  .sidebar{position:fixed;inset:0 auto 0 0;width:var(--sidebar-w);border-right:1px solid var(--border);background:#050508;
    display:flex;flex-direction:column;z-index:30;overflow-y:auto}
  .sidebar-logo{display:flex;align-items:center;gap:10px;padding:22px 22px 18px;border-bottom:1px solid var(--border)}
  .sidebar-logo img{height:20px}
  .badge{font-size:.62rem;letter-spacing:.12em;text-transform:uppercase;color:var(--primary);border:1px solid rgba(60,184,235,.3);
    background:rgba(60,184,235,.08);padding:3px 8px;border-radius:999px;font-weight:600}
  .sidebar nav{padding:14px 12px 28px}
  .nav-home{display:block;padding:9px 12px;border-radius:8px;color:var(--white);font-size:.86rem;font-weight:500;margin-bottom:10px}
  .nav-home:hover,.nav-home.active{background:rgba(255,255,255,.05)}
  .nav-group{margin-top:14px}
  .nav-group-title{display:flex;align-items:center;gap:8px;padding:6px 12px;font-size:.68rem;letter-spacing:.14em;text-transform:uppercase;
    color:var(--muted);font-weight:600}
  .nav-group-title img{width:16px;border-radius:2px}
  .nav-group ul{list-style:none;margin-top:4px}
  .nav-group a{display:block;padding:8px 12px 8px 14px;border-left:2px solid transparent;font-size:.84rem;color:rgba(255,255,255,.66);
    line-height:1.35;border-radius:0 8px 8px 0}
  .nav-group a:hover{color:var(--white);background:rgba(255,255,255,.03)}
  .nav-group a.active{color:var(--white);border-left-color:var(--primary);background:rgba(60,184,235,.07)}
  .nav-group[data-country="co"] a.active{border-left-color:var(--purple);background:rgba(171,75,150,.09)}
  .main{margin-left:var(--sidebar-w);display:grid;grid-template-columns:minmax(0,1fr) 240px;gap:48px;padding:56px 56px 96px;max-width:1280px}
  .doc{min-width:0;max-width:780px}
  .eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--primary);font-weight:600;margin-bottom:16px}
  .eyebrow img{width:18px;border-radius:2px}
  body[data-country="co"] .eyebrow{color:#d57fc1}
  .doc h1{font-size:clamp(28px,3.6vw,40px);line-height:1.15;letter-spacing:-.02em;color:var(--white);font-weight:600;margin-bottom:14px}
  .doc-meta{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:.82rem;color:var(--muted);padding-bottom:26px;margin-bottom:30px;border-bottom:1px solid var(--border)}
  .doc h2{font-size:1.22rem;color:var(--white);font-weight:600;letter-spacing:-.01em;margin:44px 0 14px;padding-top:4px}
  .doc h3{font-size:1.02rem;color:var(--white);font-weight:600;margin:28px 0 10px}
  .doc h4{font-size:.95rem;color:var(--white);font-weight:600;margin:22px 0 8px}
  .doc p,.doc li{font-size:.95rem;line-height:1.8;font-weight:300}
  .doc p{margin-bottom:16px}
  .doc strong{color:var(--white);font-weight:600}
  .doc ul,.doc ol{padding-left:22px;margin-bottom:18px;display:flex;flex-direction:column;gap:8px}
  .doc table{width:100%;border-collapse:collapse;margin:8px 0 24px;font-size:.86rem;display:block;overflow-x:auto}
  .doc th,.doc td{border:1px solid rgba(255,255,255,.12);padding:10px 12px;text-align:left;vertical-align:top;line-height:1.55}
  .doc th{color:var(--white);background:rgba(255,255,255,.04);font-weight:600}
  .doc blockquote{border-left:2px solid var(--primary);padding-left:16px;margin:0 0 16px}
  mark.legal-pending{background:#ffe066;color:#000;padding:0 4px;border-radius:4px;font-weight:600}
  .toc{position:sticky;top:56px;align-self:start;max-height:calc(100vh - 80px);overflow-y:auto;font-size:.8rem}
  .toc-title{font-size:.68rem;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);font-weight:600;margin-bottom:12px}
  .toc a{display:block;color:rgba(255,255,255,.55);padding:5px 0 5px 12px;border-left:1px solid var(--border);line-height:1.4}
  .toc a:hover,.toc a.active{color:var(--white);border-left-color:var(--primary)}
  .hub-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px;margin:18px 0 40px}
  .hub-card{display:block;padding:20px;border:1px solid var(--border);background:var(--panel);border-radius:14px;transition:.2s}
  .hub-card:hover{border-color:rgba(60,184,235,.4);transform:translateY(-2px)}
  .hub-card strong{display:block;color:var(--white);font-size:.95rem;margin-bottom:6px}
  .hub-card span{font-size:.82rem;color:var(--muted);line-height:1.5;font-weight:300}
  .hub-country{display:flex;align-items:center;gap:10px;margin-top:36px;color:var(--white);font-size:1.1rem;font-weight:600}
  .hub-country img{width:22px;border-radius:2px}
  .hub-op{font-size:.8rem;color:var(--muted);margin-top:4px}
  .mobile-bar{display:none}
  .back-site{display:block;margin:18px 12px 0;padding:10px 12px;font-size:.8rem;color:var(--muted);border-top:1px solid var(--border)}
  @media (max-width:1100px){.main{grid-template-columns:1fr}.toc{display:none}}
  @media (max-width:820px){
    .sidebar{transform:translateX(-100%);transition:transform .25s}
    body.nav-open .sidebar{transform:none}
    .main{margin-left:0;padding:84px 20px 64px}
    .mobile-bar{display:flex;position:fixed;top:0;left:0;right:0;height:60px;align-items:center;justify-content:space-between;
      padding:0 18px;background:rgba(0,0,0,.9);backdrop-filter:blur(10px);border-bottom:1px solid var(--border);z-index:40}
    .mobile-bar img{height:18px}
    .mobile-bar button{background:none;border:1px solid var(--border);color:var(--white);border-radius:8px;padding:7px 12px;font-family:var(--font);font-size:.8rem}
  }
"""

JS = """
<script>
  document.querySelector('.mobile-bar button')?.addEventListener('click',()=>document.body.classList.toggle('nav-open'));
  document.querySelectorAll('.sidebar a').forEach(a=>a.addEventListener('click',()=>document.body.classList.remove('nav-open')));
  const links=[...document.querySelectorAll('.toc a')];
  if(links.length){
    const map=new Map(links.map(l=>[l.getAttribute('href').slice(1),l]));
    const obs=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){links.forEach(l=>l.classList.remove('active'));
      const l=map.get(e.target.id); if(l) l.classList.add('active');}})},{rootMargin:'-10% 0px -80% 0px'});
    document.querySelectorAll('.doc h2[id]').forEach(h=>obs.observe(h));
  }
</script>
"""


def href_of(d):
    return d[6] if d[6] else f"{d[0]}"


def sidebar(active):
    out = ['<a class="nav-home{}" href="./">Centro legal</a>'.format(" active" if active == "index" else "")]
    for c in ("mx", "co"):
        name, op, flag = COUNTRY[c]
        out.append(f'<div class="nav-group" data-country="{c}"><div class="nav-group-title"><img src="{flag}" alt="">{name}</div><ul>')
        for d in DOCS:
            if d[1] != c:
                continue
            cls = ' class="active"' if d[0] == active else ""
            out.append(f'<li><a{cls} href="{href_of(d)}">{html.escape(d[2])}</a></li>')
        out.append("</ul></div>")
    out.append('<a class="back-site" href="../">← Volver a fluxone</a>')
    return "\n".join(out)


def page(title, active, country, body, toc_html=""):
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)} — fluX One</title>
  <meta name="description" content="{html.escape(title)} de fluX One.">
  <link rel="icon" type="image/svg+xml" href="../assets/images/logos/favicon.svg">
  <link rel="icon" type="image/png" sizes="48x48" href="../assets/images/logos/favicon-48x48.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">
  <style>{CSS}</style>
</head>
<body data-country="{country}">
  <div class="mobile-bar"><a href="./"><img src="../assets/images/logos/flux%20one%20en%20blanco_1.svg" alt="fluX One"></a><button type="button">Menú</button></div>
  <aside class="sidebar">
    <div class="sidebar-logo"><a href="../"><img src="../assets/images/logos/flux%20one%20en%20blanco_1.svg" alt="fluX One"></a><span class="badge">Legal</span></div>
    <nav>{sidebar(active)}</nav>
  </aside>
  <main class="main">
    <article class="doc">
{body}
    </article>
    {toc_html}
  </main>
{JS}
</body>
</html>
"""


def build_doc(d):
    slug, c, title, src, fecha, desc, _ = d
    frag_path = SRC / src
    if not frag_path.exists():
        print("FALTA fuente:", src)
        return
    frag = clean_fragment(frag_path.read_text(encoding="utf-8"))
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', frag)
    toc = '<aside class="toc"><div class="toc-title">En esta página</div>' + "".join(
        f'<a href="#{i}">{t}</a>' for i, t in heads) + "</aside>"
    name, op, flag = COUNTRY[c]
    meta = [f"<span>{op}</span>"]
    if fecha:
        meta.append(f"<span>Última actualización: {fecha}</span>")
    body = f"""      <div class="eyebrow"><img src="{flag}" alt="">fluX One {name}</div>
      <h1>{html.escape(title)}</h1>
      <div class="doc-meta">{''.join(meta)}</div>
{frag}"""
    (OUT / f"{slug}.html").write_text(page(title, slug, c, body, toc), encoding="utf-8")
    pend = len(re.findall("legal-pending", frag))
    print(f"ok {slug}: {len(heads)} secciones, {pend} pendientes")


def build_index():
    parts = ["""      <div class="eyebrow">fluX One</div>
      <h1>Centro legal</h1>
      <div class="doc-meta"><span>Términos, políticas y avisos que aplican a fluX One en cada país.</span></div>
      <p>fluX One opera con una entidad distinta en cada país. Elija el país para ver los documentos que le aplican.</p>"""]
    for c in ("mx", "co"):
        name, op, flag = COUNTRY[c]
        parts.append(f'<div class="hub-country" id="{c}"><img src="{flag}" alt="">{name}</div><div class="hub-op">Operado por {op}</div><div class="hub-grid">')
        for d in DOCS:
            if d[1] == c:
                parts.append(f'<a class="hub-card" href="{href_of(d)}"><strong>{html.escape(d[2])}</strong><span>{html.escape(d[5])}</span></a>')
        parts.append("</div>")
    (OUT / "index.html").write_text(page("Centro legal", "index", "mx", "\n".join(parts)), encoding="utf-8")
    print("ok index")


for d in DOCS:
    if d[3]:
        build_doc(d)
build_index()
