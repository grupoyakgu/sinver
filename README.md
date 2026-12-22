# Sinver – sitio web (es / en / it)

Sitio estático multilingüe de SINVER Consultoría Profesional, con contenido de sinver.es y diseño nuevo.

- `build.py` genera `public/` (que se commitea; Vercel lo sirve sin paso de build).
- `src/content_{es,en,it}.py`: textos por idioma. `src/posts_i18n.py`: artículos del blog.
- `src/assets/`: CSS, JS, fuentes (autoalojadas), imágenes. Las de `img/original/` son las del sitio original; el resto son marcadores que se pueden sustituir.
- `tools/make_brand.py`: genera logotipos (4 propuestas en `public/logos/`), favicon, patrón hexagonal e imagen OG.
- `api/contact.js`: formulario de contacto (Resend).

## Uso
```bash
python3 tools/make_brand.py   # opcional: pip install fonttools brotli pillow
python3 build.py
```

## Vercel
Importar el repo, sin framework, output `public`. Variables de entorno: `RESEND_API_KEY` (obligatoria), `CONTACT_TO` (por defecto info@sinver.es), `CONTACT_FROM`.

## Cambiar el logotipo
Copiar `src/assets/logos/logo-option-N-{light,dark}.svg` a `src/assets/brand/logo-{light,dark}.svg` y ejecutar `python3 build.py`.
