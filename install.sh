#!/usr/bin/env bash
set -euo pipefail

REPO_TARBALL_URL="https://github.com/quentradetrading/quentrade-quant-skills/archive/refs/heads/main.tar.gz"
MARKER_FILE=".quentrade-skill.json"
LOCAL_BIN_PATH="${HOME}/.local/bin/quentrade-skill"

# Colors (Quentrade #00ff88 / #00d4ff)
if [ -t 1 ] || [ -e /dev/tty ]; then
  C_RESET=$'\033[0m'
  C_BOLD=$'\033[1m'
  C_DIM=$'\033[2m'
  C_BRAND=$'\033[38;2;0;255;136m'
  C_CYAN=$'\033[38;2;0;212;255m'
  C_YELLOW=$'\033[38;2;250;204;21m'
  C_RED=$'\033[38;2;248;113;113m'
  C_WHITE=$'\033[97m'
else
  C_RESET="" C_BOLD="" C_DIM="" C_BRAND="" C_CYAN="" C_YELLOW="" C_RED="" C_WHITE=""
fi

TMP_ROOT=""
cleanup() {
  if [ -n "${TMP_ROOT}" ] && [ -d "${TMP_ROOT}" ]; then
    rm -rf "${TMP_ROOT}"
  fi
}
trap cleanup EXIT

ALL_PACKAGES=(
  "quentrade-quant-pine-script"
  "quentrade-quant-rust"
  "quentrade-quant-python"
  "quentrade-quant-backtesting"
)

AGENT_KEYS=("claude" "codex" "antigravity" "cursor" "opencode" "hermes")
AGENT_LABELS=("Claude Code" "OpenAI Codex" "Antigravity" "Cursor" "OpenCode" "Hermes")
AGENT_DETECT=("${HOME}/.claude" "${HOME}/.codex" "${HOME}/.gemini" "${HOME}/.cursor" "${HOME}/.config/opencode" "${HOME}/.hermes")
AGENT_DIRS=("${HOME}/.claude/skills" "${HOME}/.agents/skills" "${HOME}/.gemini/config/skills" "${HOME}/.cursor/skills" "${HOME}/.config/opencode/skills" "${HOME}/.hermes/skills")

MODE=""
ARG_SKILLS=""
ARG_AGENTS=""
ARG_PROJECT=0
ARG_YES=0
ARG_FORCE=0
SOURCE_DIR=""

while [ $# -gt 0 ]; do
  case "$1" in
    --install|install) MODE="install" ;;
    --update|update) MODE="update" ;;
    --uninstall|uninstall) MODE="uninstall" ;;
    --status|status) MODE="status" ;;
    --skill|--skills) ARG_SKILLS="${2:-}"; shift ;;
    --agent|--agents) ARG_AGENTS="${2:-}"; shift ;;
    --project) ARG_PROJECT=1 ;;
    --force) ARG_FORCE=1 ;;
    -y|--yes) ARG_YES=1 ;;
    --source-dir) SOURCE_DIR="${2:-}"; shift ;;
    -h|--help)
      cat <<EOF
Quentrade Quant Skills — Rich Installer & Updater

Usage:
  curl -fsSL https://quentrade.com/quant-skill/latest/install | bash
  curl -fsSL https://quentrade.com/quant-skill/latest/install | bash -s -- --update
  quentrade-skill [install|update|status|uninstall]

Options:
  --skill <all|pine,rust,python,backtesting>
  --agent <claude,codex,antigravity,cursor,opencode,hermes,all>
  --project          Install/uninstall into ./.agents/skills & ./.claude/skills
  --force            Overwrite non-marker manual directories
  -y, --yes          Skip interactive confirmation
EOF
      exit 0
      ;;
    *) echo "${C_RED}Unknown option: $1${C_RESET}" >&2; exit 1 ;;
  esac
  shift
done

print_banner() {
  printf "\n"
  printf "%s╭────────────────────────────────────────────────────────────────────────╮%s\n" "${C_BRAND}${C_BOLD}" "${C_RESET}"
  printf "%s│%s  %sQUENTRADE QUANT SKILLS%s  %s· Interactive Installer & Live Updater%s          %s│%s\n" "${C_BRAND}${C_BOLD}" "${C_RESET}" "${C_WHITE}${C_BOLD}" "${C_RESET}" "${C_CYAN}" "${C_RESET}" "${C_BRAND}${C_BOLD}" "${C_RESET}"
  printf "%s│%s  %sPine Script v6 · Native Rust DSL · Python AST · Walk-Forward Quant%s    %s│%s\n" "${C_BRAND}${C_BOLD}" "${C_RESET}" "${C_DIM}" "${C_RESET}" "${C_BRAND}${C_BOLD}" "${C_RESET}"
  printf "%s╰────────────────────────────────────────────────────────────────────────╯%s\n" "${C_BRAND}${C_BOLD}" "${C_RESET}"
}

read_marker_version() {
  local m="$1"
  [ -f "$m" ] || return 1
  grep -o '"version"[[:space:]]*:[[:space:]]*"[^"]*"' "$m" | head -n1 | sed 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/'
}

read_pkg_version() {
  local p="$1/package.json"
  [ -f "$p" ] || { echo "latest"; return; }
  grep -o '"version"[[:space:]]*:[[:space:]]*"[^"]*"' "$p" | head -n1 | sed 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/'
}

ensure_source_bundle() {
  if [ -n "$SOURCE_DIR" ]; then
    [ -d "$SOURCE_DIR/packages" ] || { echo "${C_RED}Invalid --source-dir: $SOURCE_DIR${C_RESET}" >&2; exit 1; }
    BUNDLE_ROOT="$SOURCE_DIR"
    return
  fi

  TMP_ROOT="$(mktemp -d)"
  local tgz="${TMP_ROOT}/quentrade-quant-skills.tar.gz"
  local spin=('⠋' '⠙' '⠹' '⠸' '⠼' '⠴' '⠦' '⠧' '⠇' '⠏')

  printf "  %s⏳ Mengunduh paket skill terbaru dari GitHub main...%s " "${C_CYAN}" "${C_RESET}"
  curl -fsSL -H "Cache-Control: no-cache" "${REPO_TARBALL_URL}?t=$(date +%s)" -o "$tgz" &
  local pid=$!
  local i=0
  while kill -0 "$pid" 2>/dev/null; do
    printf "\r  %s%s%s Mengunduh paket skill terbaru... " "${C_BRAND}" "${spin[$((i % 10))]}" "${C_RESET}"
    i=$((i + 1))
    sleep 0.1
  done
  wait "$pid" || { printf "\r  %s× Gagal mengunduh dari GitHub.%s\n" "${C_RED}" "${C_RESET}"; exit 1; }
  tar -xzf "$tgz" -C "$TMP_ROOT"
  BUNDLE_ROOT="$(find "$TMP_ROOT" -maxdepth 1 -mindepth 1 -type d | head -n1)"
  [ -d "${BUNDLE_ROOT}/packages" ] || { echo "${C_RED}Bundle tidak valid.${C_RESET}" >&2; exit 1; }
  printf "\r  %s✓ Paket skill terbaru siap.%s                  \n" "${C_BRAND}" "${C_RESET}"
}

show_status() {
  printf "\n  %sStatus Skill Terpasang:%s\n" "${C_BOLD}" "${C_RESET}"
  local any=0
  for idx in "${!AGENT_KEYS[@]}"; do
    local ag_label="${AGENT_LABELS[$idx]}"
    local ag_dir="${AGENT_DIRS[$idx]}"
    for pkg in "${ALL_PACKAGES[@]}"; do
      local dst="${ag_dir}/${pkg}"
      if [ -d "$dst" ]; then
        any=1
        local ver
        ver="$(read_marker_version "${dst}/${MARKER_FILE}" || echo "manual")"
        printf "    %s✓%s %-13s %s%-29s%s %s%s%s\n" "${C_BRAND}" "${C_RESET}" "$ag_label" "${C_WHITE}" "$pkg" "${C_RESET}" "${C_CYAN}" "v${ver}" "${C_RESET}"
      fi
    done
  done
  for pdir in "${PWD}/.claude/skills" "${PWD}/.agents/skills"; do
    for pkg in "${ALL_PACKAGES[@]}"; do
      local dst="${pdir}/${pkg}"
      if [ -d "$dst" ]; then
        any=1
        local ver
        ver="$(read_marker_version "${dst}/${MARKER_FILE}" || echo "manual")"
        printf "    %s✓%s %-13s %s%-29s%s %s%s%s\n" "${C_BRAND}" "${C_RESET}" "Project" "${C_WHITE}" "$pkg" "${C_RESET}" "${C_CYAN}" "v${ver}" "${C_RESET}"
      fi
    done
  done
  if [ "$any" -eq 0 ]; then
    printf "    %s· Belum ada skill Quentrade yang terpasang.%s\n" "${C_DIM}" "${C_RESET}"
  fi
  printf "\n"
}

# Interactive single-select using arrow keys / numbers on /dev/tty
select_single() {
  local title="$1"
  shift
  local items=("$@")
  local count=${#items[@]}
  local cur=0

  if [ ! -r /dev/tty ]; then
    echo "0"
    return
  fi

  printf "\n  %s%s%s %s(Gunakan ↑/↓ + Enter atau tekan angka 1-%d)%s\n" "${C_BOLD}" "$title" "${C_RESET}" "${C_DIM}" "$count" "${C_RESET}" >/dev/tty
  for i in "${!items[@]}"; do
    printf "    \n" >/dev/tty
  done

  while true; do
    printf "\033[%dA" "$count" >/dev/tty
    for i in "${!items[@]}"; do
      if [ "$i" -eq "$cur" ]; then
        printf "\r\033[K    %s› %d) %s%s\n" "${C_BRAND}${C_BOLD}" "$((i + 1))" "${items[$i]}" "${C_RESET}" >/dev/tty
      else
        printf "\r\033[K      %s%d) %s%s\n" "${C_DIM}" "$((i + 1))" "${items[$i]}" "${C_RESET}" >/dev/tty
      fi
    done

    local key=""
    IFS= read -rsn1 key < /dev/tty || true
    if [ -z "$key" ]; then
      echo "$cur"
      return
    elif [ "$key" = $'\x1b' ]; then
      local seq=""
      IFS= read -rsn2 -t 0.05 seq < /dev/tty || true
      case "$seq" in
        "[A") cur=$(((cur - 1 + count) % count)) ;;
        "[B") cur=$(((cur + 1) % count)) ;;
      esac
    elif [[ "$key" =~ ^[1-9]$ ]] && [ "$key" -le "$count" ]; then
      echo "$((key - 1))"
      return
    fi
  done
}

# Interactive multi-select on /dev/tty (Space toggle, ↑/↓ move, a toggle all, Enter confirm)
select_multi() {
  local title="$1"
  local allow_all_key="$2"
  shift 2
  local -a labels=()
  local -a selected=()
  while [ $# -gt 0 ]; do
    labels+=("$1")
    selected+=("$2")
    shift 2
  done
  local count=${#labels[@]}
  local cur=0

  printf "\n  %s%s%s %s(↑/↓ gerak · Space/angka toggle · a semua · Enter lanjut)%s\n" "${C_BOLD}" "$title" "${C_RESET}" "${C_DIM}" "${C_RESET}" >/dev/tty
  for i in "${!labels[@]}"; do
    printf "    \n" >/dev/tty
  done

  while true; do
    printf "\033[%dA" "$count" >/dev/tty
    for i in "${!labels[@]}"; do
      local box="${C_DIM}[ ]${C_RESET}"
      [ "${selected[$i]}" -eq 1 ] && box="${C_BRAND}[✓]${C_RESET}"
      if [ "$i" -eq "$cur" ]; then
        printf "\r\033[K    %s›%s %s %s%d. %s%s\n" "${C_BRAND}${C_BOLD}" "${C_RESET}" "$box" "${C_WHITE}${C_BOLD}" "$((i + 1))" "${labels[$i]}" "${C_RESET}" >/dev/tty
      else
        printf "\r\033[K      %s %d. %s\n" "$box" "$((i + 1))" "${labels[$i]}" >/dev/tty
      fi
    done

    local key=""
    IFS= read -rsn1 key < /dev/tty || true
    if [ -z "$key" ]; then
      local out=()
      for i in "${!selected[@]}"; do
        [ "${selected[$i]}" -eq 1 ] && out+=("$i")
      done
      if [ ${#out[@]} -eq 0 ]; then
        out+=("$cur")
      fi
      echo "${out[*]}"
      return
    elif [ "$key" = " " ]; then
      selected[$cur]=$((1 - selected[$cur]))
    elif [ "$allow_all_key" = "1" ] && { [ "$key" = "a" ] || [ "$key" = "A" ]; }; then
      local any_zero=0
      for s in "${selected[@]}"; do [ "$s" -eq 0 ] && any_zero=1; done
      local target=$((any_zero))
      for i in "${!selected[@]}"; do selected[$i]=$target; done
    elif [ "$key" = $'\x1b' ]; then
      local seq=""
      IFS= read -rsn2 -t 0.05 seq < /dev/tty || true
      case "$seq" in
        "[A") cur=$(((cur - 1 + count) % count)) ;;
        "[B") cur=$(((cur + 1) % count)) ;;
      esac
    elif [[ "$key" =~ ^[1-9]$ ]] && [ "$key" -le "$count" ]; then
      local idx=$((key - 1))
      selected[$idx]=$((1 - selected[$idx]))
      cur=$idx
    fi
  done
}

install_pkg_to_dir() {
  local pkg="$1"
  local target_base="$2"
  local target_label="$3"
  local src_pkg="${BUNDLE_ROOT}/packages/${pkg}"
  local src_skill="${src_pkg}/skill"
  local dst="${target_base}/${pkg}"
  local ver
  ver="$(read_pkg_version "$src_pkg")"

  if [ -d "$dst" ] && [ ! -f "${dst}/${MARKER_FILE}" ] && [ "$ARG_FORCE" -ne 1 ]; then
    printf "    %s!%s %-13s %-29s %sdilewati (bukan buatan installer, pakai --force)%s\n" "${C_YELLOW}" "${C_RESET}" "$target_label" "$pkg" "${C_DIM}" "${C_RESET}"
    return 0
  fi
  rm -rf "$dst"
  mkdir -p "$target_base"
  cp -R "$src_skill" "$dst"
  printf '{"name":"%s","version":"%s","source":"quentrade-quant-skills"}\n' "$pkg" "$ver" > "${dst}/${MARKER_FILE}"
  local short_dst="${dst/#$HOME/~}"
  printf "    %s✓%s %-13s %s%-29s%s %sv%-7s%s %s%s%s\n" "${C_BRAND}" "${C_RESET}" "$target_label" "${C_WHITE}" "$pkg" "${C_RESET}" "${C_CYAN}" "$ver" "${C_RESET}" "${C_DIM}" "$short_dst" "${C_RESET}"
}

uninstall_pkg_from_dir() {
  local pkg="$1"
  local target_base="$2"
  local target_label="$3"
  local dst="${target_base}/${pkg}"
  [ -d "$dst" ] || return 0
  if [ ! -f "${dst}/${MARKER_FILE}" ] && [ "$ARG_FORCE" -ne 1 ]; then
    printf "    %s!%s %-13s %-29s %sdilewati (folder manual)%s\n" "${C_YELLOW}" "${C_RESET}" "$target_label" "$pkg" "${C_DIM}" "${C_RESET}"
    return 0
  fi
  rm -rf "$dst"
  local short_dst="${dst/#$HOME/~}"
  printf "    %s×%s %-13s %-29s %sdihapus (%s)%s\n" "${C_RED}" "${C_RESET}" "$target_label" "$pkg" "${C_DIM}" "$short_dst" "${C_RESET}"
}

ensure_path_entry() {
  local rc_file="$1"
  local line="$2"
  if [ -f "$rc_file" ] && grep -qE '\.local/bin|LOCAL/BIN' "$rc_file" 2>/dev/null; then
    return 1
  fi
  printf '\n# Added by Quentrade Quant Skills\n%s\n' "$line" >> "$rc_file"
  return 0
}

install_local_updater() {
  local bin_dir
  bin_dir="$(dirname "$LOCAL_BIN_PATH")"
  mkdir -p "$bin_dir"
  cat > "$LOCAL_BIN_PATH" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
exec curl -fsSL https://quentrade.com/quant-skill/latest/install | bash -s -- "$@"
EOF
  chmod +x "$LOCAL_BIN_PATH"

  # Link into any standard writable PATH bin dir so `quentrade-skill` runs directly without path prefix
  local candidate
  for candidate in "/usr/local/bin" "/opt/homebrew/bin" "${HOME}/bin" "/data/data/com.termux/files/usr/bin"; do
    case ":${PATH:-}:" in
      *":${candidate}:"*)
        if [ -d "$candidate" ] && [ -w "$candidate" ] && [ "$candidate" != "$bin_dir" ]; then
          ln -sf "$LOCAL_BIN_PATH" "${candidate}/quentrade-skill" 2>/dev/null || cp "$LOCAL_BIN_PATH" "${candidate}/quentrade-skill"
          chmod +x "${candidate}/quentrade-skill" 2>/dev/null || true
        fi
        ;;
    esac
  done

  # Ensure ~/.local/bin is in PATH for future shells (bash, zsh, profile, fish)
  local updated_rc=0
  local path_line='export PATH="$HOME/.local/bin:$PATH"'
  local rc
  for rc in "${HOME}/.bashrc" "${HOME}/.zshrc" "${HOME}/.profile" "${HOME}/.bash_profile"; do
    if [ -f "$rc" ]; then
      if ensure_path_entry "$rc" "$path_line"; then
        updated_rc=1
      fi
    fi
  done
  if [ ! -f "${HOME}/.bashrc" ] && [ ! -f "${HOME}/.zshrc" ] && [ ! -f "${HOME}/.profile" ]; then
    if ensure_path_entry "${HOME}/.bashrc" "$path_line"; then
      updated_rc=1
    fi
  fi
  if [ -d "${HOME}/.config/fish" ]; then
    local fish_cfg="${HOME}/.config/fish/config.fish"
    if [ ! -f "$fish_cfg" ] || ! grep -q '\.local/bin' "$fish_cfg" 2>/dev/null; then
      printf '\n# Added by Quentrade Quant Skills\nfish_add_path -g "$HOME/.local/bin"\n' >> "$fish_cfg"
      updated_rc=1
    fi
  fi
  export PATH="${bin_dir}:${PATH:-}"
  UPDATER_RC_UPDATED="$updated_rc"
}

UPDATER_RC_UPDATED=0

run_update() {
  ensure_source_bundle
  printf "\n  %sMemperbarui seluruh skill Quentrade yang sudah terpasang...%s\n\n" "${C_BOLD}" "${C_RESET}"
  local updated=0
  for idx in "${!AGENT_KEYS[@]}"; do
    local ag_label="${AGENT_LABELS[$idx]}"
    local ag_dir="${AGENT_DIRS[$idx]}"
    for pkg in "${ALL_PACKAGES[@]}"; do
      if [ -f "${ag_dir}/${pkg}/${MARKER_FILE}" ]; then
        install_pkg_to_dir "$pkg" "$ag_dir" "$ag_label"
        updated=$((updated + 1))
      fi
    done
  done
  for pdir in "${PWD}/.claude/skills" "${PWD}/.agents/skills"; do
    for pkg in "${ALL_PACKAGES[@]}"; do
      if [ -f "${pdir}/${pkg}/${MARKER_FILE}" ]; then
        install_pkg_to_dir "$pkg" "$pdir" "Project"
        updated=$((updated + 1))
      fi
    done
  done
  if [ "$updated" -eq 0 ]; then
    printf "  %s! Belum ada skill Quentrade terpasang untuk di-update.%s\n" "${C_YELLOW}" "${C_RESET}"
    printf "    Jalankan tanpa flag untuk memilih & memasang skill terlebih dahulu.\n\n"
  else
    install_local_updater
    printf "\n  %s✓ Update selesai (%d target diperbarui).%s\n\n" "${C_BRAND}${C_BOLD}" "$updated" "${C_RESET}"
  fi
}

resolve_skill_list() {
  local raw="$1"
  local out=()
  IFS=',' read -ra tokens <<< "$raw"
  for tok in "${tokens[@]}"; do
    case "$(echo "$tok" | tr '[:upper:]' '[:lower:]')" in
      all) out=("${ALL_PACKAGES[@]}"); break ;;
      pine|pine-script|quentrade-quant-pine-script) out+=("quentrade-quant-pine-script") ;;
      rust|quentrade-quant-rust) out+=("quentrade-quant-rust") ;;
      python|py|quentrade-quant-python) out+=("quentrade-quant-python") ;;
      backtesting|bt|quentrade-quant-backtesting) out+=("quentrade-quant-backtesting") ;;
      *) echo "${C_RED}Skill tidak dikenal: $tok${C_RESET}" >&2; exit 1 ;;
    esac
  done
  printf "%s\n" "${out[@]}" | awk '!seen[$0]++'
}

main() {
  print_banner

  if [ -z "$MODE" ]; then
    if [ -n "$ARG_SKILLS" ] || [ -n "$ARG_AGENTS" ] || [ "$ARG_PROJECT" -eq 1 ]; then
      MODE="install"
    elif [ -r /dev/tty ]; then
      show_status
      local menu_idx
      menu_idx="$(select_single "Pilih Aksi:" \
        "Install / Pilih Skill Quentrade" \
        "Update Semua Skill Terpasang ke Versi Terbaru" \
        "Cek Status Skill Terpasang" \
        "Uninstall Skill Quentrade")"
      case "$menu_idx" in
        0) MODE="install" ;;
        1) MODE="update" ;;
        2) MODE="status" ;;
        3) MODE="uninstall" ;;
      esac
    else
      MODE="status"
    fi
  fi

  case "$MODE" in
    status)
      show_status
      exit 0
      ;;
    update)
      run_update
      exit 0
      ;;
  esac

  local -a selected_pkgs=()
  local -a selected_agent_idxs=()
  local use_project=$ARG_PROJECT

  if [ -n "$ARG_SKILLS" ]; then
    while IFS= read -r line; do [ -n "$line" ] && selected_pkgs+=("$line"); done < <(resolve_skill_list "$ARG_SKILLS")
  elif [ -r /dev/tty ]; then
    local skill_idx
    skill_idx="$(select_single "Step 1 — Pilih Paket Skill:" \
      "QUENTRADE QUANT ALL SKILL          (Pine + Rust + Python + Backtesting)" \
      "QUENTRADE QUANT PINE SKILL         (TradingView Pine v6 + Webhook)" \
      "QUENTRADE QUANT RUST SKILL         (Native Rust DSL + quant-core)" \
      "QUENTRADE QUANT PYTHON SKILL       (Python AST Sandbox + Multi-Asset)" \
      "QUENTRADE QUANT BACKTESTING SKILL  (Walk-Forward + PSR/DSR/Bootstrap)")"
    case "$skill_idx" in
      0) selected_pkgs=("${ALL_PACKAGES[@]}") ;;
      1) selected_pkgs=("quentrade-quant-pine-script") ;;
      2) selected_pkgs=("quentrade-quant-rust") ;;
      3) selected_pkgs=("quentrade-quant-python") ;;
      4) selected_pkgs=("quentrade-quant-backtesting") ;;
    esac
  else
    selected_pkgs=("${ALL_PACKAGES[@]}")
  fi

  if [ -n "$ARG_AGENTS" ]; then
    if [ "$ARG_AGENTS" = "all" ]; then
      for i in "${!AGENT_KEYS[@]}"; do selected_agent_idxs+=("$i"); done
    else
      IFS=',' read -ra atoks <<< "$ARG_AGENTS"
      for tok in "${atoks[@]}"; do
        local matched=0
        for i in "${!AGENT_KEYS[@]}"; do
          if [ "${AGENT_KEYS[$i]}" = "$tok" ]; then
            selected_agent_idxs+=("$i"); matched=1
          fi
        done
        if [ "$tok" = "project" ]; then use_project=1; matched=1; fi
        [ "$matched" -eq 1 ] || { echo "${C_RED}Agent tidak dikenal: $tok${C_RESET}" >&2; exit 1; }
      done
    fi
  elif [ "$use_project" -eq 0 ] && [ -r /dev/tty ]; then
    local -a ms_args=()
    for i in "${!AGENT_KEYS[@]}"; do
      local pre=0
      local note=""
      if [ -d "${AGENT_DETECT[$i]}" ]; then
        pre=1
        note=" ${C_BRAND}[terdeteksi]${C_RESET}"
      fi
      local short_dir="${AGENT_DIRS[$i]/#$HOME/~}"
      ms_args+=("$(printf "%-13s %s(%s)%s%s" "${AGENT_LABELS[$i]}" "${C_DIM}" "$short_dir" "${C_RESET}" "$note")" "$pre")
    done
    ms_args+=("Project Lokal ${C_DIM}(./.agents/skills & ./.claude/skills)${C_RESET}" "0")

    local picked_raw
    picked_raw="$(select_multi "Step 2 — Pilih Target AI Agent (bisa lebih dari 1):" "1" "${ms_args[@]}")"
    for idx in $picked_raw; do
      if [ "$idx" -eq "${#AGENT_KEYS[@]}" ]; then
        use_project=1
      else
        selected_agent_idxs+=("$idx")
      fi
    done
  fi

  if [ "$MODE" = "install" ]; then
    ensure_source_bundle
    printf "\n  %sMemasang skill terpilih...%s\n\n" "${C_BOLD}" "${C_RESET}"
    for pkg in "${selected_pkgs[@]}"; do
      for idx in "${selected_agent_idxs[@]}"; do
        install_pkg_to_dir "$pkg" "${AGENT_DIRS[$idx]}" "${AGENT_LABELS[$idx]}"
      done
      if [ "$use_project" -eq 1 ]; then
        install_pkg_to_dir "$pkg" "${PWD}/.claude/skills" "Project"
        install_pkg_to_dir "$pkg" "${PWD}/.agents/skills" "Project"
      fi
    done
    install_local_updater
    printf "\n  %s✓ Instalasi selesai!%s\n" "${C_BRAND}${C_BOLD}" "${C_RESET}"
    printf "  %sUntuk update skill ke versi terbaru kapan saja cukup jalankan:%s\n" "${C_DIM}" "${C_RESET}"
    printf "    %s›%s %squentrade-skill update%s\n" "${C_BRAND}" "${C_RESET}" "${C_CYAN}" "${C_RESET}"
    printf "    %s›%s %scurl -fsSL https://quentrade.com/quant-skill/latest/install | bash -s -- --update%s\n" "${C_BRAND}" "${C_RESET}" "${C_CYAN}" "${C_RESET}"
    if [ "${UPDATER_RC_UPDATED:-0}" -eq 1 ]; then
      printf "  %s(Untuk terminal yang sedang terbuka ini, jalankan sekali: %ssource ~/.bashrc%s atau buka terminal baru)%s\n" "${C_DIM}" "${C_CYAN}" "${C_DIM}" "${C_RESET}"
    fi
    printf "\n"
  else
    printf "\n  %sMenghapus skill terpilih...%s\n\n" "${C_BOLD}" "${C_RESET}"
    for pkg in "${selected_pkgs[@]}"; do
      for idx in "${selected_agent_idxs[@]}"; do
        uninstall_pkg_from_dir "$pkg" "${AGENT_DIRS[$idx]}" "${AGENT_LABELS[$idx]}"
      done
      if [ "$use_project" -eq 1 ]; then
        uninstall_pkg_from_dir "$pkg" "${PWD}/.claude/skills" "Project"
        uninstall_pkg_from_dir "$pkg" "${PWD}/.agents/skills" "Project"
      fi
    done
    printf "\n  %s✓ Uninstall selesai.%s\n\n" "${C_BRAND}${C_BOLD}" "${C_RESET}"
  fi
}

main "$@"
