# LINUX FOR AI — OPERATIONS SOP

Document ID: MJD-TC-20261205-AG03-LESSON11-LINUX-FOR-AI-096
Version: 1.0.0
Owner: L0
Planner: AG-03
Executor: AG-07
Governance: DOLA / AG-02

Status: PROPOSAL_PENDING_REVIEW

## 1. Purpose

This SOP standardizes Linux operations for AI engineering workloads.
It covers filesystem, permissions, APT, process, systemd, disk, GPU, SSH, rsync, tmux, WSL2, and macOS/Linux compatibility.
The primary operational target is Ubuntu on a remote GPU host. PC-i5 remains the local SSOT and orchestration machine.

## 2. Operating Platform Contract

| Environment | Primary shell | Primary responsibility |
|---|---|---|
| PC-i5 Windows | PowerShell 7 | Local orchestration and repository control |
| PC-i5 WSL2 | Bash / Ubuntu-24.04 | Linux command compatibility and local testing |
| Cloud GPU | Bash / Ubuntu | Training, GPU monitoring and remote runtime |
| macOS | zsh | Local developer workstation |

Do not assume commands are portable across shells.

## 3. Linux Filesystem Layout

| Path | Purpose | Operational guidance |
|---|---|---|
| / | Filesystem root | Do not perform broad recursive cleanup |
| /home | User directories | Normal project and workspace location |
| /tmp | Temporary files | Contents may be cleared |
| /usr | System programs and libraries | Do not modify manually |
| /etc | System configuration | Changes require authorization |
| /var/log | System and service logs | Read selectively |
| /mnt | Mounted filesystems | Includes Windows drives in WSL2 |
| /media | Removable and mounted media | Inspect before using |
| /proc | Virtual process/kernel information | Runtime interface |
| /sys | Virtual device/kernel information | Runtime interface |

Bash:

```bash
pwd
ls -la
cd ~
```

PowerShell 7:

```powershell
Get-Location
Get-ChildItem -Force
Set-Location $HOME
```

WSL2:

```bash
wsl.exe --list --verbose
wsl.exe -d Ubuntu-24.04 -- pwd
```

## 4. Essential File Operations

```bash
mkdir -p a/b/c
cp -r src/ src-backup/
mv old.txt new.txt
rm file.txt
```

PowerShell 7:

```powershell
New-Item -ItemType Directory -Path .\a\b\c
Copy-Item -LiteralPath .\src -Destination .\src-backup -Recurse
Move-Item -LiteralPath .\old.txt -Destination .\new.txt
Remove-Item -LiteralPath .\file.txt
```

Recursive deletion is high risk. Documentation only:

```bash
rm -rf -- <VERIFIED_ABSOLUTE_PATH>
```

Before authorized recursive deletion: resolve exact absolute path, confirm allowlist root, check mount/symlink, check contents, verify protected surfaces, confirm with human authority, preserve recoverable backup. Never embed unrestricted rm -rf in unattended agent scripts.

## 5. Reading and Searching Files

```bash
cat file.txt
head -20 file.txt
tail -f log.txt
grep -ri "learning_rate" .
find . -name "*.py"
```

```powershell
Get-Content -LiteralPath .\file.txt -Tail 20
Select-String -Path .\training.log -Pattern "error"
Get-ChildItem -Path . -Filter *.py -File -Recurse
```

## 6. Linux Permissions and Ownership

```bash
whoami
id
ls -l train.py
chmod +x train.sh
chmod 755 deploy.sh
chmod 644 config.yaml
```

Ownership change (may require sudo):

```bash
chown <AUTHORIZED_USER>:<AUTHORIZED_GROUP> file.txt
```

Windows ACL and POSIX mode bits are not interchangeable. Use WSL stat/ls -l for Linux permissions.
Do not automatically apply chmod/chown when Permission denied occurs; inspect user, owner, group, parent, mount type first.

## 7. User Privilege and sudo

```bash
sudo <AUTHORIZED_COMMAND>
```

sudo su opens a root shell; use sparingly. Never run every AI training or file operation as root.

## 8. APT Package Management

Read-only inventory:

```bash
apt list --installed
apt-cache policy git
```

Installation example (requires separate authorization):

```bash
sudo apt update
sudo apt install -y build-essential git curl wget tmux htop unzip python3-venv
```

Do not run installation automatically from linux_gpu_box_preflight.sh.

## 9. Process Tree and Signal Lifecycle

Process tree:

```text
systemd / init (PID 1)
   |
   +---- sshd
            |
            +---- bash
                     |
                     +---- python train.py
                              |
                              +---- child workers
```

```bash
ps aux
ps -eo pid,ppid,comm,args
```

| Signal | Meaning | Operational policy |
|---|---|---|
| SIGINT | Interrupt | Commonly sent by Ctrl+C |
| SIGTERM | Graceful termination request | Preferred signal |
| SIGKILL | Forced termination | Last resort only |

Graceful stop:

```bash
kill -TERM <VERIFIED_PID>
```

Documentation only for SIGKILL:

```bash
kill -9 <VERIFIED_PID>
```

Before SIGKILL: verify PID and parent, verify command identity, confirm ownership, try SIGTERM first, check PID reuse, obtain explicit human confirmation. Never kill all Python processes with a broad wildcard.

## 10. systemd Service Operations

```bash
systemctl status <AUTHORIZED_SERVICE>
sudo systemctl start <AUTHORIZED_SERVICE>
sudo systemctl stop <AUTHORIZED_SERVICE>
sudo systemctl restart <AUTHORIZED_SERVICE>
sudo systemctl enable <AUTHORIZED_SERVICE>
```

Check WSL2 service-manager availability:

```bash
ps -p 1 -o pid,comm,args
systemctl is-system-running
```

## 11. Disk and Cache Monitoring

```bash
df -h
df -h /home
du -sh ~/.cache
du -h --max-depth=1 / 2>/dev/null | sort -hr | head -20
pip cache dir
pip cache info
```

Cache cleanup (destructive; separate authorization required):

```bash
pip cache purge
sudo apt clean
```

Never delete training checkpoints solely because disk usage is high.

## 12. GPU Monitoring

```bash
nvidia-smi
watch -n1 nvidia-smi
nvidia-smi --query-compute-apps=pid,name,used_memory --format=csv
```

Missing nvidia-smi can mean no NVIDIA GPU, missing driver, missing container toolkit, or absent PATH. It does not automatically indicate a Python runtime failure.

## 13. Networking and Downloads

```bash
curl -s https://example.com/health
curl -s https://example.com/health | python3 -m json.tool
wget https://example.com/approved-file.tar.gz
```

Downloads require approved source, license/usage checks, storage assessment, integrity verification, and defined destination.

## 14. SSH Remote Access

```bash
ssh ubuntu@203.0.113.50
```

203.0.113.50 is an RFC 5737 TEST-NET documentation placeholder; not a real GPU host endpoint.

Port forwarding:

```bash
ssh -L 8888:localhost:8888 ubuntu@203.0.113.50
```

Private keys must remain outside Git.

## 15. SCP and rsync Transfer

```bash
scp ./approved-file.txt ubuntu@203.0.113.50:~/incoming/
scp -r ./approved-directory/ ubuntu@203.0.113.50:~/incoming/
```

Preview first:

```bash
rsync -avzn --progress ./approved-data/ ubuntu@203.0.113.50:~/incoming/approved-data/
```

After review and explicit confirmation:

```bash
rsync -avz --progress ./approved-data/ ubuntu@203.0.113.50:~/incoming/approved-data/
```

Do not add --delete to the standard transfer command. Verify file count, size, and selected SHA-256 after transfer.

## 16. tmux Persistent Sessions

```bash
tmux new -s training
tmux ls
tmux attach -t training
```

Detach: Ctrl+B then D. Vertical split: Ctrl+B then %. Horizontal split: Ctrl+B then ".

Example panes: python train.py | watch -n1 nvidia-smi | tail -f logs/train.log.
tmux preserves the session after detach; it does not restart crashed processes.

## 17. WSL2 for Windows Users

```bash
wsl.exe --list --verbose
wsl.exe --status
wsl.exe -d Ubuntu-24.04
```

Windows drive access inside Ubuntu: /mnt/c/ (or /mnt/d/ for D: drive).

For standard WSL2 GPU passthrough: install and maintain the NVIDIA driver on Windows, use the supported WSL2 CUDA interface, run nvidia-smi inside WSL2. Do not install a separate Linux NVIDIA kernel driver inside standard WSL2 GPU passthrough configuration.

## 18. macOS-to-Linux Compatibility Matrix

| Topic | macOS | Linux | Notes |
|---|---|---|---|
| Package manager | brew | apt | Package names can differ |
| Open file | open | xdg-open | Remote GPU hosts may be headless |
| Clipboard | pbcopy, pbpaste | No default SSH clipboard | Clipboard forwarding is separate |
| User shell config | ~/.zshrc | ~/.bashrc | Depends on shell |
| Binary paths | /opt/homebrew/, /usr/local/bin/ | /usr/bin/, /usr/local/bin/ | Inspect PATH |
| In-place sed | sed -i \u0027\u0027 | sed -i | GNU/BSD syntax differs |
| Filename case | Often case-insensitive | Usually case-sensitive | Model.py vs model.py |
| Line endings | LF | LF | Windows files may use CRLF |

Inspect line endings with `file script.sh`. `dos2unix script.sh` is optional; do not run against a whole repository without backup, scope review, and explicit approval.

## 19. DOLA C1-C8 — Operational Security Mapping

Proposed operational mapping for this Lesson 11 module. Does not replace canonical DOLA C1-C8 text or amend MJD-DC-S-03.

| Control | Proposed operational enforcement |
|---|---|
| C1 — Identity | Verify host, OS, effective user, PID and remote endpoint |
| C2 — Least privilege | Regular user by default; explicit sudo for approved operations |
| C3 — Protected surfaces | No access to NODE-05, vaults, .env, *.key, SSH private keys, frozen Rclone remotes |
| C4 — Destructive action containment | rm -rf, kill -9, cache cleanup, service changes need verification and human approval |
| C5 — Transfer boundary | Allowlisted source root, TEST-NET examples, rsync dry-run, explicit confirmation |
| C6 — Network and credential safety | No private key or password in Git; preserve SSH host verification; no broad env dumps |
| C7 — Evidence integrity | Record actual hashes and outputs; never rewrite or truncate L6 |
| C8 — Authority and governance | Execution Change Order, GATE_04, DOLA review, L0 authorization |

If canonical DOLA control text differs, the canonical governance document prevails.

## 20. Verification Exercises

1. Filesystem navigation in WSL2 or authorized Linux host.
2. Inspect script permissions with ls -l; explain Permission denied without unauthorized chmod.
3. tmux session create, detach, verify, reattach.
4. df -h and du -sh ~/.cache without deletion.
5. rsync dry-run on non-sensitive file, review, confirm, verify destination.

## 21. Knowledge Check

1. ~ is the current user home directory.
2. sudo runs a command with administrator/root privileges.
3. chmod +x adds executable permission.
4. du -h --max-depth=1 / | sort -hr | head -20 identifies large directories.
5. macOS sed -i commonly requires an empty suffix argument (sed -i \u0027\u0027); GNU/Linux sed -i does not.

## 22. Acceptance Criteria

- Host identity and OS release inspectable.
- /home and /tmp permissions reported.
- Core utility availability inventoried without installation.
- GPU inspection available where NVIDIA tooling exists.
- Python process metadata displayed without raw arguments.
- Disk and cache footprint reported.
- CRLF scan runs within explicit scope.
- rsync preview uses -avzn.
- Live transfer requires explicit TRANSFER confirmation.
- Helper blocks forbidden paths.
- Linux and PowerShell/WSL2 command equivalents documented.
- Destructive commands have explicit safety restrictions.
- No sensitive identifiers or secrets in templates.

Configuration presence does not prove successful operation on a particular Cloud GPU host.

## 23. Governance and Evidence

Task ID: MJD-TC-20261205-AG03-LESSON11-LINUX-FOR-AI-096
Expected branch: feat/phase-00-linux-for-ai-096
Expected main baseline: fd5beee2d348c770c02f0485a7581a8e80c277cb
L6 latest supplied tail: 9067b93e99eb0e1acfaf15717689016350943ead891aea943f1ee7dae7f7a4d6
Task 091 reconciliation must be accepted by DOLA before new L6 event can be appended.

Required governance sequence: AG-07 Execution -> PR and CI -> GATE_04 Independent Audit -> DOLA Governance Review -> L0 Decision.
No direct main mutation. No automatic merge while main branch protection is absent.

## 24. Final Status

PROPOSAL_PENDING_REVIEW

Awaiting GATE_04 audit, DOLA reconciliation and L0 decision.
