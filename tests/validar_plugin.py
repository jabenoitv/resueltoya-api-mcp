# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Valida la integridad del plugin multi-cliente de Resuelto Ya (Antigravity, Claude Code, Cursor y MCP Registry).

Uso:
  uv run tests/validar_plugin.py          # validación local (manifiestos, skill, catálogo e higiene)
  uv run tests/validar_plugin.py --live   # agrega chequeo contra https://resueltoya.cl/api/v1/ y /mcp
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MCP_URL = "https://resueltoya.cl/mcp"
API_INDEX_URL = "https://resueltoya.cl/api/v1/"
OPENAPI_URL = "https://resueltoya.cl/api/v1/openapi.json"
SERVER_CARD_URL = "https://resueltoya.cl/mcp/server-card"
AI_CATALOG_URL = "https://resueltoya.cl/.well-known/ai-catalog.json"

REQUIRED_JSON = [
    "plugin.json",
    "mcp_config.json",
    ".mcp.json",
    "cursor.mcp.json",
    "codex.mcp.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".cursor-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    "server.json",
    "glama.json",
]

FORBIDDEN_PATTERNS = [
    (re.compile(r"\bry_[A-Za-z0-9_-]{16,}\b"), "posible llave real ry_ expuesta"),
    (re.compile(r"C:\\\\dev\\\\|C:/dev/", re.IGNORECASE), "ruta local interna C:/dev/"),
    (re.compile(r"vitrina/lib/", re.IGNORECASE), "ruta interna vitrina/lib/"),
    (re.compile(r"La\s+Riojana", re.IGNORECASE), "dirección particular prohibida"),
    (re.compile(r"8139\s*4953"), "teléfono personal prohibido"),
]


def cargar_json(rel: str) -> dict:
    ruta = ROOT / rel
    if not ruta.is_file():
        raise AssertionError(f"Falta archivo obligatorio: {rel}")
    return json.loads(ruta.read_text(encoding="utf-8"))


def validar_local() -> list[str]:
    errores: list[str] = []
    cargados: dict[str, dict] = {}

    for rel in REQUIRED_JSON:
        try:
            cargados[rel] = cargar_json(rel)
        except Exception as exc:
            errores.append(f"{rel}: {exc}")

    if errores:
        return errores

    # 1. Consistencia de URL MCP en las 3 configs de cliente + server.json
    for cfg_name in ("mcp_config.json", ".mcp.json", "cursor.mcp.json"):
        srv = cargados[cfg_name].get("mcpServers", {}).get("resueltoya")
        if not isinstance(srv, dict):
            errores.append(f"{cfg_name}: falta mcpServers.resueltoya")
            continue
        if srv.get("url") != MCP_URL:
            errores.append(f"{cfg_name}: url esperada {MCP_URL}, encontrada {srv.get('url')!r}")
        auth = srv.get("headers", {}).get("Authorization", "")
        if "RY_LLAVE" not in auth:
            errores.append(f"{cfg_name}: Authorization debe referenciar RY_LLAVE (encontrado: {auth!r})")

    if cargados[".mcp.json"]["mcpServers"]["resueltoya"].get("type") != "http":
        errores.append(".mcp.json: falta type='http' para Claude Code")

    if "${env:RY_LLAVE}" not in cargados["cursor.mcp.json"]["mcpServers"]["resueltoya"]["headers"]["Authorization"]:
        errores.append("cursor.mcp.json: debe usar sintaxis Cursor ${env:RY_LLAVE}")

    codex_srv = cargados["codex.mcp.json"].get("mcpServers", {}).get("resueltoya", {})
    if codex_srv.get("url") != MCP_URL:
        errores.append(f"codex.mcp.json: url esperada {MCP_URL}, encontrada {codex_srv.get('url')!r}")
    if codex_srv.get("bearer_token_env_var") != "RY_LLAVE":
        errores.append("codex.mcp.json: debe declarar bearer_token_env_var='RY_LLAVE'")

    if "jabenoitv" not in (cargados["glama.json"].get("maintainers") or []):
        errores.append("glama.json: debe incluir 'jabenoitv' en maintainers")

    # 2. Consistencia de versión entre manifiestos versionados
    versiones = {
        "server.json": cargados["server.json"].get("version"),
        ".claude-plugin/plugin.json": cargados[".claude-plugin/plugin.json"].get("version"),
        ".claude-plugin/marketplace.json": cargados[".claude-plugin/marketplace.json"]["plugins"][0].get("version"),
        ".cursor-plugin/plugin.json": cargados[".cursor-plugin/plugin.json"].get("version"),
        ".codex-plugin/plugin.json": cargados[".codex-plugin/plugin.json"].get("version"),
    }
    if len(set(versiones.values())) != 1:
        errores.append(f"Versiones inconsistentes entre manifiestos: {versiones}")

    # 3. Rutas referenciadas por manifiestos existen
    for manifest_rel in (".claude-plugin/plugin.json", ".cursor-plugin/plugin.json", ".codex-plugin/plugin.json"):
        m = cargados[manifest_rel]
        for key in ("skills", "mcpServers"):
            ref = m.get(key)
            if not ref or not (ROOT / ref).exists():
                errores.append(f"{manifest_rel}: referencia '{key}' no existe: {ref!r}")

    # 4. Reglas y skill
    rules_path = ROOT / "rules" / "AGENTS.md"
    if not rules_path.is_file():
        errores.append("Falta rules/AGENTS.md para Antigravity")

    skill_path = ROOT / "skills" / "resueltoya-calculos" / "SKILL.md"
    if not skill_path.is_file():
        errores.append("Falta skills/resueltoya-calculos/SKILL.md")
    else:
        skill_txt = skill_path.read_text(encoding="utf-8")
        if not skill_txt.startswith("---\n"):
            errores.append("SKILL.md debe comenzar con frontmatter YAML (---)")
        if "name: resueltoya-calculos" not in skill_txt:
            errores.append("SKILL.md debe declarar name: resueltoya-calculos")
        if "description:" not in skill_txt:
            errores.append("SKILL.md debe declarar description:")

    motores_path = ROOT / "skills" / "resueltoya-calculos" / "references" / "motores.md"
    if not motores_path.is_file():
        errores.append("Falta skills/resueltoya-calculos/references/motores.md")
    else:
        motores_txt = motores_path.read_text(encoding="utf-8")
        slugs_doc = re.findall(r"^\|\s*`([a-z0-9-]+)`\s*\|\s*`calcular_([a-z0-9_]+)`\s*\|", motores_txt, re.M)
        if len(slugs_doc) != 38:
            errores.append(f"references/motores.md debe listar 38 motores, encontrados {len(slugs_doc)}")
        for slug, tool_suffix in slugs_doc:
            if slug.replace("-", "_") != tool_suffix:
                errores.append(f"Descalce slug/tool en motores.md: {slug} vs calcular_{tool_suffix}")

    # 5. Higiene de secretos, PII y rutas internas en todo el repositorio
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.name == "validar_plugin.py":
            continue
        try:
            contenido = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = path.relative_to(ROOT).as_posix()
        for patron, motivo in FORBIDDEN_PATTERNS:
            if patron.search(contenido):
                errores.append(f"Higiene fallida en {rel}: {motivo}")

    return errores


def validar_live() -> list[str]:
    errores: list[str] = []
    ua = "resueltoya-plugin-validator/1.0"

    # 1. Comparar 38 slugs contra GET /api/v1/
    req_api = urllib.request.Request(API_INDEX_URL, headers={"User-Agent": ua, "Accept": "application/json"})
    with urllib.request.urlopen(req_api, timeout=15) as resp:
        api_data = json.loads(resp.read().decode("utf-8"))
    slugs_vivos = set(api_data.get("motores", {}).keys())

    motores_txt = (ROOT / "skills" / "resueltoya-calculos" / "references" / "motores.md").read_text(encoding="utf-8")
    slugs_doc = {m[0] for m in re.findall(r"^\|\s*`([a-z0-9-]+)`\s*\|\s*`calcular_([a-z0-9_]+)`\s*\|", motores_txt, re.M)}

    faltan = sorted(slugs_vivos - slugs_doc)
    sobran = sorted(slugs_doc - slugs_vivos)
    if faltan:
        errores.append(f"Motores vivos faltantes en references/motores.md: {faltan}")
    if sobran:
        errores.append(f"Motores en references/motores.md ausentes en producción: {sobran}")

    # 2. Verificar MCP remoto tools/list (incluso enviando Authorization vacío como en .mcp.json sin RY_LLAVE)
    payload = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/list",
            "params": {
                "_meta": {
                    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
                    "io.modelcontextprotocol/clientCapabilities": {},
                }
            },
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        MCP_URL,
        data=payload,
        headers={
            "User-Agent": ua,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Authorization": "Bearer ",
            "MCP-Protocol-Version": "2026-07-28",
            "Mcp-Method": "tools/list",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        mcp_data = json.loads(resp.read().decode("utf-8"))
    tools = mcp_data.get("result", {}).get("tools", [])
    if len(tools) != len(slugs_vivos) + 1:
        errores.append(f"MCP tools/list devolvió {len(tools)} herramientas (esperadas {len(slugs_vivos) + 1})")

    # 3. Verificar llamada gratuita ejemplo_entrada
    ej_payload = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "ejemplo_entrada",
                "arguments": {"motor": "finiquito"},
                "_meta": {
                    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
                    "io.modelcontextprotocol/clientCapabilities": {},
                },
            },
        }
    ).encode("utf-8")
    req_ej = urllib.request.Request(
        MCP_URL,
        data=ej_payload,
        headers={
            "User-Agent": ua,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Authorization": "Bearer ",
            "MCP-Protocol-Version": "2026-07-28",
            "Mcp-Method": "tools/call",
            "Mcp-Name": "ejemplo_entrada",
        },
        method="POST",
    )
    with urllib.request.urlopen(req_ej, timeout=15) as resp:
        ej_data = json.loads(resp.read().decode("utf-8"))
    sc = ej_data.get("result", {}).get("structuredContent", {})
    if not sc.get("ok") or sc.get("motor") != "finiquito":
        errores.append(f"ejemplo_entrada(finiquito) devolvió respuesta inesperada: {sc}")

    # 4. Verificar descubrimiento público (OpenAPI 3.1, MCP Server Card, AI Catalog, server/discover)
    req_oa = urllib.request.Request(OPENAPI_URL, headers={"User-Agent": ua, "Accept": "application/json"})
    with urllib.request.urlopen(req_oa, timeout=15) as resp:
        oa = json.loads(resp.read().decode("utf-8"))
    if not str(oa.get("openapi", "")).startswith("3.1"):
        errores.append(f"openapi.json versión inesperada: {oa.get('openapi')!r}")

    req_sc = urllib.request.Request(SERVER_CARD_URL, headers={"User-Agent": ua, "Accept": "application/json"})
    with urllib.request.urlopen(req_sc, timeout=15) as resp:
        sc_card = json.loads(resp.read().decode("utf-8"))
    if not any(r.get("url") == MCP_URL for r in sc_card.get("remotes", [])):
        errores.append("mcp/server-card no expone el remote https://resueltoya.cl/mcp")

    req_ai = urllib.request.Request(AI_CATALOG_URL, headers={"User-Agent": ua, "Accept": "application/json"})
    with urllib.request.urlopen(req_ai, timeout=15) as resp:
        ai_cat = json.loads(resp.read().decode("utf-8"))
    if not any(e.get("url") == SERVER_CARD_URL for e in ai_cat.get("entries", [])):
        errores.append(".well-known/ai-catalog.json no referencia https://resueltoya.cl/mcp/server-card")

    disc_payload = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "server/discover",
            "params": {
                "_meta": {
                    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
                    "io.modelcontextprotocol/clientCapabilities": {},
                }
            },
        }
    ).encode("utf-8")
    req_disc = urllib.request.Request(
        MCP_URL,
        data=disc_payload,
        headers={
            "User-Agent": ua,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": "2026-07-28",
            "Mcp-Method": "server/discover",
        },
        method="POST",
    )
    with urllib.request.urlopen(req_disc, timeout=15) as resp:
        disc_data = json.loads(resp.read().decode("utf-8"))
    if "2026-07-28" not in disc_data.get("result", {}).get("supportedVersions", []):
        errores.append("server/discover no anunció soporte para 2026-07-28")

    return errores


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Valida también contra https://resueltoya.cl en vivo")
    args = parser.parse_args()

    errores = validar_local()
    if args.live and not errores:
        errores.extend(validar_live())

    if errores:
        print("FALLÓ la validación del plugin Resuelto Ya:", file=sys.stderr)
        for e in errores:
            print(f"  - {e}", file=sys.stderr)
        return 1

    modo = "local + live" if args.live else "local"
    print(f"OK ({modo}): plugin multi-cliente Resuelto Ya válido (38 motores + ejemplo_entrada).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
