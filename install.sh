#!/usr/bin/env bash
set -euo pipefail

# git-whatif one-click installer (zero external dependencies)
# Supports Claude Code, Cursor, and Google Antigravity.

SKILL_NAME="git-whatif"
REPO_OWNER="hchunhei81-cyber"
REPO_URL="https://github.com/${REPO_OWNER}/${SKILL_NAME}.git"
BRANCH="main"

GREEN="\033[0;32m"
BLUE="\033[0;34m"
YELLOW="\033[0;33m"
RED="\033[0;31m"
BOLD="\033[1m"
RESET="\033[0m"

TARGET_CLAUDE=false
TARGET_CURSOR=false
TARGET_ANTIGRAVITY=false
SCOPE="global" # "global" or "project"
HAS_EXPLICIT_TARGET=false
TMP_DIR=""

cleanup() {
  if [[ -n "${TMP_DIR}" && -d "${TMP_DIR}" ]]; then
    rm -rf "${TMP_DIR}"
  fi
}
trap cleanup EXIT

usage() {
  cat <<EOF
Usage: ./install.sh [OPTIONS]

Install the ${SKILL_NAME} Agent Skill into Claude Code, Cursor, and/or Google Antigravity.

Options:
  --claude         Install for Claude Code
  --cursor         Install for Cursor
  --antigravity    Install for Google Antigravity
  --all            Install for all three tools
  --project        Install into the current project directory instead of global home
  -h, --help       Show this help message

Run without target flags for an interactive menu.
EOF
}

parse_args() {
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --claude)
        TARGET_CLAUDE=true
        HAS_EXPLICIT_TARGET=true
        ;;
      --cursor)
        TARGET_CURSOR=true
        HAS_EXPLICIT_TARGET=true
        ;;
      --antigravity)
        TARGET_ANTIGRAVITY=true
        HAS_EXPLICIT_TARGET=true
        ;;
      --all)
        TARGET_CLAUDE=true
        TARGET_CURSOR=true
        TARGET_ANTIGRAVITY=true
        HAS_EXPLICIT_TARGET=true
        ;;
      --project)
        SCOPE="project"
        ;;
      -h|--help)
        usage
        exit 0
        ;;
      *)
        echo -e "${RED}Unknown option: $1${RESET}" >&2
        usage >&2
        exit 1
        ;;
    esac
    shift
  done
}

interactive_menu() {
  echo -e "${BOLD}${BLUE}=== ${SKILL_NAME} Installer ===${RESET}"
  echo ""
  echo "Select target tool(s):"
  echo "  1) Claude Code"
  echo "  2) Cursor"
  echo "  3) Google Antigravity"
  echo "  4) All of the above"
  echo ""
  read -r -p "Enter choice [1-4] (default: 4): " tool_choice
  tool_choice="${tool_choice:-4}"

  case "${tool_choice}" in
    1) TARGET_CLAUDE=true ;;
    2) TARGET_CURSOR=true ;;
    3) TARGET_ANTIGRAVITY=true ;;
    4)
      TARGET_CLAUDE=true
      TARGET_CURSOR=true
      TARGET_ANTIGRAVITY=true
      ;;
    *)
      echo -e "${RED}Invalid selection: ${tool_choice}${RESET}" >&2
      exit 1
      ;;
  esac

  echo ""
  echo "Select installation scope:"
  echo "  1) Global (user home directory)"
  echo "  2) Project (current directory: $(pwd))"
  echo ""
  read -r -p "Enter choice [1-2] (default: 1): " scope_choice
  scope_choice="${scope_choice:-1}"

  case "${scope_choice}" in
    1) SCOPE="global" ;;
    2) SCOPE="project" ;;
    *)
      echo -e "${RED}Invalid scope selection: ${scope_choice}${RESET}" >&2
      exit 1
      ;;
  esac
}

resolve_source_dir() {
  local script_path="${BASH_SOURCE[0]:-}"
  if [[ -n "${script_path}" && -f "${script_path}" ]]; then
    local script_dir
    script_dir="$(cd "$(dirname "${script_path}")" && pwd)"
    if [[ -f "${script_dir}/SKILL.md" && -d "${script_dir}/scripts" ]]; then
      echo "${script_dir}"
      return 0
    fi
  fi

  TMP_DIR="$(mktemp -d)"
  echo -e "${BLUE}Fetching ${SKILL_NAME} from GitHub...${RESET}" >&2

  if command -v git >/dev/null 2>&1; then
    git clone --depth 1 --branch "${BRANCH}" "${REPO_URL}" "${TMP_DIR}/repo" >/dev/null 2>&1
    echo "${TMP_DIR}/repo"
    return 0
  fi

  if command -v curl >/dev/null 2>&1 && command -v tar >/dev/null 2>&1; then
    curl -fsSL "https://github.com/${REPO_OWNER}/${SKILL_NAME}/archive/refs/heads/${BRANCH}.tar.gz" \
      | tar -xz -C "${TMP_DIR}"
    echo "${TMP_DIR}/${SKILL_NAME}-${BRANCH}"
    return 0
  fi

  echo -e "${RED}Error: git or curl+tar is required to download ${SKILL_NAME}.${RESET}" >&2
  exit 1
}

install_to_target() {
  local label="$1"
  local dest="$2"
  local src="$3"

  if [[ -d "${dest}" ]]; then
    local backup="${dest}.bak.$(date +%Y%m%d%H%M%S)"
    echo -e "${YELLOW}[${label}] Existing installation found. Backing up to ${backup}${RESET}"
    mv "${dest}" "${backup}"
  fi

  mkdir -p "${dest}/scripts"
  cp "${src}/SKILL.md" "${dest}/SKILL.md"
  cp -R "${src}/scripts/." "${dest}/scripts/"
  find "${dest}/scripts" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
  if [[ -f "${dest}/scripts/scan_decisions.py" ]]; then
    chmod +x "${dest}/scripts/scan_decisions.py"
  fi

  echo -e "${GREEN}✔ [${label}] Installed to ${dest}${RESET}"
}

main() {
  parse_args "$@"

  if [[ "${HAS_EXPLICIT_TARGET}" == "false" ]]; then
    if [[ -t 0 ]]; then
      interactive_menu
    else
      # Non-interactive pipe (e.g. curl | bash) defaults to installing for all tools globally.
      TARGET_CLAUDE=true
      TARGET_CURSOR=true
      TARGET_ANTIGRAVITY=true
      SCOPE="global"
      echo -e "${BLUE}Non-interactive mode detected: installing for all tools (global).${RESET}"
    fi
  fi

  local src_dir
  src_dir="$(resolve_source_dir)"

  if [[ ! -f "${src_dir}/SKILL.md" || ! -d "${src_dir}/scripts" ]]; then
    echo -e "${RED}Error: SKILL.md or scripts/ missing in ${src_dir}${RESET}" >&2
    exit 1
  fi

  echo ""
  if [[ "${TARGET_CLAUDE}" == "true" ]]; then
    if [[ "${SCOPE}" == "global" ]]; then
      install_to_target "Claude Code (global)" "${HOME}/.claude/skills/${SKILL_NAME}" "${src_dir}"
    else
      install_to_target "Claude Code (project)" "$(pwd)/.claude/skills/${SKILL_NAME}" "${src_dir}"
    fi
  fi

  if [[ "${TARGET_CURSOR}" == "true" ]]; then
    if [[ "${SCOPE}" == "global" ]]; then
      install_to_target "Cursor (global)" "${HOME}/.cursor/skills/${SKILL_NAME}" "${src_dir}"
    else
      install_to_target "Cursor (project)" "$(pwd)/.cursor/skills/${SKILL_NAME}" "${src_dir}"
    fi
  fi

  if [[ "${TARGET_ANTIGRAVITY}" == "true" ]]; then
    if [[ "${SCOPE}" == "global" ]]; then
      install_to_target "Antigravity (global)" "${HOME}/.gemini/config/skills/${SKILL_NAME}" "${src_dir}"
    else
      install_to_target "Antigravity (project)" "$(pwd)/.agent/skills/${SKILL_NAME}" "${src_dir}"
    fi
  fi

  echo ""
  echo -e "${GREEN}${BOLD}Done!${RESET} Try it in any Git repository:"
  echo -e "  ${BOLD}/git-whatif What if we had chosen PostgreSQL over MongoDB?${RESET}"
  echo -e "  ${BOLD}/git-whatif --surprise-me${RESET}"
}

main "$@"
