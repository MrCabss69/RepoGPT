# RepoGPT Cheatsheet

Guía práctica de uso para **RepoGPT**. Abstracción, resumen e inteligencia de código para humanos y LLMs.

---

## 🚀 Quick Start

**Analizar un repo y guardar en JSON:**
```bash
repogpt /path/to/repo -o report.json
```

**Ver mapa del proyecto en terminal (Human View):**
```bash
repogpt . --view human:map --stdout
```

**Generar contexto para LLM (XML Map):**
```bash
repogpt . --view llm:map --stdout > context.xml
```

---

## 🔁 Flujo básico y checks locales

**Comandos habituales de desarrollo / CI local:**

```bash
make lint   # ruff sobre src/ y tests/
make type   # mypy estricto sobre src/ y tests/
make test   # pytest con la suite completa
```

Estos comandos son los mismos que debería ejecutar cualquier pipeline de CI.

---

## 🎯 Plantillas de ejecución (starter kits)

- **Human quick map (onboarding dev humano):**

  ```bash
  repogpt . --view human:map --stdout
  ```

- **LLM architect / interface skeleton:**

  ```bash
  repogpt . --view llm:interface --stdout > skeleton.py
  ```

- **RAG ingest (NDJSON por nodo):**

  ```bash
  repogpt . --flatten node --format ndjson --stdout > repogpt_nodes.ndjson
  ```

- **Auditoría estricta (fail-fast + logs detallados):**

  ```bash
  repogpt . \
      --format ndjson \
      --flatten file \
      --include-tests \
      --log-level DEBUG \
      --fail-fast \
      --stdout > repogpt_audit.ndjson
  ```

---

## 📦 Instalación

```bash
git clone https://github.com/MrCabss69/RepoGPT.git
cd RepoGPT
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

---

## 🧠 Conceptos Core

RepoGPT tiene dos modos principales de operar:

1.  **Views (Vistas):** Presets optimizados para un consumidor específico (Humano o LLM).
    *   `human:map`: Árbol visual de archivos y símbolos.
    *   `llm:interface`: Esqueletos de código (firmas + docstrings).
    *   `llm:source`: Código fuente completo envuelto en XML.
    *   `llm:graph`: Grafo de imports entre archivos (edges `from → import`, útil para arquitectura y tooling).
2.  **Low-Level Flags:** Control total sobre el formato y aplanado (`--format`, `--flatten`).

---

## 🛠 CLI Reference

| Flag | Descripción | Ejemplo |
| :--- | :--- | :--- |
| `path` | Ruta al repositorio a analizar (Argumento posicional). | `repogpt .` |
| `--view` | **Recomendado**. Preset de vista (`human:map`, `llm:interface`, etc). | `--view llm:map` |
| `-o, --output` | Archivo de salida. | `-o analysis.json` |
| `--stdout` | Imprimir a consola (útil para pipes). | `--stdout` |
| `--languages` | Filtrar extensiones (por defecto todas las soportadas). | `--languages py,md` |
| `--include-tests` | Incluir carpetas de tests (excluidas por defecto). | `--include-tests` |
| `--log-level` | Nivel de log (`INFO`, `DEBUG`). | `--log-level DEBUG` |
| `--fail-fast` | Abortar al primer error de parseo. | `--fail-fast` |

---

## workflow-examples

### 1. Exploración Visual (Humanos)

Ver la estructura del proyecto sin ruido:
```bash
repogpt . --view human:map --stdout
```

### 2. Contexto Ligero para LLM (Interfaces)

Generar un "esqueleto" del proyecto (solo clases, funciones y docstrings) para que el LLM entienda la arquitectura sin consumir tokens en implementación:
```bash
repogpt . --view llm:interface --stdout > skeleton.py
```

### 3. Contexto Completo para RAG/LLM

Generar un dump completo del código fuente en formato XML amigable para LLMs:
```bash
repogpt . --view llm:source --stdout > full_dump.xml
```

### 4. Filtrado y Procesamiento (Advanced)

Procesar solo archivos Python, ignorando tests, y sacando NDJSON para procesar con `jq`:
```bash
repogpt . --languages py --format ndjson --stdout | jq 'select(.type=="Class")'
```

### 5. Grafo de imports (llm:graph)

Generar un grafo de dependencias de import entre archivos (NDJSON, un edge por línea):

```bash
repogpt . --view llm:graph --stdout > imports_graph.ndjson
```

Cada línea tiene la forma:

```json
{"from": "src/repogpt/foo.py", "import": "repogpt.bar", "dep_type": "internal"}
```

Ideal para análisis de arquitectura, tooling o como input extra para LLMs.

---

## 💡 Tips

*   **Ignorar archivos:** Crea un `.repogptignore` en la raíz del repo (sintaxis gitignore) para excluir archivos o carpetas extra.
*   **Logs vs Data:** La data va a `stdout` (o archivo), los logs van a `stderr`. Puedes redirigir la salida limpia: `repogpt . --stdout > data.txt 2> logs.txt`.
*   **Debug:** Si algo falla, usa `--fail-fast --log-level DEBUG` para encontrar el error exacto.
