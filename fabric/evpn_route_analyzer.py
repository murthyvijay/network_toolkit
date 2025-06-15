#!/usr/bin/env python3
"""
EVPN Route Analyzer
Decodes BGP EVPN NLRI (Route Types 2 and 3)
"""

from dataclasses import dataclass
from typing import Optional
from enum import Enum


class EVPNRouteType(Enum):
    """EVPN Route Types (RFC 7432)"""
    ETHERNET_AUTO_DISCOVERY = 1
    MAC_IP_ADVERTISEMENT = 2
    INCLUSIVE_MULTICAST = 3
    ETHERNET_SEGMENT = 4
    IP_PREFIX = 5


@dataclass
class EVPNRoute:
    """Base EVPN route"""
    route_type: EVPNRouteType
    route_distinguisher: str
    originating_router: str


@dataclass
class Type2Route(EVPNRoute):
    """Type 2: MAC/IP Advertisement Route"""
    ethernet_tag: int
    mac_address: str
    mac_length: int
    ip_address: Optional[str]
    ip_length: int
    mpls_label1: int
    mpls_label2: Optional[int]

    def __str__(self):
        result = f"\n  [Type 2] MAC/IP Advertisement Route\n"
        result += f"    Route Distinguisher: {self.route_distinguisher}\n"
        result += f"    Ethernet Tag: {self.ethernet_tag}\n"
        result += f"    MAC Address: {self.mac_address} (/{self.mac_length})\n"

        if self.ip_address:
            result += f"    IP Address: {self.ip_address}/{self.ip_length}\n"
        else:
            result += f"    IP Address: Not present\n"

        result += f"    MPLS Label1: {self.mpls_label1}\n"

        if self.mpls_label2:
            result += f"    MPLS Label2: {self.mpls_label2}\n"

        result += f"    Originating Router: {self.originating_router}\n"

        return result


@dataclass
class Type3Route(EVPNRoute):
    """Type 3: Inclusive Multicast Ethernet Tag Route"""
    ethernet_tag: int
    ip_address_length: int
    originating_router_ip: str
    pmsi_tunnel_type: str
    mpls_label: int

    def __str__(self):
        result = f"\n  [Type 3] Inclusive Multicast Route\n"
        result += f"    Route Distinguisher: {self.route_distinguisher}\n"
        result += f"    Ethernet Tag: {self.ethernet_tag}\n"
        result += f"    Originating Router IP: {self.originating_router_ip}\n"
        result += f"    PMSI Tunnel Type: {self.pmsi_tunnel_type}\n"
        result += f"    MPLS Label: {self.mpls_label}\n"
        result += f"    Originating Router: {self.originating_router}\n"

        return result


class EVPNRouteAnalyzer:
    """EVPN Route analysis engine"""

    def __init__(self):
        self.routes = []

    def add_type2_route(self, rd: str, mac: str, ip: Optional[str],
                       vni: int, router: str, ethernet_tag: int = 0):
        """Add Type 2 MAC/IP route"""
        route = Type2Route(
            route_type=EVPNRouteType.MAC_IP_ADVERTISEMENT,
            route_distinguisher=rd,
            originating_router=router,
            ethernet_tag=ethernet_tag,
            mac_address=mac,
            mac_length=48,
            ip_address=ip,
            ip_length=32 if ip else 0,
            mpls_label1=vni,
            mpls_label2=None
        )
        self.routes.append(route)
        return route

    def add_type3_route(self, rd: str, originating_ip: str,
                       vni: int, router: str, ethernet_tag: int = 0,
                       tunnel_type: str = "Ingress Replication"):
        """Add Type 3 Inclusive Multicast route"""
        route = Type3Route(
            route_type=EVPNRouteType.INCLUSIVE_MULTICAST,
            route_distinguisher=rd,
            originating_router=router,
            ethernet_tag=ethernet_tag,
            ip_address_length=32,
            originating_router_ip=originating_ip,
            pmsi_tunnel_type=tunnel_type,
            mpls_label=vni
        )
        self.routes.append(route)
        return route

    def analyze_bum_traffic(self):
        """Analyze BUM traffic handling"""
        print(f"\n{'='*80}")
        print("BUM Traffic Analysis")
        print(f"{'='*80}\n")

        type3_routes = [r for r in self.routes
                       if r.route_type == EVPNRouteType.INCLUSIVE_MULTICAST]

        if not type3_routes:
            print("No Type 3 routes found - BUM traffic cannot be forwarded")
            return

        print(f"Type 3 Routes (BUM Traffic Handling): {len(type3_routes)}\n")

        by_ethernet_tag = {}
        for route in type3_routes:
            if route.ethernet_tag not in by_ethernet_tag:
                by_ethernet_tag[route.ethernet_tag] = []
            by_ethernet_tag[route.ethernet_tag].append(route)

        for etag, routes in by_ethernet_tag.items():
            print(f"Ethernet Tag {etag}:")
            print(f"  VTEPs participating: {len(routes)}")

            for route in routes:
                print(f"    - {route.originating_router_ip} "
                      f"(VNI {route.mpls_label}, {route.pmsi_tunnel_type})")

            print()

    def analyze_mac_mobility(self):
        """Analyze MAC addresses across VTEPs"""
        print(f"\n{'='*80}")
        print("MAC Mobility Analysis")
        print(f"{'='*80}\n")

        type2_routes = [r for r in self.routes
                       if r.route_type == EVPNRouteType.MAC_IP_ADVERTISEMENT]

        mac_locations = {}

        for route in type2_routes:
            if route.mac_address not in mac_locations:
                mac_locations[route.mac_address] = []
            mac_locations[route.mac_address].append(route)

        mobile_macs = {mac: routes for mac, routes in mac_locations.items()
                      if len(routes) > 1}

        if mobile_macs:
            print(f"⚠ Detected {len(mobile_macs)} MAC addresses on multiple VTEPs:\n")

            for mac, routes in mobile_macs.items():
                print(f"MAC {mac}:")
                for route in routes:
                    ip_info = f"IP {route.ip_address}" if route.ip_address else "No IP"
                    print(f"  - VTEP {route.originating_router} ({ip_info}, VNI {route.mpls_label1})")
                print()
        else:
            print("✓ No MAC mobility detected - all MACs on single VTEP")

    def display_all_routes(self):
        """Display all EVPN routes"""
        print(f"\n{'='*80}")
        print("EVPN Route Table")
        print(f"{'='*80}")

        type2_count = sum(1 for r in self.routes
                         if r.route_type == EVPNRouteType.MAC_IP_ADVERTISEMENT)
        type3_count = sum(1 for r in self.routes
                         if r.route_type == EVPNRouteType.INCLUSIVE_MULTICAST)

        print(f"\nType 2 (MAC/IP): {type2_count} routes")
        print(f"Type 3 (IMET): {type3_count} routes\n")

        for route in self.routes:
            print(route)


def demo_evpn_analysis():
    """Demo: EVPN route analysis"""
    print("\n" + "="*80)
    print("EVPN Route Analysis Demo")
    print("="*80)

    analyzer = EVPNRouteAnalyzer()

    analyzer.add_type3_route(
        rd="10.0.0.1:100",
        originating_ip="10.0.0.1",
        vni=10100,
        router="Leaf-1"
    )

    analyzer.add_type3_route(
        rd="10.0.0.2:100",
        originating_ip="10.0.0.2",
        vni=10100,
        router="Leaf-2"
    )

    analyzer.add_type3_route(
        rd="10.0.0.3:100",
        originating_ip="10.0.0.3",
        vni=10100,
        router="Leaf-3"
    )

    analyzer.add_type2_route(
        rd="10.0.0.1:100",
        mac="00:50:56:AA:BB:CC",
        ip="192.168.1.10",
        vni=10100,
        router="Leaf-1"
    )

    analyzer.add_type2_route(
        rd="10.0.0.2:100",
        mac="00:50:56:DD:EE:FF",
        ip="192.168.1.20",
        vni=10100,
        router="Leaf-2"
    )

    analyzer.add_type2_route(
        rd="10.0.0.1:100",
        mac="00:50:56:11:22:33",
        ip="192.168.1.30",
        vni=10100,
        router="Leaf-1"
    )

    analyzer.add_type2_route(
        rd="10.0.0.3:100",
        mac="00:50:56:AA:BB:CC",
        ip="192.168.1.10",
        vni=10100,
        router="Leaf-3"
    )

    analyzer.display_all_routes()
    analyzer.analyze_bum_traffic()
    analyzer.analyze_mac_mobility()


if __name__ == "__main__":
    demo_evpn_analysis()
