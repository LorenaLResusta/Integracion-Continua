---
title: "Cómo son las prácticas"
weight: 6
bookToc: true
---

# Cómo son las prácticas y cómo se evalúan

Cada unidad tiene una página de **prácticas**. Son la parte principal del módulo: los criterios de evaluación se demuestran **haciendo** (escribiendo pipelines, rompiéndolos y arreglándolos), no memorizando definiciones.

## 1. Tipos de práctica

| Tipo | Qué es | Cómo se trabaja |
|---|---|---|
| **Guiada** | Se presenta el procedimiento paso a paso. Su objetivo es aprender la técnica. | En clase. Se comprueba al final de la sesión con la lista de comprobación. |
| **Autónoma** | Un problema parecido sin el procedimiento. Su objetivo es aplicar la técnica. | Individual. Se entrega y se evalúa. |
| **Reto** | Un problema abierto o con una dificultad extra. Exige analizar y decidir. | Opcional o para subir nota. Se defiende oralmente. |
| **Proyecto** | La tarea de MiTienda de la unidad. | Individual o por parejas. Forma parte del proyecto final. |

La dificultad se indica con tres puntos: ●○○ básico, ●●○ intermedio y ●●● avanzado.

## 2. Estructura de una práctica

{{< practica num="X.Y" tipo="Guiada" duracion="Tiempo orientativo" nivel="2" ra="RAx: criterios" entorno="Software y versión" entrega="Qué hay que entregar" >}}

1. **Objetivo.** Qué competencia se desarrolla.
2. **Contexto.** La situación profesional que se plantea.
3. **Desarrollo** (guiadas) o **Enunciado** (autónomas y retos).
4. **Comprobación.** Pruebas que demuestran que el resultado es correcto.
5. **Errores habituales.** Problemas frecuentes y cómo diagnosticarlos.
6. **Ampliación.** Una variación para aplicar lo aprendido por tu cuenta.

> [!TIP]
> Lee la **Comprobación** antes de empezar: te dice exactamente qué tienes que conseguir.

## 3. Repositorio de entregas

Las entregas van en dos repositorios de GitHub:

- `ci-<tu-usuario>` (**privado**, con acceso de lectura para la profesora): informes y evidencias de cada práctica, en carpetas `ud01/` a `ud06/`.
- `mitienda` (dentro de la organización de tu equipo): el proyecto transversal. Si vienes de Metodología DevOps, usa el mismo; si no, créalo en la práctica 1.1.

## 4. Normas para las entregas

- Los informes se escriben en **Markdown** y se leen bien en GitHub.
- Las evidencias son **texto de la terminal** (`orden > evidencias/fichero.txt 2>&1`) o capturas donde se vean la orden y la salida.
- **Ningún secreto** en un repositorio: contraseñas, tokens, claves privadas y ficheros de estado de OpenTofu se quedan fuera (`.gitignore`). Un secreto subido una vez se considera filtrado aunque lo borres después.
- Los flujos de trabajo deben **pasar en verde** en tu repositorio y el `README` debe explicar cómo ejecutarlos.

## 5. Rúbrica de las prácticas entregables

| Criterio | Peso | Excelente (10) | Adecuado (6-8) | Insuficiente (0-4) |
|---|--:|---|---|---|
| **Funciona** | 40 % | Hace lo pedido sin intervención manual, en una máquina limpia | Funciona con pequeños ajustes | No funciona o no hace lo pedido |
| **Comprobación** | 20 % | Evidencias completas, incluida una prueba de fallo y su recuperación | Faltan algunas evidencias | Sin evidencias |
| **Buenas prácticas** | 20 % | Sin secretos, versiones fijas, permisos mínimos, flujos reutilizables e idempotentes | Alguna mala práctica menor | Secretos en claro o permisos excesivos |
| **Documentación** | 10 % | README claro: requisitos, uso, verificación y vuelta atrás | Incompleta | Sin documentación |
| **Defensa** | 10 % | Explica cada decisión y responde a cambios en directo | Explica con dudas | No sabe explicar lo entregado |

## 6. Evaluación del módulo

| Instrumento | Peso | RA |
|---|--:|---|
| Pruebas teórico-prácticas por unidad (6) | 30 % | RA1-RA3 |
| Prácticas autónomas, retos e informes | 25 % | RA1-RA3 |
| **Proyecto MiTienda** (tareas de cada unidad y defensa final) | 45 % | RA1-RA3 |

Para aprobar se necesita al menos un 5 en cada RA. Las prácticas guiadas no se califican, pero lo que trabajan **entra en las pruebas**.
