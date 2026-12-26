---
title: "Integración continua"
weight: 1
bookToc: true
---

# Definición de flujos de procesos en integración continua

Apuntes y prácticas del módulo **5167 · Definición de flujos de procesos en integración continua**, del curso de especialización de FP de grado superior en **Despliegue de productos software en contenedores** ([Real Decreto 144/2026](https://www.boe.es/boe/dias/2026/02/28/pdfs/BOE-A-2026-4672.pdf)). Curso **2026/27**.

La **integración continua** consiste en que cada cambio que alguien hace en el código se **integre, construya y valide automáticamente** en minutos. Al terminar este módulo sabrás gestionar repositorios con criterios de calidad y seguridad, escribir y mantener el **código de integración** (los *pipelines*) y sus **plantillas**, producir **artefactos versionados** y conectar todo con las herramientas de **comunicación y gestión** del equipo.

| Característica | Valor |
|---|---|
| **Duración** | **75 horas** (9 ECTS) · ≈ 20 h de teoría y 55 h de prácticas |
| **Resultados de aprendizaje** | 3 (RA1 a RA3). Consulta la [guía](/guia/ra-ce/) |
| **Profesorado** | Especialidad de **Informática** |
| **Entorno de laboratorio** | Debian 13 · Git · GitHub y GitHub Actions · Docker Engine · Python 3.13 y pytest · Semgrep y CodeQL · Mattermost |
| **Proyecto común** | [MiTienda: su integración continua de principio a fin](/guia/proyecto-mitienda/) |

> [!NOTE]
> Este módulo continúa lo que se preparó en [Metodología DevOps (5165)](https://lorenalresusta.github.io/Metodologia-DevOps/): allí se dejaron el repositorio protegido, las primeras validaciones y los entornos. Aquí el foco es **el propio flujo de integración**: cómo se escribe, se prueba, se reutiliza, se diagnostica y se comunica. El [portal de FP](https://lorenalresusta.github.io/FP/) reúne todas las asignaturas.

## El hilo del módulo

```mermaid
flowchart LR
    A[Repositorio<br/>ramas, accesos<br/>y copias · UD01] --> B[Validar el código<br/>pruebas, análisis<br/>y seguridad · UD02]
    B --> C[El pipeline<br/>y sus plantillas<br/>UD03]
    C --> D[Artefactos<br/>versiones y<br/>parámetros · UD04]
    D --> E[A la rama<br/>estable · UD05]
    E --> F[Comunicación<br/>y trazabilidad<br/>UD06]
```

## Unidades didácticas

<div class="sad-cards">
  <div class="sad-card"><span class="sad-card-ra">RA1 · 14 h</span><h3>UD01 · Git y gestión de repositorios</h3><p>Estrategias de ramas, conflictos, versionado semántico, autenticación de integraciones, repositorios grandes y copias de seguridad.</p><div class="sad-card-links"><a href="ud01-repositorios/ud01-teoria/">Teoría</a> · <a href="ud01-repositorios/ud01-practicas/">Prácticas</a> · <a href="ud01-repositorios/ud01-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA1 · 12 h</span><h3>UD02 · Validación automática del código</h3><p>Pruebas unitarias y cobertura, sintaxis y semántica, versiones de librerías y análisis de seguridad (SAST).</p><div class="sad-card-links"><a href="ud02-validacion/ud02-teoria/">Teoría</a> · <a href="ud02-validacion/ud02-practicas/">Prácticas</a> · <a href="ud02-validacion/ud02-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA2 · 16 h</span><h3>UD03 · Pipelines de integración continua</h3><p>GitHub Actions a fondo, pruebas de integración con contenedores, caché y matrices, plantillas reutilizables, creación automatizada y diagnóstico.</p><div class="sad-card-links"><a href="ud03-pipelines/ud03-teoria/">Teoría</a> · <a href="ud03-pipelines/ud03-practicas/">Prácticas</a> · <a href="ud03-pipelines/ud03-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA2 · 15 h</span><h3>UD04 · Artefactos, versiones y parámetros</h3><p>Imágenes como artefacto, etiquetas, SBOM y firma, ciclo de vida de datos e infraestructura, parámetros reutilizables y únicos.</p><div class="sad-card-links"><a href="ud04-artefactos/ud04-teoria/">Teoría</a> · <a href="ud04-artefactos/ud04-practicas/">Prácticas</a> · <a href="ud04-artefactos/ud04-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA2 · 6 h</span><h3>UD05 · Integrar en la rama estable</h3><p>Commits convencionales, cola de fusión, resolución de conflictos, versiones automáticas y cierre de incidencias.</p><div class="sad-card-links"><a href="ud05-rama-estable/ud05-teoria/">Teoría</a> · <a href="ud05-rama-estable/ud05-practicas/">Prácticas</a> · <a href="ud05-rama-estable/ud05-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA3 · 12 h</span><h3>UD06 · Comunicación y colaboración</h3><p>Mattermost, integración con el repositorio, notificaciones de CI y alertas, relación entre errores y cambios, métricas del equipo.</p><div class="sad-card-links"><a href="ud06-comunicacion/ud06-teoria/">Teoría</a> · <a href="ud06-comunicacion/ud06-practicas/">Prácticas</a> · <a href="ud06-comunicacion/ud06-juego/">Juego</a></div></div>
</div>

## Tu progreso

Cada unidad tiene un **juego** con tres retos: quiz, parejas y caza de errores. Complétalos para ganar su medalla y subir de nivel. Las marcas se guardan solo en este navegador.

{{< progreso >}}

## Relación entre unidades y resultados de aprendizaje

| Unidad | RA1 | RA2 | RA3 | Horas |
|---|:-:|:-:|:-:|--:|
| UD01 Git y gestión de repositorios | ● | | | 14 |
| UD02 Validación automática del código | ● | ○ | | 12 |
| UD03 Pipelines de integración continua | ○ | ● | | 16 |
| UD04 Artefactos, versiones y parámetros | | ● | | 15 |
| UD05 Integrar en la rama estable | ○ | ● | ○ | 6 |
| UD06 Comunicación y colaboración | | | ● | 12 |
| **Total** | | | | **75** |

● contribución principal · ○ contribución secundaria. El detalle por criterio está en [Resultados de aprendizaje y criterios de evaluación](/guia/ra-ce/).
