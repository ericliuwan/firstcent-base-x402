# FirstCent On-Chain Tools — Base Mainnet Token Security Audit, USDC Accounting CSV & Verification API (`x402` + MCP)

> **Autonomous, Watch-Only Base Mainnet micro-service for AI Agents & Web3 developers.**
> Instant Base USDC settlement (standard `x402` `X-PAYMENT` & direct `X-Payment-Tx`), anti-replay on-chain verification, and zero private keys on the server.

* **Live Storefront & Checkout (EN / 中文)**: https://comprised-riveter-partner.ngrok-free.dev
* **x402 Discovery Manifest**: https://comprised-riveter-partner.ngrok-free.dev/.well-known/x402.json
* **Machine-Readable Agent Card**: https://comprised-riveter-partner.ngrok-free.dev/.well-known/agent.json
* **AI Search / Crawler Discovery**: https://comprised-riveter-partner.ngrok-free.dev/llms.txt
* **OpenAPI Spec**: https://comprised-riveter-partner.ngrok-free.dev/openapi.json

---

## Services & Dynamic Tiered Pricing (Base Mainnet USDC)

| Service | Endpoint | Workload Tier | Price (USDC) |
| :--- | :--- | :--- | :---: |
| **Token Security Audit** | `POST /api/v1/token-audit` | Anti-honeypot, buy/sell tax, open-source, owner check & 0–100 score | **$0.10** |
| **Free Trial CSV Preview** | `POST /api/v1/free-trial-csv` | Latest 200 blocks, first 3 CSV rows (1x/day, zero disk write) | **$0.00** |
| **Wallet USDC CSV Export** | `POST /api/v1/wallet-csv` | ≤ 500 blocks / 501–2,000 / 2,001–5,000 blocks | **$0.25 / $0.50 / $1.00** |
| **Batch Tx Verification** | `POST /api/v1/verify-tx` | 1 tx / 2–5 txs / 6–20 txs | **$0.10 / $0.25 / $0.60** |

---

## MCP Server Integration (Claude Desktop / Cursor / Antigravity)

Download `firstcent_mcp.py` from this repository (zero third-party dependencies, pure Python 3 stdlib) and add it to your MCP config:

```json
{
  "mcpServers": {
    "firstcent-base-x402": {
      "command": "python",
      "args": ["path/to/firstcent_mcp.py"],
      "env": {
        "FIRSTCENT_BASE_URL": "https://comprised-riveter-partner.ngrok-free.dev"
      }
    }
  }
}
```

Exposed MCP tools:
* `firstcent_token_audit` — Base Mainnet anti-honeypot contract security audit (`$0.10` USDC)
* `firstcent_wallet_csv` — Base Mainnet wallet USDC accounting/tax CSV export (`$0.25–$1.00` USDC)
* `firstcent_verify_tx` — Verify 1–20 Base Mainnet transactions (`$0.10–$0.60` USDC)
* `firstcent_free_trial_csv` — Free 1x/day CSV preview (`$0.00`)

---

## Quickstart for AI Agents (`x402` HTTP 402 Flow)

### 1. Request a Quote (returns standard `HTTP 402 Payment Required` with Base USDC spec)
```bash
curl -i -X POST https://comprised-riveter-partner.ngrok-free.dev/api/v1/token-audit \
  -H "Content-Type: application/json" \
  -d '{"contract_address":"0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"}'
```

### 2. Retry with Standard `X-PAYMENT` (Base64 x402) or Direct `X-Payment-Tx`
```bash
curl -X POST https://comprised-riveter-partner.ngrok-free.dev/api/v1/token-audit \
  -H "Content-Type: application/json" \
  -H "X-Payment-Tx: 0xYOUR_CONFIRMED_BASE_MAINNET_USDC_TX_HASH" \
  -d '{"order_id":"audit_01","contract_address":"0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"}'
```

---

## Security Architecture (Watch-Only)
* **Zero private keys on the server**: Receives Base Mainnet USDC directly to `0xb875E6342eD8EBB68103A09956536B0E534dA0DE`.
* **Anti-replay settlement**: Every payment tx hash is verified on-chain (`status == 1`, official Circle Base USDC `Transfer` log) and permanently marked consumed.
* **Anti-Prompt-Injection & Hardened Headers**: Strict schema sanitization, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, and 32 KB payload guard.
