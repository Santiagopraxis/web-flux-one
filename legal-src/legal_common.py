"""Centro legal fluX One (estilo Ontop, con la estética del portal de developers).

Genera flux-web-final/legal/*.html a partir de fragmentos HTML convertidos con pandoc.
Uso: python3 build_legal_center.py <ruta flux-web-final>
"""
import html
import re
import sys
from pathlib import Path


MX_OPERATOR = "Trueque Digital, S.A. de C.V."
CO_OPERATOR = "FLUXONE COLOMBIA S.A.S. · NIT 901.253.464-8"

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
    if m and "Tabla de contenido" in frag[:m.start()]:
        frag = frag[m.start():]
    frag = re.sub(r"<p>\s*(<strong>)?\s*\*{3}\s*(</strong>)?\s*</p>", "", frag)
    frag = re.sub(r'<span>\d+</span>', "", frag)

    # numerar h1 que vienen sin número (numeración automática de Word) y bajar niveles
    counter = 0
    used = set()

    def h1(m):
        nonlocal counter
        if "nonum" in m.group(1):
            inner = re.sub(r"\s+", " ", re.sub(r"</?strong>", "", m.group(2))).strip()
            return f'<h2 id="{slugify(inner)}">{inner}</h2>'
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


