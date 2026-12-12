# Second Brain With Obsidian

> Optional suggestion only. Do not change your speaking or working style to match this file. Ask the owner what they need first, use only the parts that fit that need, and adapt them to the owner. Nothing here ships with anyone's private data: every vault, registry, and note is created fresh inside the owner's own workspace.

A second brain is a structured knowledge vault the agent consults before working and updates after working, so the owner never has to repeat decisions, rules, and past errors. Conversation context and compressed summaries are only a starting point, never the sole source of truth.

## Setup — ask first, then build only what the owner confirms

1. Ask the owner whether they want a second brain at all, and what it should cover (projects, decisions, errors, rules). Do not create one unasked.
2. Obsidian is free; notes are plain Markdown files in a folder (a vault), linked with wikilinks. No account needed.
3. Put the vault where it survives machine changes: a synced folder (for example Google Drive) or a backed-up workspace. Obsidian Sync is a paid add-on; a synced folder does the same job for free.
4. Suggested structure, adapted to the owner: an index folder, decisions (with date and reason), projects, errors and root-cause fixes, operating rules. One topic, one canonical note; merge duplicates instead of letting two versions live side by side.
5. Copy the clean templates from `templates/` in this skill folder into the owner's vault and fill them with the owner's own content:
   - `templates/brain.py` — token-saving lookup tool (below).
   - `templates/project-note.md` — the standard project note.
   - `templates/chat-registry.example.json` — chat-channel registry keyed by `chat_id`.
   - `templates/secret_scan.py` — secret scan to run before pushing vault content anywhere.

## The lookup gate — consult before work, every time

If the owner adopts this system, make it a gate, not a suggestion the agent may skip:

- Before assigning work, editing, or concluding anything, look up the relevant vault note **and** compare it against the real source: project files, source code, the live version or file, saved memory/rules, original chat history, or an external source when needed.
- Work briefs and completion reports name the vault note consulted and the real source compared. A report missing either is not finished — send it back and do the lookup first.
- When the real source contradicts the vault or the conversation context, trust the newest real source and fix the note.
- If the real source cannot be checked, say so plainly instead of inferring from context.
- When something breaks, search the vault first. Do not re-diagnose from zero what was already solved.

## Token-saving lookup tool — `brain.py`

Reading the whole vault for every task wastes time and tokens. `templates/brain.py` answers from note summaries first and only opens full text when asked:

```bash
python3 brain.py --vault ~/second-brain list            # every note, one line each
python3 brain.py --vault ~/second-brain search <keyword> # notes matching a keyword
python3 brain.py --vault ~/second-brain get <note-name>  # summary table of one note
python3 brain.py --vault ~/second-brain get <note-name> --full  # full text, only when needed
python3 brain.py --vault ~/second-brain status           # counts and most recently updated notes
```

The vault path can also come from the `SECOND_BRAIN_VAULT` environment variable. Lookup order for a task: `search` or `get` first; `--full` only when the summary is not enough. A keyword with no match reports that explicitly instead of guessing.

## Standard project note

Every active piece of work gets one canonical note from `templates/project-note.md`: what it is, current state, what is being done, debts and waiting decisions, latest decision, open errors, latest milestone, and paths to the full log/code (kept in the project folder, not pasted into the note). Summary-shaped content uses a table so it can be read at a glance. Update the note immediately after each work loop: decision made, error found, root cause, fix, verification result.

## Chat-channel registry and label sync

Chat names written by hand in several places drift apart. Keep one registry as the single source of truth for names and labels:

- Registry file lives in the vault (for example `00-index/chat-registry.json`), keyed by the durable `chat_id`, never by name. Each entry: display name, label/heading, group, state (active/archived/deleted), last rename time. See `templates/chat-registry.example.json`.
- Before generating any display payload, scan the real chat list (including archived chats) and reconcile against the registry: a new chat adds an entry, a rename follows the real name, archived/deleted chats are hidden, drift is repaired toward the registry and logged.
- Duplicate active names are disambiguated with a `chat_id` suffix in the display name; never merge two chats because they share a name.
- Never hand-write a chat name anywhere else; every surface reads the name from the registry by `chat_id`.

## One source, many display surfaces

The vault is the single place state is written. Display surfaces (a Space, a dashboard, an office view) only render what the vault says:

- Teams write once in the vault; each surface syncs from the vault and shows the change. Nobody edits state on a display surface.
- Sync pushes only what changed, then reads back and confirms the displayed content matches the vault (hash or note count) before calling it synced.
- A sync that silently drops or alters content is a failure: report it, repair it, and verify by reading the surface back against the vault.
- Full logs and code stay behind in the project folder; the owner sees summaries. The vault note records the paths so the team can find them.

## Secret scan before pushing

Vault content gets pushed to display surfaces, backups, and repos, so scan before every push:

- Run `templates/secret_scan.py` over the vault (or the payload about to be pushed). It flags lines that look like passwords, tokens, API keys, OTPs, or private keys, and prints only file and line number — never the value.
- A labeled hash (commit hash, payload hash, SHA/MD5 checksum) is not a secret and passes; a real credential value is blocked.
- Blocked lines are not pushed. Report the file and line count, remove the secret from the note, and push again.
- Never store passwords, OTPs, tokens, API keys, or private keys in the vault in the first place.

## Rules replace rules — remove the old version

- When a new decision or rule replaces an old one, state what it replaces and remove or clearly mark the old text in the same edit. Two live versions of one rule guarantee the agent follows the wrong one.
- Stale notes are worse than no notes: if a note no longer matches reality, fix it or delete it the moment you notice.
- Back the vault up on a schedule and verify the backup by restoring or listing it, not by trusting the job ran.
