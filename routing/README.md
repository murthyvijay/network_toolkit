# IGP & Core Routing Protocols

This directory contains scripts for IGP (Interior Gateway Protocol) and core routing analysis, including OSPF, IS-IS, and BGP implementations.

## Scripts

### OSPF (Open Shortest Path First)
- **ospf_spf_calculator.py** - Graph-based SPF tree calculator
- **ospf_lsa_decoder.py** - LSA database parser and visualizer
- **route_leak_policy_engine.py** - OSPF area route leak validator

### IS-IS (Intermediate System to Intermediate System)
- **isis_metric_optimizer.py** - Wide metric calculator for high-speed links

### BGP (Border Gateway Protocol)
- **bgp_best_path_engine.py** - Complete BGP best path selection algorithm
- **bgp_as_prepend_sim.py** - AS-PATH prepending traffic engineering simulator
- **bgp_community_tagger.py** - Intent-based BGP community mapper
- **bgp_rr_cluster_validator.py** - Route reflector configuration validator

---

## RFC Protocol Summaries

### RFC 2328 - OSPF Version 2

**Open Shortest Path First (OSPFv2)** is a link-state routing protocol for IPv4 networks.

**Key Features:**
- **Link-State Database (LSDB)**: Each router maintains a complete topology map
- **Dijkstra's Algorithm**: Calculates shortest path tree from LSDB
- **Area Hierarchy**: Supports multi-area designs with Area 0 as backbone
- **LSA Types**:
  - Type 1 (Router LSA): Describes router's links within an area
  - Type 2 (Network LSA): Describes multi-access network segments
  - Type 3 (Summary LSA): Inter-area route advertisements
  - Type 4 (ASBR Summary): Path to ASBR routers
  - Type 5 (External LSA): External routes redistributed into OSPF

**Cost Calculation:**
```
Cost = Reference Bandwidth / Interface Bandwidth
Default Reference Bandwidth = 100 Mbps
```

**Neighbor States:**
1. Down → Init → 2-Way → ExStart → Exchange → Loading → Full

**Design Considerations:**
- Area 0 must be contiguous
- All areas must connect to Area 0 (or use virtual links)
- Stub areas reduce LSDB size
- SPF runs when topology changes occur

---

### RFC 1195 - IS-IS for IP

**Intermediate System to Intermediate System (IS-IS)** is a link-state routing protocol originally designed for OSI networks, extended for IP.

**Key Features:**
- **Level-1 and Level-2 Routing**: Two-level hierarchy
  - L1: Intra-area routing (like OSPF intra-area)
  - L2: Inter-area routing (like OSPF backbone)
  - L1/L2: Router participates in both levels
- **TLVs (Type-Length-Value)**: Extensible format for carrying information
- **Wide Metrics (RFC 5305)**: 24-bit metrics supporting high-speed links
- **No Special Backbone Area**: More flexible than OSPF

**Metric Types:**
- **Narrow Metrics**: 6-bit (max 63), legacy
- **Wide Metrics**: 24-bit (max 16,777,214), modern default

**Design Considerations:**
- Commonly used in service provider networks
- Better scalability for large networks
- Runs directly on Layer 2 (no IP required)
- Default metric is 10 for all interfaces

---

### RFC 4271 - BGP-4

**Border Gateway Protocol (BGP)** is the exterior gateway protocol of the Internet.

**Key Features:**
- **Path Vector Protocol**: Uses AS-PATH to prevent loops
- **Policy-Based Routing**: Rich policy controls via attributes
- **TCP-Based**: Reliable transport (port 179)
- **Incremental Updates**: Only changes are sent after initial sync

**Best Path Selection Algorithm:**
1. **Weight** (Cisco proprietary, highest preferred)
2. **Local Preference** (highest preferred)
3. **Locally Originated** (prefer local routes)
4. **AS-PATH Length** (shortest preferred)
5. **Origin Code** (IGP < EGP < Incomplete)
6. **MED** (lowest preferred, compared if from same AS)
7. **eBGP over iBGP** (external preferred)
8. **IGP Metric** (lowest to next-hop)
9. **Oldest Route** (prefer stability)
10. **Router ID** (lowest preferred)
11. **Neighbor Address** (lowest preferred)

**Route Reflectors (RFC 4456):**
- Solves iBGP full-mesh requirement
- **Cluster-ID**: Identifies RR cluster
- **Originator-ID**: Tracks original route source
- Prevents loops within iBGP domain

---

### RFC 1997 - BGP Communities

**BGP Communities** are optional transitive attributes used for grouping and policy application.

**Well-Known Communities:**
- **NO_EXPORT (0xFFFFFF01)**: Don't advertise to eBGP peers
- **NO_ADVERTISE (0xFFFFFF02)**: Don't advertise to any peer
- **NO_EXPORT_SUBCONFED (0xFFFFFF03)**: Don't advertise outside sub-confederation

**Standard Community Format:**
- 32-bit value, typically represented as `AS:Value`
- Example: `65000:100` (AS 65000, value 100)

**Common Use Cases:**
- Traffic engineering (prepending, preferencing)
- Route filtering (NO_EXPORT, regional tagging)
- Blackhole routing (DDoS mitigation)
- Regional route identification

**Extended Communities (RFC 4360):**
- 64-bit values for more granular control
- Used extensively in MPLS VPNs

---

## Usage Examples

### Running Scripts

```bash
# Calculate OSPF SPF tree
python ospf_spf_calculator.py

# Decode OSPF LSA database
python ospf_lsa_decoder.py

# Optimize IS-IS metrics for 400G links
python isis_metric_optimizer.py

# Simulate BGP best path selection
python bgp_best_path_engine.py

# Test AS-PATH prepending scenarios
python bgp_as_prepend_sim.py

# Tag routes with BGP communities
python bgp_community_tagger.py

# Validate route reflector configuration
python bgp_rr_cluster_validator.py

# Validate route leak policies
python route_leak_policy_engine.py
```

---

## References

- **RFC 2328**: OSPF Version 2
- **RFC 5340**: OSPF for IPv6 (OSPFv3)
- **RFC 1195**: Use of OSI IS-IS for Routing in TCP/IP
- **RFC 5305**: IS-IS Extensions for Traffic Engineering
- **RFC 4271**: Border Gateway Protocol 4 (BGP-4)
- **RFC 4456**: BGP Route Reflection
- **RFC 1997**: BGP Communities Attribute
- **RFC 4360**: BGP Extended Communities Attribute
- **RFC 7938**: Use of BGP for Routing in Large-Scale Data Centers
