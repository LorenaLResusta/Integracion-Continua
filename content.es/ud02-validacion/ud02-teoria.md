---
title: "UD02 · Teoría"
weight: 1
bookToc: true
---

# UD02 · Validación automática del código

## Resumen del tema

Integrar a menudo solo es seguro si cada integración **se valida sola**. Hay que comprobar que el código está bien escrito (**sintaxis**), que hace lo que debe (**semántica**: pruebas y tipos), que sus librerías son las previstas y no tienen fallos conocidos (**versiones**) y que no abre puertas a un atacante (**seguridad**). Todo en minutos, en cada cambio, y con resultados que se entiendan.

{{< ra "RA1:c,d" >}}

> [!TIP]
> **Desde cero.** Un corrector ortográfico mira la **sintaxis** («la casa es rojo»). Que la frase diga lo que querías decir es la **semántica**: eso solo lo comprueba alguien que conoce la intención, y en programación ese «alguien» son las **pruebas**.

### Objetivos de aprendizaje

- Diseñar una batería de pruebas según la pirámide de pruebas y medir su cobertura.
- Validar automáticamente la sintaxis y la semántica del código.
- Fijar y auditar las versiones de las librerías.
- Comprobar la seguridad del código con herramientas de análisis estático y gestionar sus hallazgos.

---

## 1. Qué se valida y dónde

| Nivel | Pregunta | Herramientas en Python | Otros lenguajes |
|---|---|---|---|
| **Sintaxis y estilo** | ¿Está bien escrito? | Ruff (`ruff check`, `ruff format`) | ESLint, Prettier, Checkstyle, hadolint, yamllint, actionlint |
| **Tipos** | ¿Encajan los datos? | mypy, Pyright | TypeScript, compiladores |
| **Pruebas unitarias** | ¿Cada pieza hace lo que debe? | pytest | JUnit, Jest, Go test |
| **Pruebas de integración** | ¿Funcionan juntas las piezas y los servicios? | pytest con servicios reales (UD03) | Testcontainers |
| **Versiones de librerías** | ¿Son las previstas y están libres de fallos conocidos? | uv (bloqueo), pip-audit | npm/yarn lock, Maven, Dependabot |
| **Seguridad del código** (SAST) | ¿Hay patrones inseguros? | Bandit (reglas `S` de Ruff), Semgrep, CodeQL | Semgrep, CodeQL, SonarQube |

Todo se ejecuta **en local** (pre-commit, el editor) para dar respuesta rápida y **en la CI** como comprobación obligatoria. El fichero de configuración de cada herramienta vive en el repositorio, para que todo el equipo valide igual.

## 2. Pruebas

### 2.1 La pirámide de pruebas

```mermaid
flowchart TB
    E2E["Extremo a extremo<br/>pocas · lentas · frágiles"] --- I["Integración<br/>algunas · con servicios reales"]
    I --- U["Unitarias<br/>muchas · milisegundos · aisladas"]
    style U stroke-width:3px
```

Muchas pruebas **unitarias** (rápidas, aisladas), algunas de **integración** (con la base de datos real) y pocas **de extremo a extremo** (a través de la web). Una pirámide invertida hace que la CI tarde mucho y falle por motivos ajenos al cambio.

### 2.2 pytest

```python
import pytest
import app as modulo

@pytest.fixture
def cliente():
    modulo.app.config.update(TESTING=True)
    return modulo.app.test_client()

def test_info_devuelve_version(cliente, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "9.9.9")
    respuesta = cliente.get("/api/info")
    assert respuesta.status_code == 200
    assert respuesta.get_json()["version"] == "9.9.9"
```

- Una prueba es una función `test_*` con `assert`.
- Las ***fixtures*** preparan lo que necesita la prueba (un cliente HTTP, un directorio temporal).
- `monkeypatch` sustituye variables de entorno o funciones (por ejemplo, la conexión a la base de datos) para **aislar** la prueba.
- Las **marcas** (`@pytest.mark.integracion`) separan grupos que se ejecutan en momentos distintos.

### 2.3 Cobertura

La **cobertura** mide qué líneas (o ramas de los `if`) se ejecutan durante las pruebas: `pytest --cov=app`. Útil para encontrar código **sin probar**, pero una cobertura alta no garantiza buenas pruebas: una prueba sin `assert` también «cubre». Se suele exigir un mínimo (`--cov-fail-under=80`) y, sobre todo, que **no baje** en cada PR.

{{< ilustra id="ud02-cobertura" alt="Una función con un if. La prueba solo usa un pedido de 50 euros, así que la línea del descuento no se ejecuta nunca: aparece en rojo. Cobertura, 3 de 4 líneas, 75 por ciento." pie="En rojo, la línea que ninguna prueba ha ejecutado: ahí puede haber un fallo sin ver." >}}

### 2.4 Pruebas deterministas

Una prueba que a veces pasa y a veces falla (*flaky*) es peor que no tenerla: el equipo deja de fiarse de la CI. Causas típicas: dependencia del orden, de la hora, de la red, de datos compartidos. Se arreglan o se ponen en **cuarentena** con una *issue*, nunca se ignoran sin más.

> [!TIP]
> **Rompe el código a propósito.** Cambia un `+` por un `-` y lanza las pruebas. Si siguen en verde, no están probando nada.

## 3. Sintaxis y semántica

- **Linters**: detectan errores y malas prácticas sin ejecutar el código (variable sin usar, `except:` genérico, comparación con `None` mal escrita). Ruff integra cientos de reglas de otros linters y es muy rápido.
- **Formateadores**: dejan el código con un estilo único (`ruff format`), así las revisiones no discuten espacios.
- **Comprobación de tipos**: con anotaciones (`def secreto(nombre: str) -> str`), mypy detecta llamadas con tipos incorrectos antes de ejecutar.
- **Linters de otros ficheros**: `hadolint` (Dockerfile), `yamllint`, **actionlint** (flujos de GitHub Actions: detecta expresiones mal escritas, variables inexistentes y problemas de inyección en `run:`).

## 4. Versiones de las librerías

`requirements.txt` con `flask==3.1.*` deja que cada instalación elija una versión distinta del parche, y **no fija las dependencias indirectas** (las de Flask). Dos ejecuciones de la CI pueden probar código diferente.

| Fichero | Qué contiene | Quién lo escribe |
|---|---|---|
| **Declaración** (`pyproject.toml`, `requirements.in`) | Lo que necesitas y qué rango admites | Las personas |
| **Bloqueo** (`uv.lock`, `requirements.txt` compilado con *hashes*) | La versión **exacta** de todo, incluidas las indirectas, con su *hash* | La herramienta (`uv lock`, `uv pip compile`) |

```bash
uv pip compile requirements.in --generate-hashes -o requirements.txt
pip install --require-hashes -r requirements.txt     # falla si un paquete cambia
pip-audit -r requirements.txt                         # vulnerabilidades conocidas (CVE)
```

En la CI se comprueba que el bloqueo está **al día** con la declaración, que se instala **con *hashes*** y que no hay vulnerabilidades conocidas. Las actualizaciones llegan como PR de Dependabot o Renovate y pasan las mismas pruebas.

## 5. Seguridad del código: SAST

El **análisis estático de seguridad** busca patrones peligrosos en el código fuente:

| Herramienta | Cómo funciona | Puntos fuertes |
|---|---|---|
| **Bandit / Ruff `S`** | Reglas sobre el árbol sintáctico de Python | Rápido; `subprocess` con `shell=True`, `eval`, contraseñas en el código |
| **Semgrep** | Reglas escritas como patrones de código, multilenguaje | Fácil escribir reglas propias; miles de reglas públicas |
| **CodeQL** | Convierte el código en una base de datos y la consulta; sigue el **flujo de datos** | Detecta inyecciones aunque el dato atraviese varias funciones. Gratuito en repositorios públicos |
| **SonarQube** | Calidad y seguridad, con historial | Panel de deuda técnica |

### 5.1 Gestionar los hallazgos

Un escáner produce **falsos positivos**. Por cada hallazgo:

1. **Entender** la regla y el flujo del dato (de dónde viene, a dónde llega).
2. **Clasificar**: vulnerabilidad real, falso positivo o riesgo aceptado.
3. **Corregir** (lo normal) o **descartar documentando** el motivo (`# nosemgrep: regla -- motivo`, o *Dismiss* en GitHub con justificación).
4. **Bloquear** en la CI solo por severidad alta y crítica para no paralizar al equipo, y revisar el resto periódicamente.

Las vulnerabilidades más habituales en una API web son las del **[OWASP Top 10](https://owasp.org/Top10/es/)**: inyección (SQL, órdenes), control de acceso roto, secretos en el código, deserialización insegura, configuración de depuración en producción…

```python
# Vulnerable: inyección SQL (el dato del usuario entra en la consulta)
c.execute(f"SELECT * FROM producto WHERE nombre = '{nombre}'")
# Correcto: consulta parametrizada
c.execute("SELECT * FROM producto WHERE nombre = %s", (nombre,))
```

## Resumen

- Validar **sintaxis** (linters, formato), **semántica** (pruebas, tipos), **versiones** (bloqueo, auditoría) y **seguridad** (SAST) en local y, obligatoriamente, en la CI.
- **Pirámide de pruebas**: muchas unitarias, algunas de integración, pocas de extremo a extremo. Cobertura como guía, no como objetivo.
- **Fichero de bloqueo con *hashes*** para que todas las ejecuciones usen exactamente las mismas librerías; `pip-audit` para las vulnerabilidades conocidas.
- **SAST** (Ruff `S`, Semgrep, CodeQL): entender, clasificar, corregir o descartar con motivo, bloquear por severidad.

## Autoevaluación

{{< quiz >}}
- q: "¿Qué tipo de prueba debería ser la más numerosa?"
  options: ["Extremo a extremo", "Integración", "Unitaria", "Manual"]
  answer: 2
  explain: "Las unitarias son rápidas y aisladas; son la base de la pirámide."
- q: "Un PR sube la cobertura del 70 % al 95 % añadiendo pruebas que llaman a las funciones sin ningún assert. ¿Qué opinas?"
  options: ["Excelente", "La cobertura sube pero no se comprueba nada: son pruebas inútiles", "Da igual", "Hay que bajar el umbral"]
  answer: 1
  explain: "La cobertura mide qué se ejecuta, no qué se comprueba."
- q: "¿Qué aporta un fichero de bloqueo con hashes frente a `flask==3.1.*`?"
  options: ["Nada", "Fija la versión exacta de todas las dependencias, también las indirectas, y detecta paquetes alterados", "Instala más rápido", "Actualiza solo"]
  answer: 1
  explain: "El bloqueo hace las instalaciones reproducibles y los hashes impiden que un paquete cambie sin que se note."
- q: "¿Qué ventaja tiene CodeQL frente a una búsqueda de patrones simple?"
  options: ["Es más rápido", "Sigue el flujo de datos de la entrada del usuario a través de varias funciones", "No da falsos positivos", "Funciona sin código fuente"]
  answer: 1
  explain: "El análisis de flujo de datos detecta inyecciones aunque el dato pase por varias funciones."
- q: "Semgrep marca un hallazgo que, tras analizarlo, es un falso positivo. ¿Qué haces?"
  options: ["Desactivar Semgrep", "Ignorarlo en silencio", "Descartarlo documentando el motivo en el código o en la herramienta", "Borrar el fichero"]
  answer: 2
  explain: "Los descartes se justifican para que otra persona pueda revisarlos."
{{< /quiz >}}

## Vídeos y recursos para aprender desde cero

{{< recurso tipo="Docs" titulo="Primeros pasos con pytest" autor="pytest" url="https://docs.pytest.org/en/stable/getting-started.html" desc="Pruebas, fixtures y marcas." >}}
{{< recurso tipo="Docs" titulo="Ruff" autor="Astral" url="https://docs.astral.sh/ruff/" desc="Linter y formateador de Python, con las reglas de Bandit incluidas." >}}
{{< recurso tipo="Interactivo" titulo="Semgrep Playground" autor="Semgrep" url="https://semgrep.dev/playground/new" desc="Escribe y prueba reglas en el navegador." >}}
{{< recurso tipo="Docs" titulo="OWASP Top 10 (en español)" autor="OWASP" url="https://owasp.org/Top10/es/" desc="Los riesgos de seguridad más importantes en aplicaciones web." >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud02-validacion/ud02-juego/): quiz, parejas y caza de errores.

## Referencias

- Fowler, M. *The Practical Test Pyramid*.
- Documentación de uv: <https://docs.astral.sh/uv/>
- Documentación de pip-audit: <https://pypi.org/project/pip-audit/>
- GitHub Docs. *Acerca del escaneo de código con CodeQL*.
