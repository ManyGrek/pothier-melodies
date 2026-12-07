# Pothier, *Les Mélodies grégoriennes* (1880): edición de estudio

## Qué es este proyecto

Edición de estudio en PDF de *Les Mélodies grégoriennes d'après la tradition* de Dom Joseph Pothier (Tournai, Desclée, 1880), hecha para un solo lector:

- Es hispanohablante, **principiante en francés**, lee inglés y sabe algo de latín.
- Es músico clásico (oboísta, organista) y canta gregoriano con el método de Solesmes.
- Quiere **leer a Pothier en francés**, con ayudas en español, sin una traducción completa.
- Quiere los **ejemplos musicales** dentro del PDF: primero como recortes del escaneo y después reescritos con Gregorio.

Todo lo que se dirija al lector (notas, glosas, comentarios, mensajes de commit, ESTADO.md) va en **español**. El texto de Pothier queda en **francés original**.

## Fuente

- `fuente/pothier-1880.pdf` es el escaneo de Internet Archive (`lesmelodiesgrego00poth`): 288 páginas de imagen con capa OCR. En el repositorio está en dos partes (`pothier-1880-parte1.pdf`, págs. 1–144, y `-parte2.pdf`, págs. 145–288), porque se subió desde la web de GitHub. `scripts/setup.sh` las une. El PDF unido no se versiona (está en .gitignore). No borres las partes.
- Equivalencia de páginas: **página del libro = página del PDF − 14** (la p. 3 del libro es la p. 17 del PDF). Hay que comprobarla en cada capítulo, porque las láminas o tablas desplegables pueden desplazarla.
- Las páginas impares llevan como cabecera el **título del capítulo**, en letra gótica. El OCR no lo lee bien, así que hay que identificarlo mirando la imagen.
- Pothier pone **manchettes** en el margen: notas breves en cursiva que resumen el párrafo (por ejemplo, "Importance de la tradition"). Son parte del texto original.
- El OCR tiene errores frecuentes: ligaduras (`œ`, `ct` → "aćtion"), versalitas al inicio de párrafo ("Cependant"), guiones de fin de línea y las manchettes mezcladas dentro del texto.
- Al final del libro hay una **fe de erratas** del autor. Aplícala a la transcripción y señala cada corrección con un comentario `% errata p. N` en el .tex.

## Reglas de fidelidad (no negociables)

1. **Nunca inventes ni completes texto de Pothier.** Transcribe del OCR y **coteja cada página con su imagen** (`pdftoppm -f N -l N -r 150 -png`). Ante cualquier duda, manda la imagen.
2. Si algo es ilegible, márcalo como `\ilegible{…}` y anótalo en ESTADO.md. No adivines.
3. Separa siempre tres voces, que deben distinguirse visualmente:
   - **Pothier**: texto principal, y sus manchettes en el margen.
   - **Ayudas de lectura**: vocabulario y gramática, en notas al pie en español.
   - **Comentario**: contexto histórico y musical, en recuadros. Nunca mezcles el comentario con el texto de Pothier.
4. Cuando el comentario diga cómo vio un punto la escuela posterior (Mocquereau, Gajard, Cardine y la semiología, Saulnier), afírmalo solo si estás seguro. Si no, formúlalo como pregunta para investigar.
5. **Ejemplos musicales**: un recorte nunca se reemplaza por GABC sin verificarlo nota por nota contra el recorte. Si la notación de Pothier no se puede representar fielmente en GABC (letras guidonianas, tablas de neumas, notación paleográfica), se queda como recorte.

## Ayudas de francés (nivel principiante)

- **Formato interlineal** (elegido por el lector el 2026-12-07): debajo de cada palabra de Pothier va su traducción **en ese contexto**, no la de diccionario. Los giros que no se entienden palabra por palabra van juntos (`de_bonne_heure=muy_pronto`). Las palabras puramente gramaticales (el *pas* de *ne… pas*) van sin traducción.
- Las notas al pie (`@nota`) no glosan vocabulario, porque ya está debajo de cada palabra. Sirven para la gramática, los falsos amigos y las paráfrasis.
- Las palabras y giros que no sean de nivel básico (A2) se añaden al glosario con `@glosa lema = traducción`, solo **la primera vez en cada capítulo**. El script genera `glosario.tex`, el glosario acumulado al final del libro.
- Explica la gramática cuando estorbe la lectura: subjuntivo, *passé simple*, pronombres *en*/*y*, *ne… que*, inversiones, frases muy largas. Hazlo en una nota breve, no en una lección.
- Marca los **falsos amigos** (*actuel*, *assister*, *sensible*…).
- Las citas en **latín** solo llevan una traducción breve al español en nota. Las de griego, transliteración y traducción.
- Aparte de la traducción palabra por palabra, no hagas traducción corrida de párrafos. Si una frase es realmente difícil, da en una `@nota` una paráfrasis en español de esa frase y nada más. La versión paralela (`paralela.tex`) es una muestra **congelada, solo del Prefacio**: no se hace para otros capítulos.

## Estructura del repositorio

```
fuente/pothier-1880-parte1.pdf escaneo original, págs. 1–144 (no modificar)
fuente/pothier-1880-parte2.pdf escaneo original, págs. 145–288 (no modificar)
fuente/ocr.txt                 texto extraído (pdftotext), generado
main.tex                       documento principal (LuaLaTeX)
preambulo.tex                  paquetes y macros (\il, \manchetteil, comentario, \ilegible, \recorte)
capitulos/00-prefacio.txt      FUENTE interlineal, un archivo por capítulo, con nombre según su título
capitulos/gen/00-prefacio.tex  generado desde el .txt (no editar)
scripts/interlineal.py         genera capitulos/gen/*.tex y glosario.tex; su cabecera describe el formato
glosario.tex                   glosario acumulado francés → español (generado, no editar)
ejemplos/recortes/             PNG recortados: pNNN-K.png (NNN = página del libro, K = orden)
ejemplos/gabc/                 versiones Gregorio: pNNN-K.gabc
ESTADO.md                      avance por capítulo y por ejemplo
scripts/setup.sh               instala dependencias
build/                         salidas intermedias (ignorado por git)
pdf/pothier-estudio.pdf        PDF final, versionado
```

## Tipografía y LaTeX

- Compila con **LuaLaTeX** (obligatorio para Gregorio): `python3 scripts/interlineal.py && latexmk` (el `.latexmkrc` fija LuaLaTeX y la salida en `build/`).
- Usa `babel` con `french` como idioma principal y `spanish` para notas y comentarios. Fuente: TeX Gyre Pagella o equivalente.
- Manchettes de Pothier: nota marginal pequeña en cursiva (`\marginnote` o `\marginpar`).
- Ayudas: traducción interlineal (`\il`, la genera el script) y notas al pie (`@nota`). Comentario: recuadro tenue (`tcolorbox`) con el título "Comentario".
- Indica en el margen la página original del libro, con algo como `\pagorig{17}`, para poder volver al escaneo.
- Ejemplos: `\recorte{p017-1}` inserta el PNG. Cuando el GABC esté verificado, se usa `\gregorioscore{ejemplos/gabc/p017-1}`. Durante la revisión se pueden mostrar ambos lado a lado.
- Gregorio necesita que **la versión del binario `gregorio` coincida con `gregoriotex.sty`**. Si falla, revisa primero `gregorio --version` y el log.

## Flujo por capítulo

1. Corre `scripts/setup.sh` si faltan `lualatex`, `gregorio` o `pdftoppm`.
2. Identifica las páginas del capítulo por la cabecera, renderiza esas páginas a PNG en `build/paginas/` y verifica la equivalencia de páginas.
3. Transcribe y corrige el texto contra las imágenes en `capitulos/NN-nombre.txt`. Aplica las erratas. Las manchettes van con `@man francés | español` y las páginas con `@pag PDF PÁGINA`.
4. Localiza los ejemplos musicales y las tablas. Recórtalos con un margen pequeño, por ejemplo con Python y PIL, usando coordenadas medidas sobre la imagen renderizada a 300 dpi.
5. Pon la traducción en contexto de cada palabra (`frances=español`), las `@nota` y las `@glosa`, y escribe los comentarios (`@comentario … @fin`): pocos y útiles, uno cada 1–2 páginas como máximo. Añade la etiqueta del capítulo en `ETIQUETAS` de `scripts/interlineal.py`. Genera con `python3 scripts/interlineal.py`.
6. Compila, **renderiza a PNG las páginas resultantes y míralas**: cortes, recortes torcidos, notas desbordadas.
7. Copia el PDF compilado a `pdf/pothier-estudio.pdf` (esta carpeta sí se versiona, para poder descargarlo desde GitHub). Actualiza ESTADO.md (capítulo, páginas, ejemplos recortados y verificados en GABC, dudas pendientes) y haz commit.

Trabaja **un capítulo por sesión** salvo que se pida otra cosa. Al terminar, resume en 3–5 líneas qué se hizo y qué quedó pendiente.

## Fase 2: reescritura con Gregorio

Solo cuando se pida y por capítulo. Escribe el GABC de cada recorte, compílalo junto al recorte y anota en ESTADO.md "verificado" solo después de comparar cada neuma. Respeta la notación tal como la da Pothier en 1880, aunque difiera de ediciones posteriores (Vaticana, Graduale Triplex). Las diferencias se señalan en el comentario y no se corrigen.
