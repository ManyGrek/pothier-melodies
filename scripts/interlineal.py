#!/usr/bin/env python3
"""Genera los capítulos interlineales y el glosario.

Fuente: capitulos/NN-nombre.txt  (una por capítulo; ver formato abajo)
Salida: capitulos/gen/NN-nombre.tex  y  glosario.tex   (no editar a mano)

FORMATO DE LA FUENTE
  Líneas que empiezan por % : comentarios, se ignoran.
  Una línea en blanco separa párrafos de Pothier.

  Palabras:  frances=español   (cada una con su traducción EN CONTEXTO)
    _              equivale a un espacio:  de_bonne_heure=muy_pronto
    sin '='        la palabra va sin traducción (p. ej. ':' o el 'pas' de ne…pas)
    LaTeX sin espacios dentro:  \\textsc{Toutefois}=sin_embargo  \\emph{Credo},=Credo

  Directivas (una por línea, en su posición dentro del texto):
    @capitulo Título | título corto para la cabecera
    @pag PDF PÁGINA              página original:  @pag 10 4
    @man francés | español       manchette de Pothier y su traducción
    @firma                       el párrafo siguiente va alineado a la derecha
    @nota texto LaTeX            nota al pie (gramática, falso amigo, paráfrasis);
                                 la llamada va en la palabra anterior
    @glosa lema = traducción     entrada del glosario (no se imprime en el texto);
                                 solo la primera vez en cada capítulo
    @comentario Título           recuadro de comentario, en LaTeX, hasta @fin
    @latex                       LaTeX tal cual, hasta @fin
    @fin

Uso:  python3 scripts/interlineal.py
"""
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAPS = RAIZ / "capitulos"
GEN = CAPS / "gen"
# Etiqueta corta de cada capítulo para el glosario
ETIQUETAS = {
    "00-prefacio": "Préf.",
}


def leer(fuente):
    """Devuelve la lista de elementos de la fuente, en orden."""
    items = []
    bloque = None          # ('latex'|'comentario', título, [líneas])
    for n, linea in enumerate(fuente.read_text(encoding="utf-8").splitlines(), 1):
        if bloque is not None:
            if linea.strip() == "@fin":
                items.append(("bloque", bloque[0], bloque[1], "\n".join(bloque[2])))
                bloque = None
            else:
                bloque[2].append(linea)
            continue
        s = linea.strip()
        if s.startswith("%"):
            continue
        if not s:
            items.append(("par",))
            continue
        if s.startswith("@"):
            cmd, _, resto = s.partition(" ")
            resto = resto.strip()
            if cmd in ("@latex", "@comentario"):
                bloque = (cmd[1:], resto, [])
            elif cmd in ("@capitulo", "@pag", "@man", "@firma", "@nota", "@glosa"):
                items.append((cmd[1:], resto, n))
            else:
                sys.exit(f"{fuente.name}:{n}: directiva desconocida {cmd}")
            continue
        for tok in s.split():
            fr, _, es = tok.partition("=")
            items.append(("w", fr.replace("_", " "), es.replace("_", " ")))
    if bloque is not None:
        sys.exit(f"{fuente.name}: falta @fin")
    return items


def generar(fuente, glosario, avisos):
    etiqueta = ETIQUETAS.get(fuente.stem, fuente.stem)
    items = leer(fuente)
    out = [f"% GENERADO por scripts/interlineal.py desde capitulos/{fuente.name}.",
           "% No editar: los cambios se hacen en el .txt."]
    par = []            # ('w', fr, es) o ('raw', latex) del párrafo en curso
    notas = {}          # índice en par -> lista de notas
    firma = False
    vistas = set()

    def cerrar_par():
        nonlocal par, notas, firma
        if par:
            partes = []
            for k, p in enumerate(par):
                if p[0] == "raw":
                    partes.append(p[1])
                elif k in notas:
                    texto = "\\par ".join(notas[k])
                    partes.append(f"\\ilnota{{{p[1]}}}{{{p[2]}}}"
                                  f"\\footnotetext{{\\foreignlanguage{{spanish}}{{{texto}}}}}")
                else:
                    partes.append(f"\\il{{{p[1]}}}{{{p[2]}}}")
            cuerpo = "\n".join(partes)
            if firma:
                out.append("\\begin{parrafoil}\\raggedleft\\noindent\n" + cuerpo
                           + "\n\\end{parrafoil}")
            else:
                out.append("\\begin{parrafoil}\n" + cuerpo + "\n\\end{parrafoil}")
        par, notas, firma = [], {}, False

    for it in items:
        tipo = it[0]
        if tipo == "par":
            cerrar_par()
        elif tipo == "bloque":
            cerrar_par()
            if it[1] == "latex":
                out.append(it[3])
            else:
                out.append(f"\\begin{{comentario}}[{it[2]}]\n{it[3]}\n\\end{{comentario}}")
        elif tipo == "capitulo":
            cerrar_par()
            titulo, _, cab = it[1].partition("|")
            cab = cab.strip() or titulo.strip()
            out.append(f"\\capitulo{{{titulo.strip()}}}{{{cab}}}")
        elif tipo == "firma":
            cerrar_par()
            firma = True
        elif tipo == "pag":
            pdf, pag = it[1].split()
            par.append(("raw", f"\\pagorig[{pdf}]{{{pag}}}"))
        elif tipo == "man":
            fr, _, es = it[1].partition("|")
            par.append(("raw", f"\\manchetteil{{{fr.strip()}}}{{{es.strip()}}}"))
        elif tipo == "nota":
            k = max((i for i, p in enumerate(par) if p[0] == "w"), default=None)
            if k is None:
                sys.exit(f"{fuente.name}:{it[2]}: @nota sin palabra anterior en el párrafo")
            notas.setdefault(k, []).append(it[1])
        elif tipo == "glosa":
            lema, _, trad = it[1].partition("=")
            lema, trad = lema.strip(), trad.strip()
            k = clave(lema)
            if (k, trad) in vistas:
                avisos.append(f"{fuente.name}:{it[2]}: «{lema} = {trad}» repetida en este capítulo")
            vistas.add((k, trad))
            e = glosario.setdefault(k, {"lema": lema, "trads": [], "caps": []})
            if trad and trad not in e["trads"]:
                e["trads"].append(trad)
            if etiqueta not in e["caps"]:
                e["caps"].append(etiqueta)
        elif tipo == "w":
            _, fr, es = it
            par.append(("w", fr, es))
    cerrar_par()
    GEN.mkdir(exist_ok=True)
    (GEN / f"{fuente.stem}.tex").write_text("\n\n".join(out) + "\n", encoding="utf-8")
    return sum(1 for i in items if i[0] == "w")


def clave(lema):
    base = lema.lower().replace("œ", "oe").replace("æ", "ae")
    base = unicodedata.normalize("NFD", base)
    base = "".join(c for c in base if unicodedata.category(c) != "Mn")
    base = re.sub(r"\\[a-z]+", "", base)
    base = re.sub(r"^(s’|s'|se |l’|l'|d’|d')", "", base)
    return re.sub(r"[^a-z ]", "", base).strip()


def escribir_glosario(glosario):
    lineas = [
        "% glosario.tex — GENERADO por scripts/interlineal.py (líneas @glosa de",
        "% capitulos/*.txt); no editar a mano.",
        "\\chapter*{\\foreignlanguage{spanish}{Glosario}}",
        "\\addcontentsline{toc}{chapter}{\\foreignlanguage{spanish}{Glosario}}",
        "\\markboth{Glosario}{Glosario}",
        "\\begin{otherlanguage}{spanish}",
        "{\\small\\sffamily Palabras y giros que conviene aprender, con su",
        "traducción y el capítulo donde aparecen por primera vez.",
        "\\falsoamigo\\ marca los falsos amigos.\\par}",
        "\\end{otherlanguage}",
        "\\medskip",
        "\\begin{multicols}{2}\\raggedright",
    ]
    for k in sorted(glosario):
        e = glosario[k]
        lineas.append(f"\\entrada{{{e['lema']}}}{{{'; '.join(e['trads'])}}}{{{', '.join(e['caps'])}}}")
    lineas.append("\\end{multicols}")
    (RAIZ / "glosario.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main():
    glosario, avisos = {}, []
    for f in sorted(CAPS.glob("*.txt")):
        n = generar(f, glosario, avisos)
        print(f"capitulos/gen/{f.stem}.tex: {n} palabras")
    escribir_glosario(glosario)
    print(f"glosario.tex: {len(glosario)} entradas")
    for a in avisos:
        print("AVISO:", a, file=sys.stderr)


if __name__ == "__main__":
    main()
