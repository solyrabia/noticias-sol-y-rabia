# Noticias Sol y Rabia

Web de noticias de rock en castellano. Se escribe en `noticias.json` y GitHub genera
y publica la web automáticamente cada vez que guardas un cambio.

## Publicarla por primera vez

1. Crea una cuenta en [github.com](https://github.com) (gratis).
2. Pulsa **New repository**. Ponle un nombre (por ejemplo `noticias-sol-y-rabia`) y déjalo **Public**.
3. Sube todo el contenido de esta carpeta, **incluida la carpeta `.github`**:
   - En la web: **Add file → Upload files** y arrastra los archivos y carpetas.
   - Si usas Mac y no ves `.github` (las carpetas con punto se ocultan; se muestran con Cmd+Mayús+.), créala a mano:
     **Add file → Create new file**, escribe el nombre `.github/workflows/publicar.yml` y pega el contenido del final de este archivo.
4. Entra en **Settings → Pages** y en **Source** elige **GitHub Actions**.
5. Ve a la pestaña **Actions**: tras uno o dos minutos la web queda publicada en
   `https://TU-USUARIO.github.io/NOMBRE-DEL-REPOSITORIO/`

## Añadir noticias con el editor (editor-noticias.html)

1. Abre `editor-noticias.html` en el navegador de tu ordenador.
2. (Solo si el editor no muestra tus noticias actuales) pulsa **Cargar noticias (.json)** y elige el `noticias.json` descargado de este repositorio.
3. Pulsa **+ Nueva noticia**, rellena los campos, añade fotos y revísala con **Vista previa**.
4. Pulsa **Descargar para GitHub (.zip)** y descomprímelo. Dentro hay `noticias.json` y la carpeta `estatico` con las fotos nuevas.
5. En el repositorio pulsa **Add file → Upload files**, arrastra `noticias.json` y la carpeta `estatico`, y pulsa **Commit changes**. GitHub reemplaza `noticias.json` y añade las fotos.
6. En uno o dos minutos la web se actualiza sola.

## Añadir una noticia a mano

1. En GitHub abre `noticias.json` y pulsa el lápiz ✏️ (Edit).
2. Copia el bloque de una noticia, pégalo **arriba** de la lista (la primera es la más reciente) y cambia los textos. Cuidado con las comas.
3. Si lleva fotos: **Add file → Upload files** dentro de `estatico/img/` y escribe la ruta en el campo `imagen` (por ejemplo `img/mi-foto.jpg`).
4. Pulsa **Commit changes**. En un par de minutos la web se actualiza sola.

El formato de las noticias (subtítulos, enlaces con iconos, fotos, vídeos de YouTube) está explicado en `LEEME.txt`.

## Publicarla en Netlify (alternativa a GitHub Pages)

Usa una de las dos webs de alojamiento, no las dos a la vez. Si eliges solo Netlify, puedes borrar la carpeta `.github`.

**Opción A, sin GitHub (la más sencilla):**
1. Descomprime `noticias-sol-y-rabia.zip` (la web ya generada).
2. Entra en [app.netlify.com/drop](https://app.netlify.com/drop) y arrastra la carpeta descomprimida.
3. Para actualizar la web, repite con la carpeta nueva.

**Opción B, conectada a GitHub (se actualiza sola):**
1. En Netlify: **Add new project → Import an existing project → GitHub** y elige el repositorio.
2. No hay que escribir nada: `netlify.toml` ya indica el comando (`python3 generar.py`) y la carpeta a publicar (`salida`).
3. Cada cambio guardado en GitHub vuelve a publicar la web. Ojo: en el plan gratuito cada publicación gasta créditos.

## Límites de GitHub Pages (plan gratuito)

- La web publicada no puede pasar de 1 GB y el repositorio conviene que no supere 1 GB.
- Ancho de banda orientativo: 100 GB al mes.
- Si en el futuro hay muchas fotos, se pueden mover a un almacenamiento aparte (por ejemplo Cloudflare R2) y dejar aquí solo los textos.

## Probarla en tu ordenador (opcional)

Con Python 3: `python3 generar.py` crea la carpeta `salida/` con la web completa.

## Contenido de `.github/workflows/publicar.yml`

```yaml
name: Publicar web

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Generar la web
        run: python3 generar.py
      - uses: actions/configure-pages@v5
      - uses: actions/upload-pages-artifact@v3
        with:
          path: salida

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v4
```
