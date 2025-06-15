# MPLS & Service Provider Technologies

This directory contains scripts for MPLS-based technologies including LDP, Segment Routing, and RSVP-TE.

## Scripts

- **mpls_label_stack_visualizer.py** - MPLS label stack calculator for SR L3VPN
- **sr_global_block_check.py** - Segment Routing Global Block validator
- **ldp_session_monitor.py** - LDP session state machine monitor
- **rsvp_te_path_optimizer.py** - CSPF path calculator for RSVP-TE tunnels

---

## RFC Protocol Summaries

### RFC 3031 - MPLS Architecture

**Multiprotocol Label Switching (MPLS)** is a routing technique that directs data using short path labels rather than network addresses.

**Key Concepts:**
- **Label**: 20-bit identifier for forwarding equivalence class (FEC)
- **LSP (Label Switched Path)**: End-to-end path through MPLS domain
- **LSR (Label Switch Router)**: MPLS-capable router
- **LER (Label Edge Router)**: Ingress/Egress router

**Label Format (32 bits):**
```
[Label: 20 bits][EXP: 3 bits][S: 1 bit][TTL: 8 bits]
- Label: Forwarding identifier
- EXP: Experimental (now used for QoS)
- S: Bottom of Stack (1 = last label)
- TTL: Time to Live
```

**Label Operations:**
- **PUSH**: Add label(s) to packet
- **POP**: Remove top label
- **SWAP**: Replace top label with new label
- **PHP (Penultimate Hop Popping)**: Pop label at second-to-last router

**Benefits:**
- Traffic engineering capabilities
- VPN services (L2VPN, L3VPN)
- Fast reroute and protection
- QoS and traffic prioritization

---

### RFC 5036 - LDP Specification

**Label Distribution Protocol (LDP)** distributes labels for forwarding equivalence classes.

**Session Establishment:**
1. **Discovery**: Hello messages (UDP 646) on directly connected links
2. **TCP Connection**: Transport session established (TCP 646)
3. **Initialization**: Session parameters negotiated
4. **Operational**: Label bindings exchanged

**Message Types:**
- **Hello**: Neighbor discovery (link or targeted)
- **Initialization**: Session setup
- **Keepalive**: Session maintenance
- **Label Mapping**: Advertise label bindings
- **Label Request**: Request specific binding (downstream-on-demand)
- **Label Withdraw**: Remove binding
- **Label Release**: Confirm binding removal

**Label Distribution Modes:**
- **Downstream Unsolicited (DU)**: Default, advertise without request
- **Downstream On-Demand (DoD)**: Advertise only when requested

**Label Retention:**
- **Liberal**: Keep all received bindings
- **Conservative**: Keep only from best next-hop

---

### RFC 8402 - Segment Routing Architecture

**Segment Routing (SR)** is a source-routing paradigm where the ingress node specifies the path.

**Key Concepts:**
- **Segment**: Instruction to perform action on packet
- **SID (Segment Identifier)**: Unique identifier for segment
- **SRGB (Segment Routing Global Block)**: Label range for prefix SIDs
- **SRLB (Segment Routing Local Block)**: Label range for adjacency SIDs

**Segment Types:**

**Prefix-SID (Node Segment):**
- Identifies a node (typically loopback)
- Global significance within SR domain
- Absolute Label = SRGB Start + SID Index
- Example: If SRGB = 16000-23999, SID Index 5 → Label 16005

**Adjacency-SID (Adj-Segment):**
- Identifies a specific link/adjacency
- Local significance only
- Used for explicit path steering
- Allocated from SRLB

**Benefits:**
- **Simplified Control Plane**: No LDP or RSVP-TE needed
- **Flexible Traffic Engineering**: Source-based path selection
- **Scalability**: Stateless midpoint forwarding
- **Fast Reroute**: TI-LFA (Topology Independent Loop-Free Alternate)

**SRGB Consistency:**
- All routers in domain should use same SRGB
- Inconsistent SRGB causes label mismatch
- Validation critical for successful SR deployment

---

### RFC 3209 - RSVP-TE Extensions

**Resource Reservation Protocol - Traffic Engineering** provides traffic engineering for MPLS.

**Features:**
- **Explicit Route Object (ERO)**: Specify exact path
- **Bandwidth Reservation**: Reserve link bandwidth
- **Fast Reroute**: Sub-50ms protection switching
- **Priority/Preemption**: 0-7 setup/holding priorities

**Path Setup:**
1. **Path Message**: Ingress → Egress with ERO
2. **Resv Message**: Egress → Ingress with label
3. **Refresh**: Periodic Path/Resv to maintain state

**CSPF (Constrained Shortest Path First):**
- Calculates path meeting constraints:
  - Bandwidth availability
  - Admin groups (colors)
  - Explicit includes/excludes
  - Metric optimization

**Fast Reroute Mechanisms:**
- **One-to-One Backup**: Dedicated backup tunnel per primary
- **Facility Backup**: Shared backup tunnel (bypass)
- **Node Protection**: Protects against node failure
- **Link Protection**: Protects against link failure

**vs Segment Routing:**
- RSVP-TE: Stateful, hop-by-hop signaling, complex
- SR: Stateless midpoints, source-routed, simpler

---

### RFC 4364 - BGP/MPLS IP VPNs

**L3VPN (Layer 3 VPN)** provides private IP routing over shared MPLS infrastructure.

**Architecture:**
- **CE (Customer Edge)**: Customer router
- **PE (Provider Edge)**: Service provider edge router with VRF
- **P (Provider)**: Core router (no VPN awareness)

**VRF (VPN Routing and Forwarding):**
- Per-customer routing table on PE
- Isolated from global routing table and other VRFs
- Unique RD (Route Distinguisher) per VRF

**Label Stack:**
```
[Transport Label] ← IGP/LDP/SR label to reach egress PE
[VPN Label]       ← Identifies VRF at egress PE
[IP Packet]       ← Customer payload
```

**Route Target (RT):**
- Extended community for VPN membership
- Import RT: Accept routes with this RT into VRF
- Export RT: Tag routes leaving VRF with this RT
- Enables flexible hub-and-spoke or any-to-any topologies

**Operation:**
1. CE advertises routes to PE via PE-CE routing protocol
2. PE imports routes into VRF, assigns VPN label
3. PE advertises routes via MP-BGP with RT
4. Remote PE imports routes if RT matches
5. Traffic forwarded with 2-label stack

---

## Usage Examples

### Running Scripts

```bash
# Visualize MPLS label stack operations
python mpls_label_stack_visualizer.py

# Validate SRGB configuration consistency
python sr_global_block_check.py

# Monitor LDP session establishment
python ldp_session_monitor.py

# Calculate RSVP-TE paths with CSPF
python rsvp_te_path_optimizer.py
```

### Segment Routing Example

**Topology:**
```
R1 ---- R2 ---- R3 ---- R4
SRGB: 16000-23999 (all routers)

Prefix-SID assignments:
R1: 10.0.0.1/32, SID 1 → Label 16001
R2: 10.0.0.2/32, SID 2 → Label 16002
R3: 10.0.0.3/32, SID 3 → Label 16003
R4: 10.0.0.4/32, SID 4 → Label 16004
```

**Packet from R1 to R4:**
```
At R1: Push label 16004
At R2: Swap 16004 → 16004
At R3: Pop (PHP)
At R4: Receive IP packet
```

---

## Design Considerations

### Segment Routing Deployment
1. **SRGB Planning:**
   - Use consistent SRGB across all routers
   - Default: 16000-23999 (8000 labels)
   - Validate before enabling SR

2. **SID Allocation:**
   - Reserve low SIDs for core infrastructure
   - Document SID allocation scheme
   - Use unique SIDs per node

3. **Migration from LDP:**
   - Run SR and LDP in parallel initially
   - Gradual rollout, validate carefully
   - Use SR Mapping Server for LDP interworking

### RSVP-TE Best Practices
- Use auto-bandwidth for dynamic adjustment
- Implement Fast Reroute for <50ms recovery
- Set appropriate priorities for critical traffic
- Monitor tunnel up/down events
- Use soft preemption to avoid traffic loss

---

## References

- **RFC 3031**: Multiprotocol Label Switching Architecture
- **RFC 5036**: LDP Specification
- **RFC 3209**: RSVP-TE Extensions to RSVP for LSP Tunnels
- **RFC 8402**: Segment Routing Architecture
- **RFC 8660**: Segment Routing with MPLS Data Plane
- **RFC 4364**: BGP/MPLS IP Virtual Private Networks (VPNs)
- **RFC 5305**: IS-IS Extensions for Traffic Engineering
- **RFC 3630**: OSPF Extensions for Traffic Engineering
