# Work on a Remote Machine Over SSH

> Optional suggestion only. Do not change your speaking or working style to match this file. Ask the owner what they need first, use only the parts that fit that need, and adapt them to the owner.

## Work where the environment lives
- A missing environment on your VM may be a routing problem; check whether an authorized remote machine has the needed toolchain.
- Find the machine that already has the toolchain and work there over SSH. Use the same onboarding on every machine (see this repo's README and AGENTS.md).
- Generalize fixes so they apply to any machine; record a machine-specific value only where the fix needs it.

## Check state first, then branch
- Before installing anything, check: Tailscale connected (`tailscale ip -4` on the PC, `tailscale status` on your VM), OpenSSH Server Installed, sshd Running/Automatic, port 22 listening, your public key present in the authorized_keys file sshd reads, and the decisive test — SSH from your VM runs `hostname` with exit 0.
- Never connected / any check fails: full setup in order, fixing only the failed items; do not reinstall items that already pass.
- Already installed and SSH connects: skip installation entirely — no onboard script, no reinstall, no key replacement, no sshd restart. Check cua-driver next: install it if missing, verify real background use if present, and do not reinstall a working setup. Record the machine's three lines, confirm a real SSH command runs, then ask the owner what they need.
- Mixed state: repair only the failed item, re-run the SSH test, then continue as already-connected. Never redo the whole installation for one failed item, and never break a working connection.

## Onboard the same way every time
- OpenSSH Server running on the machine plus your VM's public key in its authorized_keys. Ask for the user's own VM public key at runtime; never hardcode a key.
- Pass the identity file explicitly with every SSH command; never rely on default key lookup (your shell may look in a different home than where the key lives).
- On Windows, an admin account's key is read from C:\ProgramData\ssh\administrators_authorized_keys, not the user profile file. PowerShell 5.1 mangles hand-written icacls grant syntax; use the repair script in this repo.
- Confirm login with a harmless command (hostname) and confirm the toolchain exists before starting real work.

## Ask the path and stay inside it
- Ask the user for the target path before creating files or starting a build on their machine. Approval covers that folder only.
- Never pick a location unilaterally, even when a sensible default exists.

## Verify before reporting
- Test on the machine that has the environment; say plainly which checks passed.
- If a machine is asleep or offline, say so and stop there. Never claim work is done on a machine you could not reach.
- Check CPU, RAM, disk, and heavy jobs already running before starting heavy work. Never stack heavy jobs.

## Keep files tidy and manage cleanup
- Project files stay in the project folder; never scatter them on Desktop, Downloads, drive roots, or the user folder.
- Temporary files go in the project's temp folder; clean your own temp files after each round.
- Distinguish project, temporary, and backup data; know where your files are.
- Delete only temp files you are certain you created. Never delete owner data, models, or files without asking.
- Check free disk space before heavy work. Report created, cleaned, and kept files with locations.

Before creating files on the PC, ask the owner where to put the working folder. Keep all machine/system command files and files you create in that one folder, with project/task/temp/backup subfolders when needed. Record the chosen location for later sessions.
