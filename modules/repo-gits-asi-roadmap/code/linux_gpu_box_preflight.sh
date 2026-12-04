#!/usr/bin/env bash
#
# MICO-JDEQ - Phase 00 Lesson 11: Linux for AI
#
# Default:
#   bash linux_gpu_box_preflight.sh --check-only
#
# CRLF scan:
#   bash linux_gpu_box_preflight.sh --scan-crlf /home/ubuntu/project
#
# Preview:
#   MICO_RSYNC_ALLOWED_ROOT=/home/ubuntu/workspaces \
#     bash linux_gpu_box_preflight.sh \
#       --rsync-preview ./project/ ubuntu@203.0.113.50:~/incoming/project/
#
# Confirmed transfer:
#   MICO_RSYNC_ALLOWED_ROOT=/home/ubuntu/workspaces \
#     bash linux_gpu_box_preflight.sh \
#       --rsync-transfer ./project/ ubuntu@203.0.113.50:~/incoming/project/
#
# This tool does not install packages, alter permissions, delete files,
# start services, terminate processes, or download datasets/models.
#
# Remote transfer mode is intentionally one-way:
# local source -> remote destination.

set -u

SCRIPT_NAME="${0##*/}"
MODE="${1:---check-only}"

PASS_COUNT=0
WARN_COUNT=0
FAIL_COUNT=0

print_header() {
    printf '\n============================================================\n'
    printf '%s\n' "$1"
    printf '============================================================\n'
}

pass() { PASS_COUNT=$((PASS_COUNT + 1)); printf '[PASS] %s\n' "$1"; }
warn() { WARN_COUNT=$((WARN_COUNT + 1)); printf '[WARN] %s\n' "$1"; }
fail() { FAIL_COUNT=$((FAIL_COUNT + 1)); printf '[FAIL] %s\n' "$1" >&2; }
info() { printf '[INFO] %s\n' "$1"; }

usage() {
    cat <<'USAGE'
Linux for AI - Read-only Preflight

Usage:
  linux_gpu_box_preflight.sh --check-only [SCAN_ROOT]
  linux_gpu_box_preflight.sh --scan-crlf PATH
  linux_gpu_box_preflight.sh --rsync-preview LOCAL_SOURCE REMOTE_DESTINATION
  linux_gpu_box_preflight.sh --rsync-transfer LOCAL_SOURCE REMOTE_DESTINATION
  linux_gpu_box_preflight.sh --help

Transfer requirements:
  MICO_RSYNC_ALLOWED_ROOT=/approved/local/workspace

Remote destination examples must use documentation-only addresses:
  ubuntu@203.0.113.50:~/incoming/

The tool always executes rsync preview with -avzn first.
Live transfer requires the operator to type TRANSFER.

No package installation, cache cleanup, chmod/chown, service change,
process termination, or recursive deletion is performed.
USAGE
}

is_linux() { [ "$(uname -s 2>/dev/null || true)" = "Linux" ]; }

check_command() {
    command_name="$1"
    if command -v "$command_name" >/dev/null 2>&1; then
        pass "command available: $command_name"
    else
        warn "command unavailable: $command_name"
    fi
}

show_identity() {
    print_header "HOST IDENTITY"
    info "hostname: $(hostname 2>/dev/null || printf 'UNKNOWN')"
    info "kernel: $(uname -sr 2>/dev/null || printf 'UNKNOWN')"
    info "architecture: $(uname -m 2>/dev/null || printf 'UNKNOWN')"
    info "effective user: $(id -un 2>/dev/null || printf 'UNKNOWN')"
    info "uid/gid: $(id 2>/dev/null || printf 'UNKNOWN')"
    info "current directory: $PWD"
    if [ -r /etc/os-release ]; then
        . /etc/os-release
        info "OS name: ${NAME:-UNKNOWN}"
        info "OS version: ${VERSION_ID:-UNKNOWN}"
        info "OS ID: ${ID:-UNKNOWN}"
    else
        warn "/etc/os-release is unavailable"
    fi
}

show_directory_permissions() {
    print_header "DIRECTORY PERMISSIONS"
    for target in /home /tmp; do
        if [ -e "$target" ]; then
            ls -ld -- "$target" 2>/dev/null || ls -ld "$target"
            if command -v stat >/dev/null 2>&1; then
                stat -c 'mode=%a owner=%U group=%G path=%n' "$target" 2>/dev/null || true
            fi
        else
            warn "directory not found: $target"
        fi
    done
    if command -v stat >/dev/null 2>&1; then
        tmp_mode="$(stat -c '%a' /tmp 2>/dev/null || true)"
        if [ "$tmp_mode" = "1777" ]; then
            pass "/tmp has expected sticky-world-writable mode 1777"
        elif [ -n "$tmp_mode" ]; then
            warn "/tmp mode is $tmp_mode; inspect locally before making changes"
        fi
    fi
    info "No chmod or chown operations were performed."
}

show_packages() {
    print_header "CORE AI TOOLCHAIN AVAILABILITY"
    for command_name in git curl wget tmux htop python3 nvidia-smi; do
        check_command "$command_name"
    done
    if command -v apt >/dev/null 2>&1; then
        pass "APT package manager available"
    else
        warn "APT package manager unavailable"
    fi
    info "This is an inventory only. No package was installed or upgraded."
}

show_gpu() {
    print_header "GPU STATUS"
    if command -v nvidia-smi >/dev/null 2>&1; then
        nvidia-smi --query-gpu=index,name,memory.total,memory.used,memory.free,utilization.gpu --format=csv,noheader 2>&1 || warn "nvidia-smi returned a non-zero status"
        printf '\nGPU process inventory:\n'
        nvidia-smi --query-compute-apps=pid,name,used_memory --format=csv,noheader 2>&1 || warn "NVIDIA compute process inventory unavailable"
    else
        warn "NVIDIA tooling unavailable; this does not prove CPU execution is broken"
    fi
}

show_training_processes() {
    print_header "PYTHON / TRAINING PROCESS TREE"
    if ! command -v ps >/dev/null 2>&1; then warn "ps is unavailable"; return; fi
    ps -eo pid,ppid,comm,args 2>/dev/null | awk '
        NR == 1 { print "PID PPID COMMAND"; next }
        tolower($3) ~ /python/ || tolower($4) ~ /train\.py|training/ {
            printf "%s %s %s [arguments redacted]\n", $1, $2, $3; found = 1
        }
        END { if (!found) print "No matching Python/training process found." }
    '
}

show_disk_and_cache() {
    print_header "DISK AND CACHE FOOTPRINT"
    if command -v df >/dev/null 2>&1; then
        df -h
        printf '\n/home filesystem:\n'
        df -h /home 2>/dev/null || warn "Cannot inspect /home filesystem"
    else
        warn "df is unavailable"
    fi
    cache_path="${HOME:-}/.cache"
    if [ -n "${HOME:-}" ] && [ -d "$cache_path" ]; then
        printf '\nCache footprint:\n'
        du -sh "$cache_path" 2>/dev/null || warn "Unable to inspect full cache footprint"
    else
        info "No default ~/.cache directory found"
    fi
    info "No cache purge or cleanup was performed."
}

scan_crlf() {
    scan_root="$1"
    if [ ! -e "$scan_root" ]; then fail "CRLF scan path does not exist: $scan_root"; return 2; fi
    if [ ! -r "$scan_root" ]; then fail "CRLF scan path is not readable: $scan_root"; return 2; fi
    print_header "CRLF LINE-ENDING SCAN"
    info "Scope: $scan_root"
    if ! command -v find >/dev/null 2>&1 || ! command -v grep >/dev/null 2>&1; then
        warn "find or grep unavailable; CRLF scan cannot run"; return 2
    fi
    cr_char="$(printf '\r')"
    found=0
    while IFS= read -r file_path; do
        if grep -Iq "$cr_char" "$file_path" 2>/dev/null; then
            warn "Possible CRLF content: $file_path"; found=1
        fi
    done <<EOF
$(find "$scan_root" -type f \( -name '*.sh' -o -name '*.bash' -o -name '*.py' -o -name '*.yaml' -o -name '*.yml' \) -print 2>/dev/null)
EOF
    if [ "$found" -eq 0 ]; then pass "No CRLF candidates found in selected file types"; fi
    info "The scan is read-only; no line endings were changed."
}

canonical_path() {
    input_path="$1"
    if command -v realpath >/dev/null 2>&1; then realpath -e -- "$input_path" 2>/dev/null; return $?; fi
    if command -v readlink >/dev/null 2>&1; then readlink -f -- "$input_path" 2>/dev/null; return $?; fi
    return 127
}

is_forbidden_path() {
    path_value="$1"
    case "$path_value" in
        *03_VAULT_KEYS*|*04_L4_DATA_VAULT*|*CHAIN.jsonl.bak_086_dup*|*.env|*.env.*|*.key|*/.ssh/id_*|*/.ssh/*) return 0 ;;
        *) return 1 ;;
    esac
}

is_under_allowed_root() {
    source_real="$1"; allowed_real="$2"
    case "$source_real" in
        "$allowed_real"/*) return 0 ;;
        *) return 1 ;;
    esac
}

validate_transfer_inputs() {
    source_path="$1"; remote_destination="$2"
    if [ -z "${MICO_RSYNC_ALLOWED_ROOT:-}" ]; then fail "MICO_RSYNC_ALLOWED_ROOT is required"; return 2; fi
    if [ ! -d "$MICO_RSYNC_ALLOWED_ROOT" ]; then fail "Approved transfer root does not exist or is not a directory"; return 2; fi
    if [ ! -e "$source_path" ]; then fail "Local source does not exist: $source_path"; return 2; fi
    source_real="$(canonical_path "$source_path")" || { fail "Unable to canonicalize source path"; return 2; }
    allowed_real="$(canonical_path "$MICO_RSYNC_ALLOWED_ROOT")" || { fail "Unable to canonicalize approved root"; return 2; }
    if ! is_under_allowed_root "$source_real" "$allowed_real"; then fail "Source is outside MICO_RSYNC_ALLOWED_ROOT"; return 2; fi
    if is_forbidden_path "$source_real" || is_forbidden_path "$remote_destination"; then fail "Forbidden path detected"; return 2; fi
    case "$remote_destination" in *:* ) ;; *) fail "Destination must use remote SSH syntax: user@host:/path"; return 2 ;; esac
    case "$remote_destination" in *' '*) fail "Destination containing spaces is not accepted by this helper"; return 2 ;; esac
    if ! command -v rsync >/dev/null 2>&1; then fail "rsync is not installed"; return 127; fi
    if ! command -v ssh >/dev/null 2>&1; then fail "ssh client is not installed"; return 127; fi
    printf '%s\n' "$source_real"
}

rsync_safe_preview() {
    if [ "$#" -ne 2 ]; then printf 'Usage: rsync_safe_preview LOCAL_SOURCE REMOTE_DESTINATION\n' >&2; return 2; fi
    source_path="$1"; remote_destination="$2"
    source_real="$(validate_transfer_inputs "$source_path" "$remote_destination")" || return $?
    print_header "RSYNC DRY-RUN PREVIEW"
    info "Local source: $source_real"
    info "Remote destination: $remote_destination"
    rsync -avzn --progress -- "$source_real" "$remote_destination"
}

rsync_safe_transfer() {
    if [ "$#" -ne 2 ]; then printf 'Usage: rsync_safe_transfer LOCAL_SOURCE REMOTE_DESTINATION\n' >&2; return 2; fi
    source_path="$1"; remote_destination="$2"
    source_real="$(validate_transfer_inputs "$source_path" "$remote_destination")" || return $?
    print_header "MANDATORY RSYNC DRY-RUN"
    info "Local source: $source_real"
    info "Remote destination: $remote_destination"
    rsync -avzn --progress -- "$source_real" "$remote_destination" || { fail "Preview failed; live transfer is blocked"; return 1; }
    printf '\n'
    printf '%s\n' "Review the preview. No files have been transferred."
    printf 'Type TRANSFER to authorize the exact transfer: '
    IFS= read -r confirmation
    if [ "$confirmation" != "TRANSFER" ]; then warn "Transfer cancelled"; return 1; fi
    printf '\n'
    info "Starting the explicitly confirmed live transfer"
    rsync -avz --progress -- "$source_real" "$remote_destination"
}

run_check_only() {
    if ! is_linux; then fail "This preflight is designed for Linux; detected: $(uname -s 2>/dev/null || echo UNKNOWN)"; return 2; fi
    show_identity; show_directory_permissions; show_packages; show_gpu; show_training_processes; show_disk_and_cache
    print_header "SUMMARY"
    printf 'PASS_COUNT=%s\n' "$PASS_COUNT"
    printf 'WARN_COUNT=%s\n' "$WARN_COUNT"
    printf 'FAIL_COUNT=%s\n' "$FAIL_COUNT"
    info "Execution mode: READ_ONLY"
    info "No packages installed, no files deleted, no permissions changed"
    if [ "$FAIL_COUNT" -gt 0 ]; then return 1; fi
    return 0
}

main() {
    case "$MODE" in
        --help|-h) usage; return 0 ;;
        --check-only)
            if [ "$#" -gt 1 ]; then scan_crlf "$2" || return $?; fi
            run_check_only ;;
        --scan-crlf)
            if [ "$#" -ne 2 ]; then usage >&2; return 2; fi
            scan_crlf "$2" ;;
        --rsync-preview)
            if [ "$#" -ne 3 ]; then usage >&2; return 2; fi
            rsync_safe_preview "$2" "$3" ;;
        --rsync-transfer)
            if [ "$#" -ne 3 ]; then usage >&2; return 2; fi
            rsync_safe_transfer "$2" "$3" ;;
        *) usage >&2; return 2 ;;
    esac
}

if [ "${BASH_SOURCE:-$0}" = "$0" ]; then main "$@"; fi
