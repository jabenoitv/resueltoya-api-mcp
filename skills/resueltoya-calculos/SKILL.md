---
name: resueltoya-calculos
description: >-
  Ejecuta cálculos deterministas de normativa laboral, tributaria, legal, comercial,
  financiera y técnica de Chile mediante el servidor MCP remoto y la API REST v1 de
  Resuelto Ya (https://resueltoya.cl/mcp). Activar cuando el usuario necesite calcular
  sueldo líquido, finiquito, gratificación, vacaciones, horas extra, pensión AFP,
  boleta de honorarios, Operación Renta (F22), IVA, RUT, Ley REP, pensión de alimentos,
  impuesto a la herencia, gastos de cobranza, reajuste de arriendo, créditos o
  integrar la API/MCP de Resuelto Ya.
---

# Resuelto Ya — Cálculos Deterministas de Chile (MCP + API REST v1)

Este skill guía el uso del servidor MCP remoto (`https://resueltoya.cl/mcp`) y de la API REST v1 (`https://resueltoya.cl/api/v1/`) de **Resuelto Ya** (38 motores deterministas: 15 laborales, tributarios y legales + 23 comerciales, financieros, técnicos y de cálculo general).

## Flujo recomendado paso a paso

1. **Identifica el motor adecuado** en [references/motores.md](./references/motores.md).
   - En **MCP**, la herramienta se llama `calcular_<slug_con_guion_bajo>` (por ejemplo, `sueldo-liquido` → `calcular_sueldo_liquido`).
   - En **REST v1**, el endpoint es `POST https://resueltoya.cl/api/v1/<slug>`.
2. **Inspecciona el esquema gratis antes de calcular** si tienes dudas sobre campos obligatorios, nombres de parámetros o enumeraciones:
   - MCP: llama a `ejemplo_entrada` con `{"motor": "<slug>"}` (`0` créditos, no exige llave).
   - REST: `GET https://resueltoya.cl/api/v1/<slug>/ejemplo` o `GET https://resueltoya.cl/api/v1/openapi.json`.
3. **Omite UF y UTM y envía `fecha` (`AAAA-MM-DD`)**:
   - Nunca pidas al usuario la UF ni la UTM del día. Si no los envías, el servidor completa automáticamente el valor oficial del Banco Central / SII correspondiente a `fecha` (por defecto hoy en Chile) y lo informa en `indicadores_usados`.
   - Para `operacion-renta`, si hay APV régimen B, la UF por defecto se resuelve al `31-12` del año de las rentas.
   - Si el usuario ya entregó un valor explícito de UF/UTM, puedes enviarlo para sobrescribir.
4. **Ejecuta el cálculo**:
   - MCP: llama a `calcular_<motor>` con los argumentos validados.
   - Consume **1 crédito solo cuando responde `200 OK`**. Los errores (`400`, `401`, `402`, `429`, `503`) no descuentan créditos.
5. **Presenta el resultado con rigor**:
   - Muestra los montos formateados en CLP (y UF/UTM cuando corresponda), junto con `indicadores_usados` (valor, fecha y fuente oficial) y los `creditos_restantes` si aplica.
   - Incluye la nota breve de alcance: estimación determinista referencial bajo norma chilena vigente; no reemplaza asesoría profesional ni dictámenes de la Dirección del Trabajo o el SII.

## Manejo de errores y pruebas sin llave

| Código | Qué significa | Qué hacer |
|---|---|---|
| `400` | Falta un dato o formato inválido (ej. fecha futura no publicada o RUT con DV inválido). No cobra crédito. | Corrige el campo indicado o consulta `ejemplo_entrada` antes de reintentar. |
| `401` | Falta la llave `ry_...` o es inválida. | Indica al usuario configurar `RY_LLAVE` (`Authorization: Bearer ry_...`) obteniendo una bolsa prepaga en `https://resueltoya.cl/desarrolladores/#llave` o llave piloto de 50 créditos en `hola@resueltoya.cl`. |
| `402` | Saldo agotado en la llave. | Indica recargar créditos en `https://resueltoya.cl/desarrolladores/#comprar` (se suman a la misma llave; vigencia 12 meses corridos). |
| `429` | Tope de frecuencia alcanzado (`30/min` o `1.000/día` por llave). | Respeta `Retry-After` o sugiere escribir a `hola@resueltoya.cl` para mayor volumen. |
| `503` | Fuente oficial de UF/UTM temporalmente sin respuesta. No cobra crédito. | Reintenta más tarde o pide al usuario si desea entregar una UF/UTM explícita; **nunca inventes un valor**. |

### Prueba rápida gratuita por REST (sin llave)
Si el usuario todavía no tiene llave `ry_...` y solo quiere probar un cálculo puntual desde terminal, puede usar el endpoint público de prueba (hasta **5 pruebas válidas/día por IP**; los `400` no consumen cupo):

```bash
curl -s -X POST https://resueltoya.cl/api/v1/sueldo-liquido/probar \
  -H "Content-Type: application/json" \
  -d '{"bruto":1200000,"noImponible":60000,"afp":"habitat","salud":"fonasa","contrato":"indefinido","fecha":"2026-12-07"}'
```

Para consultar el saldo de una llave existente:
```bash
curl -s https://resueltoya.cl/api/v1/saldo -H "Authorization: Bearer $RY_LLAVE"
```

## Límites de alcance y privacidad

- **Cálculo determinista puro:** Resuelto Ya **no** emite DTE del SII y **no** se conecta a portales del SII, TGR, Previred ni bancos.
- **Procesamiento efímero:** no se almacenan los datos ni resultados de los cálculos; solo se registra el conteo por llave, motor y estado (de la llave solo se guarda su huella SHA-256).
- **Marco legal Chile:** hoy rige la **Ley 19.628**; la **Ley 21.719** entra en vigencia el **15-10-2027**. Términos vigentes: `https://resueltoya.cl/desarrolladores/terminos/`.
