#!/usr/bin/env python3
"""
Nexus vPC Consistency Checker
Simulates Type-1/Type-2 consistency checks between vPC peer switches
"""

from dataclasses import dataclass
from typing import List, Dict
from enum import Enum


class ConsistencyType(Enum):
    """vPC Consistency Check Types"""
    TYPE1 = "Type-1 (Must Match)"
    TYPE2 = "Type-2 (Should Match)"


@dataclass
class VPCParameter:
    """vPC configuration parameter"""
    name: str
    peer1_value: str
    peer2_value: str
    consistency_type: ConsistencyType
    category: str

    def is_consistent(self) -> bool:
        """Check if parameter is consistent"""
        return self.peer1_value == self.peer2_value


class VPCConsistencyChecker:
    """vPC consistency validation engine"""

    def __init__(self, peer1_name: str, peer2_name: str):
        self.peer1_name = peer1_name
        self.peer2_name = peer2_name
        self.parameters: List[VPCParameter] = []

    def add_parameter(self, name: str, peer1_val: str, peer2_val: str,
                     consistency_type: ConsistencyType, category: str):
        """Add a parameter to check"""
        param = VPCParameter(name, peer1_val, peer2_val, consistency_type, category)
        self.parameters.append(param)

    def check_consistency(self) -> Dict[str, List[VPCParameter]]:
        """Run consistency checks"""
        results = {
            'type1_pass': [],
            'type1_fail': [],
            'type2_pass': [],
            'type2_fail': []
        }

        for param in self.parameters:
            is_consistent = param.is_consistent()

            if param.consistency_type == ConsistencyType.TYPE1:
                if is_consistent:
                    results['type1_pass'].append(param)
                else:
                    results['type1_fail'].append(param)
            else:
                if is_consistent:
                    results['type2_pass'].append(param)
                else:
                    results['type2_fail'].append(param)

        return results

    def display_results(self):
        """Display consistency check results"""
        results = self.check_consistency()

        print(f"\n{'='*90}")
        print(f"vPC Consistency Check: {self.peer1_name} ↔ {self.peer2_name}")
        print(f"{'='*90}\n")

        type1_fails = results['type1_fail']
        type2_fails = results['type2_fail']

        if type1_fails:
            print(f"{'⚠'*45}")
            print(f"TYPE-1 FAILURES (CRITICAL - vPC will be suspended!)")
            print(f"{'⚠'*45}\n")

            print(f"{'Parameter':<30} {self.peer1_name:<20} {self.peer2_name:<20} {'Category'}")
            print(f"{'-'*90}")

            for param in type1_fails:
                print(f"{param.name:<30} {param.peer1_value:<20} {param.peer2_value:<20} {param.category}")

            print()

        if type2_fails:
            print(f"\n⚠ TYPE-2 MISMATCHES (Warning - Should match but not critical)\n")

            print(f"{'Parameter':<30} {self.peer1_name:<20} {self.peer2_name:<20} {'Category'}")
            print(f"{'-'*90}")

            for param in type2_fails:
                print(f"{param.name:<30} {param.peer1_value:<20} {param.peer2_value:<20} {param.category}")

            print()

        if not type1_fails and not type2_fails:
            print("✓ All consistency checks passed!\n")
        elif not type1_fails:
            print("✓ All Type-1 checks passed (vPC operational)")
            print(f"⚠ {len(type2_fails)} Type-2 mismatches detected\n")
        else:
            print(f"⚠ CRITICAL: {len(type1_fails)} Type-1 failures - vPC will be suspended!\n")

        print(f"{'='*90}")
        print(f"Summary:")
        print(f"  Type-1 Parameters: {len(results['type1_pass']) + len(type1_fails)} "
              f"(Pass: {len(results['type1_pass'])}, Fail: {len(type1_fails)})")
        print(f"  Type-2 Parameters: {len(results['type2_pass']) + len(type2_fails)} "
              f"(Pass: {len(results['type2_pass'])}, Fail: {len(type2_fails)})")
        print(f"{'='*90}\n")


def demo_vpc_consistency_pass():
    """Demo: Successful vPC consistency check"""
    print("\n" + "="*90)
    print("Demo 1: Consistent vPC Configuration")
    print("="*90)

    checker = VPCConsistencyChecker("Nexus-A", "Nexus-B")

    checker.add_parameter("Port Mode", "trunk", "trunk",
                         ConsistencyType.TYPE1, "Interface")
    checker.add_parameter("Port Speed", "10G", "10G",
                         ConsistencyType.TYPE1, "Interface")
    checker.add_parameter("Native VLAN", "1", "1",
                         ConsistencyType.TYPE1, "Interface")
    checker.add_parameter("Allowed VLANs", "1-100", "1-100",
                         ConsistencyType.TYPE1, "Interface")
    checker.add_parameter("MTU", "9216", "9216",
                         ConsistencyType.TYPE1, "Global")
    checker.add_parameter("STP Port Type", "edge", "edge",
                         ConsistencyType.TYPE1, "STP")
    checker.add_parameter("STP Guard", "loop", "loop",
                         ConsistencyType.TYPE1, "STP")
    checker.add_parameter("LACP Mode", "active", "active",
                         ConsistencyType.TYPE2, "PortChannel")
    checker.add_parameter("LACP Rate", "fast", "fast",
                         ConsistencyType.TYPE2, "PortChannel")

    checker.display_results()


def demo_vpc_consistency_fail():
    """Demo: vPC consistency check with failures"""
    print("\n" + "="*90)
    print("Demo 2: Inconsistent vPC Configuration (Type-1 Failures)")
    print("="*90)

    checker = VPCConsistencyChecker("Nexus-A", "Nexus-B")

    checker.add_parameter("Port Mode", "trunk", "access",
                         ConsistencyType.TYPE1, "Interface")
    checker.add_parameter("Port Speed", "10G", "10G",
                         ConsistencyType.TYPE1, "Interface")
    checker.add_parameter("Native VLAN", "1", "10",
                         ConsistencyType.TYPE1, "Interface")
    checker.add_parameter("Allowed VLANs", "1-100", "1-200",
                         ConsistencyType.TYPE1, "Interface")
    checker.add_parameter("MTU", "9216", "1500",
                         ConsistencyType.TYPE1, "Global")
    checker.add_parameter("STP Port Type", "edge", "normal",
                         ConsistencyType.TYPE1, "STP")
    checker.add_parameter("LACP Mode", "active", "passive",
                         ConsistencyType.TYPE2, "PortChannel")

    checker.display_results()


def demo_vpc_type2_mismatch():
    """Demo: Type-2 mismatches only"""
    print("\n" + "="*90)
    print("Demo 3: Type-2 Mismatches (Non-Critical)")
    print("="*90)

    checker = VPCConsistencyChecker("Nexus-A", "Nexus-B")

    checker.add_parameter("Port Mode", "trunk", "trunk",
                         ConsistencyType.TYPE1, "Interface")
    checker.add_parameter("Native VLAN", "1", "1",
                         ConsistencyType.TYPE1, "Interface")
    checker.add_parameter("MTU", "9216", "9216",
                         ConsistencyType.TYPE1, "Global")
    checker.add_parameter("LACP Mode", "active", "passive",
                         ConsistencyType.TYPE2, "PortChannel")
    checker.add_parameter("LACP Rate", "fast", "normal",
                         ConsistencyType.TYPE2, "PortChannel")
    checker.add_parameter("UDLD Mode", "aggressive", "normal",
                         ConsistencyType.TYPE2, "Global")

    checker.display_results()


if __name__ == "__main__":
    demo_vpc_consistency_pass()
    demo_vpc_consistency_fail()
    demo_vpc_type2_mismatch()
