---
title: "El curso de especialización"
weight: 7
bookToc: true
---

# El curso de especialización en Despliegue de productos software en contenedores

El [Real Decreto 144/2026, de 25 de febrero](https://www.boe.es/boe/dias/2026/02/28/pdfs/BOE-A-2026-4672.pdf), establece este curso de especialización de **grado superior** (38 ECTS). Pueden acceder quienes tengan el título de Técnico Superior en **Administración de Sistemas Informáticos en Red**, **Desarrollo de Aplicaciones Multiplataforma** o **Desarrollo de Aplicaciones Web**.

## Los cinco módulos

| Código | Módulo | Horas | Especialidad del profesorado | Apuntes |
|---|---|--:|---|---|
| 5165 | Metodología DevOps: preparación de entornos de despliegue | 60 | Informática | [Metodología DevOps](https://lorenalresusta.github.io/Metodologia-DevOps/) |
| 5166 | Despliegue de plataformas de ejecución de contenedores | 60 | Sistemas y Aplicaciones Informáticas | [Despliegue de contenedores](https://lorenalresusta.github.io/Despliegue-Contenedores/) |
| 5167 | **Definición de flujos de procesos en integración continua** | 75 | Informática | Estás aquí |
| 5168 | Definición de flujos de procesos de despliegue continuo | 75 | Sistemas y Aplicaciones Informáticas | |
| 5169 | Mantenimiento del sistema de contenedores desplegado | 45 | Informática y Sistemas y Aplicaciones Informáticas | [Mantenimiento de contenedores](https://lorenalresusta.github.io/Mantenimiento-Contenedores/) |

## Cómo encajan

```mermaid
flowchart LR
    A[5165 DevOps<br/>preparar entornos] --> B[5167 Integración<br/>continua]
    A --> C[5166 Plataformas<br/>de contenedores]
    B --> D[5168 Despliegue<br/>continuo]
    C --> D
    D --> E[5169 Mantenimiento<br/>del sistema]
```

**Metodología DevOps** prepara el terreno (repositorio, entornos, automatización). **Este módulo** se ocupa de que cada cambio se integre, se construya y se valide automáticamente, y de producir el **artefacto** (la imagen) que después llevará a los entornos el **despliegue continuo**, sobre las **plataformas** de contenedores, y que **mantenimiento** vigilará en producción.

| Lo que haces aquí | De dónde viene | Dónde continúa |
|---|---|---|
| Gestión de repositorios y ramas (UD01) | Metodología DevOps: repositorio protegido | Despliegue continuo: obtener el código de la rama estable |
| Validación automática (UD02) | Metodología DevOps: pre-commit y primeras comprobaciones | Despliegue continuo: validar el paquete |
| Pipelines y plantillas (UD03) | Metodología DevOps: flujos de entornos | Despliegue continuo: pipelines de despliegue |
| Artefactos versionados (UD04) | | Despliegue continuo: paquete y repositorio de versiones |
| Notificaciones y métricas (UD06) | Metodología DevOps: monitorización | Mantenimiento: alarmas e indicadores |
