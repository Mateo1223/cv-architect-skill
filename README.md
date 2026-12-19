# cv-architect

Skill reutilizable bajo el estándar abierto **Agent Skills** para construir, auditar, mantener y adaptar currículums compatibles con **ATS** desde una única fuente de verdad (`PERFIL-MAESTRO.md`).

Funciona con **Antigravity, Claude Code, OpenCode, Cursor, Codex y Gemini CLI**, sirve para **cualquier profesión** (con módulos opcionales para IT/GitHub, Google Drive, LinkedIn y extracción de memoria desde otras IAs) y permite exportar el CV en **Markdown, HTML y PDF A4** listo para postulaciones.

---

## ¿Qué resuelve?

1. **Sistema vivo en tu carpeta de trabajo:** separa el contexto crudo (`contexto/`), la fuente única de verdad verificada (`PERFIL-MAESTRO.md`), el CV base (`cv-base/`) y cada postulación (`postulaciones/`).
2. **Extracción multifuente sin asumir herramientas:** combina tu CV previo, respuestas de otras IAs (ChatGPT, Claude, Gemini, DeepSeek, etc.), LinkedIn (navegador o exportación PDF), analíticos académicos, carpetas locales o Drive y repositorios de código (opcional).
3. **Cero alucinaciones y calibración honesta:** entrevista en 5 bloques para detectar restos de plantillas copiadas, corregir fechas, distinguir dominio autónomo vs. asistido por IA o académico y respetar temas que preferís omitir.
4. **Adaptación a ofertas laborales (ATS):** analiza cada búsqueda, arma una matriz de match honesto y genera un CV específico en el idioma requerido (español, inglés u otro) con trazabilidad.
5. **Exportación PDF multiplataforma:** scripts listos para Windows (`PowerShell`) y macOS/Linux (`Bash`) usando Chrome, Chromium o Edge en modo headless.

---

## Estructura del paquete

```text
cv-architect-skill/
├── LICENSE
├── README.md
└── skills/
    └── cv-architect/
        ├── SKILL.md
        ├── references/
        │   ├── fuentes-y-extraccion.md
        │   ├── entrevista-y-veracidad.md
        │   └── adaptacion-y-ats.md
        ├── resources/
        │   ├── prompt-extraccion-ias.md
        │   ├── plantilla-perfil-maestro.md
        │   ├── plantilla-cv-ats.html
        │   ├── plantilla-readme-proyecto.md
        │   └── plantilla-postulacion.md
        └── scripts/
            ├── exportar-pdf.ps1
            ├── exportar-pdf.sh
            └── validar-ats.py
```

La especificación completa del flujo para agentes vive en [SKILL.md](./skills/cv-architect/SKILL.md), bajo licencia [MIT](./LICENSE).

---

## Estructura que la skill crea en tu proyecto personal

Cuando la ejecutás dentro de una carpeta vacía o en tu proyecto de CV, el agente organiza tu espacio así:

```text
mi-cv/
├── README.md
├── PERFIL-MAESTRO.md              # Fuente única de verdad (hechos verificados + exclusiones)
├── contexto/                      # Material crudo extraído de tus fuentes
│   ├── 00-resumen-ejecutivo.md
│   └── agentes-ia/                # Exportaciones de ChatGPT, Claude, Gemini, etc.
├── cv-base/                       # CV genérico base (.md, .html y .pdf)
├── postulaciones/                 # Adaptaciones por empresa y puesto (YYYY-MM-empresa-rol/)
│   └── README.md
└── scripts/                       # Copias locales de exportar-pdf.ps1 / exportar-pdf.sh y validar-ats.py
```

---

## Instalación

Copiá la carpeta `skills/cv-architect/` dentro del directorio de skills de tu agente favorito.

### Antigravity

- **Por proyecto** (recomendado):
  ```bash
  mkdir -p .agents/skills
  cp -r path/to/cv-architect-skill/skills/cv-architect .agents/skills/cv-architect
  ```
- **Global**:
  ```bash
  mkdir -p ~/.gemini/config/skills
  cp -r path/to/cv-architect-skill/skills/cv-architect ~/.gemini/config/skills/cv-architect
  ```

### Claude Code

- **Por proyecto**:
  ```bash
  mkdir -p .claude/skills
  cp -r path/to/cv-architect-skill/skills/cv-architect .claude/skills/cv-architect
  ```
- **Global**:
  ```bash
  mkdir -p ~/.claude/skills
  cp -r path/to/cv-architect-skill/skills/cv-architect ~/.claude/skills/cv-architect
  ```

### OpenCode, Codex, Cursor y Gemini CLI

- **OpenCode / Codex / Gemini CLI**: copiá `skills/cv-architect/` en la ruta de skills de proyecto o usuario que lea tu CLI (por ejemplo `.agents/skills/cv-architect/`).
- **Cursor**: copiá la carpeta en `.cursor/skills/cv-architect/` (o `.agents/skills/cv-architect/`).
- **Fallback universal**: si tu herramienta aún no descubre carpetas de skills automáticamente, adjuntá o referenciá `./skills/cv-architect/SKILL.md` al iniciar la conversación.

### Requisitos opcionales para exportar a PDF y validar ATS

Para convertir el HTML del CV a PDF A4 de forma local sin depender de servicios externos, necesitás tener instalado al menos uno de estos navegadores:
- **Windows:** Google Chrome o Microsoft Edge (PowerShell 5.1+).
- **macOS / Linux:** Google Chrome, Chromium o Microsoft Edge (`bash` + permisos de ejecución con `chmod +x scripts/exportar-pdf.sh`).

Para la validación ATS automática post-exportación (`validar-ats.py`), se recomienda **Python 3** con `pypdf` y `pdfminer.six` (opcional; si faltan, la exportación continúa con aviso no bloqueante).

---

## Ejemplos de prompts para empezar

- **Crear tu proyecto de CV desde cero:**
  > *"Usando la skill cv-architect, inicializá este workspace para construir mi CV profesional. Te paso mi CV viejo y quiero que primero me des el prompt para traer contexto de otras IAs."*
- **Sumar contexto de carrera, estudios o proyectos:**
  > *"Acabo de dejar mi constancia de materias aprobadas y el export de ChatGPT en `contexto/`. Auditá todo, haceme las preguntas necesarias para evitar datos falsos, actualizá `PERFIL-MAESTRO.md` y regenerá el PDF."*
- **Adaptar el CV a una oferta laboral:**
  > *"Usando `cv-architect`, adaptá mi CV a esta búsqueda laboral (adjunto texto o link). Armá la carpeta en `postulaciones/`, analizá brechas de forma honesta y exportá el PDF adaptado en inglés."*
- **Alinear LinkedIn con el CV:**
  > *"Revisá mi `PERFIL-MAESTRO.md` y ayudame a alinear experiencia, titular y proyectos en LinkedIn sin notificar a mi red."*
