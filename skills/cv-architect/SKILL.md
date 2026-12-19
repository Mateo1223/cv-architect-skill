---
name: cv-architect
description: Builds, updates, and tailors ATS-friendly CVs and resumes for any profession from a single-source-of-truth Master Profile, combining multi-source context extraction (prior CVs, other AI agents, LinkedIn, academic records, Drive, GitHub), anti-hallucination verification interviews, HTML/PDF export, and job-specific adaptation. Use when the user asks to create, improve, audit, update, or adapt a CV/resume, extract career context from other tools or AIs, export a PDF resume, or align LinkedIn with their CV.
---

# CV Architect

Metodología integral para construir, auditar, mantener y adaptar currículums compatibles con **ATS** desde una única fuente de verdad (`PERFIL-MAESTRO.md`), válida para cualquier profesión.

---

## Árbol de decisión rápido

| Situación del usuario | Qué hacer |
| :--- | :--- |
| **Proyecto nuevo / crear CV desde cero** | Ejecutar **Fase 1 -> Fase 2 -> Fase 3 -> Fase 4**. |
| **Ya existe `PERFIL-MAESTRO.md` y suma contexto nuevo** | Guardar lo nuevo en `contexto/`, ejecutar **Fase 2** (solo deltas/dudas), actualizar **Fase 3** y regenerar **Fase 4**. |
| **Adaptar CV a una oferta laboral (JD)** | Verificar que `PERFIL-MAESTRO.md` esté al día y ejecutar **Fase 5** con [adaptacion-y-ats.md](./references/adaptacion-y-ats.md). |
| **Extraer contexto de otras IAs** | Entregar de inmediato [prompt-extraccion-ias.md](./resources/prompt-extraccion-ias.md) y guardar respuestas en `contexto/agentes-ia/`. |
| **Alinear LinkedIn o respaldar en Drive** | Ejecutar la sección de sincronización segura en [adaptacion-y-ats.md](./references/adaptacion-y-ats.md). |

---

## Reglas no negociables

1. **Cero alucinaciones y separación de hechos:** jamás inventar fechas, métricas, cargos, empresas, logros ni herramientas. Separar explícitamente datos *confirmados* de datos *pendientes de confirmación* y señalar restos de plantillas copiadas o contradicciones entre fuentes.
2. **Calibración honesta de habilidades:** distinguir competencias de *dominio autónomo* vs. *uso asistido por IA / operativo* vs. *nociones académicas*, y registrar explícitamente las exclusiones que pida el usuario para no reintroducirlas luego.
3. **Firewall de privacidad y secretos:** nunca leer archivos `.env`, claves API, tokens ni contraseñas de prueba. Nunca guardar número de documento nacional (DNI/pasaporte), legajos internos ni códigos de validación en `PERFIL-MAESTRO.md` ni en el CV.
4. **Degradación elegante:** nunca asumir acceso a CLI (`gh`, `gdrive`), navegador integrado o herramientas MCP. Si falta una herramienta, ofrecer de inmediato el fallback manual equivalente (exportar PDF de LinkedIn, pegar textos o copiar archivos en `contexto/`).
5. **Idioma flexible:** esta skill está en español, pero redactá cada CV y sus encabezados en el idioma que pida el usuario o el de la oferta laboral (sin mezclar idiomas salvo nombres propios o términos técnicos estándar del rubro).
6. **Exportación PDF y revisión visual obligatoria:** generar siempre HTML + PDF usando los scripts provistos e inspeccionar visualmente el PDF renderizado (si tu entorno es multimodal) para verificar paginación, cortes y márgenes antes de cerrar la entrega.

---

## Flujo de trabajo en 5 fases

### Fase 1 — Bootstrap y Recolección de Fuentes
1. Si el workspace está vacío o incompleto, crear la estructura base:
   - `README.md` (desde [plantilla-readme-proyecto.md](./resources/plantilla-readme-proyecto.md))
   - `PERFIL-MAESTRO.md` (desde [plantilla-perfil-maestro.md](./resources/plantilla-perfil-maestro.md))
   - `contexto/`, `contexto/agentes-ia/`, `cv-base/`, `postulaciones/` y `scripts/`
2. Seguir [fuentes-y-extraccion.md](./references/fuentes-y-extraccion.md) para recolectar información sin duplicar ni inventar:
   - CV previo, LinkedIn, formación/certificaciones, carpetas/Drive y portafolio.
   - Si el usuario usa ChatGPT, Claude, Gemini, DeepSeek u otro agente, entregar [prompt-extraccion-ias.md](./resources/prompt-extraccion-ias.md) para importar su historial útil en `contexto/agentes-ia/`.
   - Activar el módulo opcional IT (GitHub/repos) o el módulo de otras profesiones según corresponda.
3. Consolidar hallazgos crudos y contradicciones detectadas en `contexto/00-resumen-ejecutivo.md`.

### Fase 2 — Entrevista de Veracidad y Calibración
1. Leer [entrevista-y-veracidad.md](./references/entrevista-y-veracidad.md).
2. Hacer preguntas numeradas y concisas en lotes (nunca abrumar ni interrumpir por detalles menores) para resolver:
   - Roles objetivo, disponibilidad e idioma(s) del CV.
   - Fechas exactas y cargo real de cada experiencia (separando título formal vs. tarea real).
   - Logros verificables y contribución individual en proyectos grupales.
   - Calibración de habilidades (autónomo vs. asistido/académico) y exclusiones explícitas.
   - Limpieza de restos de plantillas copiadas o eventos en los que no participó.

### Fase 3 — Consolidación de `PERFIL-MAESTRO.md`
1. Volcar toda la información validada usando [plantilla-perfil-maestro.md](./resources/plantilla-perfil-maestro.md).
2. Actualizar versión (`v1.0`, `v1.1`...), fecha y lista de fuentes integradas.
3. Registrar en la sección de exclusiones y decisiones descartadas todo lo que el usuario pidió omitir para preservarlo entre futuras iteraciones.

### Fase 4 — Generación del CV Base ATS y PDF
1. Crear `cv-base/CV-[Nombre]-Base.md` como respaldo legible en texto plano/Markdown.
2. Crear `cv-base/CV-[Nombre]-Base.html` usando [plantilla-cv-ats.html](./resources/plantilla-cv-ats.html) (1 columna, CSS variables personalizables, reglas `@page` A4 y `break-inside: avoid`).
3. Copiar a `scripts/` el exportador del sistema del usuario ([exportar-pdf.ps1](./scripts/exportar-pdf.ps1) en Windows o [exportar-pdf.sh](./scripts/exportar-pdf.sh) en macOS/Linux) junto con [validar-ats.py](./scripts/validar-ats.py), y ejecutar el exportador para generar `cv-base/CV-[Nombre]-Base.pdf` (corre la auditoría ATS automáticamente si Python está disponible).
4. Revisar el reporte de `validar-ats.py` (sin `FAIL` ni `WARN` evitables) e inspeccionar visualmente el PDF resultante; ajustar espaciado/contenido si queda una última página casi vacía o un salto incómodo.

### Fase 5 — Adaptación por Oferta y Sincronización Externa (opcional)
1. Para cada búsqueda laboral, seguir [adaptacion-y-ats.md](./references/adaptacion-y-ats.md) y [plantilla-postulacion.md](./resources/plantilla-postulacion.md) creando `postulaciones/YYYY-MM-empresa-rol/` con `oferta.md`, `notas-adaptacion.md`, el CV adaptado (`.md`, `.html`, `.pdf`) y actualizando `postulaciones/README.md`. Al exportar, pasar `-Keywords "kw1,kw2,..."` (PowerShell) o `--keywords "kw1,kw2,..."` (Bash/Python) a `validar-ats.py` para verificar cobertura literal de la oferta.
2. Si el usuario solicita alinear LinkedIn o actualizar su PDF en Drive/nube, aplicar estrictamente las reglas de sincronización segura (en LinkedIn, desactivar **"Notificar a la red"** en cada cambio; en Drive, actualizar el archivo existente en el lugar cuando aplique).

---

## Checklist final antes de entregar

- [ ] Todos los hechos del CV coinciden 100 % con datos confirmados en `PERFIL-MAESTRO.md`.
- [ ] Cero exclusiones reintroducidas, cero DNI/códigos internos/secretos filtrados.
- [ ] HTML semántico (`<h1>`, `<h2>`, `<h3>`, `<address>`, `<meta name="author">`) en 1 sola columna con flujo vertical, ligaduras desactivadas y PDF exportado con tamaño > 0 bytes.
- [ ] `validar-ats.py` ejecutado sin `FAIL` (y en adaptaciones, validado con `--keywords` de la oferta).
- [ ] PDF inspeccionado visualmente (si el entorno lo permite): sin cortes feos ni páginas huérfanas de 2–5 líneas.
- [ ] Si se tocó LinkedIn o Drive, se confirmó la regla de no notificar a la red / no duplicar archivos.
