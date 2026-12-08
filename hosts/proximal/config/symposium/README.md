# Symposium on proximal

Installed at the owner's request on 2026-12-08 from
<https://symposium.dev/install.html>, with global hook registration (the
owner's choice). Symposium gives coding agents Rust skills, MCP servers and
hooks chosen from a workspace's crate dependencies. Source:
<https://github.com/symposium-dev/symposium>.

- Package: crates.io `symposium` 0.7.0, built from source with
  `CARGO_TARGET_DIR=<dir under ~/.cache> cargo install symposium --locked`
  (rustc 1.99.1). `cargo binstall` is not installed on this host.
- Binaries: `~/.cargo/bin/symposium`, `cargo-agents` (the same command as a
  cargo subcommand) and `symposium-pm-cargo`.
- `~/.local/bin/symposium` is a symlink to `~/.cargo/bin/symposium`. The hook
  rows call the bare name `symposium`, and `~/.cargo/bin` is not on the systemd
  user manager PATH ([`../systemd-user/`](../systemd-user/)). Without the link
  an agent started from a user unit gets `symposium: not found` on every hook.
- User config: `~/.symposium/config.toml`, written by `symposium init`. All
  values are the defaults: agents `antigravity`, `claude`, `codex`, `opencode`
  (the ones init detected), hook scope global, `auto-sync = true`,
  `auto-update = "on"`, telemetry off. State, cache and logs are under
  `~/.symposium/`.

## Hook rows

`symposium init` merges its own rows and leaves the others (Cairn, Herdr,
git-hygiene) in place. It rewrites each file, so key order and indentation can
change.

| File | Rows |
|---|---|
| `~/.claude/settings.json`, `~/.claude-harm/settings.json` | `symposium hook claude <event>` on PreToolUse, PostToolUse, UserPromptSubmit, SessionStart, Stop |
| `~/.codex/hooks.json`, `~/.codex-harm/hooks.json` | `symposium hook codex <event>` on the same five events, timeout 10 s |
| `~/.gemini/config/hooks.json` | one named entry `symposium` (PreToolUse, PostToolUse, PreInvocation, SessionStart, Stop), timeout 30 s |
| OpenCode | none: OpenCode has no shell hooks. It gets skills only |

Symposium writes Claude Code rows to `$CLAUDE_CONFIG_DIR` and Codex rows to
`$CODEX_HOME`, one location per run. To cover both profiles, init ran twice:

```sh
symposium init --hook-scope global </dev/null      # CLAUDE_CONFIG_DIR=~/.claude-harm, ~/.codex
env -u CLAUDE_CONFIG_DIR CODEX_HOME="$HOME/.codex-harm" \
  symposium init --hook-scope global </dev/null    # ~/.claude, ~/.codex-harm
```

Without a terminal, init configures the detected agents and asks nothing. A
second run changes no file.

Codex runs a hook only after the owner trusts it: open `/hooks` in Codex, in
each profile, and trust the Symposium rows. Until then Codex skips them and
warns at startup.

## What it does in a project

- Outside a Rust workspace a hook event exits 0 with empty output and writes
  nothing into the project.
- In a Rust workspace the first hook event runs `symposium sync`. It copies
  skills into `.claude/skills/`, `.agents/skills/`, `.opencode/skills/` and
  `.symposium/` in the project. Each copy has a `.gitignore` containing `*`
  and a `.symposium` marker file, so the copies do not show in
  `git status --porcelain`.
- Symposium finds the workspace from the hook payload's working directory
  with a plain `cargo metadata` (no `--locked`). Cargo then writes
  `Cargo.lock` when the file is absent or is not in the form cargo generates,
  and that change does show in `git status`. Found on 2026-12-08 on a copy of
  cairn `11b4e968`: `rust/semantic-backend/Cargo.lock` (assembled by hand;
  cargo adds its two header lines) and `rust/semantic-text/Cargo.lock`
  (`version = 3` becomes `version = 4`) are rewritten. The other six lock
  files there do not change. `cargo metadata --locked` changes none. The
  answer is cached for each workspace with the lock mtime
  (`~/.symposium/cache/workspaces/`), so the write occurs when Symposium first
  sees a crate and after each lock change. A session whose working directory
  is the cairn repository root is not affected: no manifest is there, and
  Symposium finds no workspace. Symposium has no documented switch to skip one
  project; the documented alternative is `hook-scope = "project"`.
- A plugin embedded in a dependency stays off until the owner enables it
  (`symposium status` lists the ones that wait). The registry
  `symposium-dev/recommendations` is trusted by default.
- With `auto-update = "on"` Symposium checks crates.io at most once in 24
  hours and, when a newer release exists, runs `cargo install symposium
  --force` from the command or hook that made the check. That build uses the
  cargo default temporary target directory, not `~/.cache`. Set
  `auto-update = "warn"` in `~/.symposium/config.toml` to get a notice
  instead.

## Verification

Checked on 2026-12-08:

- Dry run first: init ran against copies of the five files in a scratch `HOME`.
  The normalized diff showed added Symposium rows and no removed line.
- After the real run each file parses as JSON, keeps mode 600, and keeps every
  hook command it had before.
- `symposium hook claude <event>` with a Claude Code payload in a non-Rust
  repository (NanoVNA-H): exit 0 for all five events, 8 to 32 ms each,
  session-start 160 to 470 ms, tree clean afterwards.
- The same in a scratch `cargo init` project: skills were installed, all under
  ignored paths. `cargo metadata` also created the missing `Cargo.lock`.
- With the systemd user manager PATH (no `~/.cargo/bin`, no `cargo`): exit 0
  through the `~/.local/bin` link in both project types.

Pre-install copies of the five files are in
`~/.local/state/symposium/pre-install-20261208/` (mode 700, with `SHA256SUMS`).

## Remove

```sh
symposium init --remove-agent claude --remove-agent codex \
  --remove-agent antigravity --remove-agent opencode   # run with CLAUDE_CONFIG_DIR=~/.claude-harm
env -u CLAUDE_CONFIG_DIR CODEX_HOME="$HOME/.codex-harm" symposium init \
  --remove-agent claude --remove-agent codex           # ~/.claude, ~/.codex-harm
cargo uninstall symposium
rm ~/.local/bin/symposium
rm -r ~/.symposium
```

Checked on 2026-12-08 against copies in a scratch `HOME`: the two init
commands removed all Symposium rows, and the five files were then equal to the
pre-install copies (compared as sorted JSON). The second command works after
the first one has emptied the agent list. Removing an agent inside a Rust
workspace also removes the skills Symposium installed there. Copies in other
workspaces stay until `symposium sync` runs in each of them.
