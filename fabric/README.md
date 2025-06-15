# Data Center Fabric (VXLAN/EVPN)

This directory contains scripts for modern data center overlay networking using VXLAN and EVPN-based fabrics.

## Scripts

- **vxlan_vni_multicast_mapper.py** - VNI to multicast group mapping automation
- **evpn_route_analyzer.py** - EVPN NLRI decoder for Route Types 2 and 3
- **vtep_mtu_calculator.py** - Precise MTU calculation for VXLAN/Geneve
- **anycast_gw_gen.py** - Distributed anycast gateway configuration generator

---

## RFC Protocol Summaries

### RFC 7348 - VXLAN

**Virtual eXtensible Local Area Network (VXLAN)** is a network virtualization technology that uses Layer 3 encapsulation to extend Layer 2 segments across Layer 3 networks.

**Key Features:**
- **24-bit VNI (VXLAN Network Identifier)**: Supports 16 million unique segments
- **UDP Encapsulation**: Default port 4789
- **VTEP (VXLAN Tunnel Endpoint)**: Devices that perform VXLAN encap/decap
- **BUM Traffic Handling**: Broadcast, Unknown unicast, Multicast

**Frame Format:**
```
[Outer Ethernet][Outer IP][Outer UDP][VXLAN Header][Original Frame]
```

**Encapsulation Overhead:**
- Outer Ethernet Header: 14 bytes
- Outer IP Header: 20 bytes (IPv4) or 40 bytes (IPv6)
- Outer UDP Header: 8 bytes
- VXLAN Header: 8 bytes
- **Total**: 50 bytes minimum overhead

**BUM Traffic Forwarding:**
1. **Multicast**: Traditional IP multicast in underlay
2. **Head-End Replication**: Unicast replication at source VTEP
3. **Ingress Replication with BGP EVPN**: Control plane driven

---

### RFC 7432 - BGP MPLS-Based EVPN

**Ethernet VPN (EVPN)** provides Layer 2 and Layer 3 VPN services using MP-BGP as the control plane.

**Key Route Types:**

**Type 1 - Ethernet Auto-Discovery (A-D)**
- Fast convergence and split-horizon
- Designated Forwarder election

**Type 2 - MAC/IP Advertisement Route**
- Advertises MAC addresses and optional IP addresses
- Enables MAC learning via control plane
- Format: `[RD][Ethernet Tag][MAC Length][MAC][IP Length][IP][Label]`

**Type 3 - Inclusive Multicast Ethernet Tag (IMET)**
- Announces VTEP participation in a VNI
- Used for BUM traffic ingress replication
- Format: `[RD][Ethernet Tag][IP Address Length][Originating Router IP]`

**Type 4 - Ethernet Segment Route**
- Multi-homing and redundancy
- ESI (Ethernet Segment Identifier) based

**Type 5 - IP Prefix Route**
- Inter-subnet routing (IRB/SVI)
- Enables routing between VNIs

**Benefits:**
- **Control Plane MAC Learning**: No data plane flooding
- **Optimal Forwarding**: No BUM traffic to uninterested VTEPs
- **Multi-Tenancy**: VRF-based isolation with route targets
- **Mobility**: Host/VM migration with MAC mobility support

---

### RFC 8365 - EVPN Overlay for VXLAN

**EVPN as VXLAN Control Plane** combines VXLAN data plane with EVPN control plane.

**Architecture:**
- **Underlay**: IP fabric (typically with OSPF/IS-IS + eBGP)
- **Overlay**: VXLAN tunnels controlled by EVPN
- **BGP EVPN**: Distributes MAC/IP reachability

**Type 2 Route Usage:**
- Advertise host MAC and IP within a VNI
- Silent hosts are learned and advertised
- Prevents unknown unicast flooding

**Type 3 Route Usage:**
- VTEP announces participation in VNI
- Builds ingress replication list for BUM traffic
- Eliminates need for multicast in underlay

**MAC Mobility:**
- Sequence numbers track MAC moves
- Duplicate MAC detection prevents loops
- Supports VM migration across fabric

---

### RFC 8926 - Geneve

**Generic Network Virtualization Encapsulation (Geneve)** is a flexible encapsulation protocol.

**Key Features:**
- **Variable-Length Options**: Extensible metadata support
- **24-bit VNI**: Like VXLAN
- **UDP-Based**: Flexible port assignment
- **OAM Support**: Built-in operational metadata

**vs VXLAN:**
- Geneve supports TLV options for metadata
- More extensible for future features
- VXLAN is more widely deployed
- Both can coexist in same fabric

**Use Cases:**
- Cloud provider networks (OpenStack, VMware NSX)
- Container networking (Kubernetes CNI)
- NFV service chaining

---

### Distributed Anycast Gateway

**Concept**: Multiple leaf switches share the same virtual IP/MAC for a subnet, enabling optimal first-hop routing.

**Implementation:**
- **Cisco Fabric Forwarding**: Uses `fabric forwarding mode anycast-gateway`
- **Arista Virtual ARP**: Uses `ip virtual-router mac-address`
- **Virtual MAC**: Must be consistent across all leafs

**Benefits:**
- Optimal east-west traffic flow
- No need for Spanning Tree at L2 edge
- Eliminates HSRP/VRRP complexity
- Enables active-active gateway design

**Configuration Requirements:**
1. Same virtual MAC on all leaf switches
2. Same SVI IP on all leafs (anycast address)
3. Unique router IDs for routing protocols
4. VXLAN with EVPN for MAC sync

---

## Usage Examples

### Running Scripts

```bash
# Map VNIs to multicast groups
python vxlan_vni_multicast_mapper.py

# Analyze EVPN routes for troubleshooting
python evpn_route_analyzer.py

# Calculate MTU requirements
python vtep_mtu_calculator.py

# Generate anycast gateway configs
python anycast_gw_gen.py
```

### MTU Calculation Example

Standard VXLAN with 1500 MTU payload:
```
Inner Frame:    1514 bytes (1500 payload + 14 Ethernet)
VXLAN Header:      8 bytes
UDP Header:        8 bytes
IP Header:        20 bytes
Outer Ethernet:   14 bytes
-------------------------
Total:          1564 bytes (requires 1600+ MTU on physical)
```

---

## Design Considerations

### VXLAN Fabric Design
1. **Underlay Requirements:**
   - IP connectivity between all VTEPs
   - MTU sized for encapsulation overhead (1600+ for 1500 payload)
   - ECMP for optimal load distribution
   - IGP (OSPF/IS-IS) + eBGP common pattern

2. **Overlay Design:**
   - Use BGP EVPN for control plane
   - Ingress replication for BUM traffic (avoid multicast complexity)
   - IRB/SVI for inter-VNI routing on border leafs or spine

3. **Anycast Gateway:**
   - Consistent virtual MAC across fabric
   - Per-VNI SVI on each leaf
   - Distributed default gateway

### EVPN Best Practices
- Use Route Type 2 for MAC/IP advertisement
- Use Route Type 3 for BUM traffic handling
- Use Route Type 5 for inter-subnet routing
- Enable MAC mobility detection
- Implement route dampening for MAC flapping

---

## References

- **RFC 7348**: Virtual eXtensible Local Area Network (VXLAN)
- **RFC 7432**: BGP MPLS-Based Ethernet VPN (EVPN)
- **RFC 8365**: A Network Virtualization Overlay Solution Using EVPN
- **RFC 8926**: Geneve: Generic Network Virtualization Encapsulation
- **RFC 8584**: Framework for Ethernet VPN Designated Forwarder Election
