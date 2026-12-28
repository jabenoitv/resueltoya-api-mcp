# Resuelto Ya — Plugin Oficial, API REST v1 & Remote MCP Server (Chile)

Plugin instalable (**Antigravity, Claude Code, Cursor y Codex**) y servidor MCP remoto + API REST v1 de **Resuelto Ya** (**JBV Ingeniería y Montajes SpA**): **38 motores deterministas de cálculo chileno** (`15` laborales, tributarios y legales + `23` comerciales, financieros, técnicos y de cálculo general), con búsqueda automática de **UF y UTM oficiales según la fecha del documento**.

> **Alcance:** API y MCP de cálculo determinista puro. **No** emite DTE del SII y **no** se conecta a portales del SII, TGR, Previred ni bancos. Los resultados son estimaciones referenciales bajo la normativa chilena vigente y no reemplazan asesoría profesional ni lo que resuelva la Dirección del Trabajo o el SII.

- **Documentación y bolsas de créditos (CLP pay-as-you-go, sin suscripción en UF):** https://resueltoya.cl/desarrolladores/
- **Especificación OpenAPI 3.1:** https://resueltoya.cl/api/v1/openapi.json
- **Endpoint MCP remoto (Streamable HTTP):** `https://resueltoya.cl/mcp`
- **MCP Server Card (SEP-2127):** https://resueltoya.cl/mcp/server-card
- **AI Catalog:** https://resueltoya.cl/.well-known/ai-catalog.json
- **Catálogo para LLMs:** https://resueltoya.cl/llms.txt · https://resueltoya.cl/llms-full.txt
- **Términos de uso:** https://resueltoya.cl/desarrolladores/terminos/

---

## Instalación como Plugin (MCP + Skill + Reglas)

Este repositorio incluye manifiestos nativos para instalar el servidor MCP remoto junto con la skill operativa (`skills/resueltoya-calculos/`) en los tres clientes principales.

### 0. Configurar tu llave (`RY_LLAVE`)
`tools/list` y `ejemplo_entrada` funcionan gratis sin llave. Para ejecutar los 38 cálculos (`calcular_<motor>`, 1 crédito por cálculo exitoso), exporta tu llave `ry_...` (disponible en [resueltoya.cl/desarrolladores/#llave](https://resueltoya.cl/desarrolladores/#llave) o llave piloto de 50 créditos vía `hola@resueltoya.cl`):

```bash
# macOS / Linux
export RY_LLAVE="ry_TU_LLAVE"
```

```powershell
# Windows (PowerShell)
$env:RY_LLAVE = "ry_TU_LLAVE"
```

> Nunca guardes tu llave real `ry_...` dentro de archivos versionados en Git.

---

### A. Antigravity (`agy`)

Este repo incluye `plugin.json`, `mcp_config.json`, `rules/AGENTS.md` y `skills/resueltoya-calculos/SKILL.md` en la raíz.

- **Opción 1 — Plugin local en tu workspace (`.agents/plugins.json`):**
  Clona el repo (por ejemplo en `resueltoya-api-mcp`) y regístralo en `.agents/plugins.json` o cópialo dentro de `.agents/plugins/resueltoya/`.
- **Opción 2 — Agregar solo el servidor MCP por CLI:**
  ```bash
  agy mcp add --type http --header "Authorization: Bearer $RY_LLAVE" resueltoya https://resueltoya.cl/mcp
  ```
- **Nota sobre credenciales en `mcp_config.json`:** el archivo incluido usa `"Authorization": "Bearer ${RY_LLAVE}"`. Si tu versión de Antigravity no interpola variables de entorno en archivos JSON estáticos, usa `agy mcp add` o configura la cabecera en tu `~/.gemini/config/mcp_config.json` local.

---

### B. Claude Code

Incluye `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`, `.mcp.json` (con `${RY_LLAVE:-}`) y `skills/resueltoya-calculos/`.

```bash
claude plugin marketplace add jabenoitv/resueltoya-api-mcp
claude plugin install resueltoya@resueltoya
```

Para instalar desde una copia local del repositorio:
```bash
claude plugin marketplace add ./resueltoya-api-mcp
claude plugin install resueltoya@resueltoya
```

---

### C. Cursor

Incluye `.cursor-plugin/plugin.json`, `cursor.mcp.json` (con `${env:RY_LLAVE}`) y `skills/resueltoya-calculos/`.

- **Como plugin de Cursor:** instala/carga este repositorio desde el soporte de plugins (`.cursor-plugin/plugin.json`) teniendo `RY_LLAVE` definida en tu entorno.
- **Manualmente en `.cursor/mcp.json` o `~/.cursor/mcp.json`:** copia el contenido de [`cursor.mcp.json`](./cursor.mcp.json):

```json
{
  "mcpServers": {
    "resueltoya": {
      "url": "https://resueltoya.cl/mcp",
      "headers": {
        "Authorization": "Bearer ${env:RY_LLAVE}"
      }
    }
  }
}
```

---

### D. OpenAI Codex

Incluye `.codex-plugin/plugin.json`, `codex.mcp.json` (`bearer_token_env_var: "RY_LLAVE"`) y `skills/resueltoya-calculos/`.

- **Por CLI (`codex`):**
  ```bash
  codex mcp add resueltoya --url https://resueltoya.cl/mcp --bearer-token-env-var RY_LLAVE
  ```
- **O en `~/.codex/config.toml`:**
  ```toml
  [mcp_servers.resueltoya]
  url = "https://resueltoya.cl/mcp"
  bearer_token_env_var = "RY_LLAVE"
  ```

---

### E. Cualquier cliente MCP remoto (Official MCP Registry / Streamable HTTP)

Publicado vía [`server.json`](./server.json) (`io.github.jabenoitv/resueltoya-mcp`, con [`glama.json`](./glama.json) para verificación de propiedad en Glama):

```json
{
  "mcpServers": {
    "resueltoya": {
      "type": "http",
      "url": "https://resueltoya.cl/mcp",
      "headers": {
        "Authorization": "Bearer ry_TU_LLAVE"
      }
    }
  }
}
```

- **Protocolos soportados:** `2026-07-28` (`server/discover`) y `2025-11-25`..`2024-11-05` (`initialize`).
- **Herramientas gratuitas sin llave:** `tools/list` y `ejemplo_entrada`.
- **Herramientas de cálculo (`calcular_<motor>`):** consumen `1` crédito solo cuando responden `200 OK`.

---

## Motores disponibles (38 en total)

Catálogo completo con slugs, nombres de herramienta MCP e indicadores automáticos en [`skills/resueltoya-calculos/references/motores.md`](./skills/resueltoya-calculos/references/motores.md).

- **Laboral (7):** `sueldo-liquido` (incluye costo empleador y reforma previsional Ley 21.735), `finiquito` (art. 159/160/161, base art. 172, vacaciones art. 71, recargos art. 168), `gratificacion` (art. 50 vs art. 47), `vacaciones`, `horas-extra` (jornada 42h Ley 21.561), `casa-particular`, `pension-afp`.
- **Tributario (5):** `boleta-honorarios` (Ley 21.133), `operacion-renta` (F22 personas), `iva`, `rut`, `ley-rep` (Ley 20.920).
- **Legal y familia (3):** `pension-alimentos` (Ley 14.908), `impuesto-herencia` (Ley 16.271), `gastos-cobranza` (Ley 19.496 art. 37).
- **Comercial, financiero, técnico y cálculo general (23):** `reajuste-arriendo`, `permisos` (patente municipal), `dias-habiles` (feriados Chile), `credito-hipotecario`, `credito-automotriz`, `interes-compuesto`, `valor-del-dinero`, `cuotas`, `precio-venta`, `equilibrio`, `cable` (RIC SEC), `motores`, `pintura`, entre otros.

### UF y UTM automáticas por fecha
En cualquier motor que utilice UF o UTM basta enviar `"fecha": "AAAA-MM-DD"` (por defecto hoy en Chile). El servidor resuelve el valor oficial del Banco Central / SII para esa fecha y lo devuelve en `indicadores_usados`. Si la fuente oficial no responde, retorna `HTTP 503` sin descontar créditos.

---

## Probar la API REST v1 gratis sin llave

Hasta **5 pruebas válidas/día por IP** (errores `400` no consumen cupo):

```bash
curl -s -X POST https://resueltoya.cl/api/v1/sueldo-liquido/probar \
  -H "Content-Type: application/json" \
  -d '{"bruto":1200000,"noImponible":60000,"afp":"habitat","salud":"fonasa","contrato":"indefinido","fecha":"2026-12-07"}'
```

Ejemplos incluidos (sin dependencias externas):
- **Node 18+ (REST v1):** `node ejemplos/sueldo-liquido.mjs`
- **Python 3.10+ (REST v1):** `uv run ejemplos/finiquito.py` (o `python3 ejemplos/finiquito.py`)
- **Python 3.10+ (MCP remoto `2026-07-28`, gratis sin llave):** `uv run ejemplos/mcp_cliente.py --motor sueldo-liquido`

---

## Validación del plugin

```bash
uv run tests/validar_plugin.py          # valida manifiestos, skill, catálogo e higiene
uv run tests/validar_plugin.py --live   # además verifica contra resueltoya.cl/api/v1 y /mcp
```

---

## Privacidad, límites y licencia

- **Procesamiento efímero:** no almacenamos los payloads ni resultados enviados (solo conteo por llave, motor y estado; de la llave solo se guarda su huella SHA-256). Marco legal Chile: **Ley 19.628** vigente hoy; **Ley 21.719** entra en vigencia el **15-10-2027**.
- **Límites por llave:** `30 req/min` y `1.000 req/día` (escribir a `hola@resueltoya.cl` para mayor volumen o llave piloto de 50 créditos).
- **Licencia de este plugin y ejemplos:** MIT (`JBV Ingeniería y Montajes SpA`). El servicio API/MCP se rige por [resueltoya.cl/desarrolladores/terminos/](https://resueltoya.cl/desarrolladores/terminos/).
