# Estado de la edición

Última actualización: 2026-12-07.

## Resumen

Desde el 2026-12-07 la edición principal es **interlineal**: cada palabra de
Pothier lleva debajo su traducción en contexto (elegido por el lector frente a
las notas de vocabulario y a la versión paralela).

| Capítulo | Fuente | Págs. libro | Págs. PDF | Texto | Ayudas | Comentarios | Ejemplos |
|---|---|---|---|---|---|---|---|
| Preliminares (portada, epígrafe, dedicatoria) | `capitulos/00-prefacio.txt` (bloque `@latex`) | — | 5–7 | cotejado | en recuadro | 2 | — |
| Préface | `capitulos/00-prefacio.txt` | 3–7 (numeración propia) | 9–13 | cotejado | interlineal ✔ (1262 palabras), 48 notas, 175 `@glosa` (glosario: 173 entradas) | 5 | no tiene |
| I. Excellence et caractère du chant liturgique | — | 1–… | 15–… | pendiente | | | |

PDF compilado: `pdf/pothier-estudio.pdf` (19 págs.).

## Formato de trabajo

- Fuente única por capítulo: `capitulos/NN-nombre.txt` (formato descrito en la
  cabecera de `scripts/interlineal.py`): `frances=español` palabra por palabra,
  y directivas `@pag`, `@man`, `@nota`, `@glosa`, `@comentario`, `@latex`, `@firma`.
- `python3 scripts/interlineal.py` genera `capitulos/gen/NN-nombre.tex` y
  `glosario.tex` (ambos **no se editan a mano**); avisa si una `@glosa` se repite
  en un capítulo. Añadir la etiqueta de cada capítulo nuevo en `ETIQUETAS`.
- Compilar todo: `python3 scripts/interlineal.py && latexmk`.
- Las notas al pie ya no glosan vocabulario (está bajo cada palabra): solo
  gramática, falsos amigos y paráfrasis de frases difíciles.
- Al pasar el Prefacio al formato nuevo, un script de conversión comprobó que
  el francés coincide letra por letra con la transcripción cotejada anterior.

### Versión paralela (congelada)

`pdf/pothier-estudio-paralela.pdf` (6 págs.; fuente `paralela.tex`,
`versiones/prefacio-es.tex`, `versiones/gen/prefacio-paralela.tex`):
francés y traducción de trabajo en dos columnas, **solo para el Prefacio**,
como muestra. No se hará para los capítulos siguientes ni se regenera; si se
corrige el francés del Prefacio, esta versión no se actualiza. `latexmk` aún la
compila.

## Equivalencia de páginas

- **Prefacio**: numeración propia 3–7 = PDF 9–13 (página impresa = PDF − 6). La p. 3 no lleva número impreso; el resto sí.
- **Cuerpo del libro**: comprobado al inicio del cap. I: p. 1 = PDF 15, p. 3 = PDF 17 (página = PDF − 14). Volver a comprobarlo en cada capítulo.
- PDF 8 en blanco; PDF 14 = *Table des matières* del original (no transcrita: el índice lo genera LaTeX).

## Erratas del autor (PDF 283)

- Ninguna afecta al Prefacio.
- Las correcciones menores del párrafo final de la fe de erratas que citan «page 1» y «page 3» corresponden al **cap. I**:
  p. 1, l. 5: *qui* → *qu'il*; p. 3, l. 7 antes del final: *produit* → *produits* (en PDF 17: «ou produit elle-même»). Aplicarlas al transcribir el cap. I.

## Prefacio: decisiones y dudas

- El Prefacio está entero **en cursiva** en el original; se compone en redonda, y lo que el original pone en redonda (*fac simile*, *Credo*, *Gloria*, títulos de Gontier y Bonhomme) va con `\emph`.
- Se conservan grafías de 1880: *rhythme*, *très-rares*, *non-seulement*, *Eglise* sin tilde, *Pie IX.* con punto.
- p. 4, *Il eut fallu*: el original imprime *eut* sin circunflejo (hoy *eût*). Se transcribe tal cual; lo explica una nota.
- p. 4, *excite* (sin acento): es presente histórico, coherente con *soit posée*; no es errata.
- p. 3 «la philosophie. la» y p. 4 «cution. dans»: el signo impreso parece un punto; por el sentido son comas y se transcriben como coma (comentado en la cabecera del .txt).
- Dedicatoria (PDF 7): dos manchas de imprenta entre AFFULGET/UTIQUE y SPES/DE; no son letras.
- p. 7: viñeta final con filacteria «Laus Deo», no reproducida.
- No hay pasajes ilegibles (`\ilegible`).

### Preguntas abiertas (formuladas así en los comentarios)

- Mocquereau (*Le Nombre musical grégorien*) frente al ritmo oratorio de Pothier: ¿en qué puntos exactos se separan?
- Semiología (Cardine): ¿cómo se relacionan sus matices de duración con el rechazo de Pothier a las «notes longues ou brèves» de Reims-Cambrai?
- ¿«La vraie musique de l'avenir» alude a la *Zukunftsmusik* de Wagner?
- ¿Fecha de san Odón elegida a propósito? ¿Quién redactó el Prefacio (Pothier o la comunidad)?
- Procedencia del epígrafe de Guéranger (PDF 6): no indicada por Pothier.

## Ejemplos musicales

| Ejemplo | Recorte | GABC | Verificado |
|---|---|---|---|
| (el Prefacio no tiene ejemplos) | | | |

## Notas técnicas

- `scripts/setup.sh` instala también `fonts-texgyre` (Pagella y Heros, que no venían con TeX Live de Debian).
- Compilar: `python3 scripts/interlineal.py && latexmk` (`.latexmkrc`: LuaLaTeX, `-shell-escape`, salida en `build/`, compila `main.tex` y `paralela.tex`).
- Gregorio 6.0.0: binario y `gregoriotex.sty` coinciden (probado con una partitura mínima). Ojo: `\gregorioscore{x}` sin opción **no** compila el .gabc; hay que usar `\gregorioscore[a]{x}` (así está en la macro `\revision`). Evitar que el nombre de la partitura coincida con un .tex.
- Notas al pie numeradas por página (`footmisc`, opción `perpage`). En el texto interlineal la llamada va con `\ilnota` y el texto con `\footnotetext` (lo genera el script).
- Queda un `Overfull \vbox` de 3,5 pt en la p. 5 (rutina de salida, por la profundidad de la última línea interlineal); no se ve en la página.
- Facsímil de la portada en `facsimiles/portada.jpg` (carpeta añadida a la estructura de CLAUDE.md: no es un ejemplo musical).
