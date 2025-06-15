# Automation & Telemetry

This directory contains scripts for network automation, monitoring, and AI/ML interconnect analysis.

## Scripts

- **nexus_vpc_consistency.py** - Cisco Nexus vPC Type-1/Type-2 consistency checker
- **aci_health_exporter.py** - ACI health score collector and analyzer
- **net_config_snapshot_diff.py** - Configuration change detector and analyzer
- **ai_interconnect_pfc_analyzer.py** - AI/ML cluster PFC and ECN analyzer

---

## Technology Summaries

### Cisco Nexus vPC (Virtual Port Channel)

**vPC** allows two Nexus switches to appear as a single logical switch to downstream devices.

**Components:**
- **vPC Peers**: Two Nexus switches (primary and secondary)
- **vPC Peer Link**: High-bandwidth link between peers (10G+ recommended)
- **vPC Peer Keepalive**: Out-of-band link for peer health monitoring
- **vPC Domain**: Unique ID shared by both peers
- **vPC Member Ports**: Links to downstream devices

**Consistency Checks:**

**Type-1 (Must Match - Will Suspend vPC):**
- Port mode (access/trunk)
- Native VLAN
- Allowed VLANs
- Port speed
- Duplex
- MTU
- STP port type and guard settings
- LACP mode (in some cases)

**Type-2 (Should Match - Warning Only):**
- LACP rate
- UDLD mode
- Port descriptions
- Certain QoS settings

**Best Practices:**
1. Use dedicated 10G/40G links for peer link
2. Use separate management VRF for keepalive
3. Enable peer-gateway for optimal routing
4. Configure consistent QoS policies
5. Monitor Type-1 consistency regularly

**Common Issues:**
- Peer link saturation causing suspension
- Keepalive failure due to management network issues
- Type-1 inconsistency from manual configuration drift
- Orphan port behavior misunderstandings

---

### Cisco ACI (Application Centric Infrastructure)

**ACI** is Cisco's software-defined networking (SDN) solution for data centers.

**Architecture:**
- **APIC (Application Policy Infrastructure Controller)**: Centralized controller cluster
- **Leaf Switches**: Top-of-Rack switches connecting endpoints
- **Spine Switches**: Non-blocking fabric interconnecting all leafs
- **EPG (Endpoint Group)**: Logical grouping of endpoints
- **Bridge Domain**: L2 forwarding domain
- **VRF**: L3 routing domain
- **Contract**: Policy defining allowed communication between EPGs

**Health Scoring:**
- **Range**: 0-100 (100 = perfect health)
- **Calculation**: Based on faults and their severity
- **Fault Severity Levels:**
  - Critical: Major service impact
  - Major: Significant but not complete failure
  - Minor: Minor issue, no immediate impact
  - Warning: Informational, potential future issue

**Health Score Categories:**
- **Excellent**: 90-100 (Green)
- **Good**: 75-89 (Light Green)
- **Fair**: 50-74 (Yellow)
- **Poor**: 25-49 (Orange)
- **Critical**: 0-24 (Red)

**Monitoring Best Practices:**
1. Monitor health scores for all tenants
2. Set up alerts for health score drops
3. Track fault trends over time
4. Correlate health with application performance
5. Regular validation of EPG contracts

---

### Priority Flow Control (PFC) - IEEE 802.1Qbb

**PFC** provides lossless Ethernet by pausing traffic on congested links.

**Operation:**
- **Per-Priority Pause**: Pause specific CoS/priority, not entire link
- **8 Priorities**: 0-7, typically priority 3 for RDMA/RoCE
- **PAUSE Frames**: Special Ethernet frames (0x8808)
- **Pause Duration**: Time in quanta (512 bit-times)

**PFC Configuration:**
```
Interface Level:
- PFC enable on specific priorities
- PFC threshold (buffer utilization %)
- PFC watchdog timer

Queue Level:
- Buffer allocation per priority
- Shared vs dedicated buffers
- Drop threshold for non-lossless traffic
```

**Head-of-Line (HOL) Blocking:**
- Occurs when paused priority blocks other priorities
- Can cascade across fabric
- Detection: High PFC RX counters, pause duration spikes
- Mitigation: Proper buffer tuning, ECN implementation

---

### Explicit Congestion Notification (ECN) - RFC 3168

**ECN** marks packets to signal congestion without dropping them.

**IP Header Bits:**
```
ECT (ECN-Capable Transport):
00 = Not ECN-Capable
01 = ECN-Capable (ECT1)
10 = ECN-Capable (ECT0)
11 = Congestion Experienced (CE)
```

**Operation:**
1. Sender marks packets as ECT
2. Switch detects congestion (queue depth)
3. Switch marks packets with CE
4. Receiver notifies sender
5. Sender reduces transmission rate

**DCQCN (Data Center Quantized Congestion Notification):**
- ECN-based congestion control for RoCE
- Used in AI/ML clusters with RDMA
- Prevents PFC pause storm
- Faster reaction than PFC

**Configuration:**
- **Marking Threshold**: Queue depth to start marking
- **Maximum Marking**: Queue depth for 100% marking
- **Probability**: Marking probability between thresholds

---

### AI/ML Interconnect Design

**Requirements:**
- **Low Latency**: <5μs for GPU-to-GPU communication
- **Lossless**: No packet loss (breaks RDMA/RoCE)
- **High Throughput**: 100G/200G/400G per GPU
- **East-West Heavy**: 80-90% intra-cluster traffic

**Technologies:**
- **RoCE v2**: RDMA over Converged Ethernet (UDP/IP based)
- **PFC**: Lossless transport (priority 3 typically)
- **ECN + DCQCN**: Congestion control
- **QoS**: Strict priority for GPU traffic

**Best Practices:**
1. **Buffer Configuration:**
   - Large buffers for lossless priorities
   - Proper headroom calculation
   - Dynamic threshold for shared buffers

2. **PFC + ECN:**
   - Enable ECN as first line of defense
   - PFC as last resort (safety net)
   - PFC watchdog to detect deadlocks

3. **Load Balancing:**
   - Flowlet-based ECMP for microbursts
   - Adaptive routing (if supported)
   - Consistent hashing for elephant flows

4. **Monitoring:**
   - PFC RX/TX counters per interface
   - ECN marking rates
   - Queue drop counters
   - Latency histograms

**Common Issues:**
- PFC pause storms causing HOL blocking
- Incast scenarios overwhelming receivers
- Slow receiver causing widespread pausing
- Buffer pool exhaustion

---

## Usage Examples

### Running Scripts

```bash
# Check vPC consistency
python nexus_vpc_consistency.py

# Export ACI health scores
python aci_health_exporter.py

# Compare configuration snapshots
python net_config_snapshot_diff.py

# Analyze AI cluster PFC statistics
python ai_interconnect_pfc_analyzer.py
```

### Interpreting PFC Statistics

**Healthy Cluster:**
```
Interface: GPU-1-NIC
  PFC RX: 50 frames
  PFC TX: 45 frames
  ECN Marked: 500 packets
  Queue Drops: 0
  Utilization: 85%
→ Status: Normal operation, ECN controlling congestion
```

**HOL Blocking:**
```
Interface: GPU-2-NIC
  PFC RX: 5000 frames
  PFC TX: 100 frames
  ECN Marked: 50000 packets
  Pause Duration: 25ms
  Queue Drops: 0
  Utilization: 95%
→ Status: Critical! Excessive pausing indicates HOL blocking
```

---

## Design Considerations

### vPC Deployment
1. Use consistent configurations via templates
2. Automate consistency validation
3. Monitor peer link utilization (<75%)
4. Implement QoS on peer link
5. Use peer-gateway feature

### ACI Monitoring
1. Baseline normal health scores
2. Alert on sustained drops below 75
3. Correlate health with fault counts
4. Monitor contract hit counters
5. Track endpoint learning/movement

### AI/ML Clusters
1. Size buffers for maximum burst
2. Set ECN thresholds conservatively
3. Enable PFC watchdog
4. Monitor all telemetry in real-time
5. Implement closed-loop optimization

---

## References

### vPC
- Cisco Nexus 9000 vPC Configuration Guide
- Cisco Nexus vPC Best Practices White Paper

### ACI
- Cisco ACI Fundamentals Guide
- ACI Health Score Calculation Document
- APIC REST API Documentation

### PFC and ECN
- **IEEE 802.1Qbb**: Priority-based Flow Control
- **RFC 3168**: Explicit Congestion Notification
- **RFC 8257**: Data Center TCP (DCTCP)

### AI/ML Interconnect
- NVIDIA Mellanox RoCE Configuration Guide
- "RoCE vs. TCP for ML Training" Benchmarks
- Microsoft "DCQCN" Research Paper
