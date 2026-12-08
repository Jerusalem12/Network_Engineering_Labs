# Network Engineering Labs

A portfolio of practical networking lab designs covering enterprise routing, WAN redundancy, TCP/IP, network programming, performance analysis and troubleshooting.

## Featured projects

| Project | Technical focus | Project files |
|---|---|---|
| **Enterprise Network Design — OSPF & BGP** | Five virtual routers, OSPF area 0, dual-ISP eBGP, route maps, prefix filtering, selective redistribution and failover | [Project guide and topology](enterprise-routing-lab/README.md) · [Router configurations](enterprise-routing-lab/configs/) · [Operations runbook](enterprise-routing-lab/docs/runbook.md) |
| **TCP Network Diagnostics & Performance Analysis** | Python sockets, TCP/IP, concurrent connections, latency, request throughput and packet analysis | [Project overview](#tcp-network-diagnostics--clientserver-lab) · [Source code](netlab/) · [Lab guide](docs/network-lab.md) |

**Validation status:** implementations, configurations and lab procedures are provided; live routing deployment, measured benchmarks and packet capture evidence are pending. These are AI-assisted educational lab extensions, not production network deployments.

## Enterprise Network Design — OSPF & BGP

```mermaid
flowchart LR
  subgraph E["Enterprise AS 65000 · OSPF area 0"]
    B[Branch] ---|cost 10| C[Core]
    C ---|cost 10| R[Edge]
    B ---|cost 10| R
  end
  R ---|"eBGP · primary"| P["ISP1 · AS 65001"]
  R ---|"eBGP · backup"| S["ISP2 · AS 65002"]
  P --> A["Shared test service"]
  S --> A
```

The lab uses FRRouting and Containerlab to model an internal OSPF triangle and dual upstream BGP connections. Inbound local preference selects the preferred ISP; prefix lists restrict route exchange. Verification and failure-injection scripts are included to exercise alternate paths and restoration.

[Full enterprise routing project](enterprise-routing-lab/README.md) · [Verification scripts](enterprise-routing-lab/scripts/) · [Cisco IOS reference](enterprise-routing-lab/docs/cisco-reference.md)

## TCP Network Diagnostics & Client–Server Lab

A Python networking portfolio project extending an original data communications exercise into a reproducible TCP application and performance diagnostics lab.

### Architecture

```mermaid
flowchart LR
  A[Python client] -->|TCP port 7000 / JSON lines| B[Threaded TCP server]
  C[Concurrent benchmark clients] --> B
  B -->|Response / application ACK| A
  B --> D[Connection and error logs]
  E[Wireshark or tcpdump] -. observes traffic .-> B
```

### Engineering highlights

- IPv4 TCP sockets, configurable bind address and destination port.
- Concurrent connections with a bounded worker pool, socket timeouts and graceful cleanup.
- Newline-delimited JSON framing to handle TCP fragmentation; validation and bounded message sizes.
- Application-level round-trip latency, success rate and request throughput under concurrent load.
- Packet capture and troubleshooting exercises covering TCP handshakes, connection teardown and failures.

### Quick start

Python 3.10+; no third-party packages required. From the repository root:

```bash
python -m netlab.server --host 127.0.0.1 --port 7000
```

In another terminal:

```bash
python -m netlab.client --number 42
python -m netlab.benchmark --requests 100 --workers 10
python -m unittest discover -s tests -v
```

The server returns a random integer from 1 to 100 and the sum, preserving the original application's purpose. The client validates the response and reports application round-trip time. The benchmark reports observed results as JSON, rather than claiming predetermined performance.

## Repository layout

| Path | Purpose |
|---|---|
| client.py, server.py | Original data communications exercise, preserved unchanged |
| netlab/protocol.py | Shared message framing and validation |
| netlab/server.py | Concurrent TCP service |
| netlab/client.py | TCP client and timing |
| netlab/benchmark.py | Concurrent load and latency measurement |
| tests/ | Loopback integration and protocol tests |
| enterprise-routing-lab/ | Enterprise OSPF and BGP topology, configurations, scripts and documentation |
| docs/network-lab.md | Addressing, packet capture, troubleshooting and evidence checklist |

### TCP network engineering lab

See [lab guide](docs/network-lab.md) for a two-host topology, addressing plan, Wireshark filters, and a structured troubleshooting workflow.

## Scope and limitations

The TCP application is educational, not a production service or a router emulator. The enterprise routing project uses virtual routers and has separate deployment and validation instructions. Traffic is plaintext and unauthenticated; bind to loopback by default and use only isolated, authorized lab networks for remote access. Benchmark latency includes application processing and connection setup; it is not ICMP RTT or link bandwidth. No physical-device deployment or measured benchmark results are claimed. The original exercise and the later portfolio extension are separate; run the new lab and record your own evidence before presenting results in interviews.
