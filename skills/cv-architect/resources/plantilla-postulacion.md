# Plantillas de Postulación (`postulaciones/`)

Este archivo agrupa las tres plantillas utilizadas en **Fase 5** cuando el usuario adapta su CV para una oferta laboral específica.

---

## 1. Índice general (`postulaciones/README.md`)

```markdown
# Historial de Postulaciones

Registro de versiones del CV adaptadas desde `PERFIL-MAESTRO.md` para búsquedas específicas.

| Fecha | Empresa | Rol | Carpeta | Idioma | Estado | Notas |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| YYYY-MM-DD | Empresa Ejemplo | Rol Objetivo | `./YYYY-MM-empresa-rol/` | Español | Borrador / Enviado | Match alto / brechas documentadas |
```

---

## 2. Captura de la oferta (`postulaciones/YYYY-MM-empresa-rol/oferta.md`)

```markdown
# Oferta — {{EMPRESA}} | {{ROL}}

- **Fecha de captura:** {{YYYY-MM-DD}}
- **Fuente / Enlace:** {{URL_OFERTA}}
- **Ubicación / Modalidad:** {{MODALIDAD}}
- **Idioma requerido del CV:** {{IDIOMA}}

## Requisitos obligatorios detectados
- {{REQUISITO_1}}
- {{REQUISITO_2}}

## Requisitos deseables
- {{DESEABLE_1}}

## Keywords ATS exactas
`{{KEYWORD_1}}`, `{{KEYWORD_2}}`, `{{KEYWORD_3}}`

## Texto completo de la oferta
> {{PEGAR_TEXTO_ORIGINAL_COMPLETO}}
```

---

## 3. Análisis y decisiones (`postulaciones/YYYY-MM-empresa-rol/notas-adaptacion.md`)

```markdown
# Notas de Adaptación — {{EMPRESA}} | {{ROL}}

- **Versión de `PERFIL-MAESTRO.md` usada:** `vX.Y`
- **CV generado:** `CV-[Nombre]-[Empresa]-[Rol].pdf`

## Matriz de match honesto

| Requisito del aviso | Respaldo verificado en `PERFIL-MAESTRO.md` | Cómo se refleja en este CV |
| :--- | :--- | :--- |
| {{REQUISITO_1}} | {{EVIDENCIA_CONFIRMADA}} | {{DONDE_SE_DESTACA}} |
| {{REQUISITO_2}} | {{BRECHA_O_NIVEL_INICIAL}} | Omitido / explicitado con honestidad |

## Qué se priorizó, resumió u omitió
- **Subido / destacado:** {{QUE_SE_SUBIO}}
- **Resumido o quitado por foco:** {{QUE_SE_QUITO}}
- **Exclusiones respetadas:** {{EXCLUSIONES_MANTENIDAS}}

## Preparación para entrevista (brechas honestas)
- {{PREGUNTA_PROBABLE_SOBRE_BRECHA_Y_COMO_RESPONDER_CON_HONESTIDAD}}
```
