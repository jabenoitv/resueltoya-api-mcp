# Resuelto Ya — API REST v1 & Remote MCP Server (Chile)

Deterministic Chilean payroll, tax, legal, and commercial calculation engines via **REST API (OpenAPI 3.1)** and **Remote MCP Server (Streamable HTTP)**, with automatic official historical UF and UTM lookup by document date.

> **Scope note:** Pure deterministic calculation API. It does **not** issue SII DTEs and does **not** connect to SII, TGR, banks, or Previred portals. Calculations are referential estimates under current Chilean rules and do not replace professional advice or rulings by the Dirección del Trabajo / SII.

- **Docs & pricing (CLP pay-as-you-go, no monthly UF subscription):** https://resueltoya.cl/desarrolladores/
- **OpenAPI 3.1 spec:** https://resueltoya.cl/api/v1/openapi.json
- **Remote MCP endpoint (Streamable HTTP):** `https://resueltoya.cl/mcp`
- **MCP Server Card (SEP-2127):** https://resueltoya.cl/mcp/server-card
- **AI Catalog:** https://resueltoya.cl/.well-known/ai-catalog.json
- **LLM catalog:** https://resueltoya.cl/llms.txt · https://resueltoya.cl/llms-full.txt
- **Terms of use:** https://resueltoya.cl/desarrolladores/terminos/

---

## Motores disponibles (38 en total)

- **Laboral (7):** `sueldo-liquido` (incluye costo empleador y reforma previsional Ley 21.735), `finiquito` (art. 159/160/161, base art. 172, vacaciones art. 71, recargos art. 168), `gratificacion` (art. 50 vs art. 47), `vacaciones`, `horas-extra` (jornada 42h Ley 21.561), `casa-particular`, `pension-afp`.
- **Tributario (5):** `boleta-honorarios` (Ley 21.133), `operacion-renta` (F22 personas), `iva`, `rut`, `ley-rep` (Ley 20.920).
- **Legal y familia (3):** `pension-alimentos` (Ley 14.908), `impuesto-herencia` (Ley 16.271), `gastos-cobranza` (Ley 19.496 art. 37).
- **Comercial, financiero, técnico y cálculo general (23):** `reajuste-arriendo`, `permisos` (patente municipal), `dias-habiles` (feriados Chile), `credito-hipotecario`, `credito-automotriz`, `interes-compuesto`, `valor-del-dinero`, `cuotas`, `precio-venta`, `equilibrio`, `cable` (RIC SEC), entre otros (ver `/api/v1/openapi.json`).

### UF y UTM automáticas por fecha
En cualquier motor que utilice UF o UTM basta enviar `"fecha": "AAAA-MM-DD"` (por defecto hoy en Chile). El servidor resuelve el valor oficial del Banco Central / SII para esa fecha y lo devuelve en `indicadores_usados`. Si la fuente oficial no responde, retorna `HTTP 503` sin descontar créditos.

---

## 1. Probar gratis sin llave (hasta 5 pruebas válidas/día por IP)

```bash
curl -s -X POST https://resueltoya.cl/api/v1/sueldo-liquido/probar \
  -H "Content-Type: application/json" \
  -d '{"bruto":1200000,"noImponible":60000,"afp":"habitat","salud":"fonasa","contrato":"indefinido","fecha":"2026-12-07"}'
```

Ejemplos listos en este repositorio:
- **Node 18+ (sin dependencias):** `node ejemplos/sueldo-liquido.mjs`
- **Python 3.10+ (sin dependencias):** `uv run ejemplos/finiquito.py` (o `python3 ejemplos/finiquito.py`)

Para usar producción, define `RY_LLAVE=ry_TU_LLAVE` y llama a `POST /api/v1/<motor>` con `Authorization: Bearer $RY_LLAVE`.

---

## 2. Conectar el Servidor MCP remoto (Cursor, Claude Code, clientes MCP)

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

- Protocolos soportados: `2026-07-28` (`server/discover`) y `2025-11-25`..`2024-11-05` (`initialize`).
- Herramientas gratuitas sin llave: `tools/list` y `ejemplo_entrada`.
- Herramientas de cálculo (`calcular_<motor>`): consumen 1 crédito solo cuando el cálculo responde `200 OK`.

---

## Privacidad, límites y licencia

- **Procesamiento efímero:** no almacenamos los payloads ni resultados enviados (solo se registra conteo por llave, motor y estado para descontar créditos y prevenir abuso; de la llave solo se guarda el SHA-256).
- **Límites por llave:** 30 req/min y 1.000 req/día (escribir a `hola@resueltoya.cl` para lotes mayores o llave piloto de 50 créditos).
- **Licencia de estos ejemplos:** MIT. El servicio API/MCP se rige por [resueltoya.cl/desarrolladores/terminos/](https://resueltoya.cl/desarrolladores/terminos/).
