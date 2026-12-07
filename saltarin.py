import json
import os
import urllib.request

CELDA, PASO, X0, Y0, DUR = 12, 15, 30, 70, 18
COLORES = {
    "NONE": "#1f2937",
    "FIRST_QUARTILE": "#0e4a5c",
    "SECOND_QUARTILE": "#0e7490",
    "THIRD_QUARTILE": "#22a7c9",
    "FOURTH_QUARTILE": "#67e8f9",
}


def obtener_semanas(usuario, token):
    consulta = """query($u: String!) { user(login: $u) { contributionsCollection {
      contributionCalendar { weeks { contributionDays { weekday contributionLevel } } } } } }"""
    peticion = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": consulta, "variables": {"u": usuario}}).encode(),
        headers={"Authorization": f"bearer {token}"},
    )
    with urllib.request.urlopen(peticion) as respuesta:
        datos = json.load(respuesta)
    return datos["data"]["user"]["contributionsCollection"]["contributionCalendar"][
        "weeks"
    ]


def generar_svg(semanas):
    ancho = X0 * 2 + len(semanas) * PASO
    alto = Y0 + 7 * PASO + 15
    inicio, fin = -20, ancho + 20
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}">',
        f'<rect width="{ancho}" height="{alto}" rx="10" fill="#0d1117"/>',
    ]

    for i, semana in enumerate(semanas):
        x = X0 + i * PASO
        t = (x + CELDA / 2 - inicio) / (fin - inicio)
        t1, t2, t3 = max(t - 0.005, 0.001), t, min(t + 0.03, 0.999)
        partes.append("<g>")
        partes.append(
            f'<animateTransform attributeName="transform" type="translate" dur="{DUR}s" '
            f'repeatCount="indefinite" values="0 0;0 0;0 5;0 0;0 0" '
            f'keyTimes="0;{t1:.4f};{t2:.4f};{t3:.4f};1"/>'
        )
        for dia in semana["contributionDays"]:
            y = Y0 + dia["weekday"] * PASO
            partes.append(
                f'<rect x="{x}" y="{y}" width="{CELDA}" height="{CELDA}" rx="2" '
                f'fill="{COLORES[dia["contributionLevel"]]}"/>'
            )
        partes.append("</g>")

    partes.append(f'''<g>
<animateTransform attributeName="transform" type="translate" dur="{DUR}s" repeatCount="indefinite" from="{inicio} {Y0}" to="{fin} {Y0}"/>
<g>
<animateTransform attributeName="transform" type="translate" dur="0.7s" repeatCount="indefinite" values="0 0;0 -32;0 0" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.2 0.7 0.5 1;0.5 0 0.8 0.3"/>
<line x1="0" y1="-26" x2="0" y2="-31" stroke="#a78bfa" stroke-width="2"/>
<circle cx="0" cy="-32" r="2.5" fill="#f0abfc"/>
<rect x="-9" y="-26" width="18" height="13" rx="4" fill="#a78bfa"/>
<rect x="-6" y="-23" width="12" height="6" rx="3" fill="#0d1117"/>
<circle cx="-2" cy="-20" r="1.5" fill="#67e8f9"/>
<circle cx="3" cy="-20" r="1.5" fill="#67e8f9"/>
<rect x="-7" y="-12" width="14" height="8" rx="2" fill="#7c3aed"/>
<rect x="-6" y="-4" width="4" height="4" fill="#a78bfa"/>
<rect x="2" y="-4" width="4" height="4" fill="#a78bfa"/>
</g>
</g>''')
    partes.append("</svg>")
    return "\n".join(partes)


if __name__ == "__main__":
    semanas = obtener_semanas(os.environ["USUARIO"], os.environ["GITHUB_TOKEN"])
    os.makedirs("dist", exist_ok=True)
    with open("dist/robot-saltarin.svg", "w", encoding="utf-8") as archivo:
        archivo.write(generar_svg(semanas))
