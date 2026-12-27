#!/usr/bin/env bash
# Retire the legacy blocklist job in small, reversible steps. Run as root, one step at a time:
#
#   bash legacy-retire.sh check      read-only: shows what the other steps would act on
#   bash legacy-retire.sh disable    saves the crontab and script, then comments out the one legacy line
#   bash legacy-retire.sh drain      waits for a run in progress to finish; never kills anything
#   bash legacy-retire.sh backup     archives the whole working copy, including data/, and checks the archive
#   bash legacy-retire.sh guard      stops pushes from the old working copy
#   bash legacy-retire.sh verify     read-only: job off, AdGuard Home answering, public list unchanged
#   bash legacy-retire.sh rollback   removes the guard and restores the line (refused once V2 is on main)
#
# It never stops AdGuard Home, never edits the working copy's files and never touches GitHub.
set -uo pipefail
export LC_ALL=C
umask 077
WORK=${WORK:-/home/adguard-filter-list}
STATE=${STATE:-/root/legacy-retirement}
REPO=${REPO:-https://github.com/milleruk/adguard-filter-list}
LIST=${LIST:-$REPO/blob/main/blocklist?raw=true}
V2_MARK=${V2_MARK:-https://raw.githubusercontent.com/milleruk/adguard-filter-list/main/config/profiles.json}
WAIT=${WAIT:-1800} PAUSE=${PAUSE:-30}
TAG='#MILLERDNS-RETIRED# '
JOB="$WORK/script.sh"
BAD=0

die()  { echo "STOPPED: $*" >&2; exit 1; }
ok()   { echo "  OK    $*"; }
note() { echo "  NOTE  $*"; }
bad()  { echo "  FAIL  $*"; BAD=1; }
mask() { sed -E 's#(https?://)[^/@[:space:]]+@#\1***@#g; s#(gh[a-z]_|github_pat_)[A-Za-z0-9_]+#\1***#g'; }
g()    { git -C "$WORK" "$@"; }

[ "$(id -u)" = 0 ] || die "run this as root"
[ -d "$WORK/.git" ] || die "$WORK is not a git working copy"
[ -f "$JOB" ] || die "$JOB not found"
cd /

live_lines()    { crontab -l 2>/dev/null | grep -vE '^[[:space:]]*#' | grep -cF "$JOB"; }
retired_lines() { crontab -l 2>/dev/null | grep -F "$TAG" | grep -cF "$JOB"; }

# Processes that belong to the legacy job: started from the script, or working inside its folder.
job_processes() {
  local skip=" $$ " p=$$ d pid cmd
  while p=$(awk '/^PPid:/{print $2}' "/proc/$p/status" 2>/dev/null) && [ "${p:-0}" -gt 0 ]; do skip+="$p "; done
  for d in /proc/[0-9]*; do
    pid=${d#/proc/}
    case "$skip" in *" $pid "*) continue;; esac
    cmd=$(tr '\0' ' ' < "$d/cmdline" 2>/dev/null) || continue
    [ -n "$cmd" ] || continue
    case "$cmd" in *"$JOB"*|*hostlist-compiler*) echo "$pid $cmd" | cut -c1-160 | mask; continue;; esac
    case "$(readlink "$d/cwd" 2>/dev/null)/" in "$WORK"/*) echo "$pid $cmd" | cut -c1-160 | mask;; esac
  done
}

other_triggers() {
  local u
  grep -rlF "$WORK" /etc/crontab /etc/cron.* /etc/systemd/system /lib/systemd/system 2>/dev/null
  cut -d: -f1 /etc/passwd | while read -r u; do
    [ "$u" = root ] && continue
    [ -n "$(crontab -l -u "$u" 2>/dev/null | grep -vE '^[[:space:]]*#' | grep -F "$WORK")" ] && echo "crontab of $u"
  done
}

adguard_pid() { pgrep -xo AdGuardHome; }
adguard_id()  { local p; p=$(adguard_pid) && echo "$p $(awk '{print $22}' "/proc/$p/stat")"; }
adguard_answers() {
  python3 - <<'PY'
import socket, subprocess, sys
q = b"\x12\x34\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00\x07example\x03com\x00\x00\x01\x00\x01"
for ip in ["127.0.0.1"] + subprocess.run(["hostname", "-I"], stdout=subprocess.PIPE).stdout.decode().split():
    if ":" in ip:
        continue
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(4); s.sendto(q, (ip, 53)); r = s.recv(4096)
        if r[:2] == q[:2] and r[3] & 15 == 0 and r[6:8] != b"\0\0":
            print(ip); sys.exit(0)
    except OSError:
        pass
sys.exit(1)
PY
}

list_facts() {  # prints "<sha256> <rules>"
  local t; t=$(mktemp); curl -fsSL --max-time 120 --retry 2 -o "$t" "$LIST" && [ -s "$t" ] && echo "$(sha256sum < "$t" | cut -c1-64) $(grep -c '^||' "$t")"
  local rc=$?; rm -f "$t"; return $rc
}
main_commit() { GIT_TERMINAL_PROMPT=0 git ls-remote "$REPO" refs/heads/main 2>/dev/null | cut -f1; }
hook_path()   { local h; h=$(g rev-parse --git-path hooks); case "$h" in /*) ;; *) h="$WORK/$h";; esac; echo "$h/pre-push"; }
our_hook()    { grep -qs MILLERDNS-RETIRED "$(hook_path)"; }

credentials() {
  local url helper f
  url=$(g remote get-url --push origin 2>/dev/null)
  echo "  push address: $(echo "$url" | mask)"
  case "$url" in
    *://*@*) echo "  -> a credential is stored inside $WORK/.git/config";;
    git@*|ssh://*) echo "  -> SSH key";;
  esac
  helper=$(g config --get-all credential.helper | tr '\n' ' '); [ -n "$helper" ] && echo "  credential helper: $helper"
  for f in /root/.git-credentials /root/.config/git/credentials; do
    [ -f "$f" ] && sed -E 's#//([^:/@]*):([a-z]+_)?[^@]*@#//\1:\2***@#' "$f" | sed "s#^#  $f: #"
  done
  [ -f /root/.config/gh/hosts.yml ] && echo "  GitHub command-line sign-in: /root/.config/gh/hosts.yml"
  for f in /root/.ssh/*.pub; do [ -f "$f" ] && echo "  SSH key $f: $(ssh-keygen -lf "$f" 2>/dev/null | cut -d' ' -f2)"; done
  return 0
}

do_check() {
  echo "Schedule"
  echo "  active legacy lines: $(live_lines)   already retired: $(retired_lines)"
  crontab -l 2>/dev/null | grep -F "$JOB" | sed 's/^/    /'
  echo "  other triggers: $(other_triggers | tr '\n' ' ')"
  echo "Running now"; job_processes | sed 's/^/  /'
  echo "Working copy"
  echo "  branch $(g rev-parse --abbrev-ref HEAD), commit $(g rev-parse --short HEAD), main on GitHub $(main_commit | cut -c1-7)"
  echo "  commits not on GitHub (as last fetched): $(g rev-list --count '@{u}..HEAD' 2>/dev/null || echo unknown)"
  g status --short | head -20 | sed 's/^/    /'
  [ -d "$WORK/data" ] && echo "  data/: $(find "$WORK/data" -type f | wc -l) files, $(du -sh "$WORK/data" | cut -f1)"
  echo "  whole folder $(du -sh "$WORK" | cut -f1); free in /root $(df -h --output=avail /root | tail -1 | tr -d ' ')"
  echo "GitHub credential (values hidden)"; credentials
  echo "AdGuard Home"
  echo "  process $(adguard_pid || echo 'not found'); answers DNS on $(adguard_answers || echo 'NO ADDRESS')"
  echo "Public list"; echo "  $(list_facts || echo 'NOT AVAILABLE')"
  [ "$(live_lines)" = 1 ] && [ -z "$(other_triggers)" ] && echo && echo "READY to disable." && return 0
  echo; echo "NOT READY: expected exactly one active line in root's crontab and no other trigger."; return 1
}

do_disable() {
  [ "$(retired_lines)" = 0 ] || die "already disabled"
  [ "$(live_lines)" = 1 ] || die "expected exactly one active line for $JOB, found $(live_lines). Nothing changed."
  mkdir -p "$STATE" && chmod 700 "$STATE" || die "cannot create $STATE"
  [ -e "$STATE/crontab.before" ] && die "$STATE already holds a saved crontab. Move it aside first."
  adguard_id > "$STATE/adguard.before" || die "AdGuard Home is not running. Nothing changed."
  adguard_answers > /dev/null || die "AdGuard Home does not answer DNS. Nothing changed."
  list_facts > "$STATE/list.before" || die "the public list cannot be read. Nothing changed."
  crontab -l > "$STATE/crontab.before" || die "cannot save the crontab"
  cp -p "$JOB" "$STATE/script.sh.local"
  awk -v job="$JOB" -v tag="$TAG" '!/^[ \t]*#/ && index($0, job) {print tag $0; next} {print}' "$STATE/crontab.before" > "$STATE/crontab.after"
  [ "$(diff "$STATE/crontab.before" "$STATE/crontab.after" | grep -c '^>')" = 1 ] || die "unexpected edit. Nothing changed."
  crontab "$STATE/crontab.after" || die "crontab was not accepted"
  crontab -l | cmp -s - "$STATE/crontab.after" || { crontab "$STATE/crontab.before"; die "crontab did not match; original restored"; }
  date -u +%FT%TZ > "$STATE/disabled.at"
  diff "$STATE/crontab.before" "$STATE/crontab.after"
  echo "Disabled. Saved in $STATE. A run already in progress is still going: next, drain."
}

do_drain() {
  [ "$(live_lines)" = 0 ] || die "disable the schedule first"
  local waited=0 clear=0 now
  while :; do
    now=$(job_processes)
    if [ -z "$now" ]; then clear=$((clear + 1)); [ "$clear" -ge 3 ] && break
    else clear=0; echo "$(date +%T) still running:"; echo "$now" | sed 's/^/  /'; fi
    [ "$waited" -ge "$WAIT" ] && die "still running after $((WAIT / 60)) minutes. Nothing was killed. See 'If a run will not finish' in the procedure."
    sleep "$PAUSE"; waited=$((waited + PAUSE))
  done
  main_commit > "$STATE/main.before"
  echo "No legacy process is running. main on GitHub: $(cut -c1-7 "$STATE/main.before")"
}

do_backup() {
  [ -s "$STATE/disabled.at" ] && [ "$(live_lines)" = 0 ] || die "disable the schedule first"
  [ -z "$(job_processes)" ] || die "a run is still in progress. Use drain."
  local tar="$STATE/working-copy.tar.gz" need free
  [ -e "$tar" ] && die "$tar already exists"
  need=$(du -sk "$WORK" | cut -f1); free=$(df -k --output=avail "$STATE" | tail -1)
  [ "$free" -gt "$((need + 204800))" ] || die "not enough space in $STATE: need $((need / 1024 + 200)) MB, have $((free / 1024)) MB"
  { g status --short; echo; g log -5 --format='%h %ci %s'; echo; echo "not pushed:"; g log --oneline '@{u}..HEAD'; echo "stashes:"; g stash list; } > "$STATE/git-state.txt" 2>&1
  g diff --binary HEAD > "$STATE/local-changes.patch"
  [ -d "$WORK/data" ] && (cd "$WORK" && find data -type f -print0 | sort -z | xargs -0 -r sha256sum) > "$STATE/data.sha256"
  tar --numeric-owner --acls --xattrs -C "$(dirname "$WORK")" -czpf "$tar.part" "$(basename "$WORK")" || die "archive failed"
  tar --acls --xattrs -C "$(dirname "$WORK")" -dzf "$tar.part" || die "the archive does not match the folder; $tar.part kept for inspection"
  mv "$tar.part" "$tar"
  (cd "$STATE" && sha256sum working-copy.tar.gz crontab.before script.sh.local > SHA256SUMS)
  echo "Backed up and compared with the original: $(du -h "$tar" | cut -f1)"
  [ -f "$STATE/data.sha256" ] && echo "data/: $(wc -l < "$STATE/data.sha256") files recorded"
  echo "Copy $STATE off this container. It may hold a GitHub credential, so keep it private."
}

do_guard() {
  [ -f "$STATE/working-copy.tar.gz" ] || die "make the backup first"
  our_hook && die "the guard is already in place"
  local h; h=$(hook_path); mkdir -p "$(dirname "$h")"
  [ -e "$h" ] && mv "$h" "$h.before-retirement"
  printf '#!/bin/sh\n# MILLERDNS-RETIRED: the V2 pipeline owns main. See legacy-retire.sh\necho "Push blocked: this working copy is retired." >&2\nexit 1\n' > "$h"
  chmod 755 "$h"
  echo "Pushes from $WORK are now blocked, even if someone runs script.sh by hand."
}

do_verify() {
  local was now
  [ -s "$STATE/disabled.at" ] || die "nothing to verify: the job was not disabled with this tool"
  echo "Disabled at $(cat "$STATE/disabled.at")"
  [ "$(live_lines)" = 0 ] && [ "$(retired_lines)" = 1 ] && ok "legacy line is commented out" || bad "legacy line is active or missing"
  crontab -l | cmp -s - "$STATE/crontab.after" && ok "every other crontab line is unchanged" || note "the crontab has been edited since"
  [ -z "$(other_triggers)" ] && ok "no other trigger found" || bad "other triggers: $(other_triggers | tr '\n' ' ')"
  [ -z "$(job_processes)" ] && ok "no legacy process running" || bad "legacy process running"
  our_hook && ok "pushes from the old copy are blocked" || bad "push guard missing"
  (cd "$STATE" && sha256sum --quiet -c SHA256SUMS >/dev/null 2>&1) && ok "backup is intact" || bad "backup missing or damaged"
  if [ -f "$STATE/data.sha256" ]; then
    (cd "$WORK" && sha256sum --quiet -c "$STATE/data.sha256" >/dev/null 2>&1) && ok "data/ is present and unchanged" || bad "data/ has changed"
  else note "there was no data/ folder"; fi
  was=$(cat "$STATE/adguard.before"); now=$(adguard_id)
  if [ -z "$now" ]; then bad "AdGuard Home is not running"
  elif [ "$was" = "$now" ]; then ok "AdGuard Home has not restarted"
  else note "AdGuard Home has restarted since; this tool does not restart it"; fi
  now=$(adguard_answers) && ok "AdGuard Home answers DNS on $now" || bad "AdGuard Home does not answer DNS"
  was=$(cat "$STATE/list.before"); now=$(list_facts)
  if [ -z "$now" ]; then bad "the public list is not available"
  elif [ "$was" = "$now" ]; then ok "public list is unchanged: ${now#* } rules"
  else note "the public list has changed: ${was#* } rules before, ${now#* } now. Expected only after an approved change."; fi
  was=$(cat "$STATE/main.before" 2>/dev/null); now=$(main_commit)
  if [ -z "$now" ]; then bad "cannot read main on GitHub"
  elif [ "$was" = "$now" ]; then ok "no new commits on main since the drain"
  else note "main has moved from ${was:0:7} to ${now:0:7}. Check who made the commits."; fi
  [ "$BAD" = 0 ] && echo "PASSED" || { echo "FAILED"; return 1; }
}

do_rollback() {
  [ "$(retired_lines)" = 1 ] || die "no retired line found"
  [ "$(live_lines)" = 0 ] || die "an active line already exists"
  local code; code=$(curl -sL -o /dev/null -w '%{http_code}' --max-time 30 "$V2_MARK")
  [ "$code" = 404 ] || die "V2 is on main, or that could not be checked (HTTP $code). The old job must not run against V2: it would strip exceptions and push. To undo V2, revert the merge on GitHub first."
  if our_hook; then local h; h=$(hook_path); rm -f "$h"; [ -e "$h.before-retirement" ] && mv "$h.before-retirement" "$h"; fi
  crontab -l | awk -v tag="$TAG" 'index($0, tag) == 1 {print substr($0, length(tag) + 1); next} {print}' > "$STATE/crontab.restored"
  crontab "$STATE/crontab.restored" || die "crontab was not accepted"
  [ "$(live_lines)" = 1 ] || die "the line was not restored. The original is $STATE/crontab.before"
  crontab -l | cmp -s - "$STATE/crontab.before" && echo "Crontab matches the original exactly." || echo "Legacy line restored; later crontab edits kept."
  mv "$STATE" "$STATE.rolled-back-$(date +%Y%m%d-%H%M%S)"
  echo "The job will run at its next scheduled time. The backup was kept."
}

case "${1:-}" in
  check|disable|drain|backup|guard|verify|rollback) "do_$1";;
  *) sed -n '2,13p' "$0"; exit 2;;
esac
