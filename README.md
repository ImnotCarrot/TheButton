# TheButton

Un botón en el escritorio que lo ordena de un clic: las imágenes a Imágenes, los documentos a Documentos, los vídeos a Vídeos y la música a Música.

Antes de mover nada enseña la lista de lo que va a hacer. Si ya hay un archivo con el mismo nombre no lo pisa: lo guarda como `foto (1).jpg`. Las carpetas y los archivos que no conoce se quedan donde están.

Solo funciona en Windows.

## Usarlo

```
python -m thebutton
```

También se le puede pasar otra carpeta para ordenar en vez del escritorio: `python -m thebutton C:\Users\yo\Downloads`.

## Crear el .exe y el acceso directo

```
python -m venv .venv
.venv\Scripts\pip install pyinstaller
.venv\Scripts\python build.py --shortcut
```

Deja `TheButton.exe` en `dist\` y pone el botón en el escritorio. Sin `--shortcut` solo crea el .exe.

## Tests

```
python -m unittest
```
