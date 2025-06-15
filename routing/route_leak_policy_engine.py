#!/usr/bin/env python3
"""
Route Leak Policy Engine
Validates OSPF/ISIS prefix-list policies for L1/L2 and Area-0 route leaking
Detects potential routing loops
"""

from dataclasses import dataclass
from typing import List, Set, Dict, Optional
from enum import Enum


class Protocol(Enum):
    """Routing protocol types"""
    OSPF = "OSPF"
    ISIS = "IS-IS"


class Action(Enum):
    """Route policy actions"""
    PERMIT = "permit"
    DENY = "deny"


@dataclass
class PrefixListEntry:
    """Individual prefix-list entry"""
    sequence: int
    action: Action
    prefix: str
    mask: str
    ge: Optional[int] = None
    le: Optional[int] = None

    def matches(self, route_prefix: str, route_mask: int) -> bool:
        """Check if a route matches this prefix-list entry"""
        if self.prefix != route_prefix:
            return False

        prefix_len = int(self.mask)

        if self.ge and self.le:
            return self.ge <= route_mask <= self.le
        elif self.ge:
            return route_mask >= self.ge
        elif self.le:
            return route_mask <= self.le
        else:
            return route_mask == prefix_len


@dataclass
class PrefixList:
    """Prefix list for route filtering"""
    name: str
    entries: List[PrefixListEntry]

    def evaluate(self, prefix: str, mask: int) -> Action:
        """Evaluate a route against the prefix list"""
        for entry in sorted(self.entries, key=lambda x: x.sequence):
            if entry.matches(prefix, mask):
                return entry.action
        return Action.DENY


@dataclass
class Route:
    """Route entry"""
    prefix: str
    mask: int
    source_area: str
    source_level: str
    metric: int
    router_id: str


class RouteLeakPolicy:
    """Route leak policy configuration"""

    def __init__(self, name: str, protocol: Protocol):
        self.name = name
        self.protocol = protocol
        self.source_area: Optional[str] = None
        self.dest_area: Optional[str] = None
        self.source_level: Optional[str] = None
        self.dest_level: Optional[str] = None
        self.prefix_list: Optional[PrefixList] = None
        self.tag: Optional[int] = None

    def set_ospf_areas(self, source: str, destination: str):
        """Configure OSPF area leaking"""
        self.source_area = source
        self.dest_area = destination

    def set_isis_levels(self, source: str, destination: str):
        """Configure IS-IS level leaking"""
        self.source_level = source
        self.dest_level = destination

    def set_prefix_list(self, prefix_list: PrefixList):
        """Attach prefix list for filtering"""
        self.prefix_list = prefix_list

    def set_route_tag(self, tag: int):
        """Set route tag for leak tracking"""
        self.tag = tag


class PolicyEngine:
    """Route leak policy validation engine"""

    def __init__(self):
        self.policies: List[RouteLeakPolicy] = []
        self.routes: List[Route] = []
        self.leaked_routes: Dict[str, List[Route]] = {}

    def add_policy(self, policy: RouteLeakPolicy):
        """Add a route leak policy"""
        self.policies.append(policy)

    def add_route(self, route: Route):
        """Add a route to the routing table"""
        self.routes.append(route)

    def apply_policies(self) -> List[Dict]:
        """Apply all policies and return leaked routes"""
        results = []

        for policy in self.policies:
            for route in self.routes:
                if policy.protocol == Protocol.OSPF:
                    if route.source_area != policy.source_area:
                        continue
                elif policy.protocol == Protocol.ISIS:
                    if route.source_level != policy.source_level:
                        continue

                if policy.prefix_list:
                    action = policy.prefix_list.evaluate(route.prefix, route.mask)
                    if action == Action.PERMIT:
                        leaked_route = Route(
                            prefix=route.prefix,
                            mask=route.mask,
                            source_area=policy.dest_area or policy.dest_level,
                            source_level=policy.dest_level or policy.dest_area,
                            metric=route.metric,
                            router_id=route.router_id
                        )

                        results.append({
                            'policy': policy.name,
                            'route': f"{route.prefix}/{route.mask}",
                            'source': route.source_area or route.source_level,
                            'destination': policy.dest_area or policy.dest_level,
                            'action': 'LEAKED',
                            'tag': policy.tag
                        })

        return results

    def detect_loops(self) -> List[Dict]:
        """Detect potential routing loops in leak policies"""
        loops = []

        for i, policy1 in enumerate(self.policies):
            for policy2 in self.policies[i+1:]:
                if policy1.protocol == Protocol.OSPF and policy2.protocol == Protocol.OSPF:
                    if (policy1.source_area == policy2.dest_area and
                        policy1.dest_area == policy2.source_area):

                        loops.append({
                            'type': 'Bidirectional Leak',
                            'policy1': policy1.name,
                            'policy2': policy2.name,
                            'area1': policy1.source_area,
                            'area2': policy1.dest_area,
                            'severity': 'HIGH',
                            'risk': 'Routing loop if both policies permit same prefixes'
                        })

                elif policy1.protocol == Protocol.ISIS and policy2.protocol == Protocol.ISIS:
                    if (policy1.source_level == policy2.dest_level and
                        policy1.dest_level == policy2.source_level):

                        loops.append({
                            'type': 'Bidirectional Leak',
                            'policy1': policy1.name,
                            'policy2': policy2.name,
                            'level1': policy1.source_level,
                            'level2': policy1.dest_level,
                            'severity': 'HIGH',
                            'risk': 'Routing loop if both policies permit same prefixes'
                        })

        for policy in self.policies:
            if policy.protocol == Protocol.OSPF:
                if policy.source_area == "0.0.0.0" and policy.dest_area == "0.0.0.0":
                    loops.append({
                        'type': 'Invalid Configuration',
                        'policy': policy.name,
                        'issue': 'Cannot leak routes within Area 0',
                        'severity': 'CRITICAL'
                    })

        return loops

    def validate_policies(self):
        """Run complete policy validation"""
        print(f"\n{'='*80}")
        print("Route Leak Policy Validation Report")
        print(f"{'='*80}\n")

        print(f"Total Policies: {len(self.policies)}")
        print(f"Total Routes: {len(self.routes)}\n")

        print(f"{'─'*80}")
        print("Applying Leak Policies...")
        print(f"{'─'*80}\n")

        results = self.apply_policies()

        if results:
            print(f"{'Policy':<20} {'Route':<20} {'Source':<15} {'Dest':<15} {'Tag'}")
            print(f"{'-'*80}")
            for result in results:
                print(f"{result['policy']:<20} {result['route']:<20} "
                      f"{result['source']:<15} {result['destination']:<15} "
                      f"{result['tag'] or 'N/A'}")
        else:
            print("No routes leaked by current policies")

        print(f"\n{'─'*80}")
        print("Loop Detection Analysis...")
        print(f"{'─'*80}\n")

        loops = self.detect_loops()

        if loops:
            for loop in loops:
                print(f"⚠ {loop['type']} - Severity: {loop['severity']}")
                if 'policy1' in loop:
                    print(f"  Policies: {loop['policy1']} ↔ {loop['policy2']}")
                    if 'area1' in loop:
                        print(f"  Areas: {loop['area1']} ↔ {loop['area2']}")
                    elif 'level1' in loop:
                        print(f"  Levels: {loop['level1']} ↔ {loop['level2']}")
                    print(f"  Risk: {loop['risk']}")
                else:
                    print(f"  Policy: {loop['policy']}")
                    print(f"  Issue: {loop['issue']}")
                print()
        else:
            print("✓ No routing loops detected\n")


def demo_ospf_area_leak():
    """Demo: OSPF inter-area route leaking"""
    print("\n" + "="*80)
    print("OSPF Area Leak Policy Demo")
    print("="*80)

    engine = PolicyEngine()

    prefix_list = PrefixList("DC-NETWORKS", [
        PrefixListEntry(10, Action.PERMIT, "10.0.0.0", "8", ge=24, le=32),
        PrefixListEntry(20, Action.DENY, "10.100.0.0", "16"),
        PrefixListEntry(30, Action.PERMIT, "172.16.0.0", "12", ge=16, le=24)
    ])

    policy1 = RouteLeakPolicy("AREA1-TO-AREA0", Protocol.OSPF)
    policy1.set_ospf_areas("0.0.0.1", "0.0.0.0")
    policy1.set_prefix_list(prefix_list)
    policy1.set_route_tag(100)
    engine.add_policy(policy1)

    policy2 = RouteLeakPolicy("AREA0-TO-AREA2", Protocol.OSPF)
    policy2.set_ospf_areas("0.0.0.0", "0.0.0.2")
    policy2.set_prefix_list(prefix_list)
    policy2.set_route_tag(200)
    engine.add_policy(policy2)

    engine.add_route(Route("10.1.1.0", 24, "0.0.0.1", None, 10, "1.1.1.1"))
    engine.add_route(Route("10.100.1.0", 24, "0.0.0.1", None, 10, "1.1.1.1"))
    engine.add_route(Route("172.16.10.0", 24, "0.0.0.1", None, 15, "1.1.1.1"))

    engine.validate_policies()


def demo_isis_level_leak():
    """Demo: IS-IS inter-level route leaking with loop detection"""
    print("\n" + "="*80)
    print("IS-IS Level Leak Policy Demo (with Loop Detection)")
    print("="*80)

    engine = PolicyEngine()

    prefix_list_l1 = PrefixList("L1-PREFIXES", [
        PrefixListEntry(10, Action.PERMIT, "192.168.0.0", "16", ge=24)
    ])

    prefix_list_l2 = PrefixList("L2-PREFIXES", [
        PrefixListEntry(10, Action.PERMIT, "192.168.0.0", "16", ge=24)
    ])

    policy_l1_to_l2 = RouteLeakPolicy("L1-TO-L2", Protocol.ISIS)
    policy_l1_to_l2.set_isis_levels("Level-1", "Level-2")
    policy_l1_to_l2.set_prefix_list(prefix_list_l1)
    engine.add_policy(policy_l1_to_l2)

    policy_l2_to_l1 = RouteLeakPolicy("L2-TO-L1", Protocol.ISIS)
    policy_l2_to_l1.set_isis_levels("Level-2", "Level-1")
    policy_l2_to_l1.set_prefix_list(prefix_list_l2)
    engine.add_policy(policy_l2_to_l1)

    engine.add_route(Route("192.168.1.0", 24, None, "Level-1", 10, "1.1.1.1"))
    engine.add_route(Route("192.168.2.0", 24, None, "Level-2", 20, "2.2.2.2"))

    engine.validate_policies()


if __name__ == "__main__":
    demo_ospf_area_leak()
    demo_isis_level_leak()
