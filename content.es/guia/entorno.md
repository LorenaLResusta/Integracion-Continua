---
title: "Entorno de trabajo"
weight: 4
bookToc: true
---

# Entorno de trabajo

En este módulo casi todo ocurre **en GitHub**: los flujos de trabajo se ejecutan en sus servidores. En tu equipo solo necesitas una máquina para programar, probar en local y alojar las herramientas del equipo.

## 1. La máquina de trabajo

Una máquina virtual **Debian 13** llamada `ci` (2 CPU, 4 GB de RAM, 30 GB de disco) con red NAT. Si vienes de [Metodología DevOps](https://lorenalresusta.github.io/Metodologia-DevOps/guia/entorno/), puedes usar tu máquina `ctl`.

```bash
sudo apt update && sudo apt install -y git gh curl jq python3-venv pipx shellcheck yamllint
pipx install pre-commit && pipx install uv && pipx ensurepath
```

Instala también **Docker Engine** desde el [repositorio oficial](https://docs.docker.com/engine/install/debian/) y añade tu usuario al grupo `docker`.

## 2. Cuentas

| Cuenta | Para qué |
|---|---|
| **GitHub** (con 2FA y, si puedes, el paquete educativo) | Repositorios, organización, Actions, Packages, Projects |
| **Semgrep** (opcional, gratuita) | Panel de resultados del análisis de seguridad |

## 3. Herramientas por unidad

| Unidad | Herramientas |
|---|---|
| UD01 | Git 2.47 o posterior, GitHub CLI, Git LFS |
| UD02 | pytest, Ruff, mypy, uv, pip-audit, Semgrep, CodeQL |
| UD03 | GitHub Actions, actionlint, `act` (opcional) |
| UD04 | Docker Buildx, Trivy, cosign, ORAS (opcional), Copier |
| UD05 | release-please |
| UD06 | Mattermost (en Docker), webhooks |

## 4. Comprobación

```bash
git --version && gh auth status && docker run --rm hello-world | head -2 && pre-commit --version && uv --version
```
