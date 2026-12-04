#!/usr/bin/env bash
#
# MICO-JDEQ - Phase 00 Lesson 10: Terminal & Shell
#
# Usage:
#   source modules/repo-gits-asi-roadmap/code/shell_aliases.sh
#
# This file does not install packages, start monitoring tools,
# kill processes automatically, or access remote hosts.

# GPU status.
gpu() {
    if ! command -v nvidia-smi >/dev/null 2>&1; then
        printf '%s\n' "nvidia-smi is unavailable on this host." >&2
        return 127
    fi

    nvidia-smi \
        --query-gpu=index,name,utilization.gpu,memory.used,memory.total,temperature.gpu \
        --format=csv,noheader
}

# Activate the repository virtual environment.
ae() {
    local activate_path=".venv/bin/activate"

    if [[ ! -f "$activate_path" ]]; then
        printf 'Virtual environment not found: %s\n' "$activate_path" >&2
        return 2
    fi

    # shellcheck disable=SC1091
    source "$activate_path"
}

# Follow one log file and filter loss records.
watchloss() {
    if [[ $# -ne 1 ]]; then
        printf 'Usage: watchloss <log-file>\n' >&2
        return 2
    fi

    local log_file="$1"

    if [[ ! -f "$log_file" ]]; then
        printf 'Log file not found: %s\n' "$log_file" >&2
        return 2
    fi

    if ! command -v grep >/dev/null 2>&1; then
        printf '%s\n' "grep is unavailable." >&2
        return 127
    fi

    tail -F -- "$log_file" | grep --line-buffered -F "loss"
}

# Stop only one explicitly supplied training PID.
# The command line must contain the word "train".
# An explicit confirmation is required before SIGTERM.
stop_training_pid() {
    if [[ $# -ne 1 ]]; then
        printf 'Usage: stop_training_pid <pid>\n' >&2
        return 2
    fi

    local target_pid="$1"
    local process_command
    local confirmation

    if [[ ! "$target_pid" =~ ^[0-9]+$ ]]; then
        printf 'Invalid PID: %s\n' "$target_pid" >&2
        return 2
    fi

    if ! kill -0 "$target_pid" 2>/dev/null; then
        printf 'PID is not running or is not accessible: %s\n' "$target_pid" >&2
        return 3
    fi

    process_command="$(ps -p "$target_pid" -o args= 2>/dev/null)" || return 3

    case "$process_command" in
        *train*) ;;
        *)
            printf 'PID does not appear to be a training process: %s\n' "$target_pid" >&2
            return 4
            ;;
    esac

    printf 'Target PID: %s\nCommand: %s\n' "$target_pid" "$process_command"
    read -r -p "Send SIGTERM to this exact PID? [y/N] " confirmation

    case "$confirmation" in
        y|Y|yes|YES)
            kill -TERM "$target_pid"
            ;;
        *)
            printf '%s\n' "Cancelled. No process was stopped."
            return 1
            ;;
    esac
}

# Display basic shell context without dumping environment variables.
mico_shell_info() {
    printf 'SHELL=%s\n' "${SHELL:-unknown}"
    printf 'PWD=%s\n' "$PWD"
    printf 'USER=%s\n' "${USER:-unknown}"
}
