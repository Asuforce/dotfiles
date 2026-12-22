#!/bin/bash
# Claude Code status line: model and repository, then the context forecast and
# prompt-cache countdown (after the token-weather mod), then the rate-limit windows
# and session cost (after the usage-meter mod). Runs every second via
# statusLine.refreshInterval, so the payload is read with a single jq call.
input=$(cat)

vars=$(jq -r '
  def n: if type == "number" then . else null end;
  @sh "model=\(.model.display_name // "Unknown")",
  @sh "workspace=\(.workspace.current_dir // "")",
  @sh "session=\(.session_id // "")",
  @sh "ctx_pct=\(.context_window.used_percentage | n // "")",
  @sh "ctx_tokens=\(.context_window.total_input_tokens | n // 0)",
  @sh "ctx_window=\(.context_window.context_window_size | n // 0)",
  @sh "cache_expires=\(.prompt_cache.expires_at | n // "")",
  @sh "rate_5h=\(.rate_limits.five_hour.used_percentage | n // "")",
  @sh "reset_5h=\(.rate_limits.five_hour.resets_at | n // "")",
  @sh "rate_7d=\(.rate_limits.seven_day.used_percentage | n // "")",
  @sh "reset_7d=\(.rate_limits.seven_day.resets_at | n // "")",
  @sh "rate_spend=\(.rate_limits.spend_limit.used_percentage | n // "")",
  @sh "reset_spend=\(.rate_limits.spend_limit.resets_at | n // "")",
  @sh "cost=\(.cost.total_cost_usd | n // 0)"
' <<<"$input" 2>/dev/null) || { echo "statusline: unreadable input"; exit 0; }
eval "$vars"

ESC=$'\033'
RESET="${ESC}[0m" DIM="${ESC}[2m" BOLD="${ESC}[1m"
color() { case "$1" in
  yellow) printf '%s' "${ESC}[33m" ;; cyan) printf '%s' "${ESC}[36m" ;;
  blue) printf '%s' "${ESC}[34m" ;; magenta) printf '%s' "${ESC}[35m" ;;
  red) printf '%s' "${ESC}[31m" ;; green) printf '%s' "${ESC}[32m" ;;
esac; }
now=$(date +%s)

# 1234 -> 1.2k, 1500000 -> 1.5M
short() {
  awk -v n="$1" 'BEGIN {
    if (n >= 1000000) s = sprintf("%.1fM", n / 1000000)
    else if (n >= 1000) s = sprintf("%.1fk", n / 1000)
    else { print n; exit }
    sub(/\.0/, "", s); print s
  }'
}

# --- line 1: model, repository, branch ---
ws_name="--"
[[ -n "$workspace" ]] && ws_name=$(basename "$workspace" | LC_ALL=C tr -d '\000-\037\177')
branch=$(git -C "$workspace" branch --show-current 2>/dev/null || echo "--")
branch="${branch:-"--"}"
echo "${model} ▸ ${ws_name} ⎇ ${branch}"

# --- line 2: context forecast and cache countdown ---
if ((ctx_window > 0)); then
  if [[ -n "$ctx_pct" ]]; then pct=${ctx_pct%.*}; else pct=$((ctx_tokens * 100 / ctx_window)); fi
  # 1M windows turn cloudy at 15% (~150k tokens): compacting near 200k is cheaper than near 250k+
  clear_max=25; ((ctx_window >= 500000)) && clear_max=15
  if ((pct < clear_max)); then f_icon='☀' f_word='Clear' f_color=yellow
  elif ((pct < 50)); then f_icon='☁' f_word='Cloudy' f_color=cyan
  elif ((pct < 75)); then f_icon='☂' f_word='Showers' f_color=blue
  elif ((pct < 90)); then f_icon='☇' f_word='Storm' f_color=magenta
  else f_icon='↯' f_word='Compact soon' f_color=red; fi

  # The last 12 context sizes of this session, one per change, for the sparkline.
  history=()
  if [[ "$session" =~ ^[A-Za-z0-9_-]+$ ]]; then
    state_dir="${XDG_STATE_HOME:-$HOME/.local/state}/claude-statusline"
    hist_file="$state_dir/$session"
    if [[ ! -f "$hist_file" ]]; then
      mkdir -p "$state_dir"
      find "$state_dir" -type f -mtime +7 -delete 2>/dev/null
    fi
    # Numbers only, so word splitting is safe; mapfile is missing from macOS's bash 3.2.
    [[ -f "$hist_file" ]] && history=($(grep -E '^[0-9]+$' "$hist_file"))
    last=""
    ((${#history[@]} > 0)) && last=${history[${#history[@]} - 1]}
    if ((ctx_tokens > 0)) && [[ "$last" != "$ctx_tokens" ]]; then
      history+=("$ctx_tokens")
      # A negative offset past the start gives nothing, so clamp it.
      ((${#history[@]} > 12)) && history=("${history[@]:${#history[@]}-12}")
      printf '%s\n' "${history[@]}" >"$hist_file"
    fi
  fi

  line="$(color $f_color)${BOLD}${f_icon} ${f_word}${RESET} ${pct}% of context${DIM} $(short "$ctx_tokens") / $(short "$ctx_window")${RESET}"

  if ((${#history[@]} > 0)); then
    bars='▁▂▃▄▅▆▇█'
    top=1
    for t in "${history[@]}"; do ((t > top)) && top=$t; done
    spark=""
    for t in "${history[@]}"; do spark+="${bars:$((t * 7 / top)):1}"; done
    line+="${DIM}  last turns ${RESET}$(color $f_color)${spark}${RESET}"
    if ((${#history[@]} > 1)); then
      delta=$((history[${#history[@]} - 1] - history[${#history[@]} - 2]))
      if ((delta > 0)); then line+="${DIM} ▲ +$(short "$delta") last turn${RESET}"
      else line+="${DIM} ▼ $(short $((-delta))) last turn${RESET}"; fi
    fi
  fi

  if [[ -n "$cache_expires" ]]; then
    left=$((cache_expires - now))
    if ((left <= 0)); then
      line+="  $(color red)${DIM}❄ cache cold since $(date -r "$cache_expires" +%H:%M 2>/dev/null || date -d "@$cache_expires" +%H:%M)${RESET}"
    else
      clock=$(printf '%d:%02d' $((left / 60)) $((left % 60)))
      if ((left < 60)); then line+="  $(color yellow)❄ cache ${clock}${RESET}"
      else line+="  ❄ cache ${clock}"; fi
    fi
  fi
  echo "$line"
fi

# --- line 3: rate-limit windows and session cost ---
# Five cells, each filled in eighths.
bar() {
  awk -v p="$1" 'BEGIN {
    split("▁ ▂ ▃ ▄ ▅ ▆ ▇ █", b, " ")
    if (p < 0) p = 0; if (p > 100) p = 100
    f = p / 100 * 5
    for (i = 0; i < 5; i++) {
      c = f - i; if (c < 0) c = 0; if (c > 1) c = 1
      printf "%s", b[int(c * 7 + 0.5) + 1]
    }
  }'
}
countdown() {
  local m=$(((${1} + 59) / 60))
  if ((m < 1)); then echo now
  elif ((m < 60)); then echo "${m}m"
  elif ((m < 1440)); then printf '%dh%02d\n' $((m / 60)) $((m % 60))
  else echo "$((m / 1440))d$((m / 60 % 24))h"; fi
}

parts=()
first=1
for kind in 5h 7d spend; do
  case $kind in
    5h) p=$rate_5h r=$reset_5h ;; 7d) p=$rate_7d r=$reset_7d ;; spend) p=$rate_spend r=$reset_spend ;;
  esac
  [[ -z "$p" ]] && continue
  [[ -n "$r" ]] && ((${r%.*} <= now)) && continue # past its reset: wait for a fresh reading
  pi=$(printf '%.0f' "$p")
  if ((pi >= 90)); then c=red; elif ((pi >= 75)); then c=yellow; else c=green; fi
  part="${DIM}${kind} ${RESET}$(color $c)$(bar "$p") ${pi}%${RESET}"
  # The first window always says when it resets; the others only once they run high.
  if [[ -n "$r" ]] && ((first || pi >= 75)); then
    part+="${DIM} · resets $(countdown $((${r%.*} - now)))${RESET}"
  fi
  parts+=("$part")
  first=0
done
if awk -v c="$cost" 'BEGIN { exit !(c > 0) }'; then
  parts+=("${DIM}$(printf '$%.2f' "$cost") session${RESET}")
fi
if ((${#parts[@]} > 0)); then
  out="${DIM}⏱ ${RESET}${parts[0]}"
  for part in "${parts[@]:1}"; do out+="${DIM} · ${RESET}${part}"; done
  echo "$out"
fi
