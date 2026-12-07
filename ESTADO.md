# Estado de la edición

Última actualización: 2026-12-07.

## Resumen

| Capítulo | Archivo | Págs. libro | Págs. PDF | Texto | Glosas | Comentarios | Ejemplos |
|---|---|---|---|---|---|---|---|
| Preliminares (portada, epígrafe, dedicatoria) | `capitulos/00-prefacio.tex` | — | 5–7 | cotejado | ayudas en recuadro | 2 | — |
| Préface | `capitulos/00-prefacio.tex` | 3–7 (numeración propia) | 9–13 | cotejado | ✔ (glosario: 173 entradas) | 5 | no tiene |
| I. Excellence et caractère du chant liturgique | — | 1–… | 15–… | pendiente | | | |

PDF compilado: `pdf/pothier-estudio.pdf` (18 págs.).

## Versiones experimentales (solo el Prefacio)

Pedidas el 2026-12-07 como prueba. **Se apartan de CLAUDE.md** («no traduzcas
párrafos completos»): son PDF aparte y no sustituyen la edición de estudio.
Falta decidir si se mantienen para los capítulos siguientes.

| Versión | PDF | Fuente |
|---|---|---|
| Paralela: francés / español en dos columnas | `pdf/pothier-estudio-paralela.pdf` (6 págs.) | `paralela.tex`, `versiones/prefacio-es.tex` |
| Interlineal: cada palabra con su traducción debajo | `pdf/pothier-estudio-interlineal.pdf` (9 págs.) | `interlineal.tex`, `versiones/prefacio-interlineal.txt` |

- El francés de ambas sale de `capitulos/00-prefacio.tex` (la edición principal).
  `python3 scripts/versiones.py` genera `versiones/gen/*.tex` y **comprueba que el
  francés del archivo interlineal coincide letra por letra** con el original (1262
  palabras), y que la traducción paralela tiene el mismo número de párrafos.
  Si se corrige el francés en el capítulo, hay que corregirlo también en
  `prefacio-interlineal.txt`; el script lo detecta.
- Las traducciones son del editor (traducción de trabajo, cercana al original).
- Los comentarios en recuadro son los mismos en las tres versiones; las glosas
  en nota al pie solo están en la edición de estudio.
- Compilar todo: `python3 scripts/versiones.py && latexmk` (el `.latexmkrc`
  compila `main.tex`, `paralela.tex` e `interlineal.tex`).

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
- p. 4, *Il eut fallu*: el original imprime *eut* sin circunflejo (hoy *eût*). Se transcribe tal cual; lo explica la glosa.
- p. 4, *excite* (sin acento): es presente histórico, coherente con *soit posée*; no es errata.
- p. 3 «la philosophie. la» y p. 4 «cution. dans»: el signo impreso parece un punto; por el sentido son comas y se transcriben como coma (comentado en el .tex).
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
- Compilar: `latexmk` (lee `.latexmkrc`: LuaLaTeX, `-shell-escape`, salida en `build/`).
- Gregorio 6.0.0: binario y `gregoriotex.sty` coinciden (probado con una partitura mínima). Ojo: `\gregorioscore{x}` sin opción **no** compila el .gabc; hay que usar `\gregorioscore[a]{x}` (así está en la macro `\revision`). Evitar que el nombre de la partitura coincida con un .tex.
- Glosario: **no se edita a mano**. Se regenera con `python3 scripts/glosario.py` a partir de las `\glosa[lema]{palabra}{traducción}` de los capítulos; el script avisa si una palabra se glosa dos veces en un mismo capítulo. Añadir la etiqueta de cada capítulo nuevo en `ETIQUETAS`.
- Notas al pie numeradas por página (`footmisc`, opción `perpage`).
- Facsímil de la portada en `facsimiles/portada.jpg` (carpeta añadida a la estructura de CLAUDE.md: no es un ejemplo musical).
