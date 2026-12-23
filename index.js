#!/usr/bin/env node

/**
 * ENCODE Toolkit — npm wrapper for the Python MCP server.
 *
 * This is a thin wrapper that spawns the Python-based encode-toolkit
 * MCP server using uvx. The actual server code is in the encode-toolkit
 * PyPI package.
 *
 * Usage:
 *   npx encode-toolkit
 *
 * Or in MCP client config:
 *   { "command": "npx", "args": ["encode-toolkit"] }
 */

const { spawn } = require("child_process");
// npm and PyPI release in lockstep. Pinning uvx to this version stops it from
// reusing an older encode-toolkit that uv cached on an earlier run.
const { version } = require("./package.json");

// Try uvx first (recommended), fall back to encode-toolkit command
function startServer() {
  const uvx = spawn("uvx", [`encode-toolkit==${version}`], {
    stdio: "inherit",
    shell: process.platform === "win32",
  });

  uvx.on("error", () => {
    // uvx not found, try direct command
    const direct = spawn("encode-toolkit", [], {
      stdio: "inherit",
      shell: process.platform === "win32",
    });

    direct.on("error", () => {
      console.error(
        "Error: Could not start encode-toolkit server.\n\n" +
        "Please install the Python package first:\n" +
        "  pip install encode-toolkit\n\n" +
        "Or install uv, which fetches and runs it for you:\n" +
        "  https://docs.astral.sh/uv/getting-started/installation/"
      );
      process.exit(1);
    });

    direct.on("exit", (code) => process.exit(code ?? 0));
  });

  uvx.on("exit", (code) => process.exit(code ?? 0));
}

startServer();
