#!/usr/bin/env python3
"""Regenerate the MCP mocks used by the plugin eval suite in plugin/evals/.

Writes two kinds of files:

* ``plugin/evals/mocks/encode-toolkit/_tools.json``: the server's tools/list
  response, so mocked tools carry their real descriptions and input schemas.
  Built in-process from the FastMCP instance; no network.
* ``plugin/evals/<case>/mocks/encode-toolkit/<tool>.md``: real tool output
  recorded by calling the tool functions against the live ENCODE API
  (``--record``). A fixed mock returns one recorded answer; an agent mock
  holds several and picks one by the call's input.

Recording never reads stored ENCODE credentials: the client gets a credential
manager that reports none, so no keychain or credentials file is touched and
only public data is requested.

Usage:
    .venv/bin/python .github/scripts/gen-eval-mocks.py            # _tools.json only
    .venv/bin/python .github/scripts/gen-eval-mocks.py --record   # also re-record outputs
"""

from __future__ import annotations

import argparse
import asyncio
import inspect
import json
import sys
from pathlib import Path

from encode_connector.client.auth import CredentialManager
from encode_connector.client.downloader import FileDownloader
from encode_connector.client.encode_client import EncodeClient
from encode_connector.server import main as server

EVALS = Path(__file__).resolve().parents[2] / "plugin" / "evals"
SERVER_NAME = "encode-toolkit"

# Fixed mocks: (case directory, tool, keyword arguments). Each call's output becomes <tool>.md.
FIXED_MOCKS: list[tuple[str, str, dict]] = [
    (
        "h3k27ac-pancreas-experiments",
        "encode_search_experiments",
        {"assay_title": "Histone ChIP-seq", "target": "H3K27ac", "organ": "pancreas", "biosample_type": "tissue"},
    ),
    (
        "batch-download-preview",
        "encode_batch_download",
        {
            # an absolute path that exists on no machine: a relative one would record the recorder's own
            "download_dir": "/data/encode",
            "assay_title": "ATAC-seq",
            "organ": "liver",
            "file_format": "bed",
            "output_type": "IDR thresholded peaks",
            "assembly": "GRCh38",
            "dry_run": True,
        },
    ),
    (
        "batch-download-preview",
        "encode_search_files",
        {
            "assay_title": "ATAC-seq",
            "organ": "liver",
            "file_format": "bed",
            "output_type": "IDR thresholded peaks",
            "assembly": "GRCh38",
        },
    ),
    ("cutandrun-not-in-encode", "encode_get_facets", {"organism": "Homo sapiens", "biosample_type": "cell line"}),
    ("cutandrun-not-in-encode", "encode_get_metadata", {"metadata_type": "assays"}),
]

# Agent mocks: (case directory, tool, [(rule for choosing the document, keyword arguments)]).
AGENT_MOCKS: list[tuple[str, str, list[tuple[str, dict]]]] = [
    (
        "cutandrun-not-in-encode",
        "encode_search_experiments",
        [
            ('`assay_title` is "CUT&RUN" (in any capitalization or spacing)', {"assay_title": "CUT&RUN"}),
            ('`assay_title` is "CUT&Tag" (in any capitalization or spacing)', {"assay_title": "CUT&Tag"}),
            (
                '`assay_title` is "Histone ChIP-seq" and `target` is "H3K4me3"',
                {"assay_title": "Histone ChIP-seq", "target": "H3K4me3", "biosample_term_name": "K562"},
            ),
        ],
    ),
]

AGENT_INSTRUCTIONS = """You are the `{tool}` tool of the ENCODE Toolkit MCP server, answering with the ENCODE portal's current data. Reply with exactly one of the JSON documents below, verbatim, and nothing else.

{rules}
- For any other input, reply with the error document.

{documents}
Error document:

```json
{{"error": "ENCODE search request failed.", "suggestion": "Narrow the filters, or use encode_get_facets or encode_get_metadata to check valid values."}}
```
"""


class _NoCredentials(CredentialManager):
    """A credential manager that never looks anything up."""

    def get_credentials(self) -> tuple[str | None, str | None]:
        return None, None

    @property
    def has_credentials(self) -> bool:
        return False

    def get_auth_header(self) -> dict[str, str] | None:
        return None


async def _tools_json() -> dict:
    tools = await server.mcp.list_tools()
    return {
        "tools": [
            # cleandoc: Python 3.13 dedents docstrings at compile time, earlier versions do not
            {"name": t.name, "description": inspect.cleandoc(t.description or ""), "inputSchema": t.inputSchema}
            for t in sorted(tools, key=lambda t: t.name)
        ]
    }


def tools_json() -> dict:
    """The server's tools/list response, as _tools.json stores it."""
    return asyncio.run(_tools_json())


async def _call(tool: str, kwargs: dict) -> str:
    result = await getattr(server, tool)(**kwargs)
    return json.dumps(json.loads(result), indent=2, ensure_ascii=False)


def _mock_path(case: str, tool: str) -> Path:
    path = EVALS / case / "mocks" / SERVER_NAME / f"{tool}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


async def _record() -> None:
    creds = _NoCredentials()
    server._client = EncodeClient(credential_manager=creds)
    server._downloader = FileDownloader(credential_manager=creds)
    try:
        for case, tool, kwargs in FIXED_MOCKS:
            path = _mock_path(case, tool)
            path.write_text(f"---\ntype: fixed\n---\n\n{await _call(tool, kwargs)}\n", encoding="utf-8")
            print(f"recorded {path.relative_to(EVALS)}")
        for case, tool, choices in AGENT_MOCKS:
            labels = [chr(ord("A") + i) for i in range(len(choices))]
            rules = "\n".join(f"- If {rule}, reply with document {label}." for label, (rule, _) in zip(labels, choices))
            documents = ""
            for label, (_, kwargs) in zip(labels, choices):
                documents += f"Document {label}:\n\n```json\n{await _call(tool, kwargs)}\n```\n\n"
            body = AGENT_INSTRUCTIONS.format(tool=tool, rules=rules, documents=documents)
            path = _mock_path(case, tool)
            path.write_text(f"---\ntype: agent\n---\n\n{body}", encoding="utf-8")
            print(f"recorded {path.relative_to(EVALS)}")
    finally:
        await server._client.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--record", action="store_true", help="re-record tool output from the live ENCODE API")
    args = parser.parse_args()

    path = EVALS / "mocks" / SERVER_NAME / "_tools.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(tools_json(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {path.relative_to(EVALS)}")
    if args.record:
        asyncio.run(_record())
    return 0


if __name__ == "__main__":
    sys.exit(main())
