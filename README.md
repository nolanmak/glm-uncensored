# GLM Uncensored

Run Experiential Labs' `glm-5.3-uncensored` with the Codex CLI coding agent and your existing Codex configuration, skills, MCP servers, and locally installed commands.

## Requirements

- Codex CLI installed and on `PATH`.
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

Run `glm` from a project directory. Arguments are passed to Codex, so `glm "explain this project"` starts with a prompt.

**This launcher disables Codex's sandbox and approval prompts.** The agent can run commands and access files and accounts available to your user. Review your provider's data and retention policies before sharing sensitive data. The model and service can still impose their own restrictions.

Your normal Codex configuration is used, but individual MCP servers may need authentication. Availability of app-specific plugins varies outside their host application. Codex and GLM model behavior can differ from other coding agents.

## Tests

```sh
python3 -m unittest discover -s tests
```
