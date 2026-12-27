#!/usr/bin/env bash
# MillerDNS production server check. READ-ONLY: it changes, stops and uploads nothing.
# Run as root:  sudo bash server-check.sh > server-check.txt 2>&1
# Common secrets are masked, but read the output before you share it.
export LC_ALL=C GIT_OPTIONAL_LOCKS=0
WORDS='adguard-filter|hostlist-compiler|invalid_domains|oisd'
FOLDERS="/home/adguard-filter-list /opt/adguard-filter-list"

mask() {
  sed -E \
    -e 's#(https?://)[^/@[:space:]]+@#\1***@#g' \
    -e 's#(gh[a-z]_|github_pat_|glpat-)[A-Za-z0-9_-]+#\1***#g' \
    -e 's#((authorization|bearer|cookie)["'"'"']?[[:space:]]*[=:]?[[:space:]]).*#\1***#Ig' \
    -e 's#((token|secret|passw(or)?d|api_?key)["'"'"']?[[:space:]]*[=:]?[[:space:]]*)[^[:space:]]+#\1***#Ig' \
    -e 's#[A-Za-z0-9_+=-]{36,}#***#g' \
    -e 's#[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}#***@***#g' \
    -e 's#\b([0-9]{1,3}\.){3}[0-9]{1,3}\b#x.x.x.x#g'
}
part() { printf '\n===== %s =====\n' "$1"; }

{
part "1. System"
date -u; uname -sr; grep PRETTY_NAME /etc/os-release; [ "$(id -u)" = 0 ] || echo "NOT ROOT: some results will be missing"

part "2. Folders"
ls -ld $FOLDERS 2>/dev/null
find /home /opt /root /srv /usr/local -xdev -type d -name node_modules -prune -o -type f -name hostlist-compiler-config.json -print 2>/dev/null

part "3. Scheduler: cron"
cut -d: -f1 /etc/passwd | while read -r u; do crontab -l -u "$u" 2>/dev/null | grep -vE '^[[:space:]]*(#|$)' | sed "s/^/[$u] /"; done
grep -rnE "$WORDS|script\.sh" /etc/crontab /etc/cron.* 2>/dev/null

part "4. Scheduler: systemd and containers"
systemctl list-timers --all --no-pager 2>/dev/null | head -40
units=$(grep -rlE "$WORDS|script\.sh" /etc/systemd /usr/lib/systemd /home/*/.config/systemd /root/.config/systemd 2>/dev/null)
for f in $units; do echo "--- $f"; cat "$f"; done
command -v docker >/dev/null && docker ps -a --format '{{.Names}} | {{.Image}} | {{.Status}}'

part "5. Scripts that mention this project"
scripts=$(grep -rIlE --exclude-dir={node_modules,.git,proc,sys} --include='*.sh' --include='*.py' --include='*.js' --include='*.pl' "$WORDS" /home /opt /root /srv /usr/local/bin /usr/local/sbin /etc 2>/dev/null | sort -u)
echo "$scripts"
for f in $scripts; do
  [ "$(basename "$f")" = "$(basename "$0")" ] && continue
  [ "$(wc -c < "$f")" -gt 20000 ] && { echo "--- $f (long, not shown)"; continue; }
  echo "--- $f  sha256 $(sha256sum "$f" | cut -c1-16)"; cat "$f"
done

part "6. Working copies"
for d in $FOLDERS; do
  [ -d "$d/.git" ] || continue
  g="git -c safe.directory=$d -C $d"
  echo "--- $d"; $g log -1 --format='%h %ci'; $g branch --show-current; $g status --short | head -20
  $g remote -v; echo "credential helper: $($g config --get credential.helper)"
  $g diff HEAD -- script.sh hostlist-compiler-config.json | head -80
done
echo "Repository script.sh starts: 55238410a4b4e42d"

part "7. Tools"
for t in hostlist-compiler node npm git; do printf '%s: ' "$t"; command -v "$t" || echo missing; done
node --version 2>/dev/null
timeout 20 npm ls -g --depth=0 2>/dev/null
ls /root/.ssh /home/*/.ssh 2>/dev/null

part "8. Recent runs"
journalctl --since '3 days ago' --no-pager 2>/dev/null | grep -E "CRON|$WORDS" | grep -E "$WORDS|script\.sh" | tail -20
find $FOLDERS -maxdepth 1 -type f -printf '%TY-%Tm-%Td %TH:%TM %s %p\n' 2>/dev/null | sort | tail -20
find /var/log /home /opt /root -xdev -maxdepth 3 -name '*.log' -newermt '-3 days' 2>/dev/null | xargs -r grep -lE "$WORDS" 2>/dev/null

part "9. Does anything else read these files?"
grep -rIlE --exclude-dir={node_modules,.git} 'adguard-filter-list' /etc /var/www /srv 2>/dev/null
command -v lsof >/dev/null && lsof +D /home/adguard-filter-list 2>/dev/null | head

part "End"
} 2>&1 | mask
