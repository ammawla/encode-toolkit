"""Start the ENCODE Toolkit MCP server from the source bundled with this plugin.

Claude Code runs this file with `uv run` (see .mcp.json). Python puts this file's
directory on the import path, so `encode_connector` is the copy next to it.
"""

from encode_connector.server.main import main

if __name__ == "__main__":
    main()
