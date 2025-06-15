#!/usr/bin/env python3
"""
Anycast Gateway Configuration Generator
Automates Distributed Anycast Gateway deployment across spine-leaf fabric
"""

from dataclasses import dataclass
from typing import List, Dict
import ipaddress


@dataclass
class VLAN:
    """VLAN configuration"""
    vlan_id: int
    name: str
    vni: int
    anycast_ip: str
    anycast_mask: int


@dataclass
class Leaf:
    """Leaf switch configuration"""
    hostname: str
    loopback0: str
    vtep_ip: str
    asn: int


class AnycastGatewayGenerator:
    """Anycast gateway configuration generator"""

    def __init__(self, virtual_mac: str = "0000.1111.2222"):
        self.virtual_mac = virtual_mac
        self.vlans: List[VLAN] = []
        self.leaves: List[Leaf] = []

    def add_vlan(self, vlan_id: int, name: str, vni: int,
                anycast_ip: str, anycast_mask: int):
        """Add a VLAN with anycast gateway"""
        vlan = VLAN(vlan_id, name, vni, anycast_ip, anycast_mask)
        self.vlans.append(vlan)

    def add_leaf(self, hostname: str, loopback0: str, vtep_ip: str, asn: int):
        """Add a leaf switch"""
        leaf = Leaf(hostname, loopback0, vtep_ip, asn)
        self.leaves.append(leaf)

    def validate_consistency(self) -> List[str]:
        """Validate virtual MAC consistency across fabric"""
        issues = []

        if not self.vlans:
            issues.append("No VLANs configured")

        if not self.leaves:
            issues.append("No leaf switches configured")

        vni_set = set()
        for vlan in self.vlans:
            if vlan.vni in vni_set:
                issues.append(f"Duplicate VNI {vlan.vni} detected")
            vni_set.add(vlan.vni)

        vlan_id_set = set()
        for vlan in self.vlans:
            if vlan.vlan_id in vlan_id_set:
                issues.append(f"Duplicate VLAN ID {vlan.vlan_id} detected")
            vlan_id_set.add(vlan.vlan_id)

        vtep_ips = set()
        for leaf in self.leaves:
            if leaf.vtep_ip in vtep_ips:
                issues.append(f"Duplicate VTEP IP {leaf.vtep_ip} detected")
            vtep_ips.add(leaf.vtep_ip)

        return issues

    def generate_leaf_config(self, leaf: Leaf, platform: str = "nxos"):
        """Generate configuration for a single leaf"""
        print(f"\n{'='*80}")
        print(f"Configuration for {leaf.hostname} ({platform.upper()})")
        print(f"{'='*80}\n")

        if platform == "nxos":
            print(f"hostname {leaf.hostname}")
            print()
            print("feature nv overlay")
            print("feature vn-segment-vlan-based")
            print("feature fabric forwarding")
            print("feature interface-vlan")
            print("feature hsrp")
            print()
            print(f"fabric forwarding anycast-gateway-mac {self.virtual_mac}")
            print()

            for vlan in self.vlans:
                print(f"vlan {vlan.vlan_id}")
                print(f"  name {vlan.name}")
                print(f"  vn-segment {vlan.vni}")
                print()

            for vlan in self.vlans:
                print(f"interface Vlan{vlan.vlan_id}")
                print(f"  no shutdown")
                print(f"  description {vlan.name}")
                print(f"  no ip redirects")
                print(f"  ip address {vlan.anycast_ip}/{vlan.anycast_mask}")
                print(f"  fabric forwarding mode anycast-gateway")
                print()

            print(f"interface loopback0")
            print(f"  description Router-ID")
            print(f"  ip address {leaf.loopback0}/32")
            print()

            print(f"interface nve1")
            print(f"  no shutdown")
            print(f"  source-interface loopback0")
            print(f"  host-reachability protocol bgp")

            for vlan in self.vlans:
                print(f"  member vni {vlan.vni}")
                print(f"    ingress-replication protocol bgp")

            print()

            print(f"router bgp {leaf.asn}")
            print(f"  router-id {leaf.loopback0}")
            print(f"  address-family l2vpn evpn")

        elif platform == "arista":
            print(f"hostname {leaf.hostname}")
            print()
            print("ip virtual-router mac-address " + self.virtual_mac.replace(".", ":"))
            print()

            for vlan in self.vlans:
                print(f"vlan {vlan.vlan_id}")
                print(f"  name {vlan.name}")
                print()

            for vlan in self.vlans:
                print(f"interface Vlan{vlan.vlan_id}")
                print(f"  description {vlan.name}")
                print(f"  ip address virtual {vlan.anycast_ip}/{vlan.anycast_mask}")
                print()

            print(f"interface Loopback0")
            print(f"  ip address {leaf.loopback0}/32")
            print()

            print(f"interface Vxlan1")
            print(f"  vxlan source-interface Loopback0")
            print(f"  vxlan udp-port 4789")

            for vlan in self.vlans:
                print(f"  vxlan vlan {vlan.vlan_id} vni {vlan.vni}")

            print()

    def generate_all_configs(self, platform: str = "nxos"):
        """Generate configuration for all leaves"""
        print(f"\n{'='*80}")
        print(f"Distributed Anycast Gateway Configuration ({len(self.leaves)} Leaves)")
        print(f"Virtual MAC: {self.virtual_mac}")
        print(f"{'='*80}")

        issues = self.validate_consistency()

        if issues:
            print("\n⚠ Validation Issues:")
            for issue in issues:
                print(f"  - {issue}")
            print()
            return

        print("\n✓ Configuration validated successfully\n")

        print(f"{'VLAN':<8} {'Name':<20} {'VNI':<10} {'Anycast Gateway'}")
        print(f"{'-'*80}")
        for vlan in self.vlans:
            print(f"{vlan.vlan_id:<8} {vlan.name:<20} {vlan.vni:<10} "
                  f"{vlan.anycast_ip}/{vlan.anycast_mask}")

        for leaf in self.leaves:
            self.generate_leaf_config(leaf, platform)


def demo_anycast_deployment():
    """Demo: 64-leaf spine-leaf fabric with anycast gateways"""
    print("\n" + "="*80)
    print("Anycast Gateway Deployment Demo")
    print("="*80)

    generator = AnycastGatewayGenerator(virtual_mac="0000.DEAD.BEEF")

    generator.add_vlan(100, "Production_Web", 10100, "10.1.1.1", 24)
    generator.add_vlan(200, "Production_App", 10200, "10.1.2.1", 24)
    generator.add_vlan(300, "Production_DB", 10300, "10.1.3.1", 24)
    generator.add_vlan(400, "Development", 10400, "10.1.4.1", 24)

    for i in range(1, 5):
        generator.add_leaf(
            hostname=f"Leaf-{i}",
            loopback0=f"10.0.0.{i}",
            vtep_ip=f"10.255.255.{i}",
            asn=65000 + i
        )

    generator.generate_all_configs(platform="nxos")

    print("\n" + "="*80)
    print("Generating Arista Configuration for Leaf-1")
    print("="*80)

    generator.generate_leaf_config(generator.leaves[0], platform="arista")


if __name__ == "__main__":
    demo_anycast_deployment()
