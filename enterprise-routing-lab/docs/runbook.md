# Operations and troubleshooting runbook

Use a separate Linux VM. Install Docker and Containerlab from their official instructions. Deploy from the lab directory and use only isolated container interfaces.

## 1. Baseline checks

```bash
sudo docker exec clab-enterprise-branch vtysh -c 'show ip ospf neighbor'
sudo docker exec clab-enterprise-branch vtysh -c 'show ip ospf database'
sudo docker exec clab-enterprise-branch vtysh -c 'show ip route ospf'
sudo docker exec clab-enterprise-edge vtysh -c 'show bgp ipv4 unicast summary'
sudo docker exec clab-enterprise-edge vtysh -c 'show bgp ipv4 unicast 203.0.113.10/32'
sudo docker exec clab-enterprise-branch ping -I 10.255.0.1 -c 5 203.0.113.10
```

Check router IDs, FULL neighbors and the OSPF external service route. Compare both BGP paths' AS_PATH and local preference. ISP1 should win because 200 is higher than 100. The edge should receive the branch prefix via OSPF and advertise it to both ISPs; both must have a return route.

## 2. Fault injection and restoration

Run scripts/failover.sh or perform each exercise manually with docker exec and ip link set. Take before/after snapshots, record timestamp and next hop. The script samples reachability and route selection; its elapsed time is approximate, not a precise packet-loss or convergence benchmark.

- Disable branch eth1: branch should reach edge through core eth2 (next hop 10.0.12.2). Restore eth1.
- Disable edge eth3: ISP1 session drops, ISP2 becomes best path (192.0.2.6). Restore eth3 and observe primary recovery.
- Inspect ISP1 advertised routes: 198.51.100.99/32 is deliberately offered but must not appear in the edge BGP table. This demonstrates routing policy, not packet filtering.

## 3. Troubleshooting decision table

| Symptom | Check | Potential cause |
|---|---|---|
| No OSPF neighbor | show interface; show ip ospf interface | Interface down, addressing or area mismatch |
| OSPF stuck in ExStart | show ip ospf neighbor detail | MTU mismatch, duplicate router ID |
| BGP Idle/Active | show bgp summary; ping peer; show running-config | TCP/179 reachability, wrong AS, peer down |
| Established but no prefixes | show bgp neighbors; show ip prefix-list; show route-map | Export/import policy or missing originating RIB entry |
| BGP route present but branch cannot reach it | show ip route; show ip ospf database; return path | Missing redistribution, forwarding or return route |
| Unexpected best path | show bgp ipv4 unicast PREFIX | Local preference, AS path, route policy |
| Intermittent connectivity | interface counters; repeated ping | Link failure or routing convergence |

## 4. Packet capture

Capture inside the edge network namespace from the host (requires host tcpdump and nsenter).

```bash
pid=$(sudo docker inspect -f '{{.State.Pid}}' clab-enterprise-edge)
sudo nsenter -t "$pid" -n tcpdump -ni eth3 'tcp port 179'
sudo nsenter -t "$pid" -n tcpdump -ni eth1 'ip proto 89'
```

Observe BGP TCP traffic on the ISP link and OSPF Hellos on the internal link. In Wireshark use display filters bgp, ospf and icmp. A stable BGP session may show keepalives rather than updates until a lab change.

## 5. Cleanup

Restore both links and stop any captures before destroying the lab. Use sudo containerlab destroy -t enterprise.clab.yml --cleanup. Preserve evidence outside generated clab-enterprise/ before cleanup.
