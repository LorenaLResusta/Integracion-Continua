# Flujos de integración continua (5167) · Apuntes

Apuntes y prácticas del módulo **5167 · Flujos de integración continua** (75 h) del curso de especialización en **Despliegue de productos software en contenedores** ([Real Decreto 144/2026](https://www.boe.es/boe/dias/2026/02/28/pdfs/BOE-A-2026-4672.pdf)). Curso 2026/27. Sitio estático con [Hugo](https://gohugo.io/) y el tema [hugo-book](https://github.com/alex-shpak/hugo-book), con la misma estructura que el resto de asignaturas.

## Estructura

```text
content.es/
├── _index.md                      portada: unidades, RA y horas
├── guia/                          RA/CE, temporalización, entorno, proyecto, prácticas, curso de especialización
├── ud01-repositorios/             RA1 · Git, ramas, accesos, integraciones, copias
├── ud02-validacion/               RA2 · pruebas, análisis estático y de seguridad, dependencias
├── ud03-pipelines/                RA2 · GitHub Actions, servicios, plantillas reutilizables
├── ud04-artefactos/               RA2 · imágenes, SBOM, firma, retención, migraciones, parámetros
├── ud05-rama-estable/             RA2 · commits convencionales, cola de fusión, versiones
└── ud06-comunicacion/             RA3 · Mattermost, webhooks, avisos, de un error a su commit, DORA
data/curriculo.yaml                RA y CE del anexo I del RD 144/2026
static/recursos/mitienda/          código del proyecto: api, flujos/, parametros/, chat/, reto/
```

## Uso local

```bash
git submodule update --init --recursive
hugo server
```

La GitHub Action de `.github/workflows/hugo.yaml` publica el sitio en GitHub Pages (Settings → Pages → Source: GitHub Actions).
