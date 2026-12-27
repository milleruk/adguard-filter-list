#!/usr/bin/env bash
# Retire the legacy blocklist job in small, reversible steps. Run as root, one step at a time:
#
#   bash legacy-retire.sh check      read-only: shows what the other steps would act on
#   bash legacy-retire.sh disable    saves the crontab and script, then comments out the one legacy line
#   bash legacy-retire.sh stuck      read-only: shows any run older than an hour, and the exact command to end it
#   bash legacy-retire.sh terminate PID...   ends that one stuck run without letting it commit or push
#   bash legacy-retire.sh drain      waits for a normal run to finish; never kills anything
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
MIN_AGE=${MIN_AGE:-3600} SAMPLE=${SAMPLE:-15}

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
    cmd=$(cat "$d/cmdline" 2>/dev/null | tr '\0' ' ') || continue
    [ -n "$cmd" ] || continue
    case "$cmd" in *"$JOB"*|*hostlist-compiler*) echo "$pid $cmd" | cut -c1-160 | mask; continue;; esac
    case "$(readlink "$d/cwd" 2>/dev/null)/" in "$WORK"/*) echo "$pid $cmd" | cut -c1-160 | mask;; esac
  done
}

stat_field()  { sed 's/.*) //' "/proc/$1/stat" 2>/dev/null | cut -d' ' -f"$2"; }  # fields counted after the name
state_of()    { stat_field "$1" 1; }
started()     { stat_field "$1" 20; }
alive()       { local st; st=$(state_of "$1"); [ -n "$st" ] && [ "$st" != Z ] && [ "$st" != X ]; }
command_of()  { tr '\0' ' ' < "/proc/$1/cmdline" 2>/dev/null | cut -c1-140 | mask; }
# Seconds since the process began. Uses the kernel's own clock, because a container's /proc/uptime can differ.
age_of() {
  python3 -c 'import os,sys,time
print(int(time.clock_gettime(time.CLOCK_BOOTTIME) - int(sys.argv[1]) / os.sysconf("SC_CLK_TCK")))' "$(started "$1")" 2>/dev/null
}
cpu_ticks() { local p t=0 a b; for p in "$@"; do a=$(stat_field "$p" 12); b=$(stat_field "$p" 13); t=$((t + ${a:-0} + ${b:-0})); done; echo "$t"; }
tree_of() {  # a process and all its descendants, parents first
  local list="$1" queue="$1" next p kids
  while [ -n "$queue" ]; do
    next=""
    for p in $queue; do
      kids=$(awk -v want="$p" '/^Pid:/{pid=$2} /^PPid:/{if ($2 == want) print pid}' /proc/[0-9]*/status 2>/dev/null | sort -n | tr '\n' ' ')
      next+="$kids"
    done
    queue=${next% }; [ -n "$queue" ] && list+=" $queue"
  done
  echo $list
}
job_roots() {  # legacy processes whose parent is not itself a legacy process
  local ids pid pp; ids=" $(job_processes | awk '{print $1}' | tr '\n' ' ')"
  for pid in $ids; do pp=$(awk '/^PPid:/{print $2}' "/proc/$pid/status" 2>/dev/null); case "$ids" in *" $pp "*) ;; *) echo "$pid";; esac; done
}
show_tree() { local p; for p in "$@"; do printf '  %-7s state %s  age %ss  %s\n' "$p" "$(state_of "$p")" "$(age_of "$p")" "$(command_of "$p")"; done; }
copy_state() { (cd "$WORK" && git rev-parse HEAD; git diff --cached | sha256sum; sha256sum blocklist invalid_domains.txt hostlist-compiler-config.json script.sh) | sha256sum; }
session_of() {  # every process in the same session or process group as $1
  local d st; for d in /proc/[0-9]*; do st=$(sed 's/.*) //' "$d/stat" 2>/dev/null) || continue; set -- "$1" $st; { [ "$4" = "$1" ] || [ "$5" = "$1" ]; } && echo "${d#/proc/}"; done | sort -n | tr '\n' ' '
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
  local p
  echo "Schedule"
  echo "  active legacy lines: $(live_lines)   already retired: $(retired_lines)"
  crontab -l 2>/dev/null | grep -F "$JOB" | sed 's/^/    /'
  echo "  other triggers: $(other_triggers | tr '\n' ' ')"
  echo "Running now"; job_processes | sed 's/^/  /'
  for p in $(job_roots); do [ "$(age_of "$p")" -ge "$MIN_AGE" ] && echo "  A run has lasted over $((MIN_AGE / 60)) minutes. After disable, use: stuck"; done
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

do_stuck() {
  local root tree found=0
  for root in $(job_roots); do
    [ "$(age_of "$root")" -ge "$MIN_AGE" ] || continue
    found=1; tree=$(tree_of "$root")
    echo "Stuck run:"; show_tree $tree
    echo "To end exactly this run, after disable:"; echo "  bash legacy-retire.sh terminate $tree"
  done
  [ "$found" = 1 ] || echo "No legacy run is older than $((MIN_AGE / 60)) minutes."
}

# Freeze first, then end the parents before the compiler. If the compiler were ended first, the script would see it
# exit and go straight on to strip, commit and push.
do_terminate() {
  local root="${1:-}" tree p before_copy before_main marks="" parents="" rest="" c1 c2 i running
  [ -n "$root" ] || die "give the process IDs shown by: stuck"
  [ -s "$STATE/disabled.at" ] && [ "$(live_lines)" = 0 ] || die "disable the schedule first, or a new run will start"
  for p in "$@"; do case "$p" in ''|*[!0-9]*) die "not a process ID: $p";; esac; alive "$p" || die "process $p does not exist. Nothing was changed."; done
  tree=$(tree_of "$root")
  [ "$(echo $tree | tr ' ' '\n' | sort -n | tr '\n' ' ')" = "$(echo "$@" | tr ' ' '\n' | sort -n | tr '\n' ' ')" ] ||
    die "the process tree is now: $tree. That is not what you listed. Nothing was changed."
  [ "$(session_of "$root")" = "$(echo $tree | tr ' ' '\n' | sort -n | tr '\n' ' ')" ] ||
    die "session and group $root contain $(session_of "$root"), which does not match the tree. Nothing was changed."
  case " $(job_roots | tr '\n' ' ') " in *" $root "*) ;; *) die "$root is not the top of a legacy run";; esac
  case "$(command_of "$root")" in *"$JOB"*) ;; *) die "$root was not started from $JOB";; esac
  for p in $(job_processes | awk '{print $1}'); do case " $tree " in *" $p "*) ;; *) die "another legacy run is active (process $p). Wait for it to finish. Nothing was changed.";; esac; done
  for p in $tree; do
    [ "$p" -gt 1 ] && [ "$p" != "$$" ] || die "refusing to act on process $p"
    case "$(cat "/proc/$p/comm")" in AdGuardHome) die "the tree contains AdGuard Home";; git*) die "git is running in this tree. Nothing was changed.";; esac
  done
  [ "$(age_of "$root")" -ge "$MIN_AGE" ] || die "this run is under $((MIN_AGE / 60)) minutes old. Use drain."
  echo "Watching for activity for $SAMPLE seconds"
  c1=$(cpu_ticks $tree); sleep "$SAMPLE"; c2=$(cpu_ticks $tree)
  [ $((c2 - c1)) -le 5 ] || die "the run is using the processor, so it may not be stuck. Nothing was changed."

  { date -u; show_tree $tree; for p in $tree; do echo "--- $p waits in: $(cat "/proc/$p/wchan" 2>/dev/null)"; ls -l "/proc/$p/fd" 2>/dev/null | awk '{print $9, $10, $11}'; done; } > "$STATE/stuck-run.txt" 2>&1
  before_copy=$(copy_state); before_main=$(main_commit); [ -n "$before_main" ] || die "cannot read main on GitHub. Nothing was changed."
  for p in $tree; do marks+="$p:$(started "$p") "; done
  install_guard || die "could not block pushes. No process was touched."

  thaw() { local q; for q in $(echo $tree | tr ' ' '\n' | sort -rn); do kill -CONT "$q" 2>/dev/null; done; }
  for p in $tree; do [ "$(started "$p")" = "$(echo "$marks" | tr ' ' '\n' | sed -n "s/^$p://p")" ] || die "process $p has changed identity. No process was touched."; done
  kill -STOP $tree
  for i in $(seq 50); do running=""; for p in $tree; do [ "$(state_of "$p")" = T ] || running+="$p "; done; [ -z "$running" ] && break; sleep 0.2; done
  if [ -n "$running" ] || [ "$(tree_of "$root")" != "$tree" ] || [ "$(copy_state)" != "$before_copy" ]; then
    thaw; die "the tree could not be frozen cleanly (${running:-it changed}). It was left as it was; pushes stay blocked."
  fi
  echo "Frozen: $tree"

  for p in $tree; do case "$(command_of "$p")" in *"$JOB"*) parents+="$p ";; *) rest+="$p ";; esac; done
  kill -KILL $parents
  for i in $(seq 50); do running=""; for p in $parents; do alive "$p" && running+="$p "; done; [ -z "$running" ] && break; sleep 0.2; done
  [ -z "$running" ] || die "parent still present: $running. The compiler is still frozen, so nothing can continue. Get help before going on."
  echo "Ended first, the script itself: $parents"
  [ -n "$rest" ] && kill -KILL $rest 2>/dev/null
  for i in $(seq 50); do running=""; for p in $rest; do alive "$p" && running+="$p "; done; [ -z "$running" ] && break; sleep 0.2; done
  [ -z "$running" ] || die "still present: $running. The script is gone, so nothing can be pushed."
  echo "Then the compiler and its helpers: $rest"

  sleep 3
  [ "$(copy_state)" = "$before_copy" ] && ok "no commit, nothing staged, blocklist and invalid_domains.txt untouched" || bad "the working copy changed"
  [ "$(main_commit)" = "$before_main" ] && ok "main on GitHub has not moved" || bad "main on GitHub has moved"
  [ -e "$WORK/.git/index.lock" ] && note "a Git lock file remains in the old copy; leave it" || ok "no Git lock left behind"
  [ "$(adguard_id)" = "$(cat "$STATE/adguard.before")" ] && adguard_answers >/dev/null && ok "AdGuard Home has not restarted and answers DNS" || bad "check AdGuard Home"
  [ "$BAD" = 0 ] && echo "The stuck run has ended. Next: drain." || return 1
}

do_drain() {
  [ "$(live_lines)" = 0 ] || die "disable the schedule first"
  local waited=0 clear=0 now seen=""
  while :; do
    now=$(job_processes)
    if [ -z "$now" ]; then clear=$((clear + 1)); [ "$clear" -ge 3 ] && break
    else clear=0; [ "$now" = "$seen" ] || { echo "$(date +%T) waiting for:"; echo "$now" | sed 's/^/  /'; }; seen=$now; fi
    [ "$waited" -ge "$WAIT" ] && die "still running after $((WAIT / 60)) minutes. Nothing was killed. If one is over an hour old, use: stuck"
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

install_guard() {
  our_hook && return 0
  local h; h=$(hook_path); mkdir -p "$(dirname "$h")" || return 1
  if [ -e "$h" ]; then mv "$h" "$h.before-retirement" || return 1; fi
  printf '#!/bin/sh\n# MILLERDNS-RETIRED: the V2 pipeline owns main. See legacy-retire.sh\necho "Push blocked: this working copy is retired." >&2\nexit 1\n' > "$h" && chmod 755 "$h" || return 1
  echo "Pushes from $WORK are now blocked."
}

do_guard() {
  [ -f "$STATE/working-copy.tar.gz" ] || die "make the backup first"
  our_hook && { echo "Pushes are already blocked."; return 0; }
  install_guard || die "could not install the push block"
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
  check|disable|stuck|drain|backup|guard|verify|rollback) "do_$1";;
  terminate) shift; do_terminate "$@";;
  *) sed -n '2,15p' "$0"; exit 2;;
esac
