<sub>NETWORKS / SYSTEMS / INFRASTRUCTURE</sub>

# Sergei Gurev

**Network & Infrastructure Engineer**

Building reliable networks, making traffic paths observable, and developing tools for infrastructure operations.

MikroTik MTCNA · MTCRE

---

## Engineering domains

| Domain | Focus |
| :--- | :--- |
| Networking | Routing, switching, VLANs, VPNs, RouterOS |
| Observability | Prometheus, Grafana, NetFlow, Wireshark |
| Linux systems | Linux, systemd, nftables, Docker |
| Automation | Ansible, RouterOS API, NetBox, Git |

---

## Featured engineering projects

### [01 / mtcap](https://github.com/gurevsergey/mtcap)

<sub>RUST · PACKET ANALYSIS · ROUTEROS</sub>

Capture live traffic from MikroTik routers and inspect it on a Linux workstation. Manage the remote sniffer, decode TZSP streams and save standard PCAP files for analysis.

```text
RouterOS ── TZSP ──► mtcap ── PCAP ──► Wireshark / tshark
```

[![mtcap terminal showing DHCP and path MTU analysis](https://raw.githubusercontent.com/gurevsergey/mtcap/main/docs/screenshots/capture.png)](https://github.com/gurevsergey/mtcap)

[Repository](https://github.com/gurevsergey/mtcap) · [Operator guide](https://github.com/gurevsergey/mtcap/blob/main/docs/operator-guide.ru.md)

### [02 / path-engine](https://github.com/gurevsergey/path-engine)

<sub>GO · NETWORK OBSERVABILITY · ROUTING AUDIT</sub>

Reconstruct forward and reverse network paths across MikroTik routers and switches. Inspect historical routing decisions, VLANs, tunnels, firewall and NAT behavior without modifying network devices.

```text
Network telemetry ──► Prometheus ──► path-engine ──► Grafana
```

[Repository](https://github.com/gurevsergey/path-engine)

---

## Other projects

**[next-hop](https://github.com/gurevsergey/next-hop)** · Rust / Linux

Command-line routing control with per-application policies, connection failover and an nftables kill switch.

**[dotfiles](https://github.com/gurevsergey/dotfiles)** · Arch Linux / Hyprland

A cohesive Linux engineering workstation, including terminal, editor, desktop and network workflow configurations.

---

<sub>RELIABILITY / OBSERVABILITY / AUTOMATION</sub>

[Website](https://trackedpacert.me)
