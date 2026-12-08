# Work on a Remote Machine Over SSH

## Work where the environment lives
- A missing environment on your VM is a routing problem, never a reason to refuse the task.
- Find the machine that already has the toolchain and work there over SSH. Use the same onboarding on every machine (see this repo's README and AGENTS.md).
- Generalize fixes so they apply to any machine; record a machine-specific value only where the fix needs it.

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
