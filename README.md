# ProcessAce · Sitio en español e inglés

GitHub Pages sirve HTML estático sin compilación. Se conserva el dominio de CNAME.

- Edita PPI en index.html y en/index.html. Ejecuta `python3 _tools/sync.py` para generar /ppi/ y /en/ppi/.
- ProcessAce Consulting SpA ofrece consultoría en /consultoria/ y /en/consulting/. El simulador de scripts/consulting.js calcula horas localmente sin enviar datos.
- PDMS se edita en pdms/index.html y en/pdms/index.html. La ruta histórica /es/ dirige a la portada.
- Estilos y comportamiento compartidos en styles/styles.css y scripts/landing.js.
- Inter se sirve localmente en tres pesos con su licencia en assets/Inter-LICENSE.txt.

## Especialidades de consultoría

| Servicio | Español | Inglés |
| --- | --- | --- |
| CIO fraccional | /consultoria/cio-fraccional/ | /en/consulting/fractional-cio/ |
| Procesos | /consultoria/transformacion-de-procesos/ | /en/consulting/process-transformation/ |
| Integraciones | /consultoria/integracion-de-sistemas/ | /en/consulting/systems-integration/ |

Las páginas son estáticas. Cada traducción comparte el identificador de Service
de su especialidad con la versión española. Actualiza también el enlace desde
la página general, el selector, llms.txt, sitemap.xml y las imágenes sociales.
Los ejemplos de scripts/specialties.js funcionan localmente. El formulario
reutiliza scripts/landing.js y distingue la especialidad y el idioma en el asunto.

## Idiomas

Las páginas son estáticas. Actualiza ambas versiones cuando cambien el contenido, los formularios o los avisos legales. Las rutas /privacidad/ y /terminos/ corresponden a /en/privacy/ y /en/terms/. El selector utiliza enlaces directos y conserva las secciones con identificadores compartidos. La preferencia de cookies se comparte entre idiomas. No hay redirección automática por idioma del navegador.

## Revisión local

Ejecuta `python3 _tools/sync.py --check` y luego `python3 -m http.server 8000`.
Abre /, /ppi/, /pdms/ y /es/ en http://localhost:8000. Revisa el menú, los ejemplos,
los planes, la cotización y el formulario con teclado y en móvil.

El formulario reutiliza el identificador público de Web3Forms del sitio anterior.
Un envío real genera un correo. Para las pruebas automáticas intercepta la solicitud
a https://api.web3forms.com/submit y simula tanto éxito como error.
Los valores de los ejemplos son ilustrativos. No se publican precios de prueba.

Los formularios comparten Web3Forms y el canal de privacidad privacy@processace.com. El asunto y el consentimiento distinguen las solicitudes de PPI y PDMS (ProcessAce Solutions SpA) de las reuniones de consultoría (ProcessAce Consulting SpA). Mantén el detalle del proveedor en las políticas de privacidad en ambos idiomas.

## Pruebas de navegador (opcionales)

Con Python 3 y Playwright instalado (`python3 -m pip install playwright` y
`python3 -m playwright install chromium`), ejecuta `python3 _tools/test_site.py`.
El script inicia su servidor local y simula Web3Forms. También admite la variable
CHROMIUM_PATH con la ruta de un ejecutable Chromium existente.

## Privacidad y cookies

Las páginas /privacidad/ y /terminos/ comparten scripts/site.js con PPI y PDMS.
El banner es independiente de la autorización de contacto. Sin elección no hay cookie.
Aceptar guarda pa_cookie_v1=yes durante 180 días con Path=/, SameSite=Lax y Secure
en HTTPS. Rechazar elimina la cookie y conserva solo una marca en sessionStorage.
El pie permite revisar la decisión. No se cargan servicios de medición ni publicidad.

Antes de publicar, validar el buzón de privacidad, los plazos de eliminación de correo
y la configuración de Web3Forms, incluidos proveedores y transferencias. Revisar el
artículo 14 ter de la Ley 19.628 reformada antes del 15 de octubre de 2027, incluida
la identificación del representante legal y del encargado de prevención si corresponde.

## Imágenes para compartir

Las páginas de producto incluyen Open Graph y Twitter Cards en el HTML estático.
La portada y el alias PPI comparten imagen en cada idioma. PDMS usa su propio
banner. Los PNG de 1200 × 630 están en assets/social/. El archivo histórico
assets/og-image.png mantiene una copia de PPI en español para enlaces anteriores.

Al renovar las imágenes, incrementa la versión del nombre, actualiza las URL
absolutas y el texto alternativo en ambos idiomas, sincroniza los alias de PPI y
ejecuta `python3 _tools/test_social.py`. Tras publicar, revisa los enlaces en
[LinkedIn Post Inspector](https://www.linkedin.com/post-inspector/).

## SEO y descubrimiento

Las páginas canónicas figuran en sitemap.xml y llms.txt. Conserva los enlaces
internos a / y /en/ para PPI. Solo el selector de idioma de los alias enlaza
a otro alias. Las páginas corporativas son /empresa/ y /en/about/.
Actualiza la descripción visible, los metadatos y el JSON-LD de cada idioma
en conjunto. Usa los mismos identificadores de empresa y producto en ambos.
Los logotipos junto al nombre de la marca llevan alt vacío para evitar repetirlo.

Antes de abrir un PR ejecuta desde la raíz del sitio con Python 3.10 o posterior

```sh
python3 _tools/sync.py --check
python3 _tools/test_seo.py
python3 _tools/test_social.py
python3 _tools/test_site.py
```

Después del despliegue, verifica por HTTPS /robots.txt, /llms.txt y /sitemap.xml.
Comprueba las treinta URL canónicas y el JSON-LD publicado en validator.schema.org.
Con acceso de propietario, envía https://processace.com/sitemap.xml a Google
Search Console y Bing Webmaster Tools. Inspecciona las portadas, PDMS, consultoría y la
empresa en ambos idiomas. Comprueba el canonical seleccionado, la respuesta
HTTP y la fecha del último rastreo. Solicita una nueva indexación si corresponde.
No agregues tokens de verificación de ejemplo ni scripts de seguimiento.

## Recursos en español e inglés

Edita las parejas de guías en `_tools/guides/`. Cada archivo JSON contiene el
icono, los textos en ambos idiomas y bloques HTML de confianza. Los índices de
`rel` remiten a las otras guías en orden de archivo. Mantén los identificadores
de sección equivalentes. El encabezado y el pie proceden de las páginas de empresa.
Ejecuta `python3 _tools/resources.py` al editar las fuentes o esas páginas.
Incluye el HTML resultante en el mismo commit. GitHub Pages lo sirve directamente.

Comprueba la generación con `python3 _tools/resources.py --check`. Si agregas rutas,
actualiza sitemap.xml, llms.txt, las imágenes por tema, filtros y enlaces comerciales.
Ejecuta `python3 _tools/test_resources.py`
para probar búsqueda, filtros, secciones y anchos de pantalla con Playwright. La prueba inicia su propio servidor local.
