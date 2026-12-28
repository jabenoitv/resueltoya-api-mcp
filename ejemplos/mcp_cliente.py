# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Cliente mínimo (stdlib) para probar el Servidor MCP remoto de Resuelto Ya (spec 2026-07-28).

Uso gratis sin llave (descubre el servidor, lista las 39 herramientas y pide ejemplo_entrada):
  uv run ejemplos/mcp_cliente.py
  uv run ejemplos/mcp_cliente.py --motor sueldo-liquido

Uso con llave (además ejecuta calcular_<motor>, consume 1 crédito si responde 200 OK):
  RY_LLAVE=ry_TU_LLAVE uv run ejemplos/mcp_cliente.py --motor iva --ejecutar
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

MCP_URL = "https://resueltoya.cl/mcp"
PROTO = "2026-07-28"
UA = "resueltoya-mcp-ejemplo/1.0"


def rpc_call(method: str, params: dict, *, tool_name: str | None = None, llave: str = "", req_id: int = 1) -> dict:
    meta = {
        "io.modelcontextprotocol/protocolVersion": PROTO,
        "io.modelcontextprotocol/clientCapabilities": {},
    }
    body = {
        "jsonrpc": "2.0",
        "id": req_id,
        "method": method,
        "params": {**params, "_meta": meta},
    }
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": UA,
        "MCP-Protocol-Version": PROTO,
        "Mcp-Method": method,
    }
    if tool_name:
        headers["Mcp-Name"] = tool_name
    if llave:
        headers["Authorization"] = f"Bearer {llave}"

    req = urllib.request.Request(
        MCP_URL,
        data=json.dumps(body).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Prueba en vivo del Servidor MCP remoto de Resuelto Ya.")
    parser.add_argument("--motor", default="finiquito", help="Slug del motor (ej: finiquito, sueldo-liquido, iva)")
    parser.add_argument(
        "--ejecutar",
        action="store_true",
        help="Además invoca calcular_<motor> con RY_LLAVE (consume 1 crédito si resulta OK)",
    )
    args = parser.parse_args()
    llave = os.environ.get("RY_LLAVE", "").strip()

    try:
        disc = rpc_call("server/discover", {}, req_id=1)["result"]
        info = disc.get("_meta", {}).get("io.modelcontextprotocol/serverInfo", {})
        print(f"1) server/discover OK -> {info.get('name')} v{info.get('version')} | protocolos: {', '.join(disc.get('supportedVersions', []))}")

        tools = rpc_call("tools/list", {}, req_id=2)["result"]["tools"]
        print(f"2) tools/list OK -> {len(tools)} herramientas (ejemplo_entrada + {len(tools) - 1} motores)")

        ej = rpc_call(
            "tools/call",
            {"name": "ejemplo_entrada", "arguments": {"motor": args.motor}},
            tool_name="ejemplo_entrada",
            req_id=3,
        )["result"]["structuredContent"]
        if not ej.get("ok"):
            print(f"Error en ejemplo_entrada({args.motor}): {ej}", file=sys.stderr)
            return 1
        print(f"3) ejemplo_entrada({args.motor}) OK (gratis, 0 créditos):")
        print(json.dumps(ej["entrada"], ensure_ascii=False, indent=2))

        if args.ejecutar:
            if not llave:
                print("\nPara --ejecutar define RY_LLAVE=ry_TU_LLAVE (https://resueltoya.cl/desarrolladores/#llave).", file=sys.stderr)
                return 2
            tool = f"calcular_{args.motor.replace('-', '_')}"
            res = rpc_call(
                "tools/call",
                {"name": tool, "arguments": ej["entrada"]},
                tool_name=tool,
                llave=llave,
                req_id=4,
            )["result"]["structuredContent"]
            print(f"\n4) {tool} -> ok={res.get('ok')} | creditos_restantes={res.get('creditos_restantes')}")
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if res.get("ok") else 1
        return 0
    except urllib.error.HTTPError as exc:
        print(f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
