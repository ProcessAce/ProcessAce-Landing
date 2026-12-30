# ProcessAce · Sitio en español

GitHub Pages sirve HTML estático sin compilación. Se conserva el dominio de CNAME.

- Edita PPI en index.html y ejecuta `python3 _tools/sync.py` para actualizar ppi/index.html.
- PDMS se edita en pdms/index.html. La ruta histórica /es/ dirige a la portada.
- Estilos y comportamiento compartidos en styles/styles.css y scripts/landing.js.
- Inter se sirve localmente en dos pesos con su licencia en assets/Inter-LICENSE.txt.

## Revisión local

Ejecuta `python3 _tools/sync.py --check` y luego `python3 -m http.server 8000`.
Abre /, /ppi/, /pdms/ y /es/ en http://localhost:8000. Revisa el menú, los ejemplos,
los planes, la cotización y el formulario con teclado y en móvil.

El formulario reutiliza el identificador público de Web3Forms del sitio anterior.
Un envío real genera un correo. Para las pruebas automáticas intercepta la solicitud
a https://api.web3forms.com/submit y simula tanto éxito como error.
Los valores de los ejemplos son ilustrativos. No se publican precios de prueba.

## Pruebas de navegador (opcionales)

Con Python 3 y Playwright instalado (`python3 -m pip install playwright` y
`python3 -m playwright install chromium`), ejecuta `python3 _tools/test_site.py`.
El script inicia su servidor local y simula Web3Forms. También admite la variable
CHROMIUM_PATH con la ruta de un ejecutable Chromium existente.
