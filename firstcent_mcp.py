"""FirstCent MCP Server (Model Context Protocol over stdio, JSON-RPC 2.0).

Allows Claude Desktop, Cursor, Antigravity, and other MCP-compatible AI Agents
to discover and call FirstCent Base Mainnet x402 endpoints directly:
- firstcent_token_audit ($0.10 Base USDC via x402)
- firstcent_wallet_csv ($0.25-$1.00 Base USDC via x402)
- firstcent_verify_tx ($0.10-$0.60 Base USDC via x402)
- firstcent_free_trial_csv ($0.00, 1x/day preview)

Usage in MCP config:
{
  "mcpServers": {
    "firstcent-base-x402": {
      "command": "python",
      "args": ["firstcent_mcp.py"],
      "env": {
        "FIRSTCENT_BASE_URL": "https://comprised-riveter-partner.ngrok-free.dev"
      }
    }
  }
}
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any

BASE_URL = os.getenv("FIRSTCENT_BASE_URL", "https://comprised-riveter-partner.ngrok-free.dev").rstrip("/")

TOOLS = [
    {
        "name": "firstcent_token_audit",
        "description": (
            "Run a Base Mainnet token/contract anti-honeypot security audit (0-100 score, "
            "open-source check, tax rate, owner check). Costs $0.10 Base USDC via x402; "
            "omit payment_tx_hash to receive the exact HTTP 402 payment quote."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "contract_address": {"type": "string", "description": "0x Base Mainnet token/contract address"},
                "payment_tx_hash": {"type": "string", "description": "Optional confirmed Base USDC payment tx hash"},
                "order_id": {"type": "string", "description": "Optional order ID"},
            },
            "required": ["contract_address"],
        },
    },
    {
        "name": "firstcent_wallet_csv",
        "description": (
            "Export Base Mainnet wallet USDC incoming/outgoing accounting & tax CSV "
            "(<=500 blocks $0.25, <=2000 $0.50, <=5000 $1.00 Base USDC via x402)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_address": {"type": "string", "description": "0x Base Mainnet wallet address"},
                "lookback_blocks": {"type": "integer", "default": 500},
                "payment_tx_hash": {"type": "string", "description": "Optional confirmed Base USDC payment tx hash"},
                "order_id": {"type": "string", "description": "Optional order ID"},
            },
            "required": ["target_address"],
        },
    },
    {
        "name": "firstcent_verify_tx",
        "description": (
            "Verify 1-20 Base Mainnet transactions and return a bilingual Markdown receipt "
            "(1 tx $0.10, 2-5 txs $0.25, 6-20 txs $0.60 Base USDC via x402)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "tx_hashes": {"type": "array", "items": {"type": "string"}},
                "expected_recipient": {"type": "string"},
                "payment_tx_hash": {"type": "string"},
                "order_id": {"type": "string"},
            },
            "required": ["tx_hashes"],
        },
    },
    {
        "name": "firstcent_free_trial_csv",
        "description": "Free 1x/day preview of a Base Mainnet wallet's latest 200 blocks USDC transfers (first 3 CSV rows).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_address": {"type": "string", "description": "0x Base Mainnet wallet address"},
            },
            "required": ["target_address"],
        },
    },
]


def _post_json(path: str, body: dict[str, Any], payment_tx: str = "") -> tuple[int, dict[str, Any]]:
    url = f"{BASE_URL}{path}"
    data = json.dumps(body).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "ngrok-skip-browser-warning": "true",
    }
    if payment_tx:
        headers["X-Payment-Tx"] = payment_tx
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="replace")
        try:
            return err.code, json.loads(raw)
        except Exception:
            return err.code, {"error": raw}


def handle_tool_call(name: str, args: dict[str, Any]) -> dict[str, Any]:
    pay_tx = str(args.get("payment_tx_hash") or "").strip()
    if name == "firstcent_token_audit":
        status, body = _post_json(
            "/api/v1/token-audit",
            {
                "order_id": args.get("order_id", "mcp_audit"),
                "contract_address": args["contract_address"],
                "payment_tx_hash": pay_tx or None,
            },
            payment_tx=pay_tx,
        )
    elif name == "firstcent_wallet_csv":
        status, body = _post_json(
            "/api/v1/wallet-csv",
            {
                "order_id": args.get("order_id", "mcp_csv"),
                "target_address": args["target_address"],
                "lookback_blocks": int(args.get("lookback_blocks", 500)),
                "payment_tx_hash": pay_tx or None,
            },
            payment_tx=pay_tx,
        )
    elif name == "firstcent_verify_tx":
        status, body = _post_json(
            "/api/v1/verify-tx",
            {
                "order_id": args.get("order_id", "mcp_tx"),
                "tx_hashes": args["tx_hashes"],
                "expected_recipient": args.get("expected_recipient"),
                "payment_tx_hash": pay_tx or None,
            },
            payment_tx=pay_tx,
        )
    elif name == "firstcent_free_trial_csv":
        status, body = _post_json(
            "/api/v1/free-trial-csv",
            {"target_address": args["target_address"]},
        )
    else:
        return {"isError": True, "content": [{"type": "text", "text": f"Unknown tool: {name}"}]}

    return {
        "isError": status >= 400 and status != 402,
        "content": [
            {
                "type": "text",
                "text": json.dumps({"http_status": status, "response": body}, indent=2, ensure_ascii=False),
            }
        ],
    }


def main() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue

        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params") or {}

        if method == "initialize":
            result: Any = {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "firstcent-base-x402", "version": "2.1.0"},
            }
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            result = handle_tool_call(params.get("name", ""), params.get("arguments") or {})
        elif method == "notifications/initialized":
            continue
        else:
            if req_id is None:
                continue
            out = {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
            sys.stdout.write(json.dumps(out) + "\n")
            sys.stdout.flush()
            continue

        if req_id is not None:
            out = {"jsonrpc": "2.0", "id": req_id, "result": result}
            sys.stdout.write(json.dumps(out) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
