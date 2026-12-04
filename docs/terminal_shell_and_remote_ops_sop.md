# TERMINAL & SHELL OPERATIONS SOP

Document ID: MJD-TC-20261204-AG03-LESSON10-TERMINAL-SHELL-095
Version: 1.0.0
Status: PROPOSAL_PENDING_REVIEW
Owner: L0 (Iswan Juman Pancoro, ST)
Planner: AG-03 (ChatGPT)
Executor: AG-07 (DeepSeek)
Governance: DOLA / AG-02

## 1. Purpose

Standardize terminal and shell operations for MICO-JDEQ AI engineering
across PC-i5 (Windows PowerShell 7), Linux cloud GPU (bash + tmux),
and macOS (zsh).

## 2. Scope and Governance

In scope: pipes, redirection, process control, tmux, monitoring, SSH,
scp, rsync, port forwarding, shell aliases.
Out of scope: NODE-05 access, vault access, broad process kill, secret dump.

## 3. Shell Concepts

### Redirection reference

| Operator | Meaning |
|---|---|
| `|` | Pipe stdout to next command |
| `>` | Redirect stdout to file (truncate) |
| `>>` | Append stdout to file |
| `2>` | Redirect stderr |
| `2>&1` | Merge stderr into stdout |
| `&` | Run in background |
| `nohup` | Protect from hangup on session exit |

Example (bash):

```bash
python train.py > training.log 2>&1 &
```

Example (PowerShell 7):

```powershell
python train.py *>&1 | Tee-Object -FilePath training.log
```

## 4. Process Control

### Process Persistence Comparison

| Method | Survives logout | Survives reboot | Suitable for AI training |
|---|---|---|---|
| `cmd &` | no | no | short tasks |
| `nohup cmd &` | yes | no | medium tasks |
| `tmux` session | yes | no | long tasks |
| systemd service | yes | yes | production |

Basic process control: `jobs`, `fg`, `bg`, `kill`, `ps`.
Never use broad-pattern process kill; always target explicit PID.

## 5. tmux Persistent Sessions

```bash
tmux new -s training
tmux split-window -h
tmux split-window -v
tmux detach-client    # Ctrl-b d
tmux attach -t training
tmux ls
tmux kill-session -t training
```

## 6. Resource Monitoring

```bash
htop
nvidia-smi
nvtop
nvidia-smi -l 1
```

Fallback: `top`, `free -h`, `df -h`, `du -sh`.

## 7. Remote Operations

### SSH

```bash
ssh gpu-box
```

### SCP

```bash
scp ./local-file.txt gpu-box:~/remote-file.txt
```

### rsync (dry-run first)

```bash
rsync -avn ./checkpoint/ gpu-box:~/checkpoint/
rsync -av  ./checkpoint/ gpu-box:~/checkpoint/
```

## 8. SSH Port Forwarding

```bash
ssh -L 8888:localhost:8888 gpu-box
```

## 9. Shell Aliases Overview

Functions provided by `shell_aliases.sh`:

- `gpu` - nvidia-smi query
- `ae` - activate repository .venv
- `watchloss` - follow log and filter loss
- `stop_training_pid <pid>` - safely stop explicit training PID
- `mico_shell_info` - print shell context without env dump

### Functions

| Function | Purpose | Safety |
|---|---|---|
| gpu | GPU status | read-only |
| ae | Activate .venv | requires .venv/bin/activate |
| watchloss | tail -F + grep | read-only |
| stop_training_pid | SIGTERM one PID | checks numeric, *train*, [y/N] confirm |
| mico_shell_info | shell info | no env dump |

## 10. Alias Safety Policy

Broad process kill (`pkill -f` with generic patterns) is PROHIBITED.
Use `stop_training_pid <pid>` which verifies:

1. PID is numeric
2. Process is alive
3. Command line contains the word `train`
4. Explicit `[y/N]` confirmation before SIGTERM

## 11. Windows PowerShell 7 Equivalents

| Bash | PowerShell 7 |
|---|---|
| `python x.py > log 2>&1 &` | `Start-Process python -ArgumentList "x.py" -RedirectStandardOutput log` |
| `nvidia-smi -l 1` | `while ($true) { nvidia-smi; Start-Sleep 1 }` |
| `df -h` | `Get-PSDrive` |
| `kill <pid>` | `Stop-Process -Id <pid>` |

## 12. Remote SSH Configuration (Documentation-only)

```sshconfig
Host gpu-box
    HostName 203.0.113.50
    User ubuntu
    IdentityFile ~/.ssh/id_ed25519
    IdentitiesOnly yes
    ForwardAgent no
    ServerAliveInterval 30
    ServerAliveCountMax 3
```

`203.0.113.50` is an RFC 5737 TEST-NET placeholder. Never a real target.
Host-key verification remains REQUIRED. Agent forwarding is disabled.

## 13. Security Rules

- No secret in terminal logs, no environment dump.
- No private SSH key in repository.
- Never disable host-key verification.
- Never target NODE-05, vaults, or Rclone remotes from any command.
- `rsync` must run `-n` (dry-run) first.

## 14. SPDCCA Recovery

Before modifying any terminal-related file:

1. Survey target.
2. Record SHA-256.
3. Back up outside the repository.
4. Verify backup hash.
5. Apply change.
6. Record new SHA-256.

Never use `git reset --hard`, `git clean -fd`, or branch deletion as recovery.

## 15. Verification Checklist

- [ ] Pipe and redirection examples parse in target shell.
- [ ] tmux session created and reattached successfully.
- [ ] GPU monitoring shown on GPU host.
- [ ] rsync dry-run verified before real transfer.
- [ ] `shell_aliases.sh` passes `bash -n`.
- [ ] No `pkill -f` present.
- [ ] `stop_training_pid` requires explicit PID and confirmation.

## 16. Final Status

PROPOSAL_PENDING_REVIEW

Awaiting GATE_04 (AG-04 Claude + AG-06 Mistral), DOLA / AG-02 review,
and L0 written ratification before any merge to main.
