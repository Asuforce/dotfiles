#!/bin/bash
# Keeps secret values in a dotenv file without printing them. Every command
# prints key names, lengths and status only; `run` hands the values to a child
# process through its environment.
#
#   envfile.sh list   [-f FILE]
#   envfile.sh check  KEY [-f FILE]
#   envfile.sh pull   KEY [-f FILE] -- COMMAND...   store COMMAND's stdout
#   envfile.sh set    KEY [-f FILE] [--clipboard]   store a typed or copied value
#   envfile.sh unset  KEY [-f FILE]
#   envfile.sh run    [-f FILE] -- COMMAND...       run with the file's values

set -euo pipefail
umask 077

die() {
  printf 'envfile: %s\n' "$1" >&2
  exit 1
}

usage() {
  sed -n '6,11p' "$0" | sed 's/^# \{0,1\}//' >&2
  exit 2
}

valid_key() {
  case "$1" in
  '' | [0-9]* | *[!A-Za-z0-9_]*) return 1 ;;
  esac
}

# Prints the value stored for a line's key, unquoting the forms write_value
# produces and plain unquoted values.
line_value() {
  local value="${1#*=}"
  case "$value" in
  \'*\')
    value="${value#\'}"
    printf '%s' "${value%\'}"
    ;;
  \"*\")
    value="${value#\"}"
    value="${value%\"}"
    value="${value//\\\"/\"}"
    printf '%s' "${value//\\\\/\\}"
    ;;
  *) printf '%s' "$value" ;;
  esac
}

line_key() {
  local key="${1%%=*}"
  key="${key#export }"
  printf '%s' "${key// /}"
}

is_entry() {
  [[ "$1" == *=* ]] && [[ "$1" != '#'* ]]
}

warn_if_tracked() {
  local dir
  dir="$(dirname "$file")"
  if git -C "$dir" rev-parse --is-inside-work-tree >/dev/null 2>&1 \
    && ! git -C "$dir" check-ignore -q "$file" 2>/dev/null; then
    printf 'envfile: warning: %s is not git-ignored\n' "$file" >&2
  fi
}

write_value() {
  local key="$1" value="$2" tmp quoted line found=0
  [ -n "$value" ] || die "empty value for $key; nothing stored"
  case "$value" in
  *$'\n'* | *$'\r'*) die "value for $key spans lines; not stored" ;;
  esac
  if [[ "$value" == *\'* ]]; then
    value="${value//\\/\\\\}"
    quoted="\"${value//\"/\\\"}\""
  else
    quoted="'$value'"
  fi
  tmp="$(mktemp "${file}.XXXXXX")"
  if [ -f "$file" ]; then
    while IFS= read -r line || [ -n "$line" ]; do
      if is_entry "$line" && [ "$(line_key "$line")" = "$key" ]; then
        [ "$found" = 0 ] && printf '%s=%s\n' "$key" "$quoted" >>"$tmp"
        found=1
      else
        printf '%s\n' "$line" >>"$tmp"
      fi
    done <"$file"
  fi
  [ "$found" = 1 ] || printf '%s=%s\n' "$key" "$quoted" >>"$tmp"
  chmod 600 "$tmp"
  mv -f "$tmp" "$file"
  warn_if_tracked
  printf '%s stored in %s (%d chars)\n' "$key" "$file" "${#2}"
}

[ $# -ge 1 ] || usage
cmd="$1"
shift
key=""
case "$cmd" in
check | pull | set | unset)
  [ $# -ge 1 ] || usage
  key="$1"
  shift
  valid_key "$key" || die "invalid key name: $key"
  ;;
list | run) ;;
*) usage ;;
esac

file=".env.local"
clipboard=0
while [ $# -gt 0 ]; do
  case "$1" in
  -f)
    [ $# -ge 2 ] || usage
    file="$2"
    shift 2
    ;;
  --clipboard)
    clipboard=1
    shift
    ;;
  --)
    shift
    break
    ;;
  *) usage ;;
  esac
done

case "$cmd" in
list)
  [ -f "$file" ] || die "$file does not exist"
  while IFS= read -r line || [ -n "$line" ]; do
    is_entry "$line" && line_key "$line" && printf '\n'
  done <"$file"
  ;;
check)
  if [ -f "$file" ]; then
    while IFS= read -r line || [ -n "$line" ]; do
      if is_entry "$line" && [ "$(line_key "$line")" = "$key" ]; then
        value="$(line_value "$line")"
        printf '%s is set in %s (%d chars)\n' "$key" "$file" "${#value}"
        exit 0
      fi
    done <"$file"
  fi
  printf '%s is not set in %s\n' "$key" "$file"
  exit 1
  ;;
pull)
  [ $# -ge 1 ] || die "pull needs -- COMMAND"
  if ! value="$("$@")"; then
    die "command failed; $key not stored"
  fi
  value="${value%$'\n'}"
  write_value "$key" "$value"
  ;;
set)
  if [ "$clipboard" = 1 ]; then
    if command -v pbpaste >/dev/null 2>&1; then
      value="$(pbpaste)"
      pbcopy </dev/null
    elif command -v wl-paste >/dev/null 2>&1; then
      value="$(wl-paste --no-newline)"
      wl-copy --clear
    else
      die "no clipboard command found"
    fi
  elif [ -t 0 ]; then
    IFS= read -rs -p "Value for $key (not echoed): " value
    printf '\n' >&2
  else
    IFS= read -r value || true
  fi
  write_value "$key" "$value"
  ;;
unset)
  [ -f "$file" ] || die "$file does not exist"
  tmp="$(mktemp "${file}.XXXXXX")"
  removed=0
  while IFS= read -r line || [ -n "$line" ]; do
    if is_entry "$line" && [ "$(line_key "$line")" = "$key" ]; then
      removed=1
    else
      printf '%s\n' "$line" >>"$tmp"
    fi
  done <"$file"
  chmod 600 "$tmp"
  mv -f "$tmp" "$file"
  if [ "$removed" = 1 ]; then
    printf '%s removed from %s\n' "$key" "$file"
  else
    printf '%s was not in %s\n' "$key" "$file"
  fi
  ;;
run)
  [ $# -ge 1 ] || die "run needs -- COMMAND"
  [ -f "$file" ] || die "$file does not exist"
  while IFS= read -r line || [ -n "$line" ]; do
    is_entry "$line" || continue
    k="$(line_key "$line")"
    valid_key "$k" || continue
    export "$k=$(line_value "$line")"
  done <"$file"
  exec "$@"
  ;;
esac
