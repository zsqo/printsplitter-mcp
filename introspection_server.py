#!/usr/bin/env python3
"""
PrintSplitter MCP Protocol Introspection Server (v1.8.0)

Cross-platform stdio JSON-RPC 2.0 introspection entrypoint for MCP registries,
Docker sandboxes (e.g., Glama Firecracker microVMs), and schema inspectors.
Exposes the exact 16 tools, 4 static resources, 1 resource template, and 2
prompts served by PrintSplitter.Mcp.exe on Windows 10/11 (x64).

On Windows 10 22H2+ / Windows 11 (x64) workstations with PrintSplitter installed,
point MCP clients directly to `C:\\Program Files\\PrintSplitter\\PrintSplitter.Mcp.exe`
to execute live operations over the CurrentUserOnly Windows Named Pipe.
"""
from __future__ import annotations

import json
import sys
from typing import Any

SERVER_NAME = "printsplitter"
SERVER_VERSION = "1.8.0"
PRIMARY_PROTOCOL_VERSION = "2025-03-26"
SUPPORTED_PROTOCOL_VERSIONS = {"2025-06-18", "2025-03-26", "2024-11-05"}

JSONRPC_PARSE_ERROR = -32700
JSONRPC_INVALID_REQUEST = -32600
JSONRPC_METHOD_NOT_FOUND = -32601
JSONRPC_INVALID_PARAMS = -32602
JSONRPC_INTERNAL_ERROR = -32603

APP_NOT_RUNNING_MESSAGE = (
    "PrintSplitter desktop host (PrintSplitter.App.exe) is not connected in this "
    "containerized introspection environment. Install PrintSplitter on Windows 10/11 (x64), "
    "enable Settings -> AI / MCP Integration, and configure PrintSplitter.Mcp.exe for live execution."
)

SERVER_INSTRUCTIONS = (
    "PrintSplitter exposes 16 tiered local Windows printing tools: "
    "L1 read-only discovery/planning (list_printers, analyze_documents, preview_split_plan, "
    "list_batches, get_batch_status, list_templates, list_hot_folders, get_hot_folder_activity, "
    "list_attention_items) plus local audit export (export_batch_report); "
    "L2 immutable SHA-256 batch freeze and zero-paper simulation (freeze_batch, simulate_batch); "
    "and L3 desktop human-in-the-loop (HITL) physical print operations "
    "(request_physical_print, pause_batch, cancel_batch, request_reprint). "
    "Always inspect printers and preview split plans before freezing a batch, and never attempt "
    "automatic reprints on child jobs in Unknown state."
)


def _source_item_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "description": "Single input document specification and per-document print ticket settings.",
        "required": ["path"],
        "additionalProperties": False,
        "properties": {
            "path": {
                "type": "string",
                "minLength": 1,
                "description": (
                    "Absolute local filesystem path to a PDF, Office, or image file "
                    "(UNC paths, device paths, and symlinks outside AllowedDirectories are rejected)."
                ),
            },
            "copies": {
                "type": "integer",
                "minimum": 1,
                "default": 1,
                "description": "Total number of complete document copies to print (>= 1).",
            },
            "paperSize": {
                "type": "string",
                "default": "A4",
                "description": "Target media size identifier such as 'A4', 'A3', 'Letter', or 'Legal'.",
            },
            "orientation": {
                "type": "string",
                "enum": ["Portrait", "Landscape"],
                "default": "Portrait",
                "description": "Page orientation applied to the print ticket.",
            },
            "duplex": {
                "type": "string",
                "enum": ["OneSided", "TwoSidedLongEdge", "TwoSidedShortEdge"],
                "default": "OneSided",
                "description": (
                    "Simplex or duplex binding mode; odd-page duplex jobs automatically "
                    "receive trailing blank-page padding to prevent copy bleed."
                ),
            },
            "colorMode": {
                "type": "string",
                "enum": ["Monochrome", "Color"],
                "default": "Monochrome",
                "description": "Output color mode requested on target printers.",
            },
            "finishing": {
                "type": "string",
                "enum": ["None", "Staple", "Booklet", "SaddleStitch"],
                "default": "None",
                "description": "Hardware finishing mode; only printers advertising matching finishing support are eligible.",
            },
            "collate": {
                "type": "boolean",
                "default": True,
                "description": "Keep pages of each copy grouped together in sequence.",
            },
            "forceWholeDocument": {
                "type": "boolean",
                "default": False,
                "description": "Keep all copies of this document on a single printer without splitting across multiple queues.",
            },
            "paperSource": {
                "type": "string",
                "description": "Optional printer input tray identifier (for example 'Auto', 'Tray1', or 'Tray2').",
            },
            "mediaType": {
                "type": "string",
                "description": "Optional media stock type hint (for example 'Plain', 'Thick', or 'Label').",
            },
        },
    }


def _tool(
    name: str,
    title: str,
    description: str,
    input_schema: dict[str, Any],
    *,
    read_only: bool,
    destructive: bool,
    idempotent: bool,
) -> dict[str, Any]:
    return {
        "name": name,
        "description": description,
        "inputSchema": input_schema,
        "annotations": {
            "title": title,
            "readOnlyHint": read_only,
            "destructiveHint": destructive,
            "idempotentHint": idempotent,
            "openWorldHint": False,
        },
    }


TOOLS_LIST: list[dict[str, Any]] = [
    _tool(
        "list_printers",
        "List Local Printers",
        (
            "List physical or simulated Windows print queues along with supported paper sizes, "
            "duplex modes, color capabilities, finishing options, and online status. "
            "Use this read-only tool first before previewing or freezing any print batch; it has no side effects."
        ),
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "includeVirtual": {
                    "type": "boolean",
                    "default": False,
                    "description": "Include virtual software printers such as Microsoft Print to PDF or XPS Document Writer.",
                },
                "includeOffline": {
                    "type": "boolean",
                    "default": False,
                    "description": "Include printers currently reported offline or paused by the Windows Print Spooler.",
                },
                "useSimulation": {
                    "type": "boolean",
                    "default": False,
                    "description": "Return built-in simulated virtual printers for zero-paper dry-run testing instead of physical queues.",
                },
            },
        },
        read_only=True,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "analyze_documents",
        "Analyze Local Documents",
        (
            "Inspect one or more local PDF, Office, or image files to determine file format, page count, "
            "encryption or password-protection status, and byte size. "
            "Use before preview_split_plan or freeze_batch to validate local paths against the Path Guard; strictly read-only."
        ),
        {
            "type": "object",
            "required": ["paths"],
            "additionalProperties": False,
            "properties": {
                "paths": {
                    "type": "array",
                    "minItems": 1,
                    "description": "Non-empty list of absolute local filesystem paths to inspect.",
                    "items": {
                        "type": "string",
                        "minLength": 1,
                        "description": "Absolute local path to a document within an allowed directory.",
                    },
                },
            },
        },
        read_only=True,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "preview_split_plan",
        "Preview Multi-Printer Split Plan",
        (
            "Compute a deterministic copy-block split plan, total impressions, physical sheet counts, "
            "odd-page duplex padding, and estimated completion balance across selected printers without persisting state. "
            "Use to verify printer compatibility and workload balance before calling freeze_batch."
        ),
        {
            "type": "object",
            "required": ["sources", "selectedPrinterIds"],
            "additionalProperties": False,
            "properties": {
                "sources": {
                    "type": "array",
                    "minItems": 1,
                    "description": "Ordered list of input documents and per-document print settings to schedule.",
                    "items": _source_item_schema(),
                },
                "selectedPrinterIds": {
                    "type": "array",
                    "minItems": 1,
                    "description": "Printer identifiers (from list_printers) eligible to receive split copy blocks.",
                    "items": {
                        "type": "string",
                        "minLength": 1,
                        "description": "Printer identifier returned by list_printers.",
                    },
                },
                "chunkSize": {
                    "type": "integer",
                    "minimum": 1,
                    "description": "Optional maximum copies per child job block (defaults to 25 copies per block when omitted).",
                },
                "autoSplit": {
                    "type": "boolean",
                    "default": True,
                    "description": "Automatically partition multi-copy jobs into balanced copy blocks across selected printers.",
                },
                "useSimulation": {
                    "type": "boolean",
                    "default": False,
                    "description": "Evaluate the split plan against simulated virtual printers rather than physical hardware queues.",
                },
            },
        },
        read_only=True,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "list_batches",
        "List Recent Print Batches",
        (
            "Return recent frozen, simulated, active, or completed print batches ordered from newest to oldest. "
            "Use to discover batch UUIDs for status checks, diagnostics, or report exports; strictly read-only."
        ),
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "limit": {
                    "type": "integer",
                    "minimum": 1,
                    "default": 20,
                    "description": "Maximum number of recent batch summaries to return (>= 1).",
                },
            },
        },
        read_only=True,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "get_batch_status",
        "Get Batch Status & Audit Trail",
        (
            "Retrieve the complete state snapshot of a batch by UUID, including child job states, printer assignments, "
            "execution attempts, impression progress, and recent SQLite WAL audit trail events. "
            "Use to monitor execution or investigate failures; strictly read-only."
        ),
        {
            "type": "object",
            "required": ["batchId"],
            "additionalProperties": False,
            "properties": {
                "batchId": {
                    "type": "string",
                    "format": "uuid",
                    "description": "UUID of the target batch returned by freeze_batch or list_batches.",
                },
            },
        },
        read_only=True,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "list_templates",
        "List Saved Print Templates",
        (
            "List reusable local print configuration templates saved in PrintSplitter (such as duplex, tray, "
            "color-split, and printer pool presets). Strictly read-only and returns no sensitive file or license secrets."
        ),
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {},
        },
        read_only=True,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "list_hot_folders",
        "List 24/7 Hot Folder Rules",
        (
            "Inspect configured 24/7 unattended hot folder rules, current license quota tier, active rule counts, "
            "and today's physical and simulated impression counters. "
            "Strictly read-only: unattended rules are DPAPI-sealed and can only be created or modified in the desktop UI."
        ),
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {},
        },
        read_only=True,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "get_hot_folder_activity",
        "Get Hot Folder Ingestion Activity",
        (
            "Query recent hot folder file ingestions, SHA-256 duplicate skips, impression circuit-breaker blocks, "
            "and archive outcomes, optionally filtered to a single rule UUID. "
            "Use to audit unattended folder pipelines without modifying any state."
        ),
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "limit": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 100,
                    "default": 25,
                    "description": "Maximum number of recent hot folder activity records to return (1 to 100).",
                },
                "ruleId": {
                    "type": "string",
                    "format": "uuid",
                    "description": "Optional hot folder rule UUID (from list_hot_folders) to filter activity records.",
                },
            },
        },
        read_only=True,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "export_batch_report",
        "Export Batch Audit Report",
        (
            "Write a structured JSON or CSV execution and reconciliation report for a batch to an allowed local file path. "
            "Use when an operator requests an offline audit log or shift handoff sheet; subject to local Path Guard checks."
        ),
        {
            "type": "object",
            "required": ["batchId", "destinationPath", "format"],
            "additionalProperties": False,
            "properties": {
                "batchId": {
                    "type": "string",
                    "format": "uuid",
                    "description": "UUID of the batch whose audit report will be exported.",
                },
                "destinationPath": {
                    "type": "string",
                    "minLength": 1,
                    "description": "Absolute local output file path inside an allowed directory (for example 'D:\\\\Reports\\\\batch.csv').",
                },
                "format": {
                    "type": "string",
                    "enum": ["Json", "Csv", "json", "csv"],
                    "description": "Serialization format for the exported batch report ('Json' or 'Csv').",
                },
            },
        },
        read_only=False,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "freeze_batch",
        "Freeze Immutable Print Batch",
        (
            "Copy source documents into content-addressed SHA-256 local archive storage and persist an immutable, "
            "frozen split batch in SQLite WAL without sending any job to printers. "
            "Use after preview_split_plan to obtain a batchId for simulate_batch or request_physical_print."
        ),
        {
            "type": "object",
            "required": ["name", "sources", "selectedPrinterIds"],
            "additionalProperties": False,
            "properties": {
                "name": {
                    "type": "string",
                    "minLength": 1,
                    "description": "Human-readable label for the frozen print batch shown in audit logs and desktop confirmation dialogs.",
                },
                "sources": {
                    "type": "array",
                    "minItems": 1,
                    "description": "Input documents and print settings to archive and lock into the batch.",
                    "items": _source_item_schema(),
                },
                "selectedPrinterIds": {
                    "type": "array",
                    "minItems": 1,
                    "description": "Target printer identifiers (from list_printers) assigned to this batch.",
                    "items": {
                        "type": "string",
                        "minLength": 1,
                        "description": "Printer identifier returned by list_printers.",
                    },
                },
                "chunkSize": {
                    "type": "integer",
                    "minimum": 1,
                    "description": "Optional maximum copies per child job block (defaults to 25 copies per block).",
                },
                "autoSplit": {
                    "type": "boolean",
                    "default": True,
                    "description": "Enable deterministic copy-block partitioning across all selected printers.",
                },
                "useSimulation": {
                    "type": "boolean",
                    "default": False,
                    "description": "Bind the batch to simulated virtual printers so it cannot dispatch physical paper.",
                },
            },
        },
        read_only=False,
        destructive=False,
        idempotent=False,
    ),
    _tool(
        "simulate_batch",
        "Simulate Frozen Batch (Zero Paper)",
        (
            "Execute a frozen batch end-to-end against simulated virtual queues with zero physical paper or toner consumed. "
            "Use to validate scheduler transitions, progress streaming, and audit events safely before physical printing."
        ),
        {
            "type": "object",
            "required": ["batchId"],
            "additionalProperties": False,
            "properties": {
                "batchId": {
                    "type": "string",
                    "format": "uuid",
                    "description": "UUID of a frozen batch created by freeze_batch.",
                },
            },
        },
        read_only=False,
        destructive=False,
        idempotent=False,
    ),
    _tool(
        "request_physical_print",
        "Request Desktop-Approved Physical Print",
        (
            "Request physical paper execution of a frozen batch across Windows print queues. "
            "Do NOT call unless the user explicitly asked for physical printing: this action consumes paper/toner and "
            "blocks on mandatory manual operator approval in the PrintSplitter desktop HITL confirmation dialog."
        ),
        {
            "type": "object",
            "required": ["batchId"],
            "additionalProperties": False,
            "properties": {
                "batchId": {
                    "type": "string",
                    "format": "uuid",
                    "description": "UUID of a frozen physical batch created by freeze_batch (with useSimulation=false).",
                },
            },
        },
        read_only=False,
        destructive=True,
        idempotent=False,
    ),
    _tool(
        "pause_batch",
        "Pause Active Print Batch",
        (
            "Pause dispatch of remaining queued child jobs in an active batch and record an operator audit reason. "
            "In-flight spooler pages finish safely while unstarted blocks remain held until resumed."
        ),
        {
            "type": "object",
            "required": ["batchId"],
            "additionalProperties": False,
            "properties": {
                "batchId": {
                    "type": "string",
                    "format": "uuid",
                    "description": "UUID of the active batch to pause.",
                },
                "reason": {
                    "type": "string",
                    "description": "Optional audit trail note explaining why the batch was paused.",
                },
            },
        },
        read_only=False,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "cancel_batch",
        "Cancel Pending Batch Jobs",
        (
            "Cancel all pending unstarted child jobs in a batch and record a permanent audit reason in SQLite WAL. "
            "Already completed child blocks remain recorded for accurate paper reconciliation."
        ),
        {
            "type": "object",
            "required": ["batchId"],
            "additionalProperties": False,
            "properties": {
                "batchId": {
                    "type": "string",
                    "format": "uuid",
                    "description": "UUID of the batch whose pending child jobs should be cancelled.",
                },
                "reason": {
                    "type": "string",
                    "description": "Optional audit reason recorded for cancelling the remaining batch segments.",
                },
            },
        },
        read_only=False,
        destructive=True,
        idempotent=True,
    ),
    _tool(
        "list_attention_items",
        "List Jobs Requiring Operator Attention",
        (
            "List child jobs in FailedConfirmed or Unknown terminal/quarantine states across all batches or a single batch. "
            "Use during fault triage to identify paper jams, offline reroutes, or ambiguous Unknown jobs needing physical tray inspection."
        ),
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "batchId": {
                    "type": "string",
                    "format": "uuid",
                    "description": "Optional batch UUID to scope attention items to a single batch.",
                },
            },
        },
        read_only=True,
        destructive=False,
        idempotent=True,
    ),
    _tool(
        "request_reprint",
        "Request Confirmed Failed Job Reprint",
        (
            "Request a manual reprint of a single child job that is in FailedConfirmed state, with an explicit audit reason. "
            "Strictly forbidden and rejected for child jobs in Unknown state (to prevent blind duplicate paper waste) and "
            "requires manual approval in the desktop HITL dialog."
        ),
        {
            "type": "object",
            "required": ["batchId", "childJobId", "reason"],
            "additionalProperties": False,
            "properties": {
                "batchId": {
                    "type": "string",
                    "format": "uuid",
                    "description": "UUID of the parent batch containing the failed child job.",
                },
                "childJobId": {
                    "type": "string",
                    "format": "uuid",
                    "description": "UUID of the FailedConfirmed child job to reprint (Unknown jobs are rejected).",
                },
                "reason": {
                    "type": "string",
                    "minLength": 1,
                    "description": "Non-empty audit justification displayed in the desktop HITL approval prompt and WAL log.",
                },
            },
        },
        read_only=False,
        destructive=True,
        idempotent=False,
    ),
]

RESOURCES_LIST: list[dict[str, Any]] = [
    {
        "uri": "printsplitter://status",
        "name": "PrintSplitter Status",
        "description": "Current PrintSplitter version, simulation mode, MCP state, license summary, and batch counts.",
        "mimeType": "application/json",
    },
    {
        "uri": "printsplitter://printers",
        "name": "Available Printers",
        "description": "Detected Windows and simulated printers along with paper, duplex, color, and finishing capabilities.",
        "mimeType": "application/json",
    },
    {
        "uri": "printsplitter://templates",
        "name": "Print Task Templates",
        "description": "Saved reusable local print configuration templates.",
        "mimeType": "application/json",
    },
    {
        "uri": "printsplitter://hot-folders",
        "name": "Hot Folders Overview",
        "description": "Read-only overview of 24/7 hot folder rules, license quota tier, daily impression counters, and recent ingestion activity.",
        "mimeType": "application/json",
    },
]

RESOURCE_TEMPLATES_LIST: list[dict[str, Any]] = [
    {
        "uriTemplate": "printsplitter://batches/{batchId}",
        "name": "Print Batch Detail",
        "description": "Detailed batch snapshot by UUID including child jobs, attempts, and recent SQLite WAL audit events.",
        "mimeType": "application/json",
    }
]

PROMPTS_LIST: list[dict[str, Any]] = [
    {
        "name": "plan_bulk_print",
        "description": "Guide safe bulk print planning from document analysis and split preview through freeze and zero-paper simulation.",
        "arguments": [
            {
                "name": "filePaths",
                "description": "Comma-separated local document paths to print.",
                "required": False,
            },
            {
                "name": "copies",
                "description": "Desired copy count per document.",
                "required": False,
            },
            {
                "name": "printerHint",
                "description": "Preferred printer model, tray, or capability hint.",
                "required": False,
            },
        ],
    },
    {
        "name": "diagnose_print_batch",
        "description": "Inspect a batch and its attention items while enforcing manual physical tray verification for Unknown jobs.",
        "arguments": [
            {
                "name": "batchId",
                "description": "Batch UUID to diagnose.",
                "required": True,
            }
        ],
    },
]

KNOWN_TOOL_NAMES = {tool["name"] for tool in TOOLS_LIST}


def _jsonrpc_success(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str, app_code: str | None = None) -> dict[str, Any]:
    err: dict[str, Any] = {"code": code, "message": message}
    if app_code:
        err["data"] = {"code": app_code}
    return {"jsonrpc": "2.0", "id": req_id, "error": err}


def _handle_prompts_get(params: dict[str, Any]) -> dict[str, Any]:
    name = params.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Missing required 'name' parameter for prompts/get.")
    raw_args = params.get("arguments")
    args = raw_args if isinstance(raw_args, dict) else {}

    if name == "plan_bulk_print":
        file_paths = args.get("filePaths") or "<specify local file paths>"
        copies = args.get("copies") or "1"
        printer_hint = args.get("printerHint") or "auto-select compatible online printers"
        text = (
            "Plan a safe bulk print job in PrintSplitter.\n"
            f"Files: {file_paths}\n"
            f"Copies per file: {copies}\n"
            f"Printer preference: {printer_hint}\n\n"
            "Follow these steps strictly:\n"
            "1. Call list_printers to inspect available online printers and their capabilities.\n"
            "2. Call analyze_documents on the requested local file paths to verify page counts and protection status.\n"
            "3. Call preview_split_plan to verify chunking, sheets, impressions, and printer pool balance.\n"
            "4. Call freeze_batch to archive inputs and create a frozen batch.\n"
            "5. Call simulate_batch first if you want a zero-paper dry run.\n"
            "6. Only call request_physical_print when the user explicitly requests real printing; "
            "the desktop confirmation dialog will require manual approval."
        )
        return {
            "description": "Step-by-step bulk print planning workflow with simulation before physical printing.",
            "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
        }

    if name == "diagnose_print_batch":
        batch_id = args.get("batchId")
        if not isinstance(batch_id, str) or not batch_id.strip():
            raise ValueError("Prompt 'diagnose_print_batch' requires argument 'batchId'.")
        text = (
            f"Diagnose PrintSplitter batch {batch_id}.\n"
            f"1. Call get_batch_status with batchId='{batch_id}' to review child jobs, attempts, and audit events.\n"
            f"2. Call list_attention_items with batchId='{batch_id}' to inspect any FailedConfirmed or Unknown items.\n"
            "3. Summarize root causes and actionable next steps.\n"
            "4. SAFETY RULE: Never attempt to auto-reprint child jobs in Unknown state; instruct the operator "
            "to verify physical paper output and resolve them manually in the PrintSplitter desktop app."
        )
        return {
            "description": "Diagnose a PrintSplitter batch, attention items, and safe recovery options.",
            "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
        }

    raise ValueError(f"Unknown prompt: {name}")


def _handle_resources_read(params: dict[str, Any]) -> dict[str, Any]:
    uri = params.get("uri")
    if not isinstance(uri, str) or not uri.strip():
        raise ValueError("Missing required 'uri' parameter for resources/read.")

    normalized = uri.strip()
    lower = normalized.lower()
    if lower == "printsplitter://status":
        payload: dict[str, Any] = {
            "serverName": SERVER_NAME,
            "version": SERVER_VERSION,
            "mode": "introspection-container",
            "hostConnected": False,
            "platformRequirement": "Windows 10 22H2+ / Windows 11 (x64)",
            "nativeBridgeExecutable": r"C:\Program Files\PrintSplitter\PrintSplitter.Mcp.exe",
            "toolsCount": len(TOOLS_LIST),
            "message": APP_NOT_RUNNING_MESSAGE,
        }
    elif lower in {
        "printsplitter://printers",
        "printsplitter://templates",
        "printsplitter://hot-folders",
    } or lower.startswith("printsplitter://batches/"):
        payload = {
            "code": "APP_NOT_RUNNING",
            "uri": normalized,
            "hostConnected": False,
            "message": APP_NOT_RUNNING_MESSAGE,
        }
    else:
        raise KeyError(f"Unknown resource URI: {normalized}")

    return {
        "contents": [
            {
                "uri": normalized,
                "mimeType": "application/json",
                "text": json.dumps(payload, ensure_ascii=False),
            }
        ]
    }


def dispatch_single(message: Any) -> dict[str, Any] | None:
    if not isinstance(message, dict):
        return _jsonrpc_error(None, JSONRPC_INVALID_REQUEST, "JSON-RPC message must be a JSON object.")

    has_id = "id" in message
    req_id = message.get("id")

    if message.get("jsonrpc") != "2.0":
        return (
            _jsonrpc_error(req_id, JSONRPC_INVALID_REQUEST, "Unsupported or missing jsonrpc version (expected '2.0').")
            if has_id
            else None
        )

    method = message.get("method")
    if not isinstance(method, str) or not method:
        return _jsonrpc_error(req_id, JSONRPC_INVALID_REQUEST, "Missing JSON-RPC method.") if has_id else None

    if not has_id:
        return None

    raw_params = message.get("params")
    params = raw_params if isinstance(raw_params, dict) else {}

    if method == "initialize":
        requested = params.get("protocolVersion")
        negotiated = requested if requested in SUPPORTED_PROTOCOL_VERSIONS else PRIMARY_PROTOCOL_VERSION
        return _jsonrpc_success(
            req_id,
            {
                "protocolVersion": negotiated,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "resources": {"subscribe": False, "listChanged": False},
                    "prompts": {"listChanged": False},
                },
                "serverInfo": {
                    "name": SERVER_NAME,
                    "version": SERVER_VERSION,
                },
                "instructions": SERVER_INSTRUCTIONS,
            },
        )

    if method == "ping":
        return _jsonrpc_success(req_id, {})

    if method == "tools/list":
        return _jsonrpc_success(req_id, {"tools": TOOLS_LIST})

    if method == "tools/call":
        tool_name = params.get("name")
        if not isinstance(tool_name, str) or not tool_name:
            return _jsonrpc_error(req_id, JSONRPC_INVALID_PARAMS, "Missing required 'name' parameter for tools/call.")
        if tool_name not in KNOWN_TOOL_NAMES:
            return _jsonrpc_error(req_id, JSONRPC_INVALID_PARAMS, f"Unknown tool: {tool_name}")
        payload = json.dumps(
            {"code": "APP_NOT_RUNNING", "tool": tool_name, "message": APP_NOT_RUNNING_MESSAGE},
            ensure_ascii=False,
        )
        return _jsonrpc_success(
            req_id,
            {"content": [{"type": "text", "text": payload}], "isError": True},
        )

    if method == "resources/list":
        return _jsonrpc_success(req_id, {"resources": RESOURCES_LIST})

    if method == "resources/templates/list":
        return _jsonrpc_success(req_id, {"resourceTemplates": RESOURCE_TEMPLATES_LIST})

    if method == "resources/read":
        try:
            return _jsonrpc_success(req_id, _handle_resources_read(params))
        except ValueError as exc:
            return _jsonrpc_error(req_id, JSONRPC_INVALID_PARAMS, str(exc))
        except KeyError as exc:
            return _jsonrpc_error(req_id, -32000, str(exc), "NOT_FOUND")

    if method == "prompts/list":
        return _jsonrpc_success(req_id, {"prompts": PROMPTS_LIST})

    if method == "prompts/get":
        try:
            return _jsonrpc_success(req_id, _handle_prompts_get(params))
        except ValueError as exc:
            return _jsonrpc_error(req_id, JSONRPC_INVALID_PARAMS, str(exc))

    return _jsonrpc_error(req_id, JSONRPC_METHOD_NOT_FOUND, f"Method not found: {method}")


def _write_response(resp: Any, use_content_length: bool) -> None:
    encoded = json.dumps(resp, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    out = sys.stdout.buffer
    if use_content_length:
        header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
        out.write(header)
        out.write(encoded)
    else:
        out.write(encoded + b"\n")
    out.flush()


def serve_stdio() -> int:
    inp = sys.stdin.buffer
    while True:
        first_line = inp.readline()
        if not first_line:
            return 0

        stripped = first_line.strip()
        if not stripped:
            continue

        use_content_length = False
        if stripped.lower().startswith(b"content-length:"):
            use_content_length = True
            try:
                length = int(stripped.split(b":", 1)[1].strip())
            except ValueError:
                _write_response(
                    _jsonrpc_error(None, JSONRPC_PARSE_ERROR, "Invalid Content-Length header."),
                    use_content_length=True,
                )
                continue

            while True:
                hdr_line = inp.readline()
                if not hdr_line or hdr_line in (b"\r\n", b"\n"):
                    break

            raw_body = inp.read(length)
            if not raw_body:
                return 0
            raw_text = raw_body.decode("utf-8", errors="replace").lstrip("\ufeff")
        else:
            raw_text = stripped.decode("utf-8", errors="replace").lstrip("\ufeff")

        try:
            parsed = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            _write_response(
                _jsonrpc_error(None, JSONRPC_PARSE_ERROR, f"JSON parse error: {exc}"),
                use_content_length=use_content_length,
            )
            continue

        if isinstance(parsed, list):
            if not parsed:
                _write_response(
                    _jsonrpc_error(None, JSONRPC_INVALID_REQUEST, "JSON-RPC batch must not be empty."),
                    use_content_length=use_content_length,
                )
                continue
            responses = [r for item in parsed if (r := dispatch_single(item)) is not None]
            if responses:
                _write_response(responses, use_content_length=use_content_length)
        else:
            resp = dispatch_single(parsed)
            if resp is not None:
                _write_response(resp, use_content_length=use_content_length)


def main(argv: list[str]) -> int:
    if "--version" in argv:
        print(f"{SERVER_NAME} {SERVER_VERSION}")
        return 0
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
