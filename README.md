# PrintSplitter & Native Local MCP (`zsqo/printsplitter-mcp`)

[![Windows x64](https://img.shields.io/badge/Windows-10%2022H2%2B%20%7C%2011%20(x64)-0078D4?logo=windows)](https://printsplitter.com/en/?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial)
[![Version](https://img.shields.io/badge/Release-v1.8.0-10B981)](https://github.com/zsqo/printsplitter-mcp/releases/tag/v1.8.0)
[![MCP Protocol](https://img.shields.io/badge/MCP-2025--03--26%20%7C%20stdio-6366F1)](https://printsplitter.com/en/mcp.html?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial)
[![Certum Signed](https://img.shields.io/badge/Code%20Signing-Certum%20Authenticode%20%2B%20RFC3161-2563EB)](#verify-installer-checksums--signatures)
[![Official MCP Registry](https://img.shields.io/badge/MCP%20Registry-com.printsplitter%2Fprintsplitter-0EA5E9)](https://registry.modelcontextprotocol.io/v0/servers?search=printsplitter)
[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/zsqo/printsplitter-mcp)
[![zsqo/printsplitter-mcp MCP server](https://glama.ai/mcp/servers/zsqo/printsplitter-mcp/badges/score.svg)](https://glama.ai/mcp/servers/zsqo/printsplitter-mcp)

> **Public companion repository for [PrintSplitter v1.8.0](https://printsplitter.com/en/?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial)** — a 100% local Windows x64 smart print routing, **WYSIWYG Duplex Preview (21 Formats Direct Print + Ctrl+S Hot-Reload)**, **24/7 Hot Folder unattended print pipeline**, & multi-printer parallel scheduler (featuring **Smart Color/Mono Cost-Saver Split**, **Mixed `Letter + Legal` / `A3 + A4` Dual-Tray Auto-Routing**, and an embedded, security-hardened `stdio` Model Context Protocol server `PrintSplitter.Mcp.exe`).
>
> *This repository distributes public documentation, MCP client configurations (`Claude Desktop`, `Cursor`, `Antigravity`), SHA-256 checksums, security policies, and community issue templates. The PrintSplitter desktop application itself is proprietary commercial software (free forever in Zero-Paper Simulation Mode, including 1 free active Simulation Hot Folder).*

---

## Why PrintSplitter Exists

Standard Windows **Printer Pooling** and legacy single-printer hot-folder tools break down in real print rooms, law/notary offices, schools, and copy shops:

| Capability | Windows Native Printer Pooling | Legacy Hot-Folder Tools ($499) | **PrintSplitter v1.8.0** |
| :--- | :--- | :--- | :--- |
| **24/7 Hot Folder unattended pipeline** | None | Single-queue folder watcher, no circuit breakers | **File-stability probe + SHA-256 dedup + per-file/daily impression circuit breakers + DPAPI rule seals** ([Comparison](https://printsplitter.com/en/foldermill-alternative.html?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial)) |
| **Smart Color / Mono Cost-Saver Split** | None (bills fake RGB grayscale as color) | Manual page range rules | **72 DPI chroma scan + RGB fake-color correction + `(2k-1, 2k)` duplex sheet alignment** ([Guide](https://printsplitter.com/en/split-color-and-black-white-printing.html?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial)) |
| **Mixed `Letter + Legal` / `A3 + A4` routing** | Clips or jams on mixed paper sizes | Manual tray/printer splitting | **Dual-tray collated direct output (`Tray1/Tray2` PrintSchema) or `Desktop A4 + Hallway A3` split** ([Guide](https://printsplitter.com/en/mixed-page-size-printing.html?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial)) |
| **Different models / brands in one array** | Requires identical print drivers | One queue at a time | **Cross-model array** guarded by a signed 390-model catalog & PrintTicket pre-flight |
| **Copy-level integrity** | Interleaves/splits blindly at port level | Single printer only | **Deterministic copy blocks** (25 copies/block default, 150-page soft cap) — intact copy boundaries |
| **Odd-page duplex safety** | Back-of-last-page bleed into next copy | Manual PDF prep required | **Automatic trailing blank-page padding** on odd-page duplex |
| **External spooler avoidance & failover** | Static port round-robin | Stops on jam/offline | **Dynamic EMA + external queue avoidance** + automatic offline failover (`3× / 15s` debounce) |
| **Crash / power-loss anti-reprint guard** | None (risks costly blind reprints) | Risk of duplicate reprints | **SQLite WAL audit** + explicit **`UNKNOWN` quarantine** (human tray inspection required; never auto-reprints) |
| **AI agent control (MCP)** | None | None | **Native `PrintSplitter.Mcp.exe` (`stdio`, 16 tools)** over `CurrentUserOnly` Named Pipe with mandatory desktop HITL approval |
| **Zero-paper dry run** | None | Time-limited watermarked trial | **Free Simulation Mode by default** (incl. 1 free Simulation Hot Folder) — test routing with zero paper spent |

---

## Live Demos (Zero-Paper Simulation, Smart Cost-Saver & Local MCP)

All three 12-second walkthroughs run in **100% local zero-paper Simulation Mode** (no cloud upload, no physical paper wasted):

### 1. Multi-Printer Parallel Split & Mid-Job Fault Failover
*200-copy PDF split deterministically across 3 heterogeneous printers → mid-job `PAPER JAM` locks ambiguous pages as `UNKNOWN` (zero blind reprint) and automatically reroutes remaining blocks to healthy printers.*

![Multi-Printer Parallel Split and Failover Demo](./docs/media/demo-parallel-failover.gif)

### 2. Smart Color/Mono Cost-Saver & 24/7 Hot Folder Unattended Pipeline
*Drop a PDF into a watched Hot Folder → 72 DPI chroma scan intercepts RGB pseudo-color pages (saving up to 78% color click fees), splits mono vs. true-color segments, and archives to `Completed\yyyy-MM-dd\` with SHA-256 dedup and daily impression circuit breakers.*

![Smart Color Cost-Saver and Hot Folder Pipeline Demo](./docs/media/demo-smart-cost-hotfolder.gif)

### 3. Local Windows MCP (`16 Tools`) + Mandatory Desktop HITL Approval
*Claude Desktop / Cursor calls `list_printers` (L1) and `preview_split_plan` (L2) over a `CurrentUserOnly` Named Pipe → `request_physical_print` (L3) pops up a high-visibility Windows Desktop HITL confirmation modal before any physical paper moves.*

![Local Windows MCP and Desktop HITL Approval Demo](./docs/media/demo-mcp-hitl.gif)

> **Interactive 3D 1→3 Printer Array & Full 1080p Walkthroughs**: [Launch Interactive Demo on printsplitter.com](https://printsplitter.com/en/?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial#videos)

---

## Native Local MCP Architecture (`PrintSplitter.Mcp.exe`)

PrintSplitter v1.8.0 ships a lightweight native `.NET 10` stdio bridge (`PrintSplitter.Mcp.exe`) alongside the desktop application (`PrintSplitter.App.exe`):

```text
AI Client (Claude Desktop / Cursor / Antigravity / Local Agents)
  <── JSON-RPC 2.0 over stdio (MCP 2025-03-26 & 2024-11-05) ──>
PrintSplitter.Mcp.exe (Thin console bridge — zero open ports, stderr logs only)
  <── Length-Prefixed UTF-8 Frames over CurrentUserOnly Windows Named Pipe ──>
PrintSplitter.App.exe (Single-instance host: Path Guard, License Check, SQLite WAL, DPAPI Hot Folders, HITL Dialog)
```

### Four Non-Negotiable Security Redlines

1. **Off by Default (Opt-In)**: MCP integration is disabled after installation. Enable it explicitly under **Settings → AI / MCP Integration** (with a separate toggle for whether physical print requests are permitted at all).
2. **Zero Open Network Ports**: Uses a Windows Named Pipe scoped with `PipeOptions.CurrentUserOnly` (current Windows SID + data-root SHA-256 hash). No TCP or HTTP ports are ever opened.
3. **Strict Filesystem Path Guard**: Rejects relative paths, UNC paths (`\\...`), device paths (`\\?\`, `\\.\`), symlinks/junctions (`ReparsePoint`), system directories, and application internal/key directories; supports explicit `AllowedDirectories` folder allowlists.
4. **Mandatory Desktop HITL, Read-Only Hot Folder MCP & No `UNKNOWN` Auto-Reprint**: Physical paper output (`request_physical_print`, `request_reprint`) requires both a valid license and a high-visibility desktop confirmation dialog (no default Enter submit, countdown auto-decline). Unattended Hot Folder rules can only be authorized in the desktop UI (sealed with Windows DPAPI; MCP exposes strictly read-only `list_hot_folders` and `get_hot_folder_activity` observability). Jobs in an `UNKNOWN` state are strictly blocked from automatic reprinting.

---

## 16 Tiered MCP Tools, 5 Resources & 2 Prompts

All tools publish standard MCP annotations and stream progress via `_meta.progressToken`.

### L1 — Read & Plan (Read-Only, Zero Side Effects)

| Tool | Description | Guardrails |
| :--- | :--- | :--- |
| `list_printers` | List physical or simulated printers with paper, duplex, color, and finishing specs | Read-only · Filters virtual/offline queues |
| `analyze_documents` | Analyze local PDF, image (PNG/JPEG/BMP/TIFF), or Office preview format, page count, protection, and size | Read-only · Strict Path Guard |
| `preview_split_plan` | Preview deterministic copy splits, sheet counts, and printer pool distribution | Read-only · Strict Path Guard |
| `list_batches` | List recent print batches ordered by creation time descending | Read-only · No side effects |
| `get_batch_status` | Get detailed batch status, child jobs, attempts, and recent SQLite WAL audit events | Read-only · No side effects |
| `list_templates` | List saved reusable local print task templates | Read-only · No files or license metadata |
| `export_batch_report` | Export a batch audit and execution report as JSON or CSV | Strict Path Guard · Local export |
| `list_hot_folders` | List configured 24/7 Hot Folder rules, quota tier, active rule counts, and today's impression budget | Read-only · Zero rule-mutation surface |
| `get_hot_folder_activity` | Query recent Hot Folder file ingestions, SHA-256 dedup skips, circuit-breaker blocks, and archive status | Read-only · Optional `ruleId` & `limit` |

### L2 — Freeze & Simulate (Immutable Archive, Zero Paper)

| Tool | Description | Guardrails |
| :--- | :--- | :--- |
| `freeze_batch` | Copy source files into immutable storage and freeze a SHA-256 split batch | Zero paper · SHA-256 archive |
| `simulate_batch` | Execute a frozen batch strictly on simulated printers with live progress | 100% zero paper · `_meta.progressToken` |

### L3 — Controlled Operation (Desktop HITL & Audit Trail)

| Tool | Description | Guardrails |
| :--- | :--- | :--- |
| `request_physical_print` | Request physical printing of a frozen batch across your Windows printer array | License check + Desktop HITL dialog |
| `pause_batch` | Pause an active print batch with an explicit audit reason | SQLite WAL audit log |
| `cancel_batch` | Cancel pending child jobs in a batch with an audit reason | Audit log · Completed segments intact |
| `list_attention_items` | List child jobs needing human review (`FailedConfirmed` or `Unknown`) | Read-only · Aids human resolution |
| `request_reprint` | Request a manual reprint of a confirmed failed job with reason | Blocks `UNKNOWN` + Desktop HITL dialog |

### Resources & Built-In Prompts

- **Resources (`resources/list`, `resources/read`)**:
  - `printsplitter://status` — App version, simulation mode, MCP state, license summary, batch counts
  - `printsplitter://printers` — Detected local printers with paper, duplex, color, and finishing capabilities
  - `printsplitter://templates` — Saved reusable local print configuration templates
  - `printsplitter://hot-folders` — Hot Folder quota tier, configured rules, daily impression usage, and recent activity
  - `printsplitter://batches/{batchId}` — Full batch snapshot by UUID (template)
- **Prompts (`prompts/list`, `prompts/get`)**:
  - `plan_bulk_print` (`filePaths`, `copies`, `printerHint`) — Enforces analyze → preview → freeze → zero-paper simulate flow
  - `diagnose_print_batch` (`batchId`) — Inspects batch alerts and enforces physical tray checks for `Unknown` jobs

---

## 3-Minute MCP Setup

1. **Download & Install** [PrintSplitter v1.8.0 for Windows x64](https://printsplitter.com/en/mcp.html?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial) (launches in free zero-paper Simulation Mode by default).
2. **Enable Local MCP**: Open **PrintSplitter → Settings → AI / MCP Integration**, enable MCP, optionally configure `AllowedDirectories`, and click **Save MCP Settings**.
3. **Add Client Config**: Use **Copy Client Config JSON** in Settings (or copy one of the templates in [`mcp-configs/`](./mcp-configs/)):

```json
{
  "mcpServers": {
    "printsplitter": {
      "command": "C:\\Program Files\\PrintSplitter\\PrintSplitter.Mcp.exe"
    }
  }
}
```

Ready-to-use client templates:
- **Claude Desktop**: [`mcp-configs/claude-desktop.json`](./mcp-configs/claude-desktop.json) (`%APPDATA%\Claude\claude_desktop_config.json`)
- **Cursor**: [`mcp-configs/cursor.json`](./mcp-configs/cursor.json) (`.cursor/mcp.json`)
- **Antigravity**: [`mcp-configs/antigravity.json`](./mcp-configs/antigravity.json) (`mcp_config.json`)

For detailed setup and custom `--data-root` flags, see the [PrintSplitter MCP Setup Guide](https://printsplitter.com/en/mcp.html?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial).

---

## Official Downloads (`v1.8.0`)

| Artifact | Audience | Direct Signed CDN Download |
| :--- | :--- | :--- |
| **Setup EXE** (`PrintSplitter-Setup-1.8.0-win-x64.exe`) | Workstations & standard users | [Download Setup EXE (81.5 MB)](https://dl.printsplitter.com/releases/PrintSplitter-Setup-1.8.0-win-x64.exe) |
| **MSI Package** (`PrintSplitter-1.8.0-win-x64.msi`) | Enterprise IT (GPO / Intune / SCCM / `msiexec /qn`) | [Download MSI (80.9 MB)](https://dl.printsplitter.com/releases/PrintSplitter-1.8.0-win-x64.msi) |
| **Release Notes & Checksums** | Changelog & `SHA256SUMS.txt` | [GitHub Release v1.8.0](https://github.com/zsqo/printsplitter-mcp/releases/tag/v1.8.0) |
| **Official Landing Page** | Features, Pricing & Docs | [printsplitter.com/en/](https://printsplitter.com/en/?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial) |

> **WinGet (Pending `microsoft/winget-pkgs` PR)**:
> ```powershell
> winget install PrintSplitter.PrintSplitter
> ```

---

## Verify Installer Checksums & Signatures

Every official release binary is Authenticode-signed (`Certum Code Signing 2021 CA` + `Certum Timestamp 2026` RFC3161). Always verify both SHA-256 hashes (see [`SHA256SUMS.txt`](./SHA256SUMS.txt)) and Authenticode signatures before deployment:

```powershell
# 1. Verify SHA-256 checksums against SHA256SUMS.txt
Get-FileHash .\PrintSplitter-Setup-1.8.0-win-x64.exe -Algorithm SHA256
# Expected: 78330B6105A2A07449B5582F4B4D5A7B24AA7AF81CA1568DB1A10564DAE89C46

Get-FileHash .\PrintSplitter-1.8.0-win-x64.msi -Algorithm SHA256
# Expected: A9E08DB645F403D209ABDC4D22B93C68B003BDD29C83B6DCE86DDA69A9DEE7CF

# 2. Verify Authenticode + RFC3161 timestamp signature
Get-AuthenticodeSignature .\PrintSplitter-Setup-1.8.0-win-x64.exe | Format-List Status, SignerCertificate, TimeStamperCertificate
Get-AuthenticodeSignature .\PrintSplitter-1.8.0-win-x64.msi | Format-List Status, SignerCertificate, TimeStamperCertificate
```

Expected certificate thumbprint: `89DD44B945C57C45FDED3FAFA535AFF53FBBF2B4` (`Issuer: CN=Certum Code Signing 2021 CA, O=Asseco Data Systems S.A., C=PL`).

---

## Licensing & Pricing Summary

- **Zero-Paper Simulation Mode**: **$0 forever** — import real PDFs, test splitting, run **1 active Simulation Hot Folder**, preview print plans, and run MCP `L1`/`L2` simulations with zero paper spent (includes 100 watermark-free out-of-the-box physical trial impressions with zero signup; ≤3 copies / ≤40 impressions per batch).
- **Pro Workstation License**: **$24 / month** or **$228 / year** ($19/mo) per Windows x64 PC — includes **up to 2 active physical/simulation Hot Folder rules**, Smart Color/Mono Cost-Saver Split, Mixed `Letter + Legal` / `A3 + A4` Dual-Tray Routing, offline-verifiable P-256 leases, and a 14-day money-back guarantee.
- **Team & Enterprise Air-Gap (MSI)**: Up to **32 active Hot Folder rules**, 365-day pure air-gapped licenses, silent `msiexec /qn /norestart` deployment, commercial invoicing, and priority printer model catalog additions.

Full details: [Pricing](https://printsplitter.com/en/?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial#pricing) · [FolderMill Comparison](https://printsplitter.com/en/foldermill-alternative.html?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial) · [Terms](https://printsplitter.com/en/terms.html) · [Privacy Policy](https://printsplitter.com/en/privacy.html) · [Refund Policy](https://printsplitter.com/en/refund.html)

---

## Glama MCP Directory

[![zsqo/printsplitter-mcp MCP server](https://glama.ai/mcp/servers/zsqo/printsplitter-mcp/badges/score.svg)](https://glama.ai/mcp/servers/zsqo/printsplitter-mcp)

View the [PrintSplitter MCP server listing on Glama](https://glama.ai/mcp/servers/zsqo/printsplitter-mcp) to:
- browse the server's 16 tiered L1/L2/L3 tools, resources, prompts, and quality/security score
- inspect MCP tool schemas online using [MCP Inspector](https://glama.ai/mcp/inspector)

---

## Support, Feedback & Security

- **Bug Reports, Feature Requests & Printer Model Requests**: [Open an Issue](https://github.com/zsqo/printsplitter-mcp/issues/new/choose)
- **Security Vulnerabilities**: Please follow [`SECURITY.md`](./SECURITY.md) (email `support@printsplitter.com` — do not open public issues for security vulnerabilities).
- **Customer Portal (Orders & Bound Licenses)**: [printsplitter.com/en/account.html](https://printsplitter.com/en/account.html?utm_source=github_public&utm_medium=readme&utm_campaign=v171_oob_trial)
