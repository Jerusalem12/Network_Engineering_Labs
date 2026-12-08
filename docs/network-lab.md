# Network engineering lab guide

## Topology and addressing

Use two VMs on the same isolated virtual switch (host-only network), or begin with loopback. Example addressing, not actual deployed configuration:

| Node | IPv4/CIDR | Role |
|---|---|---|
| Client VM | 192.168.56.10/24 | TCP initiator |
| Server VM | 192.168.56.20/24 | TCP listener, port 7000 |

Both addresses are in 192.168.56.0/24; no router is needed for same-subnet communication. Choose addresses that do not conflict with your virtual network. A gateway is needed for off-subnet routing; this exercise does not configure one.

Start the server with `python -m netlab.server --host 192.168.56.20` and the client with `python -m netlab.client --host 192.168.56.20`. Do not expose the plaintext service to the internet.

## Packet analysis

Capture on the active virtual NIC (or loopback for local testing). Wireshark display filters:

| Filter | Purpose |
|---|---|
| arp | Observe address resolution on an Ethernet segment |
| tcp.port == 7000 | Isolate lab traffic |
| tcp.port == 7000 && tcp.flags.syn == 1 | Inspect connection setup |
| tcp.port == 7000 && tcp.flags.fin == 1 | Inspect orderly teardown |
| tcp.port == 7000 && tcp.analysis.retransmission | Investigate possible retransmissions |

On Linux, use `sudo tcpdump -i any -nn 'tcp port 7000'` in your authorized lab. Identify SYN, SYN-ACK, ACK, payload and connection teardown; compare sequence/acknowledgment numbers. Use Follow TCP Stream to inspect the plaintext JSON. Do not assume retransmissions will occur.

## Troubleshooting runbook

1. Verify link and addresses: `ip -br addr`, `ip route`.
2. Check reachability: `ping -c 3 192.168.56.20`; ICMP failure alone does not prove TCP failure.
3. Check the listener on the server: `ss -lnt`; verify bind address and port.
4. Check TCP connectivity from the client: `nc -vz -w 3 192.168.56.20 7000`.
5. Check local firewall policy and packet capture if the handshake fails. A reset may indicate no listener; unanswered SYNs may indicate filtering or a path problem.
6. If handshake succeeds but application fails, inspect server logs, framing, validation and timeout behavior.

## Experiments and evidence

Run 100 requests at concurrency 1, 4 and 10; repeat each three times. Save the JSON output, record VM specifications and compare median, p95, success rate and successful requests/second. Stop the server and repeat a single client request to observe a connection failure. Restore it and verify recovery. For a controlled comparison, use a different worker count on the server and observe whether overload leads to rejected connections.

Record actual observations, not expected results. Include sanitized packet screenshots, command output, date, and a short explanation of anomalies. Do not publish private addresses from real organizations or sensitive captures.

## Further learning

Possible separate extensions: inter-VLAN routing in Packet Tracer, OSPF convergence, ACL validation, and SNMP telemetry. These are not implemented by this TCP application.
