#!/bin/sh
set -eu
cd "$(dirname "$0")"
NODE=nathan
EXPECTED_DNS=nathan.tail7c3c5a.ts.net
LABEL=dev.nathannunes.portfolio
PROJECT=/projects/rule-replay-lab
PIT=/projects
CREW_ASSETS="pit-engineer.webp pit-principal.webp"
test -r "$PWD/public/index.html" || { echo "Missing public/index.html" >&2; exit 1; }
if [ "$(id -u)" = 0 ]; then d() { docker "$@"; }; else d() { sudo docker "$@"; }; fi
ours() {
  [ "$(d inspect --type container --format '{{index .Config.Labels "dev.nathannunes.portfolio"}}' "$NODE" 2>/dev/null || true)" = nathan-v1 ] ||
    { echo "Portfolio node is missing or not managed by this script. Run: sh portfolio.sh start" >&2; exit 1; }
}
ts() { d exec "$NODE" tailscale "$@"; }
check_dns() {
  actual=$(ts status --json | sed -n 's/^[[:space:]]*"DNSName": "\([^"]*\)".*/\1/p' | head -n 1)
  if [ "${actual%.}" != "$EXPECTED_DNS" ]; then
    printf 'Expected %s, got %s. Check the node name and tailnet before publishing.\n' "$EXPECTED_DNS" "${actual:-no hostname}" >&2
    exit 1
  fi
}
publish_files() {
  method=$1
  test -r "$PWD/public/assets/sf26.js" || { echo "Missing public/assets/sf26.js; pull the complete checkout" >&2; exit 1; }
  test -r "$PWD/public$PROJECT.html" || { echo "Missing built Rule Replay Lab page; pull the complete checkout" >&2; exit 1; }
  test -r "$PWD/public$PIT.html" || { echo "Missing project pit lane page; pull the complete checkout" >&2; exit 1; }
  for asset in $CREW_ASSETS; do
    test -r "$PWD/public/assets/$asset" || { echo "Missing pit crew asset $asset; pull the complete checkout" >&2; exit 1; }
  done
  for asset in $CREW_ASSETS; do
    ts "$method" --bg --https=443 --set-path="/assets/$asset" "/portfolio/assets/$asset"
  done
  ts "$method" --bg --https=443 --set-path="$PIT" "/portfolio$PIT.html"
  ts "$method" --bg --https=443 --set-path="$PROJECT" "/portfolio$PROJECT.html"
  ts "$method" --bg --https=443 --set-path=/assets/sf26.js /portfolio/assets/sf26.js
  ts "$method" --bg --https=443 /portfolio/index.html
  ts "$method" status
}
case "${1:-start}" in
  start)
    if d inspect --type container "$NODE" >/dev/null 2>&1; then
      ours
      d start "$NODE" >/dev/null
    else
      d run -d --name "$NODE" --label "$LABEL=nathan-v1" --restart unless-stopped \
        -e TS_HOSTNAME="$NODE" -e TS_USERSPACE=true -e TS_ACCEPT_DNS=false \
        -e TS_STATE_DIR=/var/lib/tailscale -e TS_AUTH_ONCE=true -e TS_SOCKET=/var/run/tailscale/tailscaled.sock \
        -v nathan-portfolio-tailstate:/var/lib/tailscale \
        --mount "type=bind,source=$PWD/public,target=/portfolio,readonly" \
        tailscale/tailscale:stable >/dev/null
    fi
    remaining=20
    until d exec "$NODE" test -S /var/run/tailscale/tailscaled.sock 2>/dev/null; do
      [ "$remaining" -gt 0 ] || { d logs --tail 24 "$NODE"; exit 1; }
      remaining=$((remaining - 1))
      sleep 1
    done
    d exec -it "$NODE" tailscale up --hostname="$NODE" --accept-dns=false
    ;;
  private)
    ours; publish_files serve ;;
  public)
    ours; check_dns; publish_files funnel ;;
  unpublish)
    ours
    if ts funnel --https=443 --set-path="$PROJECT" off; then :; fi
    if ts funnel --https=443 --set-path="$PIT" off; then :; fi
    if ts funnel --https=443 --set-path=/assets/sf26.js off; then :; fi
    for asset in $CREW_ASSETS; do
      if ts funnel --https=443 --set-path="/assets/$asset" off; then :; fi
    done
    ts funnel --https=443 off ;;
  status)
    ours; ts serve status ;;
  stop)
    ours; d stop "$NODE" ;;
  *)
    echo "Usage: sh portfolio.sh {start|private|public|unpublish|status|stop}" >&2; exit 2 ;;
esac
