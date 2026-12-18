# Prompt para extraer contexto de otros agentes de IA

Copiá y pegá el bloque siguiente tal cual en cada IA que hayas usado para trabajar, estudiar o resolver proyectos (ChatGPT, Claude, Gemini, DeepSeek, Copilot, OpenCode, etc.). Luego guardá cada respuesta en `contexto/agentes-ia/<nombre-ia>.md`.

---

```text
Hola. Estoy armando y actualizando mi CV profesional con un sistema estructurado basado únicamente en hechos verificables. Necesito que revises tu memoria y todo el historial de nuestras conversaciones pasadas para extraer UNICAMENTE información útil para mi currículum (experiencia laboral, proyectos, conocimientos, herramientas, logros, formación e idiomas).

Reglas estrictas para tu respuesta:
1. NO inventes datos, métricas, fechas, cargos ni tecnologías que no surjan claramente de nuestras charlas.
2. Si algo es una inferencia tuya, un proyecto que quedó a medias o no estás seguro de que lo haya terminado o dominado, marcá explícitamente ese punto como "[A CONFIRMAR]" en lugar de darlo por hecho.
3. Omití información personal irrelevante para un CV (conversaciones casuales, saludos, claves, datos sensibles o temas privados fuera del plano laboral/académico/profesional).
4. Si trabajé en proyectos con herramientas de programación o con asistencia tuya, distinguí qué construí o gestioné directamente y qué conocimientos parecen más bien introductorios o asistidos.

Devolveme la información en formato Markdown estructurado con estas secciones:

## 1. Roles objetivo y perfil profesional percibido
## 2. Experiencia laboral y/o emprendimientos mencionados
(Empresa/actividad, rol real, fechas aproximadas si las sabés, tareas y logros concretos)
## 3. Proyectos relevantes o casos de éxito
(Qué era, qué rol cumplí, herramientas/métodos usados, resultados o estado)
## 4. Habilidades, herramientas y conocimientos observados
(Separá lo que usé con soltura práctica de lo que solo vimos de forma inicial o teórica)
## 5. Formación académica, cursos, certificaciones e idiomas
## 6. Datos `[A CONFIRMAR]` o posibles inconsistencias
```
