# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `1.7.x` (Windows x64) | ✅ Active security updates |
| `1.6.x` (Windows x64) | ✅ Critical security fixes |
| `< 1.6.0` | ❌ Please upgrade to the latest signed release |

## Architecture & Security Guarantees

PrintSplitter is designed for confidential, air-gapped, and local-first print rooms:

1. **100% Local Document Processing**: PDFs, images, Office previews, XPS rendering streams, Hot Folder queues, and SQLite WAL audit logs never leave your Windows workstation.
2. **MCP Local-Only IPC**: `PrintSplitter.Mcp.exe` relays `stdio` JSON-RPC 2.0 frames exclusively over a `PipeOptions.CurrentUserOnly` Windows Named Pipe bound to the active Windows user SID and data-root hash. No TCP or HTTP ports are opened.
3. **Filesystem Path Guard**: Both MCP file-accepting tools and Hot Folder watched directories block relative paths, UNC network paths, Windows device paths (`\\?\`, `\\.\`), drive roots, symlinks/junctions (`ReparsePoint`), system folders, and internal credential/database directories.
4. **Human-in-the-Loop (HITL) & DPAPI Rule Seals**: Physical printing and reprinting via MCP require explicit user confirmation in a high-visibility desktop dialog (no default Enter submit, automatic timeout rejection). Unattended physical Hot Folder rules can only be authorized in the desktop UI (cryptographically sealed via Windows DPAPI `CurrentUser`; MCP exposes strictly read-only observability tools). Jobs in an `UNKNOWN` state are never automatically reprinted.
5. **Signed Releases**: Official `1.7.0` binaries are Authenticode-signed (`Certum Code Signing 2021 CA`, RFC3161 timestamped) and verifiable against `SHA256SUMS.txt`.

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Send a detailed report to **`support@printsplitter.com`** with the subject prefix `[SECURITY]`:
- Affected PrintSplitter version (and Windows build)
- Component involved (`PrintSplitter.Mcp.exe`, Named Pipe IPC, Path Guard, Hot Folder Supervisor, installer, licensing verification, or website)
- Minimal reproduction steps or proof-of-concept
- Potential impact assessment

We acknowledge vulnerability reports within **2 business days** and coordinate disclosure and remediation timelines with reporters before public advisories are issued.
