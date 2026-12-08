# Cisco IOS / IOS XE interview reference

The deployed lab uses FRRouting, not a Cisco device. These are equivalent concepts and illustrative IOS commands; interface names and features vary by platform. No Cisco image or Packet Tracer project is included.

| Task | IOS example |
|---|---|
| Enable OSPF on interface | ip ospf 10 area 0 |
| Point-to-point OSPF | ip ospf network point-to-point |
| Set interface cost | ip ospf cost 10 |
| Configure OSPF process | router ospf 10 |
| Set router ID in OSPF | router-id 10.255.0.3 |
| Make loopback passive | passive-interface Loopback0 |
| Configure BGP process | router bgp 65000 |
| Define eBGP peer | neighbor 192.0.2.2 remote-as 65001 |
| Originate exact prefix in IPv4 AF | network 10.255.0.1 mask 255.255.255.255 |
| Prefer an upstream in inbound route map | set local-preference 200 |
| Apply policy in IPv4 AF | neighbor 192.0.2.2 route-map PRIMARY in |
| Verify OSPF | show ip ospf neighbor |
| Verify BGP | show ip bgp summary |
| Verify routing | show ip route |

## Interview questions to practice

1. Why use OSPF inside an enterprise and BGP between autonomous systems?
2. How does OSPF build a link-state database and calculate shortest paths?
3. Why use loopbacks and point-to-point OSPF?
4. Why does higher local preference select the preferred outbound upstream? How is that different from AS_PATH?
5. Why can BGP be Established while no routes are accepted?
6. Why avoid unrestricted redistribution between BGP and OSPF?
7. What changes when the direct link or primary ISP fails? What evidence confirms recovery?
8. What single point of failure remains? How would two edge routers, iBGP and first-hop redundancy improve the design?

Practice explaining the control plane (protocol routes) versus data plane (actual forwarded packets). Be clear that this lab demonstrates eBGP, not iBGP, single-area OSPF, not multi-area OSPF, and virtual rather than physical routers.
