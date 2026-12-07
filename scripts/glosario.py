#!/usr/bin/env python3
"""Regenera glosario.tex a partir de las glosas de capitulos/*.tex.

Lee cada \\glosa[lema]{palabra}{traducción; nota} y escribe una entrada por
lema (o por palabra, si no hay lema) con la traducción (lo que va antes del
primer «;» de nivel superior) y los capítulos donde aparece.

Además avisa si una palabra se glosa dos veces en el mismo capítulo
(regla: glosar solo la primera vez en cada capítulo).

Uso:  python3 scripts/glosario.py
"""
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# Etiqueta corta de cada capítulo para las referencias del glosario
ETIQUETAS = {
    "00-prefacio": "Préf.",
}


def leer_grupo(s, i, abre="{", cierra="}"):
    """Devuelve (contenido, índice tras el cierre) del grupo que empieza en s[i]."""
    assert s[i] == abre
    prof, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == abre:
            prof += 1
        elif c == cierra:
            prof -= 1
            if prof == 0:
                return s[i + 1 : j], j + 1
        j += 1
    raise ValueError("grupo sin cerrar")


def sin_comentarios(texto):
    return "\n".join(re.sub(r"(?<!\\)%.*", "", l) for l in texto.splitlines())


def glosas(texto):
    texto = sin_comentarios(texto)
    for m in re.finditer(r"\\glosa(?![a-zA-Z])", texto):
        i = m.end()
        while texto[i].isspace():
            i += 1
        lema = None
        if texto[i] == "[":
            lema, i = leer_grupo(texto, i, "[", "]")
        while texto[i].isspace():
            i += 1
        palabra, i = leer_grupo(texto, i)
        while texto[i].isspace():
            i += 1
        trad, i = leer_grupo(texto, i)
        yield lema, palabra, trad


def limpiar(t):
    """Quita macros de formato sencillas para el lema."""
    t = re.sub(r"\\(textsc|textit|emph|textbf)\{([^{}]*)\}", r"\2", t)
    return " ".join(t.split())


def primera_parte(trad):
    """Traducción hasta el primer ';' o '.' de nivel superior."""
    prof = 0
    for k, c in enumerate(trad):
        if c == "{":
            prof += 1
        elif c == "}":
            prof -= 1
        elif c in ";." and prof == 0:
            # no cortar en abreviaturas como «qqch.»
            return trad[:k].strip()
    return trad.strip()


def clave(lema):
    base = lema.lower().replace("œ", "oe").replace("æ", "ae")
    base = unicodedata.normalize("NFD", base)
    base = "".join(c for c in base if unicodedata.category(c) != "Mn")
    base = re.sub(r"^(s’|s'|se |l’|l'|d’|d')", "", base)
    return re.sub(r"[^a-z ]", "", base)


def main():
    entradas = {}
    avisos = []
    for f in sorted((RAIZ / "capitulos").glob("*.tex")):
        etiqueta = ETIQUETAS.get(f.stem, f.stem)
        vistas = set()
        for lema, palabra, trad in glosas(f.read_text(encoding="utf-8")):
            lema = limpiar(lema if lema else palabra)
            forma = limpiar(palabra)
            k = clave(lema)
            if (k, clave(forma)) in vistas:
                avisos.append(f"{f.name}: «{forma}» glosada más de una vez")
            vistas.add((k, clave(forma)))
            e = entradas.setdefault(k, {"lema": lema, "formas": [],
                                        "falso": False, "caps": []})
            t = " ".join(primera_parte(trad).split())
            if forma.lower() != lema.lower():
                e["formas"].append(f"\\textit{{{forma}}}: {t}")
            elif not any(x.startswith("=") for x in e["formas"]):
                e["formas"].insert(0, "=" + t)
            if "\\falsoamigo" in trad:
                e["falso"] = True
            if etiqueta not in e["caps"]:
                e["caps"].append(etiqueta)

    lineas = [
        "% glosario.tex — GENERADO por scripts/glosario.py; no editar a mano.",
        "% Para cambiar una entrada, corrige la \\glosa en el capítulo y vuelve",
        "% a ejecutar:  python3 scripts/glosario.py",
        "\\chapter*{\\foreignlanguage{spanish}{Glosario}}",
        "\\addcontentsline{toc}{chapter}{\\foreignlanguage{spanish}{Glosario}}",
        "\\markboth{Glosario}{Glosario}",
        "\\begin{otherlanguage}{spanish}",
        "{\\small\\sffamily Palabras glosadas en las notas, con la primera",
        "traducción dada y el capítulo donde aparecen. Los verbos van en",
        "infinitivo cuando la nota da el lema. \\falsoamigo\\ marca los falsos amigos.\\par}",
        "\\end{otherlanguage}",
        "\\medskip",
        "\\begin{multicols}{2}\\raggedright",
    ]
    for k in sorted(entradas, key=lambda x: (x, entradas[x]["lema"])):
        e = entradas[k]
        partes = [x[1:] if x.startswith("=") else x for x in e["formas"]]
        trad = "; ".join(partes)
        trad = trad.replace("\\falsoamigo:", "").replace("\\falsoamigo", "").strip(" ,:")
        if e["falso"]:
            trad += " (\\falsoamigo)"
        lineas.append(f"\\entrada{{{e['lema']}}}{{{trad}}}{{{', '.join(e['caps'])}}}")
    lineas.append("\\end{multicols}")
    (RAIZ / "glosario.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"glosario.tex: {len(entradas)} entradas")
    for a in avisos:
        print("AVISO:", a, file=sys.stderr)


if __name__ == "__main__":
    main()
