# TidyButton

Un botón en el escritorio que lo ordena de un clic: las imágenes a Imágenes, los documentos a Documentos, los vídeos a Vídeos y la música a Música. Los libros (`.epub`) y los comprimidos (`.zip`, `.rar`, `.7z`) también van a Documentos.

![La ventana de TidyButton con los archivos agrupados por carpeta](docs/screenshot.png)

Antes de mover nada, enseña la lista de lo que va a hacer, y con un clic en un archivo lo quitas o lo vuelves a incluir. Si ya hay un archivo con el mismo nombre, no lo pisa: lo guarda como `foto (1).jpg`. Las carpetas y los archivos que no conoce se quedan donde están. Si te arrepientes, cada clic en "Deshacer" devuelve a su sitio la última ordenación que quede (se guardan las 20 últimas).

Solo funciona en Windows.

## Descargarlo

El `.exe` está en [Releases](https://github.com/ImnotCarrot/TidyButton/releases/latest) y no hay que instalar nada. Como no está firmado, Windows puede mostrar un aviso la primera vez: pulsa "Más información" y luego "Ejecutar de todas formas".

## Usarlo con Python

```
python -m tidybutton
```

A la izquierda se elige qué ordenar: el Escritorio, Descargas o cualquier otra con "Elegir carpeta…". "Actualizar" vuelve a leer la carpeta por si ha cambiado algo. También se le puede pasar una carpeta al abrirlo, que sale la primera en la lista: `python -m tidybutton C:\Users\yo\Fotos`.

## Crear el .exe y el acceso directo

```
python -m venv .venv
.venv\Scripts\pip install pyinstaller
.venv\Scripts\python build.py --shortcut
```

El último comando crea `TidyButton.exe` en `dist\` y pone el acceso directo en el escritorio. Sin `--shortcut` solo crea el `.exe`.

## Tests

```
python -m unittest
```
