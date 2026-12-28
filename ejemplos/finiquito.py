# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Ejemplo Python (stdlib) para calcular finiquito art. 161 en Resuelto Ya API v1.

Uso gratis sin llave (/probar, 5 pruebas válidas/día por IP):
  uv run ejemplos/finiquito.py
Uso producción con llave:
  RY_LLAVE=ry_TU_LLAVE uv run ejemplos/finiquito.py
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

LLAVE = os.environ.get("RY_LLAVE", "").strip()
URL = (
    "https://resueltoya.cl/api/v1/finiquito"
    if LLAVE
    else "https://resueltoya.cl/api/v1/finiquito/probar"
)

ENTRADA = {
    "ingreso": "2022-03-01",
    "termino": "2026-12-07",
    "causal_pro": "161_1",
    "aviso30": False,
    "sueldo_base": 1200000,
    "gratificacion_mensual": 200000,
    "colacion": 50000,
    "movilizacion": 40000,
    "tomados": 30,
    "fecha": "2026-12-07",
}

headers = {
    "Content-Type": "application/json",
    "User-Agent": "resueltoya-api-ejemplo/1.0",
}
if LLAVE:
    headers["Authorization"] = f"Bearer {LLAVE}"

req = urllib.request.Request(
    URL,
    data=json.dumps(ENTRADA).encode("utf-8"),
    headers=headers,
    method="POST",
)

try:
    with urllib.request.urlopen(req, timeout=20) as resp:
        cuerpo = json.loads(resp.read().decode("utf-8"))
        print(f"HTTP {resp.status} ({'producción' if LLAVE else 'modo /probar'})")
        restantes = resp.headers.get("X-Creditos-Restantes")
        if restantes is not None:
            print(f"Créditos restantes: {restantes}")
        print(json.dumps(cuerpo, ensure_ascii=False, indent=2))
except urllib.error.HTTPError as e:
    print(f"HTTP {e.code}", file=sys.stderr)
    print(e.read().decode("utf-8", errors="replace"), file=sys.stderr)
    sys.exit(1)
