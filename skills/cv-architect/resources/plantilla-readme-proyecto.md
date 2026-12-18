# Proyecto de CV Profesional — {{NOMBRE_COMPLETO}}

Este workspace centraliza tu trayectoria verificada para mantener tu CV actualizado y generar versiones adaptadas a cada búsqueda laboral sin inventar datos.

## Estructura del proyecto

- [`PERFIL-MAESTRO.md`](./PERFIL-MAESTRO.md): Fuente única de verdad con tu experiencia, logros, habilidades calibradas, formación y exclusiones explícitas.
- `contexto/`: Insumos crudos extraídos de tus fuentes (CV anterior, LinkedIn, analíticos, proyectos y carpeta `contexto/agentes-ia/`).
- `cv-base/`: Versión genérica base de tu CV (`.md`, `.html` y `.pdf`).
- [`postulaciones/`](./postulaciones/README.md): Adaptaciones específicas por empresa y puesto (`YYYY-MM-empresa-rol/`).
- `scripts/`: Exportadores locales de HTML a PDF A4 (`exportar-pdf.ps1` en Windows / `exportar-pdf.sh` en macOS y Linux).

## Cómo mantenerlo vivo

1. **Sumar contexto nuevo:** guardá nuevos archivos o respuestas de otras IAs en `contexto/` y pedile al agente que los integre a `PERFIL-MAESTRO.md` y regenere `cv-base/`.
2. **Postular a un aviso:** pegá la descripción del puesto al agente y pedile una adaptación en `postulaciones/` indicando si querés el CV en español, inglés u otro idioma.
3. **Exportar PDF manualmente:**
   - **Windows (PowerShell):**
     ```powershell
     powershell -ExecutionPolicy Bypass -File .\scripts\exportar-pdf.ps1 -InputHtml .\cv-base\CV-Base.html -OutputPdf .\cv-base\CV-Base.pdf
     ```
   - **macOS / Linux:**
     ```bash
     ./scripts/exportar-pdf.sh ./cv-base/CV-Base.html ./cv-base/CV-Base.pdf
     ```
