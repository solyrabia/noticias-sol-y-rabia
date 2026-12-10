#!/usr/bin/env python3
"""Generador de la web de noticias. Uso:  python3 generar.py
Lee noticias.json + plantillas/ y crea la carpeta salida/ lista para subir al hosting."""
import html, json, re, shutil, sys, unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

RAIZ = Path(__file__).parent
SALIDA = RAIZ / "salida"
OBLIGATORIOS = ["titulo", "categoria", "fecha", "resumen", "texto"]
ICONOS = json.loads((RAIZ / "plantillas" / "iconos.json").read_text(encoding="utf-8"))
YT = re.compile(r"^https?://(?:www\.|m\.)?(?:youtube\.com/(?:watch\?(?:\S*?&)?v=|shorts/|embed/)|youtu\.be/)([\w-]{11})\S*$")
PERMISOS_VIDEO = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"


def icono(u):
    host = (urlparse(u).hostname or "").lower()
    for clave, rx in ICONOS["hosts"]:
        if re.search(rx, host):
            return f'<svg class="ico" viewBox="0 0 20 20" aria-hidden="true">{ICONOS["svg"][clave]}</svg>'
    return ""


def slug(texto):
    s = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    if len(s) > 60:
        s = s[:60].rsplit("-", 1)[0]
    return s or "noticia"


def leer(nombre):
    return (RAIZ / "plantillas" / nombre).read_text(encoding="utf-8")


def pintar(plantilla, datos):
    for clave, valor in datos.items():
        plantilla = plantilla.replace("{{" + clave + "}}", str(valor))
    return plantilla


def txt(s):
    return html.escape(s, quote=False)


def atr(s):
    return html.escape(s, quote=True)


def inline(s):
    """*cursiva*, **negrita** y [texto](enlace)"""
    s = txt(s)

    def enlace(m):
        t, u = m.group(1), m.group(2)
        ext = ' target="_blank" rel="noopener"' if re.match(r"https?:", u) else ""
        return f'<a href="{u}"{ext}>{icono(u)}{t}</a>'

    s = re.sub(r"\[([^\]]+)\]\(((?:https?://|mailto:|[\w./#-])[^)\s]*)\)", enlace, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)


def bloques(parrafos):
    out = []
    for p in parrafos:
        m = re.match(r"^## (.+)$", p)
        if m:
            out.append(f'<h2 class="sub">{inline(m.group(1))}</h2>\n')
            continue
        m = re.match(r"^!\[(.*?)\]\((.+?)\)$", p)
        if m:
            out.append(f'<figure><img src="{atr(m.group(2))}" alt="{atr(m.group(1))}" loading="lazy"></figure>\n')
            continue
        m = YT.match(p.strip())
        if m:
            out.append(f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{m.group(1)}" title="Vídeo de YouTube" loading="lazy" allow="{PERMISOS_VIDEO}" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>\n')
            continue
        out.append("<p>" + inline(p).replace("\n", "<br>\n") + "</p>\n")
    return "".join(out)


def fondo(n):
    if n.get("imagen"):
        return f"background:url('{n['imagen']}') center 35%/cover"
    c1, c2 = n.get("color1", "#d7261e"), n.get("color2", "#2a0a07")
    return f"background:linear-gradient(135deg,{c1},{c2})"


def portada(n):
    if n.get("imagen"):
        return f'<img class="hero" src="{atr(n["imagen"])}" alt="{atr(n["titulo"])}">'
    return f'<div class="img" style="{fondo(n)}">{n.get("emoji", "")}</div>'


def main():
    datos = json.loads((RAIZ / "noticias.json").read_text(encoding="utf-8"))
    sitio, lema = datos.get("sitio", "Mi web de rock"), datos.get("lema", "")
    noticias = datos["noticias"]
    if not noticias:
        sys.exit("Error: noticias.json no tiene ninguna noticia")

    usados = set()
    for i, n in enumerate(noticias, 1):
        faltan = [c for c in OBLIGATORIOS if not n.get(c)]
        if faltan:
            sys.exit(f"Error: a la noticia nº {i} le faltan los campos: {', '.join(faltan)}")
        base = n.get("slug") or slug(n["titulo"])
        nombre, k = base, 2
        while nombre in usados:
            nombre, k = f"{base}-{k}", k + 1
        usados.add(nombre)
        n["_archivo"] = nombre + ".html"
        if isinstance(n["texto"], str):
            n["texto"] = [p.strip() for p in re.split(r"\n\s*\n", n["texto"]) if p.strip()]

    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    shutil.copytree(RAIZ / "estatico", SALIDA)

    base_tpl, tarjeta_tpl = leer("base.html"), leer("tarjeta.html")
    index_tpl, noticia_tpl = leer("index.html"), leer("noticia.html")
    cabecera = datos.get("cabecera", "img/cabecera.jpg")
    if not (SALIDA / cabecera).exists():
        print(f"Aviso: no encuentro la cabecera {cabecera} en estatico/")
    comunes = {"sitio": txt(sitio), "lema": txt(lema), "anio": date.today().year, "cabecera": atr(cabecera),
                "radio_url": atr(datos.get("radio_url", "https://solyrabia.com.es/")),
                "radio_texto": txt(datos.get("radio_texto", "Escucha SOL Y RABIA Radio"))}

    def pagina(titulo, descripcion, contenido):
        return pintar(base_tpl, {**comunes, "titulo_pagina": txt(titulo),
                                 "descripcion": atr(descripcion), "contenido": contenido})

    tarjetas = "".join(pintar(tarjeta_tpl, {
        "archivo": n["_archivo"], "fondo": fondo(n), "emoji": "" if n.get("imagen") else n.get("emoji", ""),
        "categoria": txt(n["categoria"]), "titulo": txt(n["titulo"]),
        "resumen": txt(n["resumen"]), "fecha": txt(n["fecha"])}) for n in noticias)
    (SALIDA / "index.html").write_text(
        pagina(f"{sitio} · Noticias de rock", lema, pintar(index_tpl, {"tarjetas": tarjetas})),
        encoding="utf-8")

    for n in noticias:
        otras = [o for o in noticias if o is not n][:3]
        rel = ""
        if otras:
            enlaces = "".join(f'<a href="{o["_archivo"]}">{txt(o["titulo"])}</a>\n' for o in otras)
            rel = f'<div class="rel"><h2 class="sec">Te puede interesar</h2>\n{enlaces}</div>'
        contenido = pintar(noticia_tpl, {
            "portada": portada(n), "categoria": txt(n["categoria"]),
            "titulo": txt(n["titulo"]), "fecha": txt(n["fecha"]),
            "autor": txt(n.get("autor", "Redacción")), "resumen": txt(n["resumen"]),
            "parrafos": bloques(n["texto"]), "relacionadas": rel})
        (SALIDA / n["_archivo"]).write_text(
            pagina(f'{n["titulo"]} · {sitio}', n["resumen"], contenido), encoding="utf-8")

    print(f"Listo: {len(noticias)} noticia(s) generada(s) en la carpeta 'salida'. Súbela a tu hosting.")


main()
