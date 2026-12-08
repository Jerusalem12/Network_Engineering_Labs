# Enterprise Routing Lab | OSPF + BGP

A reproducible five-router enterprise WAN design using real routing daemons (FRRouting) in an isolated Containerlab environment. The goal is to learn routing architecture, policy, fault isolation and convergence — not to simulate protocol behavior in Python.

**Status:** configuration and validation runbook prepared; live deployment and measured results pending. All results described below are acceptance criteria, not recorded observations.

## Logical topology

```mermaid
flowchart LR
  subgraph E["Enterprise AS 65000 · OSPF area 0"]
    B["Branch<br/>10.255.0.1/32"]
    C["Core<br/>10.255.0.2/32"]
    R["Edge<br/>10.255.0.3/32"]
    B ---|"cost 10"| C
    C ---|"cost 10"| R
    B ---|"cost 10 · preferred"| R
  end
  R ---|"eBGP · local-pref 200"| P["ISP1 · AS 65001"]
  R ---|"eBGP · local-pref 100"| S["ISP2 · AS 65002"]
  P --> A["Shared test service<br/>203.0.113.10/32"]
  S --> A
```

## Design decisions

- OSPFv2 area 0 provides dynamic internal routes and an alternate path through the core. Point-to-point interfaces avoid DR/BDR election.
- The edge establishes two directly connected eBGP sessions. Inbound route maps prefer ISP1 for the shared test service; ISP2 remains a backup.
- Exact-match prefix lists limit advertisements to the branch loopback and acceptance to the test service. ISP1 deliberately advertises an extra test prefix, which the edge must reject.
- The edge selectively redistributes the service's BGP route into OSPF. The branch prefix enters BGP through an explicit network statement, not unrestricted OSPF redistribution.
- The shared service address is configured on both simulated ISPs as an anycast-style loopback, solely for testing reachability. It is not a real hosted service or Internet connection.
- The edge remains a single point of failure. This is a link/upstream redundancy exercise, not a fully redundant production design.

## Addressing plan

| Link | Endpoint A | Endpoint B | Protocol |
|---|---|---|---|
| Branch–Edge | branch eth1 10.0.13.1/30 | edge eth1 10.0.13.2/30 | OSPF |
| Branch–Core | branch eth2 10.0.12.1/30 | core eth1 10.0.12.2/30 | OSPF |
| Core–Edge | core eth2 10.0.23.1/30 | edge eth2 10.0.23.2/30 | OSPF |
| Edge–ISP1 | edge eth3 192.0.2.1/30 | isp1 eth1 192.0.2.2/30 | eBGP |
| Edge–ISP2 | edge eth4 192.0.2.5/30 | isp2 eth1 192.0.2.6/30 | eBGP |

The /32 loopbacks represent stable router IDs and test destinations; ISP IDs are 10.255.1.1 and 10.255.2.1. RFC 1918 and documentation prefixes plus private ASNs are used. Management interfaces are not included in OSPF or BGP.

## Deploy

Requirements: Linux VM (Ubuntu recommended), Docker and Containerlab with native FRR kind support (see official documentation; use v0.80 or later), and sudo access. Allow sufficient VM memory for five containers. The FRR image is pinned to 10.7.1. No commercial router images required.

From this folder:

```bash
sudo containerlab deploy -t enterprise.clab.yml
sudo bash scripts/verify.sh
sudo bash scripts/failover.sh
sudo containerlab destroy -t enterprise.clab.yml --cleanup
```

The failover script temporarily disables links only inside the lab containers and restores them on exit. Run it on a clean baseline; review the script first. Do not attach the lab to production routers or advertise its prefixes externally.

## Validation plan

| Scenario | Expected result |
|---|---|
| OSPF neighbors | Two FULL adjacencies on each enterprise router |
| BGP sessions | Two established eBGP peers at edge |
| Baseline reachability | Branch loopback can ping the shared service |
| BGP policy | Edge prefers ISP1; rejects ISP1's extra prefix |
| Internal failure | Branch–edge link down; alternate route through core |
| ISP failure | Edge–ISP1 link down; ISP2 selected |
| Recovery | Original preferred paths return |

[Operations runbook](docs/runbook.md) · [Evidence template](docs/results-template.md) · [Cisco IOS command reference](docs/cisco-reference.md)

## Skills demonstrated by the design

TCP/IP, IPv4 subnetting, OSPF, eBGP, ASNs, BGP path selection, prefix lists, route maps, route redistribution, routing tables, Linux networking, fault isolation and network documentation.

## References

- [Containerlab FRR kind](https://containerlab.dev/manual/kinds/frr/)
- [FRR OSPFv2](https://docs.frrouting.org/en/latest/ospfd.html)
- [FRR BGP](https://docs.frrouting.org/en/stable-10.7/bgp.html)

This is a learning lab prepared with AI assistance. Run and understand each configuration, collect your own evidence, and distinguish lab experience from production experience when discussing it professionally.
