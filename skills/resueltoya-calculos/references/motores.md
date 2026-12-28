# Catálogo de Motores — Resuelto Ya (38 motores públicos · API v1 / MCP)

Herramienta gratuita de apoyo (0 créditos, sin llave):
- **`ejemplo_entrada`** (`GET /api/v1/<slug>/ejemplo`): devuelve un payload válido de ejemplo para cualquier slug listado abajo.

> **Indicadores automáticos:** los motores marcados con `UF` o `UTM` completan el valor oficial automáticamente según `fecha` (`AAAA-MM-DD`, por defecto hoy en Chile). Los marcados como condicionales solo lo resuelven cuando se envían los campos que lo requieren (ej. APV régimen B en `operacion-renta` o `capital_propio` en `permisos`).

## 1. Laboral (7)

| Slug REST (`/api/v1/<slug>`) | Herramienta MCP | Qué calcula | Indicadores auto |
|---|---|---|---|
| `finiquito` | `calcular_finiquito` | Finiquito laboral art. 159/160/161, base art. 172, vacaciones art. 71 y recargos art. 168 | `uf` |
| `vacaciones` | `calcular_vacaciones` | Saldo de feriado legal y progresivo con historial de tramos | — |
| `gratificacion` | `calcular_gratificacion` | Gratificación legal art. 50 vs art. 47, reliquidación anual e Impuesto Único | `utm` |
| `casa-particular` | `calcular_casa_particular` | Liquidación de trabajadora de casa particular y aportes del empleador | `uf`, `utm` |
| `sueldo-liquido` | `calcular_sueldo_liquido` | Sueldo líquido desde bruto y costo empleador (incluye reforma Ley 21.735) | `uf`, `utm` |
| `horas-extra` | `calcular_horas_extra` | Valor hora ordinaria y extraordinaria (+50%, jornada Ley 21.561) | — |
| `pension-afp` | `calcular_pension_afp` | Pensión AFP proyectada con reforma Ley 21.735, PGU y pensión líquida | `uf`, `utm` |

## 2. Tributario (5)

| Slug REST (`/api/v1/<slug>`) | Herramienta MCP | Qué calcula | Indicadores auto |
|---|---|---|---|
| `boleta-honorarios` | `calcular_boleta_honorarios` | Retención SII (Ley 21.133) bruto↔líquido y proyección anual opcional | — |
| `operacion-renta` | `calcular_operacion_renta` | Operación Renta (F22) de personas: sueldos, honorarios, APV A/B y art. 55 bis | `uf` (si APV B) |
| `iva` | `calcular_iva` | Neto, IVA (19% DL 825 u otra tasa) y Total Bruto al peso | — |
| `rut` | `calcular_rut` | Validador de RUT Módulo 11, cálculo de DV y limpiador masivo | — |
| `ley-rep` | `calcular_ley_rep` | Diagnóstico anual y control mensual Ley REP (Ley 20.920) | — |

## 3. Legal y familia (3)

| Slug REST (`/api/v1/<slug>`) | Herramienta MCP | Qué calcula | Indicadores auto |
|---|---|---|---|
| `gastos-cobranza` | `calcular_gastos_cobranza` | Tope legal de gastos de cobranza extrajudicial (Ley 19.496 art. 37) | `uf` |
| `pension-alimentos` | `calcular_pension_alimentos` | Piso mínimo legal y tope 50% (Ley 14.908) en CLP y UTM | `utm` |
| `impuesto-herencia` | `calcular_impuesto_herencia` | Impuesto a la herencia por heredero (Ley 16.271, tramos en UTA) | — |

## 4. Comercial y financiero (10)

| Slug REST (`/api/v1/<slug>`) | Herramienta MCP | Qué calcula | Indicadores auto |
|---|---|---|---|
| `precio-venta` | `calcular_precio_venta` | Precio de venta, margen vs recargo, IVA y comisión de medios de pago | — |
| `descuento` | `calcular_descuento` | Descuentos simples, sucesivos (20% + 10%) y promociones 3x2 / 2x1 | — |
| `cuotas` | `calcular_cuotas` | Tasa mensual implícita en compras en cuotas vs contado y amortización | — |
| `equilibrio` | `calcular_equilibrio` | Punto de equilibrio en unidades/pesos, utilidad meta y margen de seguridad | — |
| `permisos` | `calcular_permisos` | Trámites para abrir negocio por rubro y patente municipal anual | `utm` (si patente) |
| `reajuste-arriendo` | `calcular_reajuste_arriendo` | Reajuste de arriendo por IPC acumulado o conversión UF a CLP | `uf` |
| `interes-compuesto` | `calcular_interes_compuesto` | Proyección de ahorro/inversión, modo meta y comparación de instrumentos | `uf` |
| `valor-del-dinero` | `calcular_valor_del_dinero` | Calculadora financiera TVM (despeja `n`, `i`, `VA`, `PAGO` o `VF`) | — |
| `credito-hipotecario` | `calcular_credito_hipotecario` | Dividendo en UF/CLP, CAE, renta mínima y capacidad de préstamo | `uf` |
| `credito-automotriz` | `calcular_credito_automotriz` | Cuota automotriz, compra inteligente (cuotón) y comparación de ofertas | — |

## 5. Técnico (3)

| Slug REST (`/api/v1/<slug>`) | Herramienta MCP | Qué calcula | Indicadores auto |
|---|---|---|---|
| `cable` | `calcular_cable` | Sección mínima de conductor de cobre, protección y caída de tensión (RIC SEC) | — |
| `pintura` | `calcular_pintura` | Litros y combinación óptima de tinetas/galones para muros y cielos | — |
| `motores` | `calcular_motores` | Corriente nominal, variador de frecuencia y relación de poleas en motores | — |

## 6. Cálculo general (10)

| Slug REST (`/api/v1/<slug>`) | Herramienta MCP | Qué calcula | Indicadores auto |
|---|---|---|---|
| `porcentaje` | `calcular_porcentaje` | X% de Y, qué % es X de Y, variación porcentual y despeje de 100% | — |
| `regla-de-tres` | `calcular_regla_de_tres` | Regla de tres simple directa e inversa | — |
| `precio-por-kilo` | `calcular_precio_por_kilo` | Comparador de precio por kilo/litro/unidad entre envases y granel | — |
| `dividir-cuenta` | `calcular_dividir_cuenta` | Propina 10% (Ley 20.729) y prorrateo exacto por persona | — |
| `dias-habiles` | `calcular_dias_habiles` | Vencimiento de plazos y conteo de días con feriados oficiales de Chile | — |
| `unidades` | `calcular_unidades` | Conversor técnico y cotidiano (pulgadas fraccionarias, cuadras, PSI/bar, HP/kW) | — |
| `qr` | `calcular_qr` | Enlaces directos `wa.me`, tramas Wi-Fi y URLs seguras para QR | — |
| `costo-viaje` | `calcular_costo_viaje` | Combustible, peajes, división por pasajero y tarifa de traslado | — |
| `escala-de-notas` | `calcular_escala_de_notas` | Escala de notas chilena 1,0–7,0 (Decreto 67), promedios y nota necesaria | — |
| `asado` | `calcular_asado` | Cantidades de carne, acompañamientos, bebidas y costo referencial por persona | — |
