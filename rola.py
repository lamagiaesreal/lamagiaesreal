import html
import random
import re
import urllib.request
import xml.etree.ElementTree as ET

PLAYLIST = "PLpzGOBU1_dehp64WuSjQ14PgfxTM0MPr-"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


def leer_canciones(xml):
    raiz = ET.fromstring(xml)
    return [(e.findtext("yt:videoId", namespaces=NS), e.findtext("a:title", namespaces=NS))
            for e in raiz.findall("a:entry", NS)]


def actualizar(readme, video, titulo):
    enlace = f"https://www.youtube.com/watch?v={video}&list={PLAYLIST}"
    bloque = f'''<!-- ROLA:INICIO -->
<div align="center">
  <a href="{html.escape(enlace)}">
    <img width="320" src="https://img.youtube.com/vi/{video}/hqdefault.jpg" alt="{html.escape(titulo)}"/>
  </a>
  <br>
  <b>{html.escape(titulo)}</b>
</div>
<!-- ROLA:FIN -->'''
    return re.sub(r"<!-- ROLA:INICIO -->.*?<!-- ROLA:FIN -->", lambda _: bloque, readme, flags=re.S)


if __name__ == "__main__":
    url = f"https://www.youtube.com/feeds/videos.xml?playlist_id={PLAYLIST}"
    with urllib.request.urlopen(url) as respuesta:
        canciones = leer_canciones(respuesta.read())
    if not canciones:
        raise SystemExit("La playlist no devolvió canciones")
    video, titulo = random.choice(canciones)
    with open("README.md", encoding="utf-8") as archivo:
        contenido = archivo.read()
    with open("README.md", "w", encoding="utf-8") as archivo:
        archivo.write(actualizar(contenido, video, titulo))