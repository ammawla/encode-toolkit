#!/usr/bin/env python3
"""Start an MCP server over stdio and check its handshake. No tool is called.

Sends `initialize` and `tools/list` to the command given on the command line and
fails unless the server answers, is named "ENCODE Toolkit", lists the expected
number of tools, and every tool has a title, a readOnlyHint and a destructiveHint
(Anthropic's directory policy asks for all three) and a name of at most 64 characters.

Usage:
    mcp-handshake.py [--tools 20] -- <command> [args...]

Example (the command the plugin's .mcp.json runs):
    mcp-handshake.py -- uv run --directory plugin --project plugin --frozen --isolated \
        --no-dev --no-build --no-config --no-python-downloads plugin/server.py
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import threading

SERVER_NAME = "ENCODE Toolkit"
MAX_TOOL_NAME = 64
TIMEOUT_SECONDS = 300


def _reply(proc: subprocess.Popen, request_id: int) -> dict | None:
    """The JSON-RPC message that answers request_id, or None if the server stops or stalls."""
    found: dict = {}

    def read() -> None:
        for line in proc.stdout:
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            if message.get("id") == request_id:
                found["message"] = message
                return

    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    reader.join(TIMEOUT_SECONDS)
    return found.get("message")


def _send(proc: subprocess.Popen, message: dict) -> None:
    proc.stdin.write(json.dumps(message) + "\n")
    proc.stdin.flush()


def handshake(command: list[str], expected_tools: int) -> list[str]:
    """Problems found while shaking hands with the server; empty when all is well."""
    proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        _send(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "mcp-handshake", "version": "1"},
                },
            },
        )
        init = _reply(proc, 1)
        if init is None or "result" not in init:
            proc.kill()
            return [f"no answer to initialize: {init}", proc.stderr.read()[-2000:]]
        problems = []
        name = init["result"]["serverInfo"]["name"]
        if name != SERVER_NAME:
            problems.append(f'server is named "{name}", expected "{SERVER_NAME}"')

        _send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})
        _send(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        listing = _reply(proc, 2)
        if listing is None or "result" not in listing:
            return [*problems, f"no answer to tools/list: {listing}"]
        tools = listing["result"]["tools"]
        if len(tools) != expected_tools:
            problems.append(f"{len(tools)} tools listed, expected {expected_tools}")
        for tool in tools:
            annotations = tool.get("annotations") or {}
            if not (tool.get("title") or annotations.get("title")):
                problems.append(f"{tool['name']}: no title")
            for hint in ("readOnlyHint", "destructiveHint"):
                if not isinstance(annotations.get(hint), bool):
                    problems.append(f"{tool['name']}: no {hint}")
            if len(tool["name"]) > MAX_TOOL_NAME:
                problems.append(f"{tool['name']}: name longer than {MAX_TOOL_NAME} characters")
        print(f"{name}: {len(tools)} tools, protocol {init['result']['protocolVersion']}")
        return problems
    finally:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tools", type=int, default=20, help="number of tools the server must list")
    parser.add_argument("command", nargs="+", help="the server command, after --")
    args = parser.parse_args()

    problems = handshake(args.command, args.tools)
    for problem in problems:
        print(f"FAIL: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
