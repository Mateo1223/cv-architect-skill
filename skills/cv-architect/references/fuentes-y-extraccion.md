# Extracción Multifuente de Contexto

Este manual guía la **Fase 1** de la skill. El objetivo es reunir toda la evidencia real de la trayectoria del usuario antes de redactar nada, adaptándose a las herramientas que tenga disponibles el agente y manteniendo estricta separación entre hechos crudos y datos validados.

---

## Estructura de la carpeta `contexto/`

Organizá el material extraído dentro del proyecto personal del usuario así:

```text
contexto/
├── 00-resumen-ejecutivo.md     # Síntesis cruzada, hallazgos y dudas para entrevistar
├── cv-anterior.md              # Transcripción / auditoría del CV previo
├── linkedin.md                 # Perfil capturado (vía navegador o PDF exportado)
├── formacion.md                # Carrera, avance académico y certificaciones
├── proyectos-y-logros.md       # Casos de éxito, portafolio, repos o emprendimientos
└── agentes-ia/                 # Respuestas importadas desde otras IAs
    ├── README.md
    └── <agente>.md             # ej. chatgpt.md, claude.md, gemini.md
```

---

## Protocolo por fuente (modo automático + fallback manual)

### 1. CV anterior (PDF, DOCX, TXT o Google Doc)
- **Si podés leer el archivo:** transcribí el contenido clave en `contexto/cv-anterior.md`.
- **Fallback manual:** pedile al usuario que pegue el texto o deje el archivo en `contexto/`.
- **Qué auditar de inmediato:**
  - Habilidades o frases genéricas con pinta de **resto de plantilla** (ej. idiomas o herramientas copiadas de un ejemplo).
  - Cargos con fechas abiertas ("Actualidad") que en realidad ya terminaron.
  - Experiencias con título formal distinto a la tarea real realizada.

### 2. Memoria de otras IAs (ChatGPT, Claude, Gemini, DeepSeek, OpenCode, etc.)
- Entregale al usuario la plantilla [prompt-extraccion-ias.md](../resources/prompt-extraccion-ias.md) para que la pegue en las IAs que suele usar.
- Guardá cada respuesta cruda en `contexto/agentes-ia/<nombre-ia>.md`.
- **Regla de oro:** la memoria de otra IA es una **fuente secundaria**, nunca verdad absoluta. Puede contener proyectos inconclusos, conjeturas o datos desactualizados. Marcá cualquier afirmación no corroborada para confirmarla en Fase 2.

### 3. Perfil de LinkedIn
- **Modo automático (si tenés herramienta de navegador y sesión iniciada):** leé Acerca de, Experiencia, Educación, Proyectos, Certificaciones, Aptitudes e Idiomas.
- **Fallback manual (si no hay navegador o no hay sesión):** indicá al usuario abrir su perfil -> botón **"Más"** -> **"Guardar en PDF"** y dejar ese PDF en `contexto/` para leerlo directamente.

### 4. Formación académica, analíticos y certificaciones
- Extraé de planes de estudio, constancias de materias aprobadas o certificados:
  - Nombre exacto de la institución, carrera o certificación.
  - Porcentaje de avance real (materias aprobadas / totales), estado (en curso, completo, título intermedio) y promedio (incluirlo en CV solo si es competitivo y el usuario lo aprueba).
  - Asignaturas o áreas troncales relevantes para el rol objetivo.
  - IDs públicos verificables de certificados internacionales (solo si son públicos y el usuario desea mostrarlos).
- **Filtro obligatorio:** descartá y jamás transcribas número de documento nacional (DNI/pasaporte), legajo interno, domicilio particular ni códigos privados de verificación documental.

### 5. Google Drive, carpetas locales o portafolio
- **Modo automático (si tenés CLI/MCP de Drive):** listá carpetas relevantes, descargá o exportá documentos de texto (`.md`, `.pdf`) y, si hay muchos archivos, pausá brevemente entre lotes para no disparar límites de cuota de la API.
- **Fallback manual:** pedile al usuario que copie en `contexto/` únicamente los documentos clave (CV viejo, informes de proyectos, certificados, descriptivos de puesto).
- Evitá descargar binarios pesados innecesarios (instaladores, videos grandes, builds compilados).

---

## Módulo opcional A — Perfiles IT / Tecnología (GitHub, GitLab o repos locales)

Activar si el usuario trabaja o estudia en desarrollo, QA, datos, DevOps, soporte IT o producto técnico:

1. **Verificación de autoría real:** no tomes un repositorio de equipo como 100 % propio. Si tenés acceso a GitHub (`gh` CLI o MCP) o repos locales, revisá commits, Pull Requests y módulos efectivamente escritos por el usuario. Distinguí repos propios, grupales y forks sin actividad.
2. **Stack verificado en código:** confirmá tecnologías leyendo manifiestos reales (`package.json`, `pyproject.toml`, `pom.xml`, `Dockerfile`, pipelines CI/CD, configuración de tests) en lugar de asumir por el título del repo.
3. **Arquitectura, despliegues y QA:** documentá si hay entornos desplegados activos, qué rol cumplió el usuario (backend, frontend, testing automatizado, infraestructura, coordinación) y qué problemas concretos resolvió.
4. **Firewall estricto:** **NUNCA** leas archivos `.env`, `.env.local`, secretos, claves SSH, tokens ni credenciales de prueba al inspeccionar un repositorio.

---

## Módulo opcional B — Profesiones no-IT (Salud, Finanzas, Diseño, Ventas, Oficios, Educación, etc.)

Activar cuando el perfil no pertenezca al sector software o combine roles no técnicos:

| Rubro / Área | Qué evidencias pedir y extraer |
| :--- | :--- |
| **Comercial / Ventas / Marketing** | Cartera de clientes, cumplimiento de cuotas (%), canales gestionados, campañas, herramientas CRM/analítica, ticket promedio o retención. |
| **Administración / Finanzas / RR. HH.** | Volumen de facturación o presupuesto supervisado, conciliaciones, ERP/Excel/BI utilizado, dotación atendida, procesos optimizados. |
| **Industria / Logística / Oficios / Taller** | Maquinaria o instrumental operado, normas de calidad/seguridad/higiene cumplidas, control de stock, mantenimiento preventivo/correctivo, capacitación a pares. |
| **Salud / Educación / Derecho** | Matrícula o habilitación profesional, nivel educativo/especialidad, volumen de pacientes/alumnos/causas, publicaciones, ateneos o docencia. |
| **Diseño / Comunicación / Creatividad** | Link a portafolio/Behance/web, tipos de piezas entregadas, clientes o industrias, herramientas de producción y resultados de negocio o alcance. |

---

## Salida obligatoria de Fase 1 (`contexto/00-resumen-ejecutivo.md`)

Antes de pasar a Fase 2, consolidá en `contexto/00-resumen-ejecutivo.md`:
1. Inventario de fuentes revisadas.
2. Hechos sólidos confirmados entre múltiples fuentes.
3. **Lista numerada de dudas, contradicciones y calibraciones** a consultar con el usuario en la entrevista.
