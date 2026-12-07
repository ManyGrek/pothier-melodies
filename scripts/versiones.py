#!/usr/bin/env python3
"""Genera las versiones experimentales del Prefacio: paralela e interlineal.

La fuente del texto francés es SIEMPRE capitulos/00-prefacio.tex (la edición
principal). De ahí se extraen los párrafos de Pothier (sin glosas ni notas) y
los comentarios. Las traducciones viven en:

  versiones/prefacio-es.tex          traducción española, párrafo por párrafo
  versiones/prefacio-interlineal.txt palabra por palabra (formato abajo)

y el script escribe versiones/gen/*.tex, que leen paralela.tex e
interlineal.tex.

El script COMPRUEBA que el francés del archivo interlineal coincide letra por
letra con el de la edición principal, y que la traducción paralela tiene el
mismo número de párrafos. Si no, se detiene.

Formato de prefacio-interlineal.txt
  - Párrafos separados por una línea en blanco (mismo orden que el original).
  - Cada palabra: frances=español. Un guion bajo _ equivale a un espacio,
    para unidades de varias palabras: de_bonne_heure=muy_pronto
  - Sin '=' la palabra va sin traducción (puntuación suelta, p. ej. ':').
  - Se admite formato LaTeX sin espacios: \\textsc{Toutefois}=sin_embargo
  - Líneas de directiva, en su posición dentro del párrafo:
      @pag PDF PÁGINA         marca de página original  (@pag 10 4)
      @man texto francés | traducción   manchette
      @firma                  (primera línea del párrafo de la firma)

Uso:  python3 scripts/versiones.py
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAP = RAIZ / "capitulos" / "00-prefacio.tex"
VER = RAIZ / "versiones"
GEN = VER / "gen"


# ------------------------------------------------------------------ utilidades
def grupo(s, i, a="{", c="}"):
    assert s[i] == a, (s[i:i + 30])
    p, j = 0, i
    while j < len(s):
        ch = s[j]
        if ch == "\\":
            j += 2
            continue
        if ch == a:
            p += 1
        elif ch == c:
            p -= 1
            if p == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError("grupo sin cerrar")


def sin_comentarios(t):
    """Como TeX: '%' elimina el resto de la línea y también el salto de línea
    (y los espacios iniciales de la línea siguiente)."""
    out = []
    pegar = False
    for l in t.splitlines():
        if pegar:
            l = l.lstrip()
        m = re.search(r"(?<!\\)%", l)
        if m:
            out.append(l[:m.start()])
            pegar = True
        else:
            out.append(l + "\n")
            pegar = False
    return "".join(out)


def quitar_macro(t, nombre, conservar=None):
    """Sustituye \\nombre[opt]{a}{b}... ; conservar = índice del argumento
    obligatorio que se deja (o None para borrar todo)."""
    out, i = [], 0
    pat = re.compile(r"\\" + nombre + r"(?![a-zA-Z])")
    while True:
        m = pat.search(t, i)
        if not m:
            out.append(t[i:])
            return "".join(out)
        out.append(t[i:m.start()])
        j = m.end()
        args = []
        while j < len(t) and t[j] in "[{":
            if t[j] == "[":
                _, j = grupo(t, j, "[", "]")
            else:
                a, j = grupo(t, j)
                args.append(a)
            if nombre in ("gram", "manchette") and len(args) == 1:
                break
            if nombre == "glosa" and len(args) == 2:
                break
            if nombre == "pagorig" and len(args) == 1:
                break
        if conservar is not None:
            out.append(args[conservar])
        i = j


# --------------------------------------------------------------- extracción
def bloques_prefacio():
    """Lista de ('par', latex) / ('coment', latex) / ('firma', latex)."""
    t = CAP.read_text(encoding="utf-8")
    t = t[t.index("\\capitulo{Préface.}"):]
    t = t[t.index("\n") + 1:]
    t = sin_comentarios(t)
    bloques = []
    pos = 0
    pat = re.compile(r"\\begin\{comentario\}.*?\\end\{comentario\}|"
                     r"\\begin\{flushright\}.*?\\end\{flushright\}", re.S)
    for m in pat.finditer(t):
        bloques += [("par", p) for p in parrafos(t[pos:m.start()])]
        tipo = "coment" if m.group().startswith("\\begin{comentario}") else "firma"
        bloques.append((tipo, m.group()))
        pos = m.end()
    bloques += [("par", p) for p in parrafos(t[pos:])]
    return bloques


def parrafos(t):
    return [p.strip() for p in re.split(r"\n\s*\n", t) if p.strip()]


def limpiar_par(p):
    """Texto de Pothier en LaTeX, sin glosas ni notas (conserva manchettes,
    \\pagorig, \\lettrine, \\textsc, \\emph)."""
    p = quitar_macro(p, "gram")
    p = quitar_macro(p, "glosa", conservar=0)
    return " ".join(p.split())


def texto_plano(p):
    """Para comparar: solo las letras de Pothier."""
    p = quitar_macro(p, "manchette")
    p = quitar_macro(p, "pagorig")
    p = re.sub(r"\\lettrine\{(.*?)\}\{(.*?)\}", r"\1\2", p)
    p = re.sub(r"\\(textsc|emph|textit)\{([^{}]*)\}", r"\2", p)
    p = p.replace("\\\\", " ").replace("\\ ", " ").replace("\\,", "").replace("\\par", "")
    p = re.sub(r"\\begin\{tabular\}\{\w+\}", " ", p)
    p = re.sub(r"\\begin\{\w+\}|\\end\{\w+\}", " ", p)
    p = re.sub(r"\{(.*?)\}", r"\1", p)
    p = p.replace("’", "'").replace("``", '"').replace("''", '"')
    p = re.sub(r"\s+", " ", p).strip()
    p = re.sub(r"\s+([,.;:)])", r"\1", p)   # tolera espacios antes de signos
    return re.sub(r"\s*\|\s*", " ", p)


# ----------------------------------------------------------------- paralela
MANCHETTES_ES = {
    "Notre époque se reprend à étudier et à aimer le passé.":
        "Nuestra época vuelve a estudiar y a amar el pasado.",
    "Restauration du chant grégorien.": "Restauración del canto gregoriano.",
    "Antiphonaires de S. Gall et de Montpellier.":
        "Antifonarios de San Gall y de Montpellier.",
    "Commission rémo-cambrésienne.": "Comisión de Reims y Cambrai.",
    "Théorie véritable de l’exécution du plain-chant.":
        "Teoría verdadera de la ejecución del canto llano.",
    "Circonstances qui ont amené le présent travail.":
        "Circunstancias que han dado lugar al presente trabajo.",
    "Conditions d’une restauration complète du chant grégorien.":
        "Condiciones de una restauración completa del canto gregoriano.",
    "Intérêt que doit inspirer le vrai plain-chant à tous les musiciens.":
        "Interés que el verdadero canto llano debe despertar en todos los músicos.",
}


def manchettes_de(p):
    res, i = [], 0
    while True:
        k = p.find("\\manchette{", i)
        if k < 0:
            return res
        a, i = grupo(p, k + len("\\manchette"))
        res.append(a)


def generar_paralela(bloques):
    es = parrafos(sin_comentarios((VER / "prefacio-es.tex").read_text(encoding="utf-8")))
    pars = [b for b in bloques if b[0] in ("par", "firma")]
    if len(es) != len(pars):
        sys.exit(f"ERROR: la traducción tiene {len(es)} párrafos y el original {len(pars)}")
    out = ["% GENERADO por scripts/versiones.py; no editar a mano."]
    k = 0
    abierto = False
    for tipo, b in bloques:
        if tipo == "coment":
            if abierto:
                out.append("\\end{paracol}")
                abierto = False
            out.append(b)
            continue
        if not abierto:
            out.append("\\begin{paracol}{2}")
            abierto = True
        else:
            out.append("\\switchcolumn*")
        fr = limpiar_par(b)
        mans = manchettes_de(fr)
        cab_fr = "".join(f"\\manchettecol{{{m}}}" for m in mans)
        cab_es = "".join(f"\\manchettecol{{{MANCHETTES_ES[m]}}}" for m in mans)
        fr = quitar_macro(fr, "manchette")
        out.append(f"{cab_fr}\n{fr}\n\\switchcolumn\n{cab_es}\n\\begin{{espanol}}{es[k]}\\end{{espanol}}")
        k += 1
    if abierto:
        out.append("\\end{paracol}")
    (GEN / "prefacio-paralela.tex").write_text("\n\n".join(out) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- interlineal
def leer_interlineal():
    texto = (VER / "prefacio-interlineal.txt").read_text(encoding="utf-8")
    pars = []
    for bloque in re.split(r"\n\s*\n", texto):
        items = []
        for linea in bloque.splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("%"):
                continue
            if linea.startswith("@"):
                items.append(("dir", linea))
                continue
            for tok in linea.split():
                fr, _, es = tok.partition("=")
                items.append(("w", fr.replace("_", " "), es.replace("_", " ")))
        if items:
            pars.append(items)
    return pars


def generar_interlineal(bloques):
    pars_il = leer_interlineal()
    originales = [b for b in bloques if b[0] in ("par", "firma")]
    if len(pars_il) != len(originales):
        sys.exit(f"ERROR: interlineal con {len(pars_il)} párrafos; el original tiene {len(originales)}")
    errores = 0
    latex_pars = []
    for n, (items, (_, orig)) in enumerate(zip(pars_il, originales), 1):
        fr_plano = texto_plano(" ".join(i[1] for i in items if i[0] == "w"))
        or_plano = texto_plano(limpiar_par(orig))
        if fr_plano != or_plano:
            errores += 1
            a, b = fr_plano.split(), or_plano.split()
            k = next((x for x in range(min(len(a), len(b))) if a[x] != b[x]), min(len(a), len(b)))
            print(f"ERROR párrafo {n}: difiere en la palabra {k + 1}:\n"
                  f"  interlineal: {' '.join(a[max(0, k - 4):k + 5])}\n"
                  f"  original:    {' '.join(b[max(0, k - 4):k + 5])}", file=sys.stderr)
        partes, firma = [], False
        for it in items:
            if it[0] == "dir":
                d = it[1]
                if d.startswith("@pag"):
                    _, pdf, pag = d.split()
                    partes.append(f"\\pagorig[{pdf}]{{{pag}}}")
                elif d.startswith("@man"):
                    f, _, e = d[4:].partition("|")
                    partes.append(f"\\manchetteil{{{f.strip()}}}{{{e.strip()}}}")
                elif d.startswith("@firma"):
                    firma = True
                continue
            _, fr, es = it
            partes.append(f"\\il{{{fr}}}{{{es}}}")
        cuerpo = " ".join(partes)
        if firma:
            cuerpo = "\\begin{flushright}" + cuerpo + "\\end{flushright}"
        latex_pars.append(cuerpo)
    if errores:
        sys.exit(f"{errores} párrafo(s) no coinciden con la edición principal")
    out = ["% GENERADO por scripts/versiones.py; no editar a mano."]
    k = 0
    for tipo, b in bloques:
        if tipo == "coment":
            out.append(b)
        else:
            out.append(latex_pars[k])
            k += 1
    (GEN / "prefacio-interlineal.tex").write_text("\n\n".join(out) + "\n", encoding="utf-8")
    return sum(1 for p in pars_il for i in p if i[0] == "w")


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    bloques = bloques_prefacio()
    if "--texto" in sys.argv:          # muestra el francés limpio, para trabajar
        for t, b in bloques:
            if t != "coment":
                print(texto_plano(limpiar_par(b)), end="\n\n")
        return
    generar_paralela(bloques)
    n = generar_interlineal(bloques)
    print(f"Versiones generadas en versiones/gen/ (interlineal: {n} palabras, francés verificado)")


if __name__ == "__main__":
    main()
