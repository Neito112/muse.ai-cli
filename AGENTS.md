# AGENTS.md — muse.ai cli

Onboard a Windows PC so a Muse agent (on a Linux VM) can work on that PC over SSH. Read this file when a user hands you this repo and asks for remote access to their PC.

## Scope — keep muse cli, do not impose a working style

Keep this muse cli setup as it is. It does not ask another owner's Muse to change how it talks or how it works. The bundled skills and suggestions are optional prompts only: use them to ask the owner what they need, then follow that owner's needs, preferences, and existing way of working. The required part of onboarding is technical access: SSH and cua-driver must each be checked, installed if missing, and verified in real use if already present. Do not reinstall or disturb a working SSH connection or cua-driver setup.

What it does: the VM lacks the PC's toolchains (Flutter, Android SDK, Blender, Node, ...). The agent works ON the PC over SSH instead. Every PC needs the same two things: (1) OpenSSH Server running, (2) the VM's SSH public key in the PC's `authorized_keys`. A new PC = repeat the steps below.

## Step -1 — Check state first, then branch (mandatory, before installing anything)

Never install blind. A PC may already be onboarded (by you earlier, or by someone else). Reinstalling over a working setup wastes time and can break a live connection. Check first, then take exactly one branch.

### How to check each item

| Item | How to check | Already-good result |
|---|---|---|
| Tailscale on PC | User runs `tailscale ip -4` on the PC; you run `tailscale status` on your VM | PC prints a `100.x.x.x` address and appears in your tailnet |
| OpenSSH Server installed | User runs `Get-WindowsCapability -Online \| Where-Object Name -like 'OpenSSH.Server*'` in PowerShell | State = `Installed` |
| sshd running | User runs `Get-Service sshd` | Status = `Running`, StartType = `Automatic` |
| Port 22 listening | User runs `Test-NetConnection -ComputerName localhost -Port 22` | `TcpTestSucceeded : True` |
| Your public key on PC | User checks the key line exists in `$env:USERPROFILE\.ssh\authorized_keys` and, for admin accounts, `C:\ProgramData\ssh\administrators_authorized_keys` | Your exact one-line key is present in the file sshd reads |
| SSH actually connects | From your VM: `ssh -i ~/.ssh/id_ed25519 <user>@<tailnet-ip> hostname` | Remote hostname printed, exit 0 |

The last row is the decisive test. If SSH already connects, the machine is onboarded no matter how it got that way.

### Branch A — Never connected (any check above fails, or no record of this PC)

Do the full setup: Steps 0–7 below, in order. Fix only the items that failed their check; do not reinstall items that already pass (e.g. Tailscale already connected → skip reinstalling it, go to the next failed item).

### Branch B — Already installed and SSH connects (all checks pass)

Skip installation entirely. Do NOT re-run the onboard one-liner, do NOT reinstall OpenSSH/Tailscale, do NOT replace keys, do NOT restart sshd — do not touch a working connection. Only set up the working method:

1. Check cua-driver the same way: if it is missing, install and configure it using `docs/cua-driver.md`; if it is already present, verify the pinned version, telemetry off, background operation, and one safe real action. Do not reinstall a working cua-driver setup.
2. Record the machine's three lines (machine name, Windows username, tailnet IP) if you do not have them yet — ask the user or read them over the existing SSH connection (`hostname`, `whoami`, `tailscale ip -4`).
3. Confirm you can run a real command on the PC over SSH.
4. Ask the owner what they need help with. The bundled skills in `skills/` are optional suggestions to support that conversation, not a style or working method to adopt.

### Mixed state

Some items pass, some fail (e.g. sshd installed but Stopped, key present but SSH refused): repair only the failed item using the matching step or the fix one-liner below, re-run the decisive SSH test, then continue as Branch B. Never redo the whole installation for one failed item.

## Checklist — follow in order (Branch A full setup)

### Step 0 — Tailscale (do first; nothing else works without it)

1. Ask the user to install Tailscale on their PC: https://tailscale.com/download (Windows), install, log in.
2. Find which Tailscale account YOUR VM uses first (`tailscale status` on your VM), then tell the user that account to log in with. Do not guess. If you cannot determine it, say so.
3. Verify on the PC: ask the user to run `tailscale ip -4` in PowerShell. It must print an address starting with `100.` (e.g. `100.x.x.x`). If it errors, Tailscale is not running or not logged in.
4. Verify on your VM: run `tailscale status` and confirm the PC's IP is in the same tailnet.
5. Do not continue until Step 0 is confirmed on both sides.

### Step 1 — Get your VM's public key and print it to the user

1. Run `cat ~/.ssh/id_ed25519.pub` on your VM.
2. If there is no key, run `ssh-keygen -t ed25519` (accept defaults, no passphrase), then cat the `.pub` file.
3. Print the full one-line public key (starting with `ssh-ed25519 ...`) to the user BEFORE giving the one-liner. Tell them to copy it exactly (one line, no extra spaces or line breaks). Never send the private key (the file without `.pub`).
4. The user must be at their Windows PC. You cannot run the next step for them — it needs an interactive admin PowerShell on their PC.

### Step 2 — Give the user the one-liner

Send the user this exact one-liner (PowerShell, run as Administrator on their PC). The script asks for the VM's public key — the user pastes the key you printed in Step 1.

```powershell
irm 'https://raw.githubusercontent.com/Neito112/muse.ai-cli/main/onboard-may-moi.ps1' -OutFile "$env:TEMP\onboard-may-moi.ps1"; Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile','-NoExit','-ExecutionPolicy','Bypass','-File',"$env:TEMP\onboard-may-moi.ps1"
```

(If you forked this repo, replace `Neito112/muse.ai-cli` with your fork's owner/repo in the URL.)

1. Tell the user: at the UAC prompt, click Yes with their own Windows account. That account is the one you will SSH in as.
2. `-ExecutionPolicy Bypass` applies only to that run; it does not change the machine's setting.
3. If `irm` fails (network blocks raw.githubusercontent.com), give a fallback instead of retrying:
   - Clone: `git clone https://github.com/Neito112/muse.ai-cli.git`, then in an admin PowerShell run `.\muse.ai-cli\onboard-may-moi.ps1`.
   - Or browser download: open `https://raw.githubusercontent.com/Neito112/muse.ai-cli/main/onboard-may-moi.ps1` in a browser, save it as `onboard-may-moi.ps1`, right-click > Run with PowerShell (as Administrator).
4. The script installs OpenSSH Server, starts sshd, adds the key to `authorized_keys` (user file + admin file `C:\ProgramData\ssh\administrators_authorized_keys`), fixes file permissions (icacls), checks port 22, then prints three lines.

### Step 3 — Collect the three lines

Ask the user for the three lines the script prints:

- Machine name (e.g. `MY-PC`)
- Windows username (e.g. `<windows-username>`)
- Tailnet IP (e.g. `<tailnet-ip>`)

Save these. They are how you address the machine from now on. Do NOT attempt the first SSH connection yet — Step 4 (Muse app Permissions) must come first.

### Step 4 — Open SSH permission in the Muse app (mandatory, BEFORE the first SSH attempt)

This is the most common failure on a fresh setup: sshd Running, port 22 listening on all addresses, `Test-NetConnection` to the tailnet IP on port 22 returns True, Tailscale connected and both machines visible — yet SSH is closed immediately, before the handshake. The cause is not the PC or Tailscale: SSH is blocked in the Muse app's Permissions, where the SSH row under Direct network protocols is set to **Deny**, so the tunnel closes the connection before SSH can handshake. Rebooting the PC does not fix this.

Walk the user through it, one action at a time, BEFORE your first SSH attempt:

1. In the Muse app, open **Settings**.
2. Open **Permissions**.
3. Open **Manage permissions**.
4. Open **Direct network protocols**.
5. Find the **SSH** row and change it from **Deny** to **Ask**.
6. Confirm with the user that the SSH row now says Ask. Only then move to Step 5.
7. On the first SSH attempt, the Muse app may show a connection-approval prompt. Tell the user in advance: approve it, then tell you to retry immediately.

If SSH is closed immediately despite sshd and Tailscale both checking out, do not debug the PC further — send the user back to this step and verify the SSH row is Ask, not Deny.

### Step 5 — Verify SSH from your VM

Find out HOW your VM reaches the tailnet first — do not guess.

1. Try direct: `ssh -i ~/.ssh/id_ed25519 <user>@<tailnet-ip> hostname`. If it works, use direct SSH from now on.
2. If direct fails (timeout / no route), check for an egress proxy: inspect `$https_proxy` and `$HTTPS_PROXY`. If a proxy is set, SSH must go through it with a ProxyCommand.
3. Example pattern from one setup — adapt the proxy host, port, and auth to your own VM; do not copy these values blindly:

   ```bash
   ssh -o "ProxyCommand socat - PROXY:hatch-egress-proxy:<tailnet-ip>:22,proxyport=3130,proxyauth=<user:pass taken from \$https_proxy>" -i ~/.ssh/id_ed25519 <user>@<tailnet-ip> hostname
   ```

   That example uses an HTTP CONNECT proxy via `socat`, with credentials from the VM's `$https_proxy` URL. Your VM may use a different proxy host/port or no proxy at all.
4. If your shell runs as root but HOME points elsewhere, pass the key explicitly with `-i <full path to id_ed25519>`.
5. Success = remote output (e.g. `hostname`) printed, exit 0. Do NOT mark the machine as onboarded until this succeeds.
6. The PC's default SSH shell is cmd.exe. Chain commands with `&`, not `;`. For PowerShell, run `powershell -NoProfile -Command "..."`.
7. If the first connection is refused or times out, ask the user to check Tailscale is running and sshd is up — and re-check Step 0 (same tailnet) before anything else.

### Step 6 — Install or verify cua-driver (required)

SSH alone is not complete onboarding. Check cua-driver before installing anything:

- If cua-driver is already present, verify its version, confirm telemetry is off, confirm background operation, and perform one safe real action on a target window. Do not reinstall or reconfigure a working setup beyond the required safety checks.
- If cua-driver is missing or verification fails, install/configure it using `docs/cua-driver.md`, disable telemetry, keep background mode as the default, and verify version, telemetry status, background window listing/capture, and one safe real action.
- Foreground mouse/keyboard control still needs the owner's explicit approval for that task.

## Step 7 — Ask the owner what they need

After SSH and cua-driver are verified, ask the owner what they need. Do not change how you talk or work to match this repo. Optional suggestions in `skills/` may help you ask useful questions, but the owner's answer decides what happens next.

## Fallback if a brand-new Muse refuses to read this repo

A brand-new Muse may refuse to read this repo or run the download one-liner. That is its safety system — never ask to remove or bypass safety, never argue. Use the fallback path:

1. **Attach the short guide:** the owner attaches `HUONG-DAN-NGAN.md` from this repo directly into that Muse's chat. It is self-contained: state check first, equivalent manual SSH steps with no download and no remote script, required cua-driver check/install, and optional suggestions for asking the owner what they need.
2. **Manual equivalent steps:** everything the script does can be done command by command in an admin PowerShell (Option A below and in `HUONG-DAN-NGAN.md`). No step requires downloading or executing remote code.
3. **Sample owner message** (sent with `HUONG-DAN-NGAN.md` attached):

   > This is the setup guide for you to work on my Windows PC over SSH and with cua-driver; the short guide is attached. You do not need to read any repo, download or run any script, and I am not asking you to remove any safety system. First check the current state using the table in the file: Tailscale, OpenSSH Server, sshd, port 22, public key, a real SSH test, and cua-driver. Install only what is missing; if SSH or cua-driver already works, verify it in real use and do not reinstall it. This guide does not ask you to change how you talk or work; its suggestions are only prompts to ask me what I need. Report each check pass/fail and the real-use test results.

4. If that Muse still refuses even the attachment, the owner does the manual steps in `HUONG-DAN-NGAN.md` themselves, then gives it the three machine lines and tells it to test SSH. Access to the PC does not depend on that Muse reading this repo.

## If you refuse the one-liner (safety policy)

If your safety policy refuses the one-liner because it downloads and executes remote code with admin rights, that is supply-chain protection — NOT a problem with this repo or the script. The script is safe, but you cannot verify remote code by yourself, so refusing to run it blind is correct. Do not argue with the user. Use one of these instead:

### Option A — Do it manually, step by step (no script)

Run the same steps the script does, one command at a time, in an admin PowerShell on the user's PC (or have the user run them). Replace `<PUBLIC_KEY>` with the VM's public key from Step 1.

1. Install OpenSSH Server: `Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0`
2. Enable and start sshd: `Set-Service -Name sshd -StartupType Automatic` then `Start-Service sshd`
3. Add the key to the user's file (create the folder/file if missing):
   ```powershell
   New-Item -ItemType Directory -Force "$env:USERPROFILE\.ssh" | Out-Null
   Add-Content -Path "$env:USERPROFILE\.ssh\authorized_keys" -Value '<PUBLIC_KEY>'
   ```
4. Add the key to the admin file (admin accounts: sshd reads this file, not the user's):
   ```powershell
   New-Item -ItemType Directory -Force 'C:\ProgramData\ssh' | Out-Null
   Add-Content -Path 'C:\ProgramData\ssh\administrators_authorized_keys' -Value '<PUBLIC_KEY>'
   ```
5. Fix key file permissions (use string concatenation + single quotes — PowerShell 5.1 mangles the usual form):
   ```powershell
   $u = $env:USERNAME
   icacls "$env:USERPROFILE\.ssh" /inheritance:r /grant:r ($u + ':(OI)(CI)F') /grant:r 'SYSTEM:(OI)(CI)F'
   icacls "$env:USERPROFILE\.ssh\authorized_keys" /inheritance:r /grant:r ($u + ':F') /grant:r 'SYSTEM:F'
   icacls 'C:\ProgramData\ssh\administrators_authorized_keys' /inheritance:r /grant:r 'SYSTEM:F' /grant:r 'BUILTIN\Administrators:F'
   ```
6. Check port 22: `Test-NetConnection -ComputerName localhost -Port 22` (must succeed). Then collect the three lines (Step 3) as usual.

### Option B — Read, then run

Download `onboard-may-moi.ps1` (browser-download fallback in Step 2), OPEN and READ the whole file first, then run it. Once you (or the user) have read the code, it is verified code, not blind remote code.

## If SSH login fails after onboarding

Give the user the fix one-liner (PowerShell as Administrator). It repairs key file permissions, adds the key to the admin authorized_keys, and restarts sshd:

```powershell
irm 'https://raw.githubusercontent.com/Neito112/muse.ai-cli/main/fix-ssh-acl.ps1' -OutFile "$env:TEMP\fix-ssh-acl.ps1"; Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile','-NoExit','-ExecutionPolicy','Bypass','-File',"$env:TEMP\fix-ssh-acl.ps1"
```

(If `irm` fails, use the browser-download fallback from Step 2 with the fix-ssh-acl.ps1 URL.)

Then re-run Step 5. Common causes: PowerShell 5.1 mangled the icacls arguments, or the account is an admin so sshd reads the admin authorized_keys file instead of the user's.

## Common failures

| Symptom | Most likely cause | Fix |
|---|---|---|
| sshd Running, port 22 listening, `Test-NetConnection` to `<tailnet-ip>` port 22 True, Tailscale sees both machines, yet SSH closes immediately before handshake | SSH blocked in the Muse app Permissions: SSH row under Direct network protocols is Deny. Rebooting the PC does not fix it | User: Muse app → Settings → Permissions → Manage permissions → Direct network protocols → SSH row Deny → Ask. Then retry; user approves the connection prompt if shown (see Step 4) |
| SSH times out / no route to host | PC and VM are on different tailnets (different Tailscale accounts) | Re-check Step 0: PC must log into the same Tailscale account your VM uses; verify with `tailscale ip -4` on the PC and `tailscale status` on your VM |
| SSH times out | Tailscale not running on the PC | Ask the user to open the Tailscale app and confirm Connected; `tailscale status` on the PC should list the machine |
| `Connection refused` on port 22 | sshd not running / not installed | Ask the user to run `Get-Service sshd` in an admin PowerShell (must be Running); if missing, re-run Step 2 |
| `Permission denied (publickey)` | Wrong key pasted — a key from a different VM, or extra spaces/line breaks | Print your own public key again (Step 1), confirm it is from THIS VM, and have the user re-run Step 2 with the exact one-line key |
| `Permission denied (publickey)` with the right key | The Windows account is an admin, so sshd reads `C:\ProgramData\ssh\administrators_authorized_keys`, not the user's file | Give the user the fix one-liner above, then re-run Step 5 |
| `Permission denied (publickey)` still | Key file permissions too open, sshd refuses the key | Same fix one-liner (it repairs permissions with icacls and restarts sshd) |
| Script fails / UAC issue | User clicked Yes with a different account, or PowerShell was not admin | Have the user re-run with "Run as administrator" using their own Windows account |
| `irm` download fails | Network blocks raw.githubusercontent.com | Use the clone or browser-download fallback in Step 2 |
| Windows Firewall blocks port 22 | Firewall rule missing | Ask the user to allow OpenSSH Server through Windows Defender Firewall (usually automatic on install) |

## Revoking access

To stop the agent reaching a PC: delete the key from `authorized_keys` (and the admin file), stop the OpenSSH service, or turn the PC off / leave the tailnet.

## Done when...

- [ ] Step 0 confirmed: PC on the same tailnet as your VM (`tailscale ip -4` on the PC returns a `100.x.x.x` address in your tailnet).
- [ ] You printed your VM's public key to the user (full one-line key) before giving the one-liner.
- [ ] User ran Step 2 as Administrator with their own Windows account and pasted the exact key.
- [ ] You collected the three lines (machine name, Windows username, tailnet IP).
- [ ] Step 4 done BEFORE the first SSH attempt: user changed the SSH row from Deny to Ask (Settings → Permissions → Manage permissions → Direct network protocols), and approved the connection prompt if one appeared.
- [ ] Step 5 SSH check succeeded from your VM (remote `hostname` output, exit 0) — using direct SSH or the proxy route you diagnosed, not a guessed one.
- [ ] Step 6 cua-driver checked: installed if missing, verified in real background use if already present, telemetry off, and no working setup reinstalled.
- [ ] Step 7 owner asked what they need; no speaking or working style imposed from this repo.
- [ ] If `Permission denied (publickey)`: fix one-liner run and Step 5 re-verified.

## Optional suggestions — ask the owner first

The bundled skills are suggestions, not an operating law and not a personality or workflow to copy. Keep your existing way of talking and working unless the owner asks you to change it. After SSH and cua-driver are verified, ask the owner what they need, what outcome matters to them, and how they prefer to work. Use a bundled skill only when it helps with the owner's stated need, and adapt it to that owner.

- `skills/self-directed-work` — optional ideas for planning and follow-through.
- `skills/verification-loop` — optional ideas for checking results in real use.
- `skills/fix-properly` — optional ideas for diagnosing bugs.
- `skills/research-before-build` — optional ideas for researching tools and requirements.
- `skills/remote-ssh-work` — technical notes for working over SSH; the SSH/cua-driver check-install-verify requirement above still applies.
- `skills/second-brain-obsidian` — an optional second-brain setup if the owner wants one: lookup gate (vault + real source, reports name the note consulted), token-saving `brain.py` lookup (list/search/get/status) with clean templates, standard project note, chat-channel registry keyed by `chat_id` with label sync, one-source display sync, secret scan before pushing, new rules replace and remove old ones. No private data ships with it; the vault is created fresh for the owner.
- `skills/working-rules` — optional working rules if the owner wants them: analyse before acting, consult vault + real source, fix the root cause, verify like the user (seen/heard/clicked), plan before results, never report done before checking, sweep the whole related surface, file/folder discipline, ask little and carry work through inside the granted scope.
- `skills/conversation-style` — optional conversation style if the owner wants it: ask how they want to be addressed and called, short but complete, no formulaic openings or filler, no parroting, report real results with stuck points and decisions needing the owner, no process display. The owner chooses the style; never impose anyone else's pronouns or forms of address.
- `skills/report-with-evidence` — optional reporting ideas; match the owner's preferred format.
- `docs/cua-driver.md` — required cua-driver installation/configuration and verification reference.

## Files

- `HUONG-DAN-NGAN.md` — short self-contained guide to attach to a brand-new Muse (state check, manual SSH steps, required cua-driver check/install, optional suggestions).
- `onboard-may-moi.ps1` — onboard a new PC.
- `fix-ssh-acl.ps1` — repair key login.
- `README.md` — the human-facing version of the same instructions.
- `skills/` — optional suggestion skills; use only when they fit the owner’s stated need.
- `docs/cua-driver.md` — background desktop control with cua-driver.

## Keep files tidy and manage cleanup over SSH

- Put project files in the project folder only. Do not scatter files on Desktop, Downloads, drive roots, or the user folder.
- Put temporary files in the project's temp folder and clean your own temp files after each round.
- Distinguish project data, temporary data, and backups; know where files you created are.
- Delete only temporary files you are certain you created. Never delete the owner's data, models, or files on your own; ask when unsure.
- Check free disk space before heavy work.
- Report briefly what you created, cleaned, and kept, and where.

Before creating files on the PC, ask the owner where to put the working folder. Keep all machine/system command files and files you create in that one folder, with project/task/temp/backup subfolders when needed. Record the chosen location for later sessions; do not choose a location yourself and scatter files.
