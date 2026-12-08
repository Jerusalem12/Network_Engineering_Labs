#!/usr/bin/env bash
# Run only against the named, isolated lab. Poll convergence instead of assuming fixed delays.
set -euo pipefail
d() { docker exec "clab-enterprise-$1" "${@:2}"; }
route_has() { d "$1" ip -4 route get "$2" | grep -Fq "via $3 "; }
ready() {
  route_has branch 10.255.0.3 10.0.13.2 &&
  route_has edge 203.0.113.10 192.0.2.2 &&
  d branch ping -I 10.255.0.1 -c 1 -W 1 203.0.113.10 >/dev/null
}
for ((i=0; i<90; i++)); do
  if ready; then break; fi
  sleep 2
done
ready || { echo "FAIL: baseline not converged"; exit 1; }
for node in branch core edge; do
  echo "=== $node OSPF ==="
  output=$(d "$node" vtysh -c "show ip ospf neighbor")
  printf '%s\n' "$output"
  test "$(grep -c 'Full/' <<< "$output")" -eq 2
done
echo "=== Edge BGP ==="
d edge vtysh -c "show bgp ipv4 unicast summary"
d edge vtysh -c "show bgp ipv4 unicast 203.0.113.10/32"
# Ensure both upstreams have a route back to the branch.
route_has isp1 10.255.0.1 192.0.2.1
route_has isp2 10.255.0.1 192.0.2.5
# Check exact route absence rather than default-route reachability.
if d edge vtysh -c "show bgp ipv4 unicast" | grep -Fq '198.51.100.99/32'; then
  echo "FAIL: unexpected prefix accepted"; exit 1
fi
d isp1 vtysh -c "show bgp ipv4 unicast neighbors 192.0.2.1 advertised-routes"
d branch vtysh -c "show ip route"
echo "PASS: baseline adjacency, reachability, preferred next hops and prefix rejection"
