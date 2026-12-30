#!/bin/sh
# Exercise the shell against a stand-in CLI. Never call the real Docker daemon.
set -eu
cd "$(dirname "$0")/.."
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT HUP INT TERM
export TEST_LOG="$temp/log" PATH="$temp:$PATH"
cat > "$temp/docker" <<'MOCK'
#!/bin/sh
printf '%s\n' "$*" >> "$TEST_LOG"
case "$*" in
  'inspect --type container --format '*) printf '%s\n' "${TEST_LABEL:-nathan-v1}" ;;
  'exec nathan tailscale status --json') printf '{\n  "Self": {\n    "DNSName": "%s."\n  }\n}\n' "$TEST_DNS" ;;
esac
MOCK
cat > "$temp/sudo" <<'MOCK'
#!/bin/sh
exec "$@"
MOCK
chmod +x "$temp/docker" "$temp/sudo"
TEST_DNS=nathan.tail7c3c5a.ts.net sh portfolio.sh public
grep -Fx 'exec nathan tailscale funnel --bg --https=443 --set-path=/projects /portfolio/projects.html' "$TEST_LOG"
for asset in pit-engineer.webp pit-principal.webp; do
  grep -Fx "exec nathan tailscale funnel --bg --https=443 --set-path=/assets/$asset /portfolio/assets/$asset" "$TEST_LOG"
done
grep -Fx 'exec nathan tailscale funnel --bg --https=443 --set-path=/projects/rule-replay-lab /portfolio/projects/rule-replay-lab.html' "$TEST_LOG"
grep -Fx 'exec nathan tailscale funnel --bg --https=443 /portfolio/index.html' "$TEST_LOG"
grep -Fx 'exec nathan tailscale funnel --bg --https=443 --set-path=/assets/sf26.js /portfolio/assets/sf26.js' "$TEST_LOG"
if grep -E 'funnel.* /portfolio/?$' "$TEST_LOG"; then exit 1; fi
: > "$TEST_LOG"
sh portfolio.sh private
grep -Fx 'exec nathan tailscale serve --bg --https=443 --set-path=/projects /portfolio/projects.html' "$TEST_LOG"
for asset in pit-engineer.webp pit-principal.webp; do
  grep -Fx "exec nathan tailscale serve --bg --https=443 --set-path=/assets/$asset /portfolio/assets/$asset" "$TEST_LOG"
done
grep -Fx 'exec nathan tailscale serve --bg --https=443 --set-path=/projects/rule-replay-lab /portfolio/projects/rule-replay-lab.html' "$TEST_LOG"
grep -Fx 'exec nathan tailscale serve --bg --https=443 --set-path=/assets/sf26.js /portfolio/assets/sf26.js' "$TEST_LOG"
: > "$TEST_LOG"
if TEST_DNS=nathan-1.tail7c3c5a.ts.net sh portfolio.sh public; then exit 1; fi
if grep -F ' funnel ' "$TEST_LOG"; then exit 1; fi
: > "$TEST_LOG"
if TEST_LABEL=unrelated sh portfolio.sh public; then exit 1; fi
if grep -F 'exec nathan' "$TEST_LOG"; then exit 1; fi
sh portfolio.sh unpublish
grep -Fx 'exec nathan tailscale funnel --https=443 --set-path=/projects off' "$TEST_LOG"
for asset in pit-engineer.webp pit-principal.webp; do
  grep -Fx "exec nathan tailscale funnel --https=443 --set-path=/assets/$asset off" "$TEST_LOG"
done
grep -Fx 'exec nathan tailscale funnel --https=443 --set-path=/projects/rule-replay-lab off' "$TEST_LOG"
grep -Fx 'exec nathan tailscale funnel --https=443 off' "$TEST_LOG"
grep -Fx 'exec nathan tailscale funnel --https=443 --set-path=/assets/sf26.js off' "$TEST_LOG"
printf '%s\n' 'PASS: correct hostname, no publish on collision, unrelated container untouched, unpublish scoped to nathan.'
