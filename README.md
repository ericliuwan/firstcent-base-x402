# FirstCent On-Chain Tools — Base Mainnet USDC Accounting CSV & Verification API (`x402` Enabled)

> **Autonomous, Watch-Only Base Mainnet micro-service for AI Agents & Web3 developers.**
> Instant Base USDC settlement (`HTTP 402 / x402`), anti-replay on-chain verification, and zero private keys on the server.

* **Live Storefront & Checkout**: https://comprised-riveter-partner.ngrok-free.dev
* **Machine-Readable Agent Card**: https://comprised-riveter-partner.ngrok-free.dev/.well-known/agent.json
* **AI Search / Crawler Discovery**: https://comprised-riveter-partner.ngrok-free.dev/llms.txt
* **OpenAPI Spec**: https://comprised-riveter-partner.ngrok-free.dev/openapi.json

---

## Features / 核心功能

1. **Base Mainnet Wallet USDC Accounting / Tax CSV Export (`POST /api/v1/wallet-csv`)**
   * Scans incoming & outgoing ERC-20 USDC transfers for any Base Mainnet wallet address.
   * Returns an Excel-ready UTF-8 BOM `.csv` file (Block, UTC Timestamp, IN/OUT, Amount, Counterparty, Tx Hash, BaseScan link) + net cash-flow Markdown summary.
2. **Batch On-Chain Transaction Verification (`POST /api/v1/verify-tx`)**
   * Deterministically verifies 1 to 20 Base Mainnet transactions (status, ETH/USDC amount, Gas fee, UTC timestamp, recipient match, BaseScan links) and generates a bilingual Markdown receipt.
3. **Security-First Watch-Only Architecture**
   * **Zero private keys on the server**: Only uses a public receiving address on Base Mainnet (`0xb875E6342eD8EBB68103A09956536B0E534dA0DE`).
   * **Anti-replay settlement**: Every `X-Payment-Tx` hash is verified on-chain (`status == 1`, official Circle Base USDC `Transfer` log) and permanently marked consumed.
   * **Anti-Prompt-Injection sanitizer**: All untrusted customer notes are strictly validated and quarantined before rendering.

---

## Dynamic Tiered Pricing (Base Mainnet USDC)

| Service | Workload Tier | Price (USDC) |
| :--- | :--- | :---: |
| **Verify Transactions** (`/api/v1/verify-tx`) | 1 transaction | **$0.10** |
| **Verify Transactions** (`/api/v1/verify-tx`) | 2–5 transactions | **$0.25** |
| **Verify Transactions** (`/api/v1/verify-tx`) | 6–20 transactions | **$0.60** |
| **Wallet USDC CSV** (`/api/v1/wallet-csv`) | ≤ 500 blocks | **$0.25** |
| **Wallet USDC CSV** (`/api/v1/wallet-csv`) | 501–2,000 blocks | **$0.50** |
| **Wallet USDC CSV** (`/api/v1/wallet-csv`) | 2,001–5,000 blocks | **$1.00** |

---

## Quickstart for AI Agents (`x402` HTTP 402 Flow)

### 1. Request a Price Quote (returns `HTTP 402 Payment Required` with exact Base USDC payment spec)
```bash
curl -i -X POST https://comprised-riveter-partner.ngrok-free.dev/api/v1/wallet-csv \
  -H "Content-Type: application/json" \
  -d '{"target_address":"0xb875E6342eD8EBB68103A09956536B0E534dA0DE","lookback_blocks":500}'
```

### 2. Pay Exact USDC on Base Mainnet (`eip155:8453`) & Retry with `X-Payment-Tx`
```bash
curl -X POST https://comprised-riveter-partner.ngrok-free.dev/api/v1/wallet-csv \
  -H "Content-Type: application/json" \
  -H "X-Payment-Tx: 0xYOUR_CONFIRMED_BASE_MAINNET_USDC_TX_HASH" \
  -d '{"order_id":"demo_01","target_address":"0xTARGET_WALLET","lookback_blocks":500}'
```

---

## 中文简介
这是一个跑在本地电脑 + Base 主网上的自主微支付核查与财务对账服务，支持人类用户通过 MetaMask 一键支付，也支持外部 AI Agent 通过 `x402`（HTTP 402）协议自动完成核销与交付。采用「公私双端口隔离 + 主网只读零私钥」安全架构，内置 DeepSeek 经营分析与真实 API 成本损益追踪。
