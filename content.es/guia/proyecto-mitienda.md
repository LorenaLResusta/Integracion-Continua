---
title: "Proyecto MiTienda"
weight: 5
bookToc: true
---

# Proyecto transversal: MiTienda

**MiTienda** es la tienda online del curso de especialización (la misma de [Metodología DevOps](https://lorenalresusta.github.io/Metodologia-DevOps/guia/proyecto-mitienda/) y [Despliegue de contenedores](https://lorenalresusta.github.io/Despliegue-Contenedores/)). En este módulo le construyes una **integración continua completa**: cada cambio se valida, se prueba contra una base de datos real, se convierte en una imagen versionada y firmada, llega a `main` sin conflictos y el equipo se entera de todo por su canal de chat.

## 1. La aplicación

```mermaid
flowchart LR
    U((Usuario)) -->|HTTP| W[web<br/>nginx]
    W -->|/api/| A[api<br/>Python + Flask]
    A --> D[(PostgreSQL 17)]
    A --> C[(Redis 7)]
```

## 2. Ficheros de partida

Además del código de la aplicación, este módulo añade **pruebas** a la API:

{{< descarga "recursos/mitienda/api/app.py" >}}
{{< descarga "recursos/mitienda/api/requirements.txt" >}}
{{< descarga "recursos/mitienda/api/requirements-dev.txt" >}}
{{< descarga "recursos/mitienda/api/pytest.ini" >}}
{{< descarga "recursos/mitienda/api/tests/test_unitarias.py" >}}
{{< descarga "recursos/mitienda/api/tests/test_integracion.py" >}}
{{< descarga "recursos/mitienda/api/Dockerfile" >}}
{{< descarga "recursos/mitienda/web/Dockerfile" >}}
{{< descarga "recursos/mitienda/web/nginx.conf" >}}
{{< descarga "recursos/mitienda/web/index.html" >}}
{{< descarga "recursos/mitienda/db/init.sql" >}}
{{< descarga "recursos/mitienda/compose.yaml" >}}

## 3. Las tareas, unidad a unidad

| Unidad | Tarea del proyecto | Resultado |
|---|---|---|
| UD01 | Política de ramas y etiquetas, accesos de las integraciones y copia de seguridad programada | `docs/ramas.md`, flujo `copia.yml` |
| UD02 | Pruebas, análisis y versiones de librerías obligatorios en cada PR | `pre-commit`, pruebas con cobertura ≥ 80 %, Semgrep y CodeQL |
| UD03 | El pipeline `ci.yml` completo, con plantillas reutilizables | Pipeline en verde en menos de 5 minutos |
| UD04 | Imágenes versionadas, con SBOM y firmadas, y su política de retención | Paquetes en ghcr.io y `parametros/` |
| UD05 | Cola de fusión y versiones automáticas | Primera *release* `v1.1.0` |
| UD06 | Canal del equipo conectado al repositorio, a la CI y a las alertas | Canal `#mitienda` en Mattermost |

El pipeline final de referencia:

{{< descarga "recursos/mitienda/flujos/ci.yml" >}}
