# latexmk: LuaLaTeX (obligatorio para Gregorio), salida en build/
$pdf_mode = 4;          # lualatex
$out_dir  = 'build';
$aux_dir  = 'build';
$lualatex = 'lualatex -interaction=nonstopmode -file-line-error -shell-escape %O %S';
@default_files = ('main.tex', 'paralela.tex', 'interlineal.tex');
