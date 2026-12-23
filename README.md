# GLM Uncensored

Run Experiential Labs' `glm-5.3-uncensored` with Codex CLI or Claude Code and the selected CLI’s configuration, skills, MCP servers, and locally installed commands.

## Requirements

- Your chosen CLI (Codex or Claude Code) installed and on `PATH`.
- An Experiential Labs API key and access to `glm-5.3-uncensored`.
- A POSIX shell.

## Install

Clone this repository, then link the launcher into a directory on your `PATH`:

```sh
git clone https://github.com/nolanmak/glm-uncensored.git
mkdir -p ~/.local/bin
ln -s "$(pwd)/glm-uncensored/glm" ~/.local/bin/glm
```

Set `EXPLABS_API_KEY` in your environment, or put `EXPLABS_API_KEY=your-key` in `~/.config/explabs/.env` and restrict the file's permissions with `chmod 600 ~/.config/explabs/.env`. The configuration file is sourced as shell code; only use a file you trust. Never commit the key.

## Usage

From the project directory, run one of these commands.

```sh
glm                         # Codex, the default
glm --codex                 # Explicit Codex selection
glm --claude                # Claude Code
glm --claude "explain this project"
```

Put the selector first. The launcher forwards subsequent arguments directly to the CLI. Both routes use the same Experiential Labs key. Codex uses the Responses API and Claude Code uses the Messages API.

Codex runs with its sandbox and approval prompts disabled. Claude Code runs with permission bypass enabled. Each CLI loads its own skills, hooks and MCP configuration and can run installed commands under your user account. MCP servers may need separate authentication. Claude Code reports that claude.ai account connectors are disabled when using API-key authentication.

## Web search in Codex

The launcher sets `web_search="disabled"` and adds [Exa's hosted MCP server](https://mcp.exa.ai/mcp) as `exa`. When Codex offers its built-in search tool, the Experiential Labs gateway searches before GLM answers, using your latest message as the query, whether or not the prompt needs it. With the MCP server, GLM decides when to search and writes its own query.

Exa works without a key, subject to its rate limits. Queries and URLs GLM looks up are sent to Exa. To run without it, use `glm -c 'mcp_servers.exa.enabled=false'`. To restore the gateway's automatic search, use `glm -c 'web_search="live"'`.

These settings apply only to the Codex route, not `glm --claude`.

## Tests

```sh
python3 -m unittest discover -s tests
```

On 2026-12-04 a clean local clone passed a live coding check with Codex CLI 0.173.0 (`glm --codex exec`) and Claude Code 2.1.336 (`glm --claude -p`). Each CLI read an input file, added a failing Python test, fixed the function and wrote the computed result. Independent runs confirmed that each new test failed against the original function and passed against the fix. Both read a project skill. The Cloudflare Workers documentation lookup worked with the configured Codex MCP server and with a session-specific HTTP MCP server passed to Claude via `--mcp-config`.
