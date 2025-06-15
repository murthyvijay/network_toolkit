#!/usr/bin/env python3
"""
OSPF LSA Decoder
Simulates Database Description process and parses LSA Types 1-5
"""

from dataclasses import dataclass
from typing import List, Dict
from enum import Enum


class LSAType(Enum):
    """OSPF LSA Types"""
    ROUTER = 1
    NETWORK = 2
    SUMMARY_NET = 3
    SUMMARY_ASBR = 4
    EXTERNAL = 5


@dataclass
class LSAHeader:
    """Common LSA header fields"""
    ls_age: int
    ls_type: LSAType
    link_state_id: str
    advertising_router: str
    ls_sequence: int
    ls_checksum: int
    length: int


@dataclass
class RouterLink:
    """Link in Type 1 LSA"""
    link_id: str
    link_data: str
    link_type: str
    metric: int


@dataclass
class Type1LSA:
    """Router LSA - Describes router's links within an area"""
    header: LSAHeader
    flags: Dict[str, bool]
    links: List[RouterLink]

    def __str__(self):
        flag_str = []
        if self.flags.get('B'): flag_str.append('ABR')
        if self.flags.get('E'): flag_str.append('ASBR')
        if self.flags.get('V'): flag_str.append('Virtual-Link-Endpoint')

        result = f"\n  Type 1 LSA (Router LSA)\n"
        result += f"    Advertising Router: {self.header.advertising_router}\n"
        result += f"    Flags: {', '.join(flag_str) if flag_str else 'None'}\n"
        result += f"    Number of Links: {len(self.links)}\n"

        for i, link in enumerate(self.links, 1):
            result += f"\n    Link {i}:\n"
            result += f"      Type: {link.link_type}\n"
            result += f"      Link ID: {link.link_id}\n"
            result += f"      Link Data: {link.link_data}\n"
            result += f"      Metric: {link.metric}\n"

        return result


@dataclass
class Type2LSA:
    """Network LSA - Describes multi-access network"""
    header: LSAHeader
    network_mask: str
    attached_routers: List[str]

    def __str__(self):
        result = f"\n  Type 2 LSA (Network LSA)\n"
        result += f"    Designated Router: {self.header.link_state_id}\n"
        result += f"    Network Mask: {self.network_mask}\n"
        result += f"    Attached Routers:\n"
        for router in self.attached_routers:
            result += f"      - {router}\n"
        return result


@dataclass
class Type3LSA:
    """Summary LSA - Describes routes to networks in other areas"""
    header: LSAHeader
    network_mask: str
    metric: int

    def __str__(self):
        result = f"\n  Type 3 LSA (Summary Network LSA)\n"
        result += f"    Network: {self.header.link_state_id}\n"
        result += f"    Mask: {self.network_mask}\n"
        result += f"    Metric: {self.metric}\n"
        result += f"    Advertising Router: {self.header.advertising_router}\n"
        return result


@dataclass
class Type4LSA:
    """ASBR Summary LSA - Describes route to ASBR"""
    header: LSAHeader
    metric: int

    def __str__(self):
        result = f"\n  Type 4 LSA (ASBR Summary LSA)\n"
        result += f"    ASBR: {self.header.link_state_id}\n"
        result += f"    Metric to ASBR: {self.metric}\n"
        result += f"    Advertising Router: {self.header.advertising_router}\n"
        return result


@dataclass
class Type5LSA:
    """External LSA - Describes routes to external destinations"""
    header: LSAHeader
    network_mask: str
    metric_type: str
    metric: int
    forwarding_address: str
    external_route_tag: int

    def __str__(self):
        result = f"\n  Type 5 LSA (External LSA)\n"
        result += f"    Network: {self.header.link_state_id}\n"
        result += f"    Mask: {self.network_mask}\n"
        result += f"    Metric Type: {self.metric_type}\n"
        result += f"    Metric: {self.metric}\n"
        result += f"    Forwarding Address: {self.forwarding_address}\n"
        result += f"    Route Tag: {self.external_route_tag}\n"
        result += f"    Advertising Router: {self.header.advertising_router}\n"
        return result


class OSPFDatabase:
    """OSPF Link State Database"""

    def __init__(self, area_id: str):
        self.area_id = area_id
        self.lsdb: Dict[LSAType, List] = {
            LSAType.ROUTER: [],
            LSAType.NETWORK: [],
            LSAType.SUMMARY_NET: [],
            LSAType.SUMMARY_ASBR: [],
            LSAType.EXTERNAL: []
        }

    def add_lsa(self, lsa):
        """Add an LSA to the database"""
        self.lsdb[lsa.header.ls_type].append(lsa)

    def display_topology(self):
        """Generate human-readable topology map"""
        print(f"\n{'='*70}")
        print(f"OSPF Link State Database - Area {self.area_id}")
        print(f"{'='*70}")

        for lsa_type in LSAType:
            lsas = self.lsdb[lsa_type]
            if lsas:
                print(f"\n{'─'*70}")
                print(f"LSA Type {lsa_type.value} ({lsa_type.name}) - Count: {len(lsas)}")
                print(f"{'─'*70}")
                for lsa in lsas:
                    print(lsa)

    def get_topology_summary(self) -> Dict[str, int]:
        """Get summary statistics"""
        return {
            lsa_type.name: len(self.lsdb[lsa_type])
            for lsa_type in LSAType
        }


def create_sample_database():
    """Create a sample OSPF database for demonstration"""
    db = OSPFDatabase("0.0.0.0")

    type1_header = LSAHeader(
        ls_age=120,
        ls_type=LSAType.ROUTER,
        link_state_id="10.0.0.1",
        advertising_router="10.0.0.1",
        ls_sequence=0x80000003,
        ls_checksum=0xABCD,
        length=48
    )

    type1 = Type1LSA(
        header=type1_header,
        flags={'B': True, 'E': False, 'V': False},
        links=[
            RouterLink("10.0.0.2", "10.1.1.1", "Point-to-Point", 10),
            RouterLink("10.100.1.1", "255.255.255.0", "Stub Network", 1),
            RouterLink("192.168.1.1", "10.2.1.1", "Transit Network", 5)
        ]
    )
    db.add_lsa(type1)

    type2_header = LSAHeader(
        ls_age=90,
        ls_type=LSAType.NETWORK,
        link_state_id="192.168.1.1",
        advertising_router="10.0.0.1",
        ls_sequence=0x80000001,
        ls_checksum=0x1234,
        length=32
    )

    type2 = Type2LSA(
        header=type2_header,
        network_mask="255.255.255.0",
        attached_routers=["10.0.0.1", "10.0.0.2", "10.0.0.3"]
    )
    db.add_lsa(type2)

    type3_header = LSAHeader(
        ls_age=200,
        ls_type=LSAType.SUMMARY_NET,
        link_state_id="172.16.0.0",
        advertising_router="10.0.0.1",
        ls_sequence=0x80000005,
        ls_checksum=0x5678,
        length=28
    )

    type3 = Type3LSA(
        header=type3_header,
        network_mask="255.255.0.0",
        metric=20
    )
    db.add_lsa(type3)

    type5_header = LSAHeader(
        ls_age=300,
        ls_type=LSAType.EXTERNAL,
        link_state_id="0.0.0.0",
        advertising_router="10.0.0.5",
        ls_sequence=0x80000002,
        ls_checksum=0x9ABC,
        length=36
    )

    type5 = Type5LSA(
        header=type5_header,
        network_mask="0.0.0.0",
        metric_type="E2",
        metric=1,
        forwarding_address="10.100.200.1",
        external_route_tag=3356
    )
    db.add_lsa(type5)

    return db


def simulate_dd_exchange():
    """Simulate Database Description exchange"""
    print("\n" + "="*70)
    print("Simulating OSPF Database Description Exchange")
    print("="*70)

    print("\nPhase 1: Init (Master/Slave Election)")
    print("  Router A: DD Sequence = 12345, I-bit=1, M-bit=1, MS-bit=1")
    print("  Router B: DD Sequence = 12345, I-bit=0, M-bit=1, MS-bit=0")
    print("  → Router A becomes Master")

    print("\nPhase 2: Exchange (LSA Headers)")
    print("  Master sends: Type 1 LSA headers (10.0.0.1, 10.0.0.2)")
    print("  Slave sends: Type 1 LSA headers (10.0.0.3)")
    print("  → Identifying missing LSAs...")

    print("\nPhase 3: Loading (LS Request/Update)")
    print("  Router B requests: LSA 10.0.0.1, LSA 10.0.0.2")
    print("  Router A sends: Full LSA content")

    print("\nPhase 4: Full Adjacency")
    print("  ✓ Databases synchronized")
    print("  ✓ State: FULL\n")


if __name__ == "__main__":
    simulate_dd_exchange()

    db = create_sample_database()
    db.display_topology()

    print("\n" + "="*70)
    print("Database Summary:")
    print("="*70)
    for lsa_type, count in db.get_topology_summary().items():
        print(f"  {lsa_type}: {count} LSAs")
