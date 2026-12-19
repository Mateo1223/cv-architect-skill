# Adaptación a Ofertas Laborales, Reglas ATS y Sincronización Externa

Este manual guía la **Fase 5** (adaptación por búsqueda laboral y sincronización opcional con LinkedIn o Google Drive) junto con los criterios técnicos de **Fase 4** para asegurar máxima legibilidad en sistemas ATS y reclutadores humanos.

---

## Parte 1 — Adaptación a una oferta laboral (`postulaciones/`)

Cada postulación vive en su propia subcarpeta con nombre ordenado:
`postulaciones/YYYY-MM-empresa-rol/` (ejemplo: `postulaciones/2026-11-acme-analista-qa/`).

### Paso a paso

1. **Capturar la oferta (`oferta.md`):** guardá el texto completo del aviso, empresa, ubicación/modalidad, enlace e idioma utilizando la estructura de [plantilla-postulacion.md](../resources/plantilla-postulacion.md).
2. **Extraer señales del aviso:**
   - **Requisitos excluyentes** (experiencia mínima, herramientas clave, idioma, disponibilidad).
   - **Requisitos deseables** (plus que suman puntos).
   - **Keywords exactas ATS** (términos literales que usa el aviso: ej. si dice *"TypeScript"* y *"SQL"*, usar exactamente esas palabras y no solo abreviaturas).
3. **Matriz de match honesto (`notas-adaptacion.md`):**
   - Compará cada requisito contra `PERFIL-MAESTRO.md` (respeta 100 % las **exclusiones explícitas**).
   - Definí qué logros/proyectos subir arriba y cuáles resumir o quitar por falta de relevancia.
   - Anotá con honestidad qué **brechas** existen para que el usuario esté preparado en la entrevista (nunca inventes experiencia para tapar una brecha).
4. **Generar el CV adaptado (`.md`, `.html` y `.pdf`):**
   - Nombralo `CV-[Nombre]-[Empresa]-[Rol].html` y `.pdf`.
   - Adaptá el **titular**, el **resumen profesional**, el orden de las **habilidades** y los bullets más relevantes para el puesto, conservando 100 % la veracidad del `PERFIL-MAESTRO.md`.
   - Redactalo íntegramente en el **idioma de la oferta** (si la oferta está en inglés, traducí también encabezados de sección, fechas y descripciones).
5. **Registrar en `postulaciones/README.md`:** agregá la fila en la tabla de seguimiento.

---

## Parte 2 — Reglas de diseño y compatibilidad ATS

Un CV ATS-friendly debe ser igualmente limpio para un parser automático y atractivo para una lectura humana de 10 segundos:

- **Estructura de 1 sola columna y flujo vertical:** sin columnas laterales, sin tablas de maquetación, sin barras de porcentaje ni estrellas de nivel. Evitá `display: flex; justify-content: space-between` para alinear fechas a la derecha, porque extractores por coordenadas (`pdfminer`, PDFBox, Workday) pueden desprender la fecha y ubicarla debajo del subtítulo.
- **HTML semántico para Tagged PDF:**
  - Incluí `<meta name="author">` y `<meta name="description">` en `<head>` como metadatos HTML y para motores compatibles (Chromium headless exporta `<title>` a `/Title`).
  - Usá `<h1>` para el nombre, `<h2>` para los títulos de sección, `<h3>` para cada cargo/proyecto/estudio, `<address>` para contacto, `<main>` para el cuerpo y `<article>` por entrada, evitando que el árbol `/StructTreeRoot` quede lleno de `/NonStruct`.
- **Desactivación de ligaduras y tamaños seguros para OCR:**
  - Desactivá ligaduras en CSS (`font-variant-ligatures: none; -webkit-font-variant-ligatures: none; font-feature-settings: "liga" 0, "clig" 0, "dlig" 0;`) para evitar glifos compuestos (`fi`, `fl`, `ffi`) que rompen búsquedas en otros sistemas operativos o fuentes.
  - Mantené cuerpo `>= 9.2pt–9.5pt` y metadatos/contacto `>= 8.85pt–9pt` para minimizar errores si un ATS viejo recurre a OCR.
- **Encabezados estándar reconocibles y `Idiomas` separado:**
  - Español: `Perfil Profesional`, `Habilidades`, `Experiencia Laboral`, `Proyectos Destacados`, `Educación` (o `Formación Académica`), `Idiomas`, `Certificaciones`.
  - Inglés: `Professional Summary`, `Skills`, `Work Experience`, `Featured Projects`, `Education`, `Languages`, `Certifications`.
  - Mantené **`Idiomas` / `Languages`** como sección propia y separada de `Certificaciones` para que el parser no deje vacío el campo de idiomas.
- **Reglas de tokenización y títulos limpios:**
  - **Prohibido unir tecnologías con `/` sin espacios** (ej. `Git/GitHub`, `ESLint/Prettier/Husky`, `TS/React/NestJS`). Separá cada término con coma (`Git, GitHub, ESLint, Prettier, Husky`) y usá nombres canónicos junto a siglas cuando aplique (`TypeScript`, `APIs REST`).
  - **No pongas `|` ni URLs dentro del título** de un cargo, empresa o proyecto (pueden interpretarse como delimitador de columna o parte del nombre del empleador). Ubicá URLs en la línea de metadatos/subtítulo.
- **Reglas de fechas y cronología:**
  - Usá orden **cronológico inverso estricto**.
  - **Jamás mezcles dos rangos discontinuos en una misma entrada laboral** (ej. `sep. 2026 – Actualidad · ene. 2021 – ene. 2022`). Dividí cada etapa en su propia entrada cronológica.
  - Usá formato inequívoco `MM/AAAA – MM/AAAA` (o `Presente` / `Present`) y nunca omitas el año inicial (ej. evitar `abr.–jun. 2026`).
- **`Proyectos` vs. `Experiencia Laboral` y *Knockout Questions*:**
  - La mayoría de los ATS calculan los años de experiencia **solo** desde `Experiencia Laboral`, no desde `Proyectos Destacados`. No inventes cargos ni traslades proyectos académicos a experiencia laboral; tené esto en cuenta al responder preguntas eliminatorias (*knockout / killer questions*) en el formulario.
- **Extensión recomendada:**
  - **1 página A4** si el perfil es inicial, con poca experiencia o apunta a un aviso muy concreto donde sobra contenido secundario.
  - **2 páginas A4 equilibradas** si existen múltiples proyectos/experiencias relevantes. **Regla estricta:** evitá siempre una segunda página con apenas 2–6 líneas sueltas; ajustá espaciado o sintetizá bullets secundarios para cerrar limpio en 1 o 2 páginas llenas.
- **Nombre de archivo limpio:** usá nombres ASCII sin espacios ni tildes (ej. `CV-Nombre-Apellido-Empresa-Rol.pdf`).
- **Jerarquía y saltos de página (CSS print):**
  - Usar `break-after: avoid` en títulos de sección (`.section-title`).
  - Usar `break-inside: avoid` en bloques individuales (`.entry`).
  - Verificar en el HTML que líneas de contacto con separadores `·` no queden partidas en el PDF dejando un símbolo colgando al inicio de línea.
- **Validación ATS automática e inspección visual obligatoria:**
  - Los scripts de exportación ejecutan automáticamente `validar-ats.py` (si Python está disponible) para verificar `ToUnicode` CMaps, Tagged PDF (`/H1`, `/H2`, `/H3`, `/Title`), extracción dual (`pypdf` + `pdfminer`), ausencia de ligaduras rotas, integridad/orden de fechas, tokens con `/`, pipes `|` y enlaces clicables.
  - En Fase 5, corré `validar-ats.py` con `--keywords "kw1,kw2,..."` para auditar cobertura literal de la oferta antes de enviar.
  - Si tu entorno permite leer PDFs o renderizar páginas, abrí el `.pdf` generado tras cada exportación y comprobá: márgenes parejos, enlaces clicables, tipografía nítida, cero cortes en medio de una experiencia y equilibrio visual entre páginas.

---

## Parte 3 — Sincronización externa segura (solo a pedido del usuario)

### LinkedIn (si el usuario pide alinear su perfil)
1. Compará sección por sección contra `PERFIL-MAESTRO.md`: titular, Acerca de, Experiencia (fechas y cargo real), Proyectos, Educación y Aptitudes.
2. **Regla crítica anti-spam:** en **cada** pantalla de edición o creación en LinkedIn, verificá que el interruptor **"Notificar a la red"** (*Notify network*) esté **DESACTIVADO (OFF)** antes de guardar.
3. Si vas a editar campos sensibles (fechas, cambios de puesto o descripciones largas) y hay ambigüedad, mostrá primero el texto propuesto o aplicá exactamente lo ya validado en `PERFIL-MAESTRO.md`.
4. Si no tenés navegador o falla la sesión, generá una guía copy-paste ordenada sección por sección para que el usuario lo actualice en 5 minutos.

### Google Drive u otra nube (si el usuario pide respaldo)
1. Preferí **actualizar en el lugar** el archivo PDF base ya compartido (conservando su ID y link anterior) en vez de acumular copias repetidas (`CV_v2`, `CV_v3_final`).
2. **Nunca** borres ni sobrescribas el documento histórico original del usuario si pidió conservarlo como referencia.
3. Si la API devuelve error de cuota/rate limit en subidas o descargas múltiples, pausá y reintentá solo los ítems pendientes.
