# Network Architecture Toolkit
### Professional Python Tools for CCIE DC & AI-Interconnect Engineers

A comprehensive suite of 20+ production-ready Python scripts for automating, simulating, and troubleshooting modern Data Center and Service Provider networks.

---

## Overview

This toolkit provides hands-on implementations of core networking protocols and technologies used in enterprise data centers, service provider networks, and high-performance AI/ML computing clusters. Each script is designed to be educational, practical, and directly applicable to real-world network engineering challenges.

**Target Audience:**
- Network Engineers (CCNP/CCIE Data Center)
- Solution Architects designing spine-leaf fabrics
- DevOps/NetOps engineers automating network operations
- AI/ML Infrastructure engineers optimizing GPU interconnects

---

## Directory Structure

```
network-toolkit/
├── routing/          # IGP & Core Routing (OSPF, IS-IS, BGP)
├── fabric/           # Data Center Fabric (VXLAN, EVPN)
├── mpls/             # MPLS & Service Provider (LDP, SR, RSVP-TE)
├── telemetry/        # Automation & AI-Interconnect Monitoring
└── README.md         # This file
```

---

## Script Categories

### 🔹 IGP & Core Routing (routing/)

**OSPF (Open Shortest Path First):**
- **ospf_spf_calculator.py** - Implements Dijkstra's algorithm to calculate the shortest path tree for an OSPF area. Accounts for interface costs, reference bandwidth changes, and provides human-readable topology visualization.

- **ospf_lsa_decoder.py** - Simulates the OSPF Database Description exchange process. Parses LSA Types 1-5 into human-readable topology maps, helping troubleshoot OSPF neighbor relationships and database synchronization.

**IS-IS (Intermediate System to Intermediate System):**
- **isis_metric_optimizer.py** - Calculates wide metrics (24-bit) for high-speed 400G/800G data center links. Identifies suboptimal paths in multi-level IS-IS hierarchies common in spine-leaf architectures.

**Route Leak Validation:**
- **route_leak_policy_engine.py** - Validates prefix-list policies for OSPF inter-area and IS-IS inter-level route leaking. Detects potential routing loops before they occur in production.

**BGP (Border Gateway Protocol):**
- **bgp_best_path_engine.py** - Full 11-step implementation of Cisco's BGP best path selection algorithm. Provides step-by-step breakdown explaining why one path was chosen over others.

- **bgp_as_prepend_sim.py** - Traffic engineering simulator that predicts the impact of AS-PATH prepending on incoming traffic patterns from multiple upstream ISPs. Helps optimize multi-homed configurations.

- **bgp_community_tagger.py** - Translates high-level intent (e.g., "Low Latency Path", "Backup Path") into provider-specific BGP community strings. Includes libraries for Hurricane Electric, Cogent, Level3, Telia, and NTT.

- **bgp_rr_cluster_validator.py** - Analyzes BGP Route Reflector configurations to detect potential loops using Cluster-ID and Originator-ID validation. Critical for large-scale iBGP deployments.

---

### 🔹 Data Center Fabric (fabric/)

**VXLAN (Virtual Extensible LAN):**
- **vxlan_vni_multicast_mapper.py** - Automates the mapping of thousands of VNIs to multicast groups (ASM/SSM) while preventing over-subscription of the multicast address space. Supports both 1:1 and many:1 mapping models.

**EVPN (Ethernet VPN):**
- **evpn_route_analyzer.py** - Decodes BGP EVPN NLRI (Network Layer Reachability Information). Differentiates between Route Type 2 (MAC-IP Advertisement) and Route Type 3 (Inclusive Multicast) for troubleshooting BUM traffic and MAC mobility issues.

**MTU Management:**
- **vtep_mtu_calculator.py** - Calculates precise MTU requirements for VXLAN/Geneve headers, including double-tagging (QinQ) and AI/ML workload scenarios with jumbo frames. Prevents fragmentation in overlay networks.

**Anycast Gateway:**
- **anycast_gw_gen.py** - Automates the deployment of Distributed Anycast Gateways across 64+ leaf spine-leaf fabrics. Ensures virtual MAC consistency and generates configuration for Cisco Nexus and Arista platforms.

---

### 🔹 MPLS & Service Provider (mpls/)

**Label Stack Visualization:**
- **mpls_label_stack_visualizer.py** - Calculates and visualizes MPLS label stack depth for L3VPN over Segment Routing. Shows top/bottom-of-stack labels and Penultimate Hop Popping (PHP) behavior.

**Segment Routing:**
- **sr_global_block_check.py** - Validates SRGB (Segment Routing Global Block) ranges across multiple routers. Detects overlaps and inconsistencies, which are common causes of Segment Routing failures.

**LDP (Label Distribution Protocol):**
- **ldp_session_monitor.py** - Multi-threaded simulator that monitors the LDP neighbor state machine: Discovery → TCP → Session → Operational. Helps understand and troubleshoot LDP session establishment.

**RSVP-TE (Traffic Engineering):**
- **rsvp_te_path_optimizer.py** - Implements Constrained Shortest Path First (CSPF) logic for RSVP-TE tunnels. Calculates optimal paths based on bandwidth constraints, admin groups, and explicit route objects.

---

### 🔹 Automation & Telemetry (telemetry/)

**Cisco Nexus:**
- **nexus_vpc_consistency.py** - Robust vPC consistency checker that simulates Type-1 (critical) and Type-2 (warning) validation between peer switches. Type-1 failures will suspend vPC operation.

**Cisco ACI:**
- **aci_health_exporter.py** - Mocks APIC REST API calls to pull health scores for Tenants, EPGs, and Bridge Domains. Provides fault breakdown (critical, major, minor, warning) and trend analysis.

**Configuration Management:**
- **net_config_snapshot_diff.py** - High-utility tool that compares "Before" and "After" configuration snapshots. Intelligently ignores timestamps, uptime strings, and other volatile data to highlight actual logic changes.

**AI/ML Interconnect:**
- **ai_interconnect_pfc_analyzer.py** - Analyzes Priority Flow Control (PFC) and Explicit Congestion Notification (ECN) statistics. Identifies Head-of-Line (HOL) blocking in AI/ML GPU clusters using RoCE/RDMA. Critical for 400G/800G fabrics supporting distributed training workloads.

---

## Protocol RFC Reference

### Core Routing Protocols
- **RFC 2328** - OSPF Version 2
- **RFC 1195** - IS-IS for IP Routing
- **RFC 4271** - BGP-4 Border Gateway Protocol
- **RFC 4456** - BGP Route Reflection
- **RFC 1997** - BGP Communities Attribute

### Data Center Technologies
- **RFC 7348** - VXLAN (Virtual eXtensible Local Area Network)
- **RFC 7432** - BGP MPLS-Based EVPN
- **RFC 8365** - EVPN Overlay for VXLAN
- **RFC 8926** - Geneve Protocol

### MPLS Technologies
- **RFC 3031** - MPLS Architecture
- **RFC 5036** - LDP (Label Distribution Protocol)
- **RFC 3209** - RSVP-TE Extensions
- **RFC 8402** - Segment Routing Architecture
- **RFC 4364** - BGP/MPLS IP VPNs (L3VPN)

### QoS and Congestion Control
- **IEEE 802.1Qbb** - Priority-based Flow Control (PFC)
- **RFC 3168** - Explicit Congestion Notification (ECN)
- **RFC 8257** - Data Center TCP (DCTCP)

---

## Prerequisites

### System Requirements
- Python 3.10 or higher
- No external dependencies for core functionality
- Optional: `pandas` for advanced telemetry analysis
- Optional: `matplotlib` for visualization

### Installation

```bash
# Clone or download the toolkit
cd network-toolkit

# Make scripts executable (Unix/Linux/macOS)
chmod +x routing/*.py fabric/*.py mpls/*.py telemetry/*.py

# Run any script
python routing/ospf_spf_calculator.py
python fabric/evpn_route_analyzer.py
python mpls/sr_global_block_check.py
python telemetry/ai_interconnect_pfc_analyzer.py
```

---

## Usage Examples

### Example 1: OSPF SPF Calculation

```bash
$ python routing/ospf_spf_calculator.py

============================================================
OSPF SPT for Area 0.0.0.0 (Root: Core-1)
Reference Bandwidth: 100000 Mbps
============================================================

Router ID       Cost       Next Hop        Path
------------------------------------------------------------
Core-1          0          (root)          Core-1
Core-2          1          Core-2          Core-1 -> Core-2
Dist-1          2          Dist-1          Core-1 -> Dist-1
Access-1        12         Dist-1          Core-1 -> Dist-1 -> Access-1
```

### Example 2: BGP Best Path Selection

```bash
$ python routing/bgp_best_path_engine.py

============================================================
BGP Best Path Selection Process
============================================================

✓ Step 1: Weight
  Selected paths with Weight=0 (3/3 paths)

✓ Step 2: Local Preference
  Selected paths with LOCAL_PREF=150 (1/3 paths)

============================================================
BEST PATH SELECTED:
============================================================
  Next Hop: 192.168.1.2
  Weight: 0
  Local Preference: 150
  AS Path: 65003 65004 65002
  Router ID: 2.2.2.2
============================================================
```

### Example 3: EVPN Route Analysis

```bash
$ python fabric/evpn_route_analyzer.py

============================================================
EVPN Route Table
============================================================

Type 2 (MAC/IP): 4 routes
Type 3 (IMET): 3 routes

  [Type 3] Inclusive Multicast Route
    Ethernet Tag: 0
    Originating Router IP: 10.0.0.1
    PMSI Tunnel Type: Ingress Replication
    MPLS Label: 10100

  [Type 2] MAC/IP Advertisement Route
    MAC Address: 00:50:56:AA:BB:CC /48
    IP Address: 192.168.1.10/32
    MPLS Label1: 10100
    Originating Router: Leaf-1
```

### Example 4: AI Interconnect PFC Analysis

```bash
$ python telemetry/ai_interconnect_pfc_analyzer.py

============================================================
AI/ML Interconnect PFC Analysis: GPU-Cluster-B
============================================================

Interface            PFC RX       PFC TX       ECN Marked   Drops      Util %
----------------------------------------------------------------------------------
GPU-3-NIC            2450         120          8500         0          92.5%
GPU-1-NIC            1800         95           6200         0          88.3%

============================================================
⚠ Issues Detected:
============================================================

[CRITICAL] Excessive Pause Duration: GPU-3-NIC
  Interface paused for 18.50ms - HOL blocking likely

Recommendations:
🔧 CRITICAL: Head-of-Line blocking detected. Consider:
   - Increasing buffer sizes for lossless priorities
   - Reviewing PFC threshold configuration
   - Checking for slow receivers in the cluster
```

---

## Key Features

### Production-Ready Code
- Error handling and input validation
- Comprehensive docstrings and comments
- Modular, object-oriented design
- Type hints for better code clarity

### Educational Value
- Step-by-step algorithm explanations
- Real-world protocol simulations
- Visual output for complex calculations
- RFC compliance and references

### Practical Applications
- Pre-change validation (route leak policies, SRGB consistency)
- Troubleshooting aids (LSA decoding, EVPN route analysis)
- Capacity planning (AS prepending simulation, CSPF optimization)
- Health monitoring (vPC consistency, ACI health scores, PFC analysis)

---

## Use Cases

### 1. Network Design & Validation
- Validate OSPF/IS-IS metric design before deployment
- Ensure SRGB consistency in Segment Routing rollouts
- Plan VNI allocation for large VXLAN fabrics
- Calculate MTU requirements for overlay networks

### 2. Troubleshooting & Analysis
- Decode OSPF LSAs to understand topology issues
- Analyze BGP best path selection for unexpected routing
- Identify MAC mobility in EVPN fabrics
- Detect Head-of-Line blocking in AI clusters

### 3. Traffic Engineering
- Simulate AS-PATH prepending for multi-homed sites
- Tag routes with appropriate BGP communities
- Calculate optimal RSVP-TE paths with CSPF
- Optimize IS-IS metrics for 400G/800G links

### 4. Operations & Automation
- Compare configuration snapshots for change validation
- Monitor vPC consistency in Nexus environments
- Export ACI health scores for trending
- Analyze PFC/ECN statistics in GPU clusters

---

## Learning Outcomes

By working with these scripts, engineers will gain deep understanding of:

1. **Routing Protocol Internals**
   - OSPF SPF calculation and LSA types
   - IS-IS metric computation and level architecture
   - BGP best path algorithm and route reflection

2. **Modern Data Center Architectures**
   - VXLAN overlay networking
   - EVPN control plane operations
   - Anycast gateway design patterns

3. **MPLS and Service Provider Technologies**
   - Label stack operations and PHP
   - Segment Routing SID allocation
   - RSVP-TE CSPF path calculation

4. **Advanced Topics**
   - vPC consistency requirements
   - ACI health scoring methodology
   - PFC/ECN behavior in lossless Ethernet
   - RoCE/RDMA congestion control (DCQCN)

---

## Contributing

This toolkit is designed for educational and professional use. Enhancements welcome:

- Additional protocol implementations
- More vendor-specific tools
- Enhanced visualizations
- Integration with real network devices (via Netmiko, NAPALM, etc.)

---

## Architecture Philosophy

### Clean Code Principles
- Single Responsibility: Each script has one clear purpose
- Separation of Concerns: Data structures, logic, and presentation are distinct
- DRY (Don't Repeat Yourself): Common functionality in reusable classes
- Readability: Code is written to be understood by network engineers

### No External Dependencies
- Core functionality uses Python standard library only
- Optional enhancements can use third-party libraries
- Easy to run in restricted environments

### Vendor-Neutral Where Possible
- Focus on protocol standards (RFCs)
- Platform-specific features clearly labeled
- Multiple vendor examples provided

---

## Future Enhancements

Potential additions to the toolkit:

- **Real Device Integration**: Netmiko/NAPALM for live device interaction
- **Telemetry Streaming**: Integration with gNMI, NETCONF, Streaming Telemetry
- **Visualization**: Network topology diagrams, traffic flow visualizations
- **AI/ML**: Anomaly detection, predictive failure analysis
- **Containerization**: Docker images for easy deployment
- **Web Interface**: Flask/FastAPI frontend for non-CLI users

---

## Disclaimer

These scripts are provided for educational and professional development purposes. They simulate protocol behaviors and perform calculations based on documented RFCs and vendor implementations.

**Important Notes:**
- Test in lab environments before using in production
- Validate all outputs against vendor documentation
- Use at your own risk in production networks
- No warranty provided - use professional judgment

---

## License

MIT License - Free for educational and commercial use.

---

## Contact & Support

For questions, suggestions, or contributions:
- Open an issue on the repository
- Submit a pull request with enhancements
- Share your use cases and feedback

---

## Acknowledgments

Built with knowledge from:
- IETF RFCs (Internet Engineering Task Force)
- Cisco CCIE Data Center curriculum
- Real-world data center and service provider deployments
- AI/ML infrastructure optimization research

**Dedicated to network engineers worldwide who keep the Internet running.**

---

## Quick Start Guide

```bash
# 1. Navigate to the toolkit directory
cd network-toolkit

# 2. Explore the routing protocols
python routing/ospf_spf_calculator.py
python routing/bgp_best_path_engine.py

# 3. Analyze data center fabrics
python fabric/evpn_route_analyzer.py
python fabric/vtep_mtu_calculator.py

# 4. Study MPLS technologies
python mpls/mpls_label_stack_visualizer.py
python mpls/sr_global_block_check.py

# 5. Monitor and troubleshoot
python telemetry/nexus_vpc_consistency.py
python telemetry/ai_interconnect_pfc_analyzer.py

# 6. Read the detailed READMEs in each directory
cat routing/README.md
cat fabric/README.md
cat mpls/README.md
cat telemetry/README.md
```

---

**Happy Networking! 🚀**
