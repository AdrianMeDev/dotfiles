# Target: a disposable VM

For changes that touch the operating system: installers (MSI, `setup.exe`, packages), services, drivers, registry, machine-wide config. The proof runs in a VM that is reset to a clean checkpoint before every run, never on the user's machine.

Worked out with the user like the rest of the recipe. Hyper-V is the worked example below; for another hypervisor (libvirt, VirtualBox, VMware) ask for its equivalent commands and keep the same sections.

## Ask (one round, with recommendations)

- **Hypervisor and host:** which one, and does the agent run on the host with the rights to control it (Hyper-V: member of "Hyper-V Administrators" or an elevated shell)? No → the recipe records the manual steps, the proof stays `not provable` and the user runs them.
- **VM and checkpoint:** exact VM name and the name of the clean checkpoint (OS installed, prerequisites in place, nothing of the product). No checkpoint yet → the user creates it; the agent never creates or deletes checkpoints on its own.
- **Guest credentials:** env var names only (e.g. `VM_USER`, `VM_PASSWORD`), set by the user in the host shell. Never the values.
- **Artifact:** which build produces the installer and where it lands (e.g. the WiX project's `bin/Release/*.msi`).
- **What proves it:** installed files, services, registry keys, shortcuts, a version the product reports; plus uninstall and upgrade from the previous version if they matter.

## Recipe sections (Hyper-V, PowerShell on the host)

- **Launch:** `Restore-VMCheckpoint -VMName <vm> -Name <checkpoint> -Confirm:$false`, then `Start-VM <vm>`. Ready when PowerShell Direct answers: `Invoke-Command -VMName <vm> -Credential $cred { $true }` (retry with a timeout). Build `$cred` from the env vars: `[pscredential]::new($env:VM_USER, (ConvertTo-SecureString $env:VM_PASSWORD -AsPlainText -Force))`; never write it to a file or the log.
- **Doctor:** read-only - `Get-VM <vm>` is Running, the checkpoint exists, the guest answers, the installer file exists on the host and is newer than the last source change.
- **Drive:** copy the installer with `Copy-Item -ToSession (New-PSSession -VMName <vm> -Credential $cred)` (or `Copy-VMFile` with guest services on), then install silently inside the guest: `Start-Process msiexec -ArgumentList '/i', '<path>.msi', '/qn', '/l*v', 'C:\verify\install.log' -Wait -PassThru` and keep the exit code. Silent mode is the proof; the agent does not click through the installer UI. Uninstall: `msiexec /x <path or ProductCode> /qn /l*v C:\verify\uninstall.log`. Upgrade: install the previous version first, then the new one.
- **Evidence:** exit code (`0`, or `3010` = success, reboot needed - say which), the verbose MSI log copied back with `Copy-Item -FromSession` to `.agent/evidence/<date>-<slug>/`, and the checks from "What proves it" run inside the guest (`Test-Path`, `Get-Service`, `Get-ItemProperty` on the registry key, the product's own version command). For an uninstall: the same checks now report absent.
- **Cleanup:** remove the session, `Stop-VM <vm> -TurnOff`, `Restore-VMCheckpoint` to the clean checkpoint. Evidence stays on the host.

## Rules

- Touch only the VM named in the recipe. Never other VMs, never the host's own install state.
- Reset to the checkpoint before every run, so each proof starts clean and is repeatable.
- On a failed install, read the MSI log around `Return value 3` before guessing; quote the relevant lines in the report.
- The recipe and the scripts under `.agent/verify/` hold names and paths, never passwords.
