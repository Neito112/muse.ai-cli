# AGENTS.md — muse.ai cli

This repo onboards a Windows PC so a Muse agent (running on a Linux VM) can work on that PC over SSH. Read this file when a user hands you this repo and asks you to set up remote access to their PC. It works for any Muse, any user, any Windows PC — nothing here is tied to one person or one machine.

## The idea (read this first)

The agent's VM usually lacks the toolchains the user has on their PC (Flutter, Android SDK, Blender, Node, ...). Instead of installing everything on the VM, the agent works ON the PC that has the environment, over SSH. Every PC gets the same two things:

1. OpenSSH Server running
2. The VM's SSH public key in the PC's `authorized_keys`

Once those two are in place, the agent runs commands on the PC via SSH and uses the PC's own toolchain. A new PC = run the same one-liner again.

## Step 0 — Tailscale (do this first — nothing else works without it)

The VM and the PC meet over Tailscale. Both must be logged into the SAME Tailscale account (same tailnet) — different accounts means the VM can never reach the PC.

1. Ask the user to install Tailscale on their Windows PC: download at https://tailscale.com/download (Windows), install, and log in.
2. Which account? Find out which Tailscale account YOUR VM uses — check it yourself first (e.g. `tailscale status` on your VM, or your own records of the tailnet), then tell the user the account name/email to log in with. Do not guess — if you cannot determine it, say so and ask the user to check with whoever set up your VM.
3. Verify on the PC side: ask the user to run `tailscale ip -4` in PowerShell. It must print an address starting with `100.` (e.g. `100.77.164.36`). If it errors or prints nothing, Tailscale is not running or not logged in — the user needs to open the Tailscale app and check its status.
4. Verify on your side: run `tailscale status` (or `tailscale ip -4`) on your VM and confirm the PC's IP appears in the same tailnet.

Do not proceed to Step 1 until Step 0 is confirmed on both sides — otherwise SSH will time out and you will not know why.

## What you (the agent) need before starting

- The VM's SSH **public** key. Get it with:
  `cat ~/.ssh/id_ed25519.pub`
  If there is no key yet, create one first:
  `ssh-keygen -t ed25519` (accept defaults, no passphrase), then cat the `.pub` file.
- **Print the public key to the user BEFORE giving the one-liner.** The user cannot run `cat` on your VM — the only way they get the key is from you. Send them the full one-line key (starting with `ssh-ed25519 ...`) in chat and tell them to copy it exactly (one line, no extra spaces or line breaks). Never send the private key (the file without `.pub`).
- The user must be at their Windows PC (or able to run a command there). They run the one-liner below in PowerShell as Administrator. You cannot run it for them — it needs an interactive admin PowerShell on their PC.
- The PC must be running Tailscale on the same tailnet (Step 0).

## Step 1 — Give the user the one-liner

Send the user this exact one-liner (PowerShell, run as Administrator on their PC). It downloads `onboard-may-moi.ps1` from this repo and runs it. The script will ask for the VM's public key — the user pastes the key you gave them.

```powershell
irm 'https://raw.githubusercontent.com/Neito112/muse.ai-cli/main/onboard-may-moi.ps1' -OutFile "$env:TEMP\onboard-may-moi.ps1"; Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile','-NoExit','-ExecutionPolicy','Bypass','-File',"$env:TEMP\onboard-may-moi.ps1"
```

(If you forked this repo, replace `Neito112/muse.ai-cli` with your fork's owner/repo in the URL.)

Tell the user: when Windows asks for admin rights (UAC), click Yes with their own Windows account — that account is the one you will SSH in as. `-ExecutionPolicy Bypass` applies only to that run; it does not change the machine's setting.

If `irm` fails (network blocks raw.githubusercontent.com), give the user a fallback instead of retrying the same command:

- Clone: `git clone https://github.com/Neito112/muse.ai-cli.git`, then in an admin PowerShell run `.\muse.ai-cli\onboard-may-moi.ps1`.
- Or browser download: open `https://raw.githubusercontent.com/Neito112/muse.ai-cli/main/onboard-may-moi.ps1` in a browser, save it as `onboard-may-moi.ps1`, right-click > Run with PowerShell (as Administrator).

What the script does on the PC: installs OpenSSH Server, starts sshd, adds the VM's public key to `authorized_keys` (both the user file and the admin file `C:\ProgramData\ssh\administrators_authorized_keys`), fixes the file permissions (icacls), checks port 22, then prints three lines.

## Step 2 — Collect the three lines

After the script finishes, ask the user for the three lines it prints:

- Machine name (e.g. `NEITO-HOME`)
- Windows username (e.g. `Neito`)
- Tailnet IP (e.g. `100.77.164.36`)

Save these — they are how you address the machine from now on.

## Step 3 — Verify SSH from your VM

SSH to the tailnet IP as that user, using the VM's private key. First find out HOW your VM reaches the tailnet — do not guess:

1. Try direct first: `ssh -i ~/.ssh/id_ed25519 <user>@<tailnet-ip> hostname`. If it works, your VM reaches the tailnet directly — use direct SSH from now on.
2. If direct fails (timeout / no route / connection refused at the network level), check whether your VM uses an egress proxy: inspect `$https_proxy` and `$HTTPS_PROXY` in your shell environment. If a proxy is set, SSH must go through it with a ProxyCommand.
3. Common pattern — EXAMPLE from one setup, adapt the proxy host, port, and auth to your own VM; do not copy these values blindly:

   ```bash
   ssh -o "ProxyCommand socat - PROXY:hatch-egress-proxy:<tailnet-ip>:22,proxyport=3130,proxyauth=<user:pass taken from \$https_proxy>" -i ~/.ssh/id_ed25519 <user>@<tailnet-ip> hostname
   ```

   In that example the proxy is an HTTP CONNECT proxy reached via `socat`, with the credentials taken from the `$https_proxy` URL of the VM (`hatch-egress-proxy` and port `3130` are that one setup's values). Your VM may use a different proxy host/port or no proxy at all — the diagnostic above (step 1, then step 2) tells you which case you are in.
4. If your shell runs as root but HOME points elsewhere, pass the key explicitly with `-i <full path to id_ed25519>` — never assume ssh finds the key on its own.

A successful check prints the remote machine's output (e.g. `hostname`) and exits 0. Do NOT mark the machine as onboarded until this succeeds.

Notes:

- The PC's default SSH shell is cmd.exe. Chain commands with `&`, not `;`. For PowerShell, invoke it explicitly: `powershell -NoProfile -Command "..."`.
- First connection to a new tailnet IP may need the user's approval (proxy/firewall). If the connection is refused or times out, ask the user to check that Tailscale is running and sshd is up — and re-check Step 0 (same tailnet) before anything else.

## Step 4 — Use the machine

Once verified, run work on the PC via SSH. The agent's VM stays the brain; the PC is the hands (its toolchain, its files). Prefer running builds/tests on the PC when the work needs its environment. Keep the VM's key out of chat and out of files — only the public key ever goes to the PC.

## If SSH login fails after onboarding

Give the user the fix one-liner (PowerShell as Administrator). It repairs the key file permissions, adds the key to the admin authorized_keys, and restarts sshd:

```powershell
irm 'https://raw.githubusercontent.com/Neito112/muse.ai-cli/main/fix-ssh-acl.ps1' -OutFile "$env:TEMP\fix-ssh-acl.ps1"; Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile','-NoExit','-ExecutionPolicy','Bypass','-File',"$env:TEMP\fix-ssh-acl.ps1"
```

(If `irm` fails, use the browser-download fallback from Step 1 with the fix-ssh-acl.ps1 URL.)

Then re-run Step 3. Common causes: PowerShell 5.1 mangled the icacls arguments (this script works around it), or the account is an admin so sshd reads the admin authorized_keys file instead of the user's.

## Common failures

| Symptom | Most likely cause | Fix |
|---|---|---|
| SSH times out / no route to host | PC and VM are on different tailnets (different Tailscale accounts) | Re-check Step 0: PC must log into the same Tailscale account your VM uses; verify with `tailscale ip -4` on the PC and `tailscale status` on your VM |
| SSH times out | Tailscale not running on the PC | Ask the user to open the Tailscale app and confirm Connected; `tailscale status` on the PC should list the machine |
| `Connection refused` on port 22 | sshd not running / not installed | Ask the user to run `Get-Service sshd` in an admin PowerShell (must be Running); if missing, re-run Step 1 |
| `Permission denied (publickey)` | Wrong key pasted — a key from a different VM, or the key was pasted with extra spaces/line breaks | Print your own public key again (see "What you need"), confirm it is from THIS VM, and have the user re-run Step 1 with the exact one-line key |
| `Permission denied (publickey)` with the right key | The Windows account is an admin, so sshd reads `C:\ProgramData\ssh\administrators_authorized_keys`, not the user's file | Give the user the fix one-liner above, then re-run Step 3 |
| `Permission denied (publickey)` still | Key file permissions too open, sshd refuses the key | Same fix one-liner (it repairs permissions with icacls and restarts sshd) |
| Script fails / UAC issue | User clicked Yes with a different account, or PowerShell was not admin | Have the user re-run with "Run as administrator" using their own Windows account |
| `irm` download fails | Network blocks raw.githubusercontent.com | Use the clone or browser-download fallback in Step 1 |
| Windows Firewall blocks port 22 | Firewall rule missing | Ask the user to allow OpenSSH Server through Windows Defender Firewall (usually automatic on install) |

## Revoking access

To stop the agent reaching a PC: delete the key from `authorized_keys` (and the admin file), stop the OpenSSH service, or turn the PC off / leave the tailnet.

## Checklist — done when...

- [ ] Step 0 confirmed: PC on the same tailnet as your VM (`tailscale ip -4` on the PC returns a `100.x.x.x` address in your tailnet).
- [ ] You printed your VM's public key to the user (full one-line key) before giving the one-liner.
- [ ] User ran Step 1 as Administrator with their own Windows account and pasted the exact key.
- [ ] You collected the three lines (machine name, Windows username, tailnet IP).
- [ ] Step 3 SSH check succeeded from your VM (remote `hostname` output, exit 0) — using direct SSH or the proxy route you diagnosed, not a guessed one.
- [ ] If `Permission denied (publickey)`: fix one-liner run and Step 3 re-verified.

## Files

- `onboard-may-moi.ps1` — onboard a new PC.
- `fix-ssh-acl.ps1` — repair key login.
- `README.md` — the human-facing version of the same instructions.
