# PrintSplitter MCP Client Configuration Templates

Before connecting any local AI client:
1. Launch **PrintSplitter** (`PrintSplitter.App.exe`).
2. Open **Settings → AI / MCP Integration**, turn on **Enable Local MCP Integration**, and click **Save MCP Settings**.
3. Click **Test Local Pipe** to verify the `CurrentUserOnly` Named Pipe responds to `initialize` / `ping` (`MCP 2025-03-26`).

## Client Config File Locations

| Client | Target Config Path | Template |
| :--- | :--- | :--- |
| **Claude Desktop** | `%APPDATA%\Claude\claude_desktop_config.json` | [`claude-desktop.json`](./claude-desktop.json) |
| **Cursor** | `.cursor/mcp.json` (workspace) or `~/.cursor/mcp.json` (global) | [`cursor.json`](./cursor.json) |
| **Antigravity** | `mcp_config.json` | [`antigravity.json`](./antigravity.json) |

## Custom Install Folder or Isolated `--data-root`

If you installed PrintSplitter to a custom directory or launch it with a custom `--data-root`, use **Settings → AI / MCP Integration → Copy Client Config JSON** inside the desktop app, or pass `"args": ["--data-root", "D:\\YourDataRoot"]` alongside `"command"`.
