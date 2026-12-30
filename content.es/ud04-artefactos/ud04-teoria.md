---
title: "UD04 · Teoría"
weight: 1
bookToc: true
---

# UD04 · Artefactos, versiones y parámetros

## Resumen del tema

La integración continua termina produciendo un **artefacto**: algo que se puede desplegar sin volver a compilar. En el curso es una **imagen de contenedor**, pero también pueden ser paquetes, binarios, *scripts* o plantillas de máquina virtual. Para que el despliegue continuo pueda confiar en él, el artefacto debe estar **versionado**, **descrito** (qué lleva dentro), **firmado** (quién lo hizo y cómo) y tener un **ciclo de vida** definido, igual que los datos de la aplicación y la infraestructura que lo acompañan. Todo ello se gobierna con **parámetros** reutilizables y únicos.

{{< ra "RA2:b,c,d,e" >}}

> [!TIP]
> **Desde cero.** Un artefacto es como un **lote de medicamentos**: lleva un número de lote (versión), un prospecto con su composición (SBOM), un precinto que garantiza que nadie lo ha abierto (firma) y una fecha de caducidad (retención). Sin eso, no se puede vender.

### Objetivos de aprendizaje

- Definir los parámetros de versión y configuración de los artefactos.
- Documentar y firmar los artefactos y su procedencia.
- Definir el ciclo de vida de los artefactos y de los datos de la aplicación.
- Definir el ciclo de vida de la infraestructura asociada: contenedores, máquinas virtuales, *scripts* y binarios.
- Definir parámetros reutilizables y comprobar su unicidad.

---

## 1. Artefactos y registros

| Artefacto | Dónde se guarda | Ejemplo |
|---|---|---|
| **Imagen de contenedor** | Registro OCI: GitHub Container Registry, Docker Hub, Harbor, Amazon ECR | `ghcr.io/miorg/mitienda-api:1.4.0` |
| **Paquete de lenguaje** | PyPI, npm, Maven, GitHub Packages | `mitienda-cliente-1.4.0.whl` |
| **Binario o *script*** | *Releases* de GitHub, Nexus, Artifactory, almacenamiento de objetos | `mitienda-cli_1.4.0_linux_amd64.tar.gz` |
| **Plantilla de máquina virtual** | Galería de imágenes de la nube, almacenamiento de Proxmox | Imagen generada con Packer |
| **Chart de Helm, módulo de OpenTofu** | Registro OCI o repositorio | `oci://ghcr.io/miorg/charts/mitienda:1.4.0` |
| **Artefactos de la CI** (informes) | `actions/upload-artifact` | `junit.xml`, `coverage.xml`, SBOM |

Los registros OCI ya no guardan solo imágenes: cualquier fichero se puede publicar como **artefacto OCI** (con `oras push`) y asociarse a una imagen (su SBOM, su firma).

{{< ilustra id="ud04-una-vez" alt="Se construye la imagen una sola vez y se guarda en el registro. De ahí la misma imagen, con la misma huella, va a pruebas y luego a producción. No se vuelve a construir para cada entorno." pie="Construir una vez y desplegar la misma en todas partes: la huella no cambia." >}}

## 2. Versión y configuración: parámetros de integración

### 2.1 Etiquetas de una imagen

| Etiqueta | Mutable | Uso |
|---|---|---|
| `sha-3f2a9c1` | No (por convenio) | Identifica exactamente el *commit*; trazabilidad |
| `1.4.0` | No (por convenio) | Versión publicada |
| `1.4`, `1` | Sí: se mueven a la última `1.4.x` / `1.x.y` | Quien quiere parches automáticos |
| `main`, `edge` | Sí | Lo último de la rama principal (revisión) |
| `latest` | Sí | **Evitar en despliegues**: no dice qué hay dentro |
| `@sha256:…` (*digest*) | **Inmutable de verdad** | Lo que debe desplegarse en producción |

{{< ilustra id="ud04-etiquetas" alt="Una etiqueta como latest se puede mover: ayer apuntaba a la imagen A y hoy a la B. Una huella sha256 siempre señala la misma imagen." pie="La etiqueta es una pegatina que se puede cambiar de sitio; la huella no." >}}

### 2.2 Metadatos OCI

Las etiquetas `org.opencontainers.image.*` integran en la imagen los parámetros que permiten saber de dónde viene:

```dockerfile
ARG VERSION=dev
ARG REVISION=desconocida
LABEL org.opencontainers.image.title="mitienda-api" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.revision="${REVISION}" \
      org.opencontainers.image.source="https://github.com/miorg/mitienda"
ENV APP_VERSION=${VERSION}
```

La acción `docker/metadata-action` calcula etiquetas y metadatos a partir del evento de Git (rama, etiqueta `v1.4.0`, *commit*), de modo que **la versión del software y su configuración salen siempre del mismo sitio**: el repositorio.

### 2.3 Multiarquitectura

Una misma etiqueta puede contener imágenes para `linux/amd64` y `linux/arm64` (un **índice de imágenes**). Buildx las construye con `--platform linux/amd64,linux/arm64` (con emulación QEMU o ejecutores de cada arquitectura).

> [!WARNING]
> **Error típico:** construir una imagen para pruebas y otra para producción. Lo que has probado no es lo que publicas. Construye una vez y cambia la configuración.

{{< ilustra id="ud04-multiarquitectura" alt="Un mismo nombre, catalogo:1.4.2, contiene dos imágenes: una para procesadores amd64 y otra para arm64. Cada equipo descarga la suya sin tener que elegir." pie="Un nombre, dos imágenes: Docker coge la que corresponde." >}}

## 3. Saber qué hay dentro y quién lo hizo

| Elemento | Qué responde | Herramientas |
|---|---|---|
| **SBOM** (lista de materiales del software) | ¿Qué paquetes y versiones lleva? | Syft, Trivy, `docker buildx --sbom`; formatos SPDX y CycloneDX |
| **Firma** | ¿Lo publicó quien dice? ¿Ha cambiado? | **cosign** (Sigstore), Notation |
| **Procedencia** (*provenance*, SLSA) | ¿Qué repositorio, *commit* y flujo lo construyeron? | `actions/attest-build-provenance`, `docker buildx --provenance` |

Con **cosign sin claves** (*keyless*), el flujo de GitHub Actions firma con su identidad OIDC: la firma demuestra que la imagen la construyó **ese flujo de ese repositorio**, y queda registrada en un registro público de transparencia. Quien despliega verifica antes:

```bash
cosign verify ghcr.io/miorg/mitienda-api@sha256:… \
  --certificate-identity-regexp "https://github.com/miorg/mitienda/.github/workflows/publicar.yml@.*" \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

## 4. Ciclo de vida de los artefactos y de los datos

### 4.1 Retención de artefactos

Sin política de retención, el registro crece sin fin (y cuesta dinero). Ejemplo de política:

| Tipo | Se conserva |
|---|---|
| Versiones publicadas (`1.4.0`) | Indefinidamente (o mientras la versión tenga soporte) |
| Imágenes `sha-*` de `main` | 90 días, y siempre las 20 últimas |
| Imágenes de ramas y PR | 14 días |
| Imágenes sin etiqueta | Se borran |
| Artefactos de la CI (informes) | 14 días (`retention-days`) |

Se aplica con un flujo programado que usa la API de paquetes (o con políticas del propio registro, como en Harbor).

### 4.2 Ciclo de vida de los datos de la aplicación

La imagen cambia en cada versión, pero **los datos** (la base de datos de MiTienda) permanecen y deben evolucionar con ella:

- **Migraciones versionadas**: cada cambio de esquema es un fichero numerado (`V002__añadir_categoria.sql`) que una herramienta (Alembic, Flyway, Liquibase) aplica en orden y registra en una tabla, de modo que se sabe en qué versión está cada base de datos.
- **Compatibilidad hacia atrás**: durante un despliegue conviven la versión vieja y la nueva; los cambios destructivos se hacen en dos pasos (*expand and contract*): primero se añade la columna nueva, después de desplegar se deja de usar la vieja y, en otra versión, se borra.
- **Datos de prueba** y **anonimización**: los entornos de revisión usan datos ficticios o anonimizados, nunca copias de producción con datos personales.
- **Retención y borrado**: cuánto tiempo se guardan registros, copias y datos personales (RGPD), y cómo se eliminan al final.

Los **parámetros** que lo definen (versión del esquema esperada por cada versión de la imagen, días de retención, origen de los datos de prueba) van en el repositorio junto al código.

## 5. Ciclo de vida de la infraestructura

La integración continua también produce y valida lo que la aplicación necesita para ejecutarse:

| Elemento | Crear | Versionar | Actualizar | Retirar |
|---|---|---|---|---|
| **Contenedores** | Imagen desde `Dockerfile` | Etiquetas y *digest* | Nueva imagen; nunca se parchea un contenedor en marcha | Borrar contenedor y, según retención, la imagen |
| **Máquinas virtuales** | Imagen base con **Packer** o **cloud-init** | Versión en el nombre de la imagen | Nueva imagen y sustitución (**infraestructura inmutable**) | Destruir con OpenTofu |
| ***Scripts*** | En el repositorio, probados (ShellCheck, `bats`) | Con el código | PR | Borrar del repositorio |
| **Binarios** | Compilados en la CI | Publicados como *release* con *checksums* y firma | Nueva *release* | Marcar como obsoleta |

Los parámetros de ese ciclo de vida (imagen base y su versión, tamaño de la máquina, tiempo de vida de un entorno efímero, política de sustitución) se definen **una vez** y los usan todos los flujos.

## 6. Parámetros reutilizables y únicos

### 6.1 Convención de nombres

Los nombres se **construyen** con parámetros, no se inventan:

```text
<organización>-<servicio>-<entorno>-<región>-<recurso>
miorg-mitienda-revision-euw-db
```

| Parámetro | Valores permitidos | Ejemplo |
|---|---|---|
| `servicio` | minúsculas y guiones, 3-20 caracteres | `mitienda` |
| `entorno` | `revision`, `produccion`, `pr-<n>` | `revision` |
| `region` | lista cerrada de códigos | `euw` |
| `recursos` | tallas `s`, `m`, `l` con CPU y memoria asociadas | `m` → 1 CPU, 512 MB |
| `permisos` | roles predefinidos | `lectura`, `despliegue` |

### 6.2 Un único fichero de parámetros, validado

```yaml
# parametros/servicios.yml
servicios:
  - nombre: mitienda
    region: euw
    talla: m
    entornos: [revision, produccion]
    propietarios: plataforma
  - nombre: catalogo
    region: euw
    talla: s
    entornos: [revision]
    propietarios: desarrollo
```

En la CI se valida automáticamente:

- **Esquema**: tipos, valores permitidos, campos obligatorios (JSON Schema con `check-jsonschema`).
- **Unicidad**: no hay dos servicios con el mismo nombre ni dos recursos con el mismo nombre construido.
- **Coherencia**: la región existe, la talla existe, el equipo propietario existe.

Si dos personas añaden a la vez el mismo nombre en ramas distintas, la comprobación de unicidad lo detecta en el segundo PR, antes de que se cree nada.

## Resumen

- El **artefacto** (imagen) se identifica por **versión**, ***commit*** y ***digest***, y lleva sus metadatos OCI.
- **SBOM**, **firma** con cosign y **procedencia** demuestran qué lleva y quién lo construyó.
- **Retención** de artefactos y **migraciones versionadas** para el ciclo de vida de los datos.
- Contenedores, máquinas virtuales, *scripts* y binarios tienen un **ciclo de vida** que también se versiona.
- **Parámetros** reutilizables, en un fichero, con **validación de esquema y de unicidad** en la CI.

## Autoevaluación

{{< quiz >}}
- q: "¿Qué identifica de forma inmutable una imagen que se va a desplegar en producción?"
  options: ["La etiqueta latest", "La etiqueta 1.4", "El digest sha256", "El nombre del repositorio"]
  answer: 2
  explain: "Las etiquetas pueden moverse; el digest es el hash del contenido."
- q: "¿Qué documenta un SBOM?"
  options: ["Quién firmó la imagen", "La lista de paquetes y versiones que contiene", "El tiempo de construcción", "Los permisos del registro"]
  answer: 1
  explain: "Es la lista de materiales del software: qué componentes y versiones lleva."
- q: "Con cosign sin claves en GitHub Actions, ¿qué demuestra la firma?"
  options: ["Que la imagen no tiene vulnerabilidades", "Que la construyó un flujo concreto de un repositorio concreto", "Que es la última versión", "Nada"]
  answer: 1
  explain: "El certificado de firma incluye la identidad OIDC del flujo que la construyó."
- q: "Hay que renombrar una columna usada por la versión actual. ¿Cómo se hace sin cortar el servicio?"
  options: ["Renombrarla en la migración de la nueva versión", "En dos pasos: añadir la nueva, desplegar, dejar de usar la vieja y borrarla después", "Parar la tienda", "No se puede"]
  answer: 1
  explain: "El patrón expand and contract mantiene la compatibilidad mientras conviven las dos versiones."
- q: "Dos PR añaden a la vez un servicio llamado `pagos`. ¿Qué lo detecta?"
  options: ["Nada", "La comprobación de unicidad de parámetros en la CI", "El linter de Python", "Git, con un conflicto siempre"]
  answer: 1
  explain: "Si los cambios están en líneas distintas Git no da conflicto; la validación de unicidad sí lo detecta."
{{< /quiz >}}

## Vídeos y recursos para aprender desde cero

{{< recurso tipo="Docs" titulo="Publicar imágenes de Docker" autor="GitHub Docs" url="https://docs.github.com/es/actions/use-cases-and-examples/publishing-packages/publishing-docker-images" desc="Construir y publicar en ghcr.io desde un flujo." >}}
{{< recurso tipo="Docs" titulo="Sigstore y cosign" autor="Sigstore" url="https://docs.sigstore.dev/" desc="Firma sin claves y verificación de artefactos." >}}
{{< recurso tipo="Docs" titulo="SLSA" autor="OpenSSF" url="https://slsa.dev/" desc="Niveles de seguridad de la cadena de suministro y procedencia." >}}
{{< recurso tipo="Docs" titulo="Alembic" autor="SQLAlchemy" url="https://alembic.sqlalchemy.org/" desc="Migraciones de base de datos versionadas para Python." >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud04-artefactos/ud04-juego/): quiz, parejas y caza de errores.

## Referencias

- Open Container Initiative. *Image Format Specification* (anotaciones predefinidas).
- Docker Docs. *Multi-platform builds* y *Attestations*.
- Sadalage, P. y Ambler, S. *Refactoring Databases*.
- check-jsonschema: <https://check-jsonschema.readthedocs.io/>
