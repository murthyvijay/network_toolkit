#!/usr/bin/env python3
"""
VXLAN VNI to Multicast Group Mapper
Automates mapping of VNIs to multicast groups (ASM/SSM)
Prevents over-subscription of multicast address space
"""

import ipaddress
from dataclasses import dataclass
from typing import List, Dict, Optional


@dataclass
class VNI:
    """VXLAN Network Identifier"""
    vni_id: int
    name: str
    tenant: str
    multicast_group: Optional[str] = None


class MulticastAddressPool:
    """Multicast address pool manager"""

    def __init__(self, pool_start: str, pool_end: str, max_per_group: int = 1):
        self.pool_start = ipaddress.IPv4Address(pool_start)
        self.pool_end = ipaddress.IPv4Address(pool_end)
        self.max_per_group = max_per_group
        self.allocated: Dict[str, List[int]] = {}
        self.current = self.pool_start

    def allocate(self, vni_id: int) -> str:
        """Allocate a multicast group for a VNI"""
        for group, vnis in self.allocated.items():
            if len(vnis) < self.max_per_group:
                self.allocated[group].append(vni_id)
                return group

        if self.current > self.pool_end:
            raise ValueError("Multicast address pool exhausted")

        new_group = str(self.current)
        self.allocated[new_group] = [vni_id]
        self.current += 1

        return new_group

    def get_utilization(self) -> Dict:
        """Get pool utilization statistics"""
        total_groups = int(self.pool_end) - int(self.pool_start) + 1
        allocated_groups = len(self.allocated)
        total_vnis = sum(len(vnis) for vnis in self.allocated.values())

        return {
            'total_groups': total_groups,
            'allocated_groups': allocated_groups,
            'utilization_pct': (allocated_groups / total_groups) * 100,
            'total_vnis': total_vnis,
            'avg_vnis_per_group': total_vnis / allocated_groups if allocated_groups > 0 else 0
        }


class VXLANMulticastMapper:
    """VXLAN VNI to Multicast mapping engine"""

    def __init__(self, mode: str = "ASM"):
        self.mode = mode
        self.vnis: List[VNI] = []

        if mode == "ASM":
            self.pool = MulticastAddressPool("239.1.1.1", "239.1.1.254", max_per_group=1)
        else:
            self.pool = MulticastAddressPool("232.0.0.1", "232.0.0.254", max_per_group=10)

    def add_vni(self, vni_id: int, name: str, tenant: str):
        """Add a VNI and assign multicast group"""
        mcast_group = self.pool.allocate(vni_id)
        vni = VNI(vni_id, name, tenant, mcast_group)
        self.vnis.append(vni)
        return vni

    def display_mapping(self):
        """Display VNI to multicast mappings"""
        print(f"\n{'='*80}")
        print(f"VXLAN VNI Multicast Mapping ({self.mode} Mode)")
        print(f"{'='*80}\n")

        print(f"{'VNI':<10} {'Name':<20} {'Tenant':<15} {'Multicast Group'}")
        print(f"{'-'*80}")

        for vni in sorted(self.vnis, key=lambda x: x.vni_id):
            print(f"{vni.vni_id:<10} {vni.name:<20} {vni.tenant:<15} {vni.multicast_group}")

        print(f"\n{'='*80}")
        print("Multicast Pool Utilization")
        print(f"{'='*80}\n")

        stats = self.pool.get_utilization()
        print(f"Total Groups Available: {stats['total_groups']}")
        print(f"Allocated Groups: {stats['allocated_groups']}")
        print(f"Utilization: {stats['utilization_pct']:.2f}%")
        print(f"Total VNIs Mapped: {stats['total_vnis']}")
        print(f"Avg VNIs per Group: {stats['avg_vnis_per_group']:.2f}")

    def generate_config(self, platform: str = "nxos"):
        """Generate device configuration"""
        print(f"\n{'='*80}")
        print(f"Configuration ({platform.upper()})")
        print(f"{'='*80}\n")

        if platform == "nxos":
            print("feature nv overlay")
            print("feature vn-segment-vlan-based")
            print()

            for vni in self.vnis[:5]:
                vlan_id = 2000 + (vni.vni_id % 1000)
                print(f"vlan {vlan_id}")
                print(f"  vn-segment {vni.vni_id}")
                print(f"  name {vni.name}")
                print()
                print(f"interface nve1")
                print(f"  member vni {vni.vni_id}")
                print(f"    mcast-group {vni.multicast_group}")
                print()


def demo_asm_mapping():
    """Demo: ASM mode with 1:1 VNI-to-Group mapping"""
    print("\n" + "="*80)
    print("ASM Mode Demo (1:1 VNI-to-Multicast Group)")
    print("="*80)

    mapper = VXLANMulticastMapper(mode="ASM")

    mapper.add_vni(10001, "VLAN_100_Prod", "Tenant-A")
    mapper.add_vni(10002, "VLAN_200_Dev", "Tenant-A")
    mapper.add_vni(10003, "VLAN_300_DB", "Tenant-B")
    mapper.add_vni(10004, "VLAN_400_Web", "Tenant-B")
    mapper.add_vni(10005, "VLAN_500_App", "Tenant-C")

    mapper.display_mapping()
    mapper.generate_config()


def demo_ssm_mapping():
    """Demo: SSM mode with many-to-one VNI-to-Group mapping"""
    print("\n" + "="*80)
    print("SSM Mode Demo (Many-to-One VNI-to-Multicast Group)")
    print("="*80)

    mapper = VXLANMulticastMapper(mode="SSM")

    for i in range(1, 51):
        mapper.add_vni(20000 + i, f"VNI_{20000+i}", f"Tenant-{(i % 5) + 1}")

    mapper.display_mapping()


if __name__ == "__main__":
    demo_asm_mapping()
    demo_ssm_mapping()
