# Editor Setup & Remote SSH SOP

Document ID: MJD-TC-20261204-AG03-LESSON08-EDITOR-SETUP-090
Version: 1.0.0
Owner: L0
Planner: AG-03
Executor: AG-07
Status: COMPLETED_PENDING_REVIEW

## 1. Base Editor

Visual Studio Code as primary AI engineering editor.
Prerequisites: VS Code, Python 3, Git, PowerShell 7 on PC-i5.

## 2. Essential Extensions (8)

1. ms-python.python
2. ms-python.vscode-pylance
3. ms-toolsai.jupyter
4. eamodio.gitlens
5. ms-vscode-remote.remote-ssh
6. ms-python.debugpy
7. ms-python.black-formatter
8. charliermarsh.ruff

## 3. LSP Workflow

Pylance provides IntelliSense and diagnostics through the Language Server Protocol.
Edit -> didChange notification -> Pylance analysis -> diagnostics returned.

## 4. Formatting and Linting

Black is the default Python formatter.
Ruff provides linting diagnostics.
Both are activated via format-on-save and diagnostics on edit.

## 5. Integrated Terminal

Windows: PowerShell 7 (pwsh.exe -NoLogo).
Linux: bash.
macOS: zsh.

Split terminal workflow:

- Terminal A: run scripts or notebooks.
- Terminal B: monitor GPU with nvidia-smi -l 1

## 6. Remote SSH (Ed25519)

Generate key on client (private key never leaves client):

    ssh-keygen -t ed25519 -C "mico-jdeq"

Documentation-only SSH config placeholder:

    Host gpu-box
        HostName 203.0.113.50
        User ubuntu
        IdentityFile ~/.ssh/id_ed25519
        IdentitiesOnly yes
        ForwardAgent no
        ServerAliveInterval 30
        ServerAliveCountMax 3

203.0.113.50 is an RFC 5737 TEST-NET placeholder.
Never use as a real connection target.
Replace only in private local SSH config after approved cloud instance is provisioned.

## 7. Security Rules

- Never commit private keys.
- Agent forwarding disabled (ForwardAgent no).
- Host-key verification stays enabled.
- No real IP, token, or credentials in repository.

## 8. Governance

Change Order MJD-CO-20261204-L0-ACC-090.
Status COMPLETED_PENDING_REVIEW pending GATE_04 audit and L0 decision.