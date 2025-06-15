#!/usr/bin/env python3
"""
VTEP MTU Calculator
Calculates precise MTU requirements for VXLAN/Geneve headers
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class EncapsulationOverhead:
    """Encapsulation overhead breakdown"""
    original_frame: int = 1500
    outer_ethernet: int = 14
    outer_vlan: int = 0
    outer_qinq: int = 0
    outer_ip: int = 20
    outer_udp: int = 8
    vxlan_header: int = 8
    inner_ethernet: int = 14
    inner_vlan: int = 0
    inner_payload: int = 1500
    outer_fcs: int = 4

    def total_overhead(self) -> int:
        """Calculate total encapsulation overhead"""
        return (self.outer_ethernet + self.outer_vlan + self.outer_qinq +
                self.outer_ip + self.outer_udp + self.vxlan_header +
                self.outer_fcs)

    def required_mtu(self) -> int:
        """Calculate required interface MTU"""
        return self.inner_payload + self.inner_ethernet + self.inner_vlan + self.total_overhead()


class VTEPMTUCalculator:
    """VTEP MTU calculation engine"""

    def __init__(self, encapsulation: str = "VXLAN"):
        self.encapsulation = encapsulation

    def calculate_vxlan_mtu(self, payload_mtu: int = 1500,
                           has_vlan: bool = False,
                           has_qinq: bool = False,
                           ipv6: bool = False) -> dict:
        """Calculate VXLAN MTU requirements"""
        overhead = EncapsulationOverhead()
        overhead.inner_payload = payload_mtu

        if has_vlan:
            overhead.inner_vlan = 4

        if has_qinq:
            overhead.outer_qinq = 8

        if ipv6:
            overhead.outer_ip = 40

        overhead.vxlan_header = 8

        total_required = overhead.required_mtu()

        return {
            'encapsulation': 'VXLAN',
            'inner_payload_mtu': payload_mtu,
            'inner_frame_size': payload_mtu + overhead.inner_ethernet + overhead.inner_vlan,
            'encapsulation_overhead': overhead.total_overhead(),
            'required_interface_mtu': total_required,
            'has_vlan': has_vlan,
            'has_qinq': has_qinq,
            'ipv6': ipv6,
            'overhead_breakdown': {
                'Outer Ethernet Header': overhead.outer_ethernet,
                'Outer QinQ Tags': overhead.outer_qinq,
                'Outer IP Header': overhead.outer_ip,
                'Outer UDP Header': overhead.outer_udp,
                'VXLAN Header': overhead.vxlan_header,
                'Outer FCS': overhead.outer_fcs
            }
        }

    def calculate_geneve_mtu(self, payload_mtu: int = 1500,
                            option_length: int = 0,
                            has_vlan: bool = False) -> dict:
        """Calculate Geneve MTU requirements"""
        overhead = EncapsulationOverhead()
        overhead.inner_payload = payload_mtu

        if has_vlan:
            overhead.inner_vlan = 4

        overhead.vxlan_header = 8 + option_length

        total_required = overhead.required_mtu()

        return {
            'encapsulation': 'Geneve',
            'inner_payload_mtu': payload_mtu,
            'inner_frame_size': payload_mtu + overhead.inner_ethernet + overhead.inner_vlan,
            'encapsulation_overhead': overhead.total_overhead(),
            'required_interface_mtu': total_required,
            'option_length': option_length,
            'has_vlan': has_vlan,
            'overhead_breakdown': {
                'Outer Ethernet Header': overhead.outer_ethernet,
                'Outer IP Header': overhead.outer_ip,
                'Outer UDP Header': overhead.outer_udp,
                'Geneve Header': overhead.vxlan_header,
                'Outer FCS': overhead.outer_fcs
            }
        }

    def calculate_ai_ml_mtu(self, payload_mtu: int = 9000) -> dict:
        """Calculate MTU for AI/ML workloads with jumbo frames"""
        return self.calculate_vxlan_mtu(payload_mtu=payload_mtu, has_vlan=True)

    def display_results(self, results: dict):
        """Display MTU calculation results"""
        print(f"\n{'='*80}")
        print(f"MTU Calculation Results - {results['encapsulation']}")
        print(f"{'='*80}\n")

        print(f"Inner Payload MTU: {results['inner_payload_mtu']} bytes")
        print(f"Inner Frame Size: {results['inner_frame_size']} bytes")
        print(f"Encapsulation Overhead: {results['encapsulation_overhead']} bytes")
        print(f"\n{'─'*80}")
        print(f"REQUIRED INTERFACE MTU: {results['required_interface_mtu']} bytes")
        print(f"{'─'*80}\n")

        print("Overhead Breakdown:")
        for component, size in results['overhead_breakdown'].items():
            if size > 0:
                print(f"  {component:<30} {size:>5} bytes")

        if results.get('has_qinq'):
            print("\n⚠ QinQ (802.1ad) enabled - additional 8 bytes overhead")

        if results.get('ipv6'):
            print("⚠ IPv6 outer header - additional 20 bytes vs IPv4")

        if results.get('option_length', 0) > 0:
            print(f"⚠ Geneve options present - additional {results['option_length']} bytes")

        fragmentation_warning = results['required_interface_mtu'] > 1500

        print(f"\n{'='*80}")
        if fragmentation_warning:
            print("⚠ WARNING: Fragmentation will occur on standard MTU interfaces!")
            print("   Ensure all devices in path support required MTU")
        else:
            print("✓ No fragmentation on standard MTU (1500) interfaces")
        print(f"{'='*80}\n")


def demo_mtu_calculations():
    """Demo: Various MTU scenarios"""
    calc = VTEPMTUCalculator()

    print("\n" + "="*80)
    print("Scenario 1: Standard VXLAN (No VLANs)")
    print("="*80)
    results = calc.calculate_vxlan_mtu(payload_mtu=1500)
    calc.display_results(results)

    print("\n" + "="*80)
    print("Scenario 2: VXLAN with VLAN Tagging")
    print("="*80)
    results = calc.calculate_vxlan_mtu(payload_mtu=1500, has_vlan=True)
    calc.display_results(results)

    print("\n" + "="*80)
    print("Scenario 3: VXLAN with QinQ (Double Tagging)")
    print("="*80)
    results = calc.calculate_vxlan_mtu(payload_mtu=1500, has_vlan=True, has_qinq=True)
    calc.display_results(results)

    print("\n" + "="*80)
    print("Scenario 4: AI/ML Workload with Jumbo Frames")
    print("="*80)
    results = calc.calculate_ai_ml_mtu(payload_mtu=9000)
    calc.display_results(results)

    print("\n" + "="*80)
    print("Scenario 5: Geneve with Options")
    print("="*80)
    results = calc.calculate_geneve_mtu(payload_mtu=1500, option_length=16, has_vlan=True)
    calc.display_results(results)


if __name__ == "__main__":
    demo_mtu_calculations()
