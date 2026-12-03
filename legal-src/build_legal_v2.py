"""Centro legal fluX One v2 — composición tipo Ontop dentro del sitio de cada país.

Hero centrado con título en degradado + tarjeta lateral con las políticas agrupadas +
documento al centro + tabla de contenido a la derecha. Usa el navbar y el footer reales
de cada país (toma co/faq.html y mx/faq.html como base).
Uso: python3 build_legal_v2.py <ruta flux-web-final>
"""
import html
import re
import sys
from pathlib import Path

from legal_common import clean_fragment

ROOT = Path(sys.argv[1])
SRC = Path(__file__).parent

COUNTRIES = {
    "co": {
        "name": "Colombia", "operator": "FLUXONE COLOMBIA S.A.S. · NIT 901.253.464-8",
        "intro": "Aquí encuentras los términos y políticas que aplican al sitio, la plataforma y los servicios de fluX One en Colombia.",
        "groups": [
            ("Términos", [
                ("terminos", "Términos y Condiciones del sitio", "co-sitio-terminos.html", "4 de noviembre de 2026"),
                ("terminos-gateway", "Modelo Gateway", "co-gateway.html", None),
                ("terminos-agregador", "Modelo Agregador", "co-agregador.html", None),
            ]),
            ("Atención y pagos", [
                ("pqrs", "Política de PQRS", "co-pqrs.html", None),
                ("contracargos", "Contracargos y disputas", "co-contracargos.html", "26 de octubre de 2026"),
            ]),
            ("Privacidad y datos", [
                ("privacidad", "Política de Privacidad", "co-privacidad.html", "4 de noviembre de 2026"),
                ("tratamiento-datos", "Tratamiento de Datos Personales", "co-datos.html", "17 de octubre de 2026"),
                ("cookies", "Política de Cookies", "co-cookies.html", "22 de junio de 2026"),
                ("eliminacion-datos", "Eliminación de datos", "co-eliminacion.html", "4 de noviembre de 2026"),
            ]),
        ],
    },
    "mx": {
        "name": "México", "operator": "Trueque Digital, S.A. de C.V.",
        "intro": "Aquí encuentras los términos y avisos que aplican al sitio, la plataforma y los servicios de fluX One en México.",
        "groups": [
            ("Términos", [
                ("terminos", "Términos y Condiciones", "mx-terminos.html", "23 de septiembre de 2026"),
            ]),
            ("Privacidad y datos", [
                ("aviso-privacidad", "Aviso de Privacidad Integral", "aviso.html", "5 de octubre de 2026"),
            ]),
            ("Sobre nosotros", [
                ("aviso-legal", "Aviso legal e identidad del operador", "mx-aviso-legal.html", "29 de octubre de 2026"),
            ]),
        ],
    },
}
CARD_DESC = {
    "privacidad": "Qué datos recogemos en el sitio y la plataforma, para qué y cómo ejercer tus derechos.",
    "cookies": "Qué cookies usa el sitio y cómo controlarlas.",
    "eliminacion-datos": "Cómo pedir que borremos tus datos personales.",
    "terminos": "Cómo funcionan el sitio, la plataforma y nuestros servicios.",
    "aviso-privacidad": "Qué datos usamos, para qué, con quién los compartimos y cómo ejercer tus derechos.",
    "aviso-legal": "Quién opera fluX One y qué hace cada proveedor financiero.",
    "terminos-gateway": "El recaudo llega directo a tu cuenta. Reglas del servicio de pasarela.",
    "terminos-agregador": "Recaudamos por ti y te dispersamos. Reglas del modelo agregador.",
    "pqrs": "Cómo radicar una petición, queja o reclamo y en cuánto te respondemos.",
    "contracargos": "Qué pasa cuando un pago se disputa o se reversa.",
    "tratamiento-datos": "Cómo tratamos tus datos personales y cómo ejercer tus derechos.",
}

CSS = """
    .lg-hero{position:relative;text-align:center;padding:150px 24px 90px;overflow:hidden;background:#000}
    .lg-hero::before{content:"";position:absolute;left:50%;top:80px;width:min(1500px,170vw);height:760px;transform:translate(-50%,-50%);pointer-events:none;
      background:
        radial-gradient(9% 14% at 50% 50%,rgba(255,255,255,.8),rgba(255,255,255,0) 100%),
        radial-gradient(34% 40% at 50% 50%,rgba(60,184,235,.55),rgba(60,184,235,0) 100%),
        radial-gradient(50% 58% at 50% 50%,rgba(171,75,150,.45),rgba(171,75,150,0) 100%);
      filter:blur(34px)}
    .lg-hero::after{content:"";position:absolute;left:50%;top:80px;width:min(760px,80vw);height:1px;transform:translateX(-50%);
      background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.85),rgba(255,255,255,0));pointer-events:none}
    .lg-hero > *{position:relative}
    .lg-logo-wrap{width:min(980px,88vw);margin:70px auto 0}
    .lg-logo{width:100%;height:auto;display:block;
      -webkit-mask-image:linear-gradient(180deg,rgba(0,0,0,.92) 0%,rgba(0,0,0,.62) 22%,rgba(0,0,0,.36) 45%,rgba(0,0,0,.16) 68%,rgba(0,0,0,.04) 88%,rgba(0,0,0,0) 100%),linear-gradient(90deg,rgba(0,0,0,.5) 0%,#000 24%,#000 76%,rgba(0,0,0,.5) 100%);-webkit-mask-composite:source-in;
      mask-image:linear-gradient(180deg,rgba(0,0,0,.92) 0%,rgba(0,0,0,.62) 22%,rgba(0,0,0,.36) 45%,rgba(0,0,0,.16) 68%,rgba(0,0,0,.04) 88%,rgba(0,0,0,0) 100%),linear-gradient(90deg,rgba(0,0,0,.5) 0%,#000 24%,#000 76%,rgba(0,0,0,.5) 100%);mask-composite:intersect}
    .lg-word{margin:6px 0 26px;padding-left:.75em;font-size:clamp(22px,2.6vw,38px);font-weight:200;letter-spacing:.75em;
      text-transform:uppercase;color:rgba(255,255,255,.92);line-height:1}
    .sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
    .lg-hero p{max-width:640px;margin:0 auto;font-size:clamp(17px,1.6vw,21px);line-height:1.5;color:rgba(255,255,255,.82);font-weight:300}
    .lg-switch{position:relative;display:inline-grid;grid-auto-flow:column;grid-auto-columns:1fr;margin-top:34px;padding:5px;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1)}
    .lg-switch-pill{position:absolute;top:5px;bottom:5px;left:5px;width:calc((100% - 10px)/2);border-radius:999px;background:#fff;
      transition:transform .45s cubic-bezier(.65,0,.35,1);z-index:0}
    .lg-switch.co-on .lg-switch-pill{transform:translateX(0)}
    .lg-switch.mx-on .lg-switch-pill{transform:translateX(100%)}
    .lg-switch a{position:relative;z-index:1;display:inline-flex;justify-content:center;align-items:center;gap:8px;padding:8px 22px;border-radius:999px;
      color:rgba(255,255,255,.72);font-size:.88rem;text-decoration:none;transition:color .35s ease}
    .lg-switch a img{width:18px;border-radius:2px}
    .lg-switch a.on{color:#000;font-weight:600}
    .lg-doc,.lg-nav,.lg-toc{transition:opacity .3s ease}
    body.lg-leaving .lg-doc,body.lg-leaving .lg-nav,body.lg-leaving .lg-toc{opacity:0}
    .lg-divider{max-width:1220px;margin:0 auto;border:0;border-top:1px solid rgba(255,255,255,.12)}
    .lg-wrap{max-width:1280px;margin:0 auto;padding:56px 32px 110px;display:grid;grid-template-columns:300px minmax(0,1fr) 230px;gap:44px;align-items:start;background:#000}
    .lg-wrap.no-toc{grid-template-columns:300px minmax(0,1fr)}
    .lg-nav{position:sticky;top:110px;padding:28px 26px;border-radius:16px;border:1px solid rgba(255,255,255,.14);
      background:linear-gradient(180deg,rgba(255,255,255,.06),rgba(255,255,255,.02));max-height:calc(100vh - 130px);overflow-y:auto}
    .lg-nav h4{color:#fff;font-size:1rem;font-weight:500;margin:0 0 12px}
    .lg-nav h4:not(:first-child){margin-top:26px}
    .lg-nav ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:9px}
    .lg-nav a{color:rgba(255,255,255,.55);font-size:.9rem;line-height:1.35;text-decoration:none;font-weight:300}
    .lg-nav a:hover{color:#fff}
    .lg-nav a.on{color:#3CB8EB;font-weight:600}
    .lg-doc{min-width:0;color:rgba(255,255,255,.78)}
    .lg-doc .lg-title{font-size:clamp(30px,3.6vw,48px);font-weight:500;color:#fff;letter-spacing:-.025em;line-height:1.1;margin:0 0 18px}
    .lg-doc .lg-meta{font-size:1rem;color:rgba(255,255,255,.75);margin:0 0 34px}
    .lg-doc h2{font-size:1.35rem;color:#fff;font-weight:600;letter-spacing:-.01em;margin:46px 0 14px;scroll-margin-top:110px}
    .lg-doc h3{font-size:1.06rem;color:#fff;font-weight:600;margin:28px 0 10px}
    .lg-doc h4{font-size:.98rem;color:#fff;font-weight:600;margin:22px 0 8px}
    .lg-doc p,.lg-doc li{font-size:1rem;line-height:1.75;font-weight:300}
    .lg-doc p{margin:0 0 16px}
    .lg-doc strong{color:#fff;font-weight:600}
    .lg-doc a{color:#3CB8EB}
    .lg-doc ul,.lg-doc ol{padding-left:22px;margin:0 0 18px;display:flex;flex-direction:column;gap:8px}
    .lg-doc table{width:100%;border-collapse:collapse;margin:8px 0 24px;font-size:.9rem;display:block;overflow-x:auto}
    .lg-doc th,.lg-doc td{border:1px solid rgba(255,255,255,.14);padding:10px 12px;text-align:left;vertical-align:top;line-height:1.55}
    .lg-doc th{color:#fff;background:rgba(255,255,255,.05);font-weight:600}
    .lg-doc blockquote{margin:0 0 16px;padding-left:16px;border-left:2px solid rgba(60,184,235,.6)}
    .lg-doc h2:not(.lg-title),.lg-doc h3,.lg-doc h4,.lg-toc a,.lg-nav a,.lg-card b{text-transform:none}
    .lg-nav h4{font-size:.78rem;letter-spacing:.12em;color:rgba(255,255,255,.9)}
    mark.legal-pending{background:none;color:inherit;padding:0;font-weight:inherit}
    .lg-toc{position:sticky;top:110px;max-height:calc(100vh - 140px);overflow-y:auto;padding:0 6px 24px 0;
      scrollbar-width:none;-ms-overflow-style:none;
      -webkit-mask-image:linear-gradient(180deg,#000 0,#000 calc(100% - 48px),transparent 100%);
      mask-image:linear-gradient(180deg,#000 0,#000 calc(100% - 48px),transparent 100%)}
    .lg-toc::-webkit-scrollbar,.lg-nav::-webkit-scrollbar{width:0;height:0}
    .lg-nav{scrollbar-width:none}
    .lg-toc h5{position:sticky;top:0;background:#000;padding:0 0 12px;margin:0 0 4px!important;z-index:1;box-shadow:0 10px 14px -4px #000}
    .lg-toc a{border-left:1px solid rgba(255,255,255,.1);padding:5px 0 5px 12px!important;transition:color .2s,border-color .2s}
    .lg-toc a.on{border-left-color:#3CB8EB}
    .lg-toc h5{color:#fff;font-size:1.05rem;font-weight:600;margin:0 0 14px}
    .lg-toc a{display:block;color:rgba(255,255,255,.85);font-size:.86rem;line-height:1.4;padding:5px 0;text-decoration:none;font-weight:400}
    .lg-toc a:hover,.lg-toc a.on{color:#3CB8EB}
    .lg-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px;margin:6px 0 34px}
    .lg-card{display:flex;flex-direction:column;gap:10px;padding:24px;border-radius:16px;border:1px solid rgba(255,255,255,.12);
      background:linear-gradient(160deg,rgba(255,255,255,.06),rgba(255,255,255,.015));text-decoration:none;transition:transform .2s,border-color .2s}
    .lg-card:hover{transform:translateY(-3px);border-color:rgba(60,184,235,.55)}
    .lg-card b{color:#fff;font-size:1.05rem;font-weight:600}
    .lg-card span{color:rgba(255,255,255,.62);font-size:.9rem;line-height:1.5;font-weight:300}
    .lg-card i{font-style:normal;color:#3CB8EB;font-size:.85rem;margin-top:auto}
    .lg-help{margin-top:10px;padding:26px;border-radius:16px;background:rgba(60,184,235,.07);border:1px solid rgba(60,184,235,.25)}
    .lg-help b{color:#fff}
    @media (max-width:1180px){.lg-wrap{grid-template-columns:260px minmax(0,1fr)}.lg-toc{display:none}}
    @media (max-width:820px){
      .lg-hero{padding:120px 16px 56px}
      .lg-hero::before{width:150vw;height:340px;top:70px;filter:blur(22px);
        background:
          radial-gradient(7% 12% at 50% 50%,rgba(255,255,255,.7),rgba(255,255,255,0) 100%),
          radial-gradient(22% 30% at 50% 50%,rgba(60,184,235,.45),rgba(60,184,235,0) 100%),
          radial-gradient(36% 46% at 50% 50%,rgba(171,75,150,.35),rgba(171,75,150,0) 100%)}
      .lg-hero::after{top:70px;width:60vw}
      .lg-word{letter-spacing:.55em;padding-left:.55em}
      .lg-logo-wrap{margin-top:36px}
      .lg-wrap,.lg-wrap.no-toc{grid-template-columns:1fr;padding:32px 20px 80px !important;gap:28px;box-sizing:border-box;width:100%}
      .lg-nav{box-sizing:border-box;width:100%}
      .lg-nav{position:static;max-height:none}
    }
"""

JS = """
  <script>
    (function(){
      var sw=document.querySelector('.lg-switch');
      if(sw){sw.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(e){
        if(a.classList.contains('on'))return; e.preventDefault();
        var to=a.getAttribute('href').indexOf('/mx/')>-1?'mx':'co';
        sw.classList.remove('mx-on','co-on'); sw.classList.add(to+'-on');
        sw.querySelectorAll('a').forEach(function(x){x.classList.toggle('on',x===a);});
        document.body.classList.add('lg-leaving');
        setTimeout(function(){window.location.href=a.href;},430);
      });});}
      window.addEventListener('pageshow',function(){document.body.classList.remove('lg-leaving');});
    })();
    (function(){
      var links=[].slice.call(document.querySelectorAll('.lg-toc a'));
      if(!links.length||!('IntersectionObserver' in window))return;
      var byId={};links.forEach(function(l){byId[l.getAttribute('href').slice(1)]=l;});
      var obs=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){
        links.forEach(function(l){l.classList.remove('on');});var l=byId[e.target.id];if(l){l.classList.add('on');var t=l.closest('.lg-toc');if(t){var top=l.offsetTop-t.clientHeight/2;t.scrollTo({top:Math.max(0,top),behavior:'smooth'});}}}});},
        {rootMargin:'-15% 0px -75% 0px'});
      document.querySelectorAll('.lg-doc h2[id]').forEach(function(h){obs.observe(h);});
    })();
  </script>
"""


MISSING = set()


def href(slug):
    return slug[5:] if slug.startswith("_ext:") else slug


def nav(country, active):
    out = []
    for title, items in COUNTRIES[country]["groups"]:
        out.append(f"<h4>{html.escape(title)}</h4><ul>")
        for slug, name, _, _ in items:
            if slug in MISSING:
                out.append(f'<li><span style="color:rgba(255,255,255,.35);font-size:.9rem;font-weight:300">{html.escape(name)} · Próximamente</span></li>')
                continue
            on = ' class="on"' if slug == active else ""
            out.append(f'<li><a{on} href="{href(slug)}">{html.escape(name)}</a></li>')
        out.append("</ul>")
    return "".join(out)


def hero(country):
    c = COUNTRIES[country]
    sw = '<span class="lg-switch-pill" aria-hidden="true"></span>' + "".join(
        f'<a class="{"on" if k == country else ""}" href="../{k}/legal"><img src="https://flagcdn.com/w40/{k}.png" alt="">{v["name"]}</a>'
        for k, v in COUNTRIES.items())
    return f"""  <header class="lg-hero">
    <div class="lg-logo-wrap" aria-hidden="true"><img class="lg-logo" src="../assets/images/logos/flux%20one%20en%20blanco_1.svg" alt=""></div>
    <h1 class="lg-word"><span class="sr-only">fluX One </span>Legal</h1>
    <p>{html.escape(c['intro'])}</p>
    <nav class="lg-switch {country}-on" aria-label="País">{sw}</nav>
  </header>
  <hr class="lg-divider">
"""


def render(country, active, title, body, toc=""):
    base = (ROOT / country / "faq.html").read_text(encoding="utf-8")
    page = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)} — fluX One {COUNTRIES[country]['name']}</title>", base, count=1)
    page = re.sub(r"<style>.*?</style>", "<style>" + CSS + "</style>", page, count=1, flags=re.S)
    cls = "lg-wrap" if toc else "lg-wrap no-toc"
    section = hero(country) + f"""  <section class="{cls}">
    <aside class="lg-nav">{nav(country, active)}</aside>
    <article class="lg-doc">
{body}
    </article>
    {toc}
  </section>

"""
    s, e = page.index("  <!-- HERO -->"), page.index("  <!-- FOOTER -->")
    page = page[:s] + section + page[e:]
    page = page.replace("</body>", JS + "</body>", 1)
    return page


def build(country):
    c = COUNTRIES[country]
    cards = []
    for _, items in c["groups"]:
        for slug, name, src, fecha in items:
            if not src:
                continue
            frag_path = SRC / src
            if not frag_path.exists():
                print("FALTA", country, slug, src)
                MISSING.add(slug)
                continue
            frag = clean_fragment(frag_path.read_text(encoding="utf-8"))
            heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', frag)
            toc = '<aside class="lg-toc"><h5>Contenido</h5>' + "".join(
                f'<a href="#{i}">{t}</a>' for i, t in heads) + "</aside>"
            meta = [c["operator"]] + ([f"Última actualización: {fecha}"] if fecha else [])
            body = f"""      <h2 class="lg-title" style="margin-top:0">{html.escape(name if country == 'mx' or not name.startswith('Modelo') else 'Términos y Condiciones · ' + name)}</h2>
      <p class="lg-meta">{' · '.join(html.escape(m) for m in meta)}</p>
{frag}"""
            (ROOT / country / f"{slug}.html").write_text(render(country, slug, name, body, toc), encoding="utf-8")
            print(f"ok {country}/{slug}: {len(heads)} secciones")
        for slug, name, src, fecha in items:
            desc = CARD_DESC.get(slug, "")
            if slug in MISSING:
                cards.append(f'<div class="lg-card" style="opacity:.55;pointer-events:none"><b>{html.escape(name)}</b><span>{html.escape(desc)}</span><i>Próximamente</i></div>')
                continue
            cards.append(f'<a class="lg-card" href="{href(slug)}"><b>{html.escape(name)}</b><span>{html.escape(desc)}</span><i>Leer →</i></a>')
    body = f"""      <h2 class="lg-title" style="margin-top:0">¿Qué quieres revisar?</h2>
      <p class="lg-meta">Operado por {html.escape(c['operator'])}</p>
      <div class="lg-cards">{''.join(cards)}</div>
      <div class="lg-help"><b>¿Tienes una duda que no está aquí?</b><p style="margin:8px 0 0">Escríbenos desde el formulario de contacto y te orientamos sobre el documento que aplica.</p></div>"""
    (ROOT / country / "legal.html").write_text(render(country, "legal", "Legal", body), encoding="utf-8")
    print(f"ok {country}/legal")


for k in COUNTRIES:
    build(k)
