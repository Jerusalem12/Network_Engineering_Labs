#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash verify.sh
d() { docker exec "clab-enterprise-$1" "${@:2}"; }
restore() {
  d branch ip link set eth1 up || true
  d edge ip link set eth3 up || true
}
trap restore EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
wait_path() {
  local node="$1" dest="$2" hop="$3" started
  started=$(date +%s)
  for ((i=0;i<90;i++)); do
    if d "$node" ip -4 route get "$dest" | grep -Fq "via $hop " &&
       d branch ping -I 10.255.0.1 -c 1 -W 1 203.0.113.10 >/dev/null; then
      echo "PASS: $node -> $dest via $hop; observed recovery within $(( $(date +%s)-started ))s of polling start"
      return 0
    fi
    sleep 1
  done
  echo "FAIL: expected path $hop not reachable"
  return 1
}
echo "=== OSPF link failure ==="
d branch ip link set eth1 down
wait_path branch 10.255.0.3 10.0.12.2
d branch vtysh -c "show ip route ospf"
d branch ip link set eth1 up
wait_path branch 10.255.0.3 10.0.13.2
echo "=== Primary eBGP link failure ==="
d edge ip link set eth3 down
wait_path edge 203.0.113.10 192.0.2.6
d edge vtysh -c "show bgp ipv4 unicast 203.0.113.10/32"
d edge ip link set eth3 up
wait_path edge 203.0.113.10 192.0.2.2
echo "PASS: alternate paths and restoration"
