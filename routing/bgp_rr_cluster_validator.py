#!/usr/bin/env python3
"""
BGP Route Reflector Cluster Validator
Checks RR configurations for potential loops using Cluster-ID and Originator-ID
"""

from dataclasses import dataclass
from typing import List, Set, Dict, Optional
from collections import defaultdict


@dataclass
class BGPRouter:
    """BGP Router"""
    router_id: str
    cluster_id: Optional[str] = None
    is_route_reflector: bool = False
    clients: List[str] = None

    def __post_init__(self):
        if self.clients is None:
            self.clients = []


@dataclass
class BGPRoute:
    """BGP Route with RR attributes"""
    prefix: str
    originator_id: str
    cluster_list: List[str]
    as_path: List[int]
    next_hop: str

    def __post_init__(self):
        if self.cluster_list is None:
            self.cluster_list = []


class RouteReflectorTopology:
    """BGP Route Reflector topology"""

    def __init__(self):
        self.routers: Dict[str, BGPRouter] = {}
        self.sessions: List[tuple] = []
        self.issues: List[Dict] = []

    def add_router(self, router: BGPRouter):
        """Add a router to the topology"""
        self.routers[router.router_id] = router

        if router.is_route_reflector and not router.cluster_id:
            router.cluster_id = router.router_id

    def add_rr_client_session(self, rr_id: str, client_id: str):
        """Add RR-client session"""
        if rr_id not in self.routers:
            raise ValueError(f"Router {rr_id} not found")

        if client_id not in self.routers:
            raise ValueError(f"Router {client_id} not found")

        rr = self.routers[rr_id]
        if not rr.is_route_reflector:
            raise ValueError(f"Router {rr_id} is not a route reflector")

        rr.clients.append(client_id)
        self.sessions.append((rr_id, client_id, "RR-Client"))

    def add_rr_rr_session(self, rr1_id: str, rr2_id: str):
        """Add session between two route reflectors"""
        self.sessions.append((rr1_id, rr2_id, "RR-RR"))

    def validate_cluster_ids(self) -> List[Dict]:
        """Validate cluster ID configuration"""
        issues = []

        rr_by_cluster: Dict[str, List[str]] = defaultdict(list)

        for router_id, router in self.routers.items():
            if router.is_route_reflector:
                rr_by_cluster[router.cluster_id].append(router_id)

        for cluster_id, rrs in rr_by_cluster.items():
            if len(rrs) > 1:
                client_sets = [set(self.routers[rr].clients) for rr in rrs]

                all_same = all(clients == client_sets[0] for clients in client_sets)

                if all_same:
                    issues.append({
                        'type': 'Valid Redundant RR Cluster',
                        'severity': 'INFO',
                        'cluster_id': cluster_id,
                        'route_reflectors': rrs,
                        'message': f"✓ Redundant RRs in cluster {cluster_id} with matching client sets"
                    })
                else:
                    issues.append({
                        'type': 'Cluster ID Mismatch',
                        'severity': 'WARNING',
                        'cluster_id': cluster_id,
                        'route_reflectors': rrs,
                        'message': f"⚠ RRs in cluster {cluster_id} have different client sets"
                    })

        rrs_without_cluster = [
            router_id for router_id, router in self.routers.items()
            if router.is_route_reflector and router.cluster_id == router.router_id
        ]

        if len(rrs_without_cluster) > 0:
            issues.append({
                'type': 'Default Cluster ID',
                'severity': 'INFO',
                'routers': rrs_without_cluster,
                'message': f"Using default Cluster-ID (Router-ID) for {len(rrs_without_cluster)} RRs"
            })

        return issues

    def simulate_route_reflection(self, originator: str, prefix: str) -> List[Dict]:
        """Simulate route propagation through RR hierarchy"""
        propagation = []

        initial_route = BGPRoute(
            prefix=prefix,
            originator_id=originator,
            cluster_list=[],
            as_path=[65000],
            next_hop="10.0.0.1"
        )

        queue = [(originator, initial_route, [])]
        visited = set()

        while queue:
            current_router, route, path = queue.pop(0)

            if current_router in visited:
                continue

            visited.add(current_router)
            path = path + [current_router]

            router = self.routers[current_router]

            for session_rr, session_peer, session_type in self.sessions:
                if session_rr == current_router:
                    peer_router = self.routers[session_peer]

                    new_route = BGPRoute(
                        prefix=route.prefix,
                        originator_id=route.originator_id,
                        cluster_list=route.cluster_list.copy(),
                        as_path=route.as_path.copy(),
                        next_hop=route.next_hop
                    )

                    if router.is_route_reflector:
                        if router.cluster_id in new_route.cluster_list:
                            propagation.append({
                                'from': current_router,
                                'to': session_peer,
                                'action': 'DROP',
                                'reason': f'Cluster-ID {router.cluster_id} already in cluster-list',
                                'path': path + [session_peer]
                            })
                            continue

                        new_route.cluster_list.append(router.cluster_id)

                    if new_route.originator_id == session_peer:
                        propagation.append({
                            'from': current_router,
                            'to': session_peer,
                            'action': 'DROP',
                            'reason': f'Originator-ID loop detected',
                            'path': path + [session_peer]
                        })
                        continue

                    propagation.append({
                        'from': current_router,
                        'to': session_peer,
                        'action': 'REFLECT',
                        'cluster_list': new_route.cluster_list.copy(),
                        'path': path + [session_peer]
                    })

                    queue.append((session_peer, new_route, path))

        return propagation

    def detect_loops(self) -> List[Dict]:
        """Detect potential routing loops in RR configuration"""
        loops = []

        for router_id in self.routers:
            propagation = self.simulate_route_reflection(router_id, "10.0.0.0/24")

            for step in propagation:
                if step['action'] == 'DROP' and 'loop' in step['reason'].lower():
                    loops.append({
                        'originator': router_id,
                        'loop_detected_at': step['to'],
                        'path': step['path'],
                        'reason': step['reason']
                    })

        cluster_groups = defaultdict(list)
        for router_id, router in self.routers.items():
            if router.is_route_reflector:
                cluster_groups[router.cluster_id].append(router_id)

        for cluster_id, rrs in cluster_groups.items():
            if len(rrs) > 1:
                for rr1 in rrs:
                    for rr2 in rrs:
                        if rr1 != rr2:
                            has_session = any(
                                (s[0] == rr1 and s[1] == rr2) or (s[0] == rr2 and s[1] == rr1)
                                for s in self.sessions
                            )

                            if not has_session:
                                loops.append({
                                    'type': 'Missing RR-RR Session',
                                    'severity': 'WARNING',
                                    'cluster_id': cluster_id,
                                    'rr1': rr1,
                                    'rr2': rr2,
                                    'message': f'No iBGP session between {rr1} and {rr2} in same cluster'
                                })

        return loops

    def display_topology(self):
        """Display RR topology"""
        print(f"\n{'='*80}")
        print("BGP Route Reflector Topology")
        print(f"{'='*80}\n")

        print(f"{'Router ID':<15} {'Type':<20} {'Cluster-ID':<15} {'Clients'}")
        print(f"{'-'*80}")

        for router_id, router in sorted(self.routers.items()):
            router_type = "Route Reflector" if router.is_route_reflector else "Client"
            cluster_id = router.cluster_id or "N/A"
            clients = ', '.join(router.clients) if router.clients else "N/A"

            print(f"{router_id:<15} {router_type:<20} {cluster_id:<15} {clients}")

        print(f"\n{'='*80}")
        print("BGP Sessions")
        print(f"{'='*80}\n")

        for rr, client, session_type in self.sessions:
            print(f"{rr} ←→ {client} ({session_type})")

    def validate(self):
        """Run complete validation"""
        self.display_topology()

        print(f"\n{'='*80}")
        print("Cluster ID Validation")
        print(f"{'='*80}\n")

        cluster_issues = self.validate_cluster_ids()
        for issue in cluster_issues:
            print(f"{issue['message']}")

        print(f"\n{'='*80}")
        print("Loop Detection")
        print(f"{'='*80}\n")

        loops = self.detect_loops()

        if loops:
            for loop in loops:
                if loop.get('type') == 'Missing RR-RR Session':
                    print(f"⚠ {loop['message']}")
                else:
                    print(f"⚠ Loop Detected:")
                    print(f"  Originator: {loop['originator']}")
                    print(f"  Path: {' → '.join(loop['path'])}")
                    print(f"  Reason: {loop['reason']}\n")
        else:
            print("✓ No routing loops detected")


def demo_rr_validation():
    """Demo: Route reflector validation"""
    print("\n" + "="*80)
    print("Route Reflector Validation Demo")
    print("="*80)

    topology = RouteReflectorTopology()

    rr1 = BGPRouter("10.0.0.1", cluster_id="100", is_route_reflector=True)
    rr2 = BGPRouter("10.0.0.2", cluster_id="100", is_route_reflector=True)
    client1 = BGPRouter("10.0.0.10")
    client2 = BGPRouter("10.0.0.11")
    client3 = BGPRouter("10.0.0.12")

    topology.add_router(rr1)
    topology.add_router(rr2)
    topology.add_router(client1)
    topology.add_router(client2)
    topology.add_router(client3)

    topology.add_rr_client_session("10.0.0.1", "10.0.0.10")
    topology.add_rr_client_session("10.0.0.1", "10.0.0.11")
    topology.add_rr_client_session("10.0.0.2", "10.0.0.10")
    topology.add_rr_client_session("10.0.0.2", "10.0.0.12")

    topology.add_rr_rr_session("10.0.0.1", "10.0.0.2")

    topology.validate()


if __name__ == "__main__":
    demo_rr_validation()
