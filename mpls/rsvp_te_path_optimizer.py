#!/usr/bin/env python3
"""
RSVP-TE Path Optimizer
Implements Constrained Shortest Path First (CSPF) for RSVP-TE tunnels
"""

import heapq
from dataclasses import dataclass
from typing import List, Dict, Set, Tuple, Optional


@dataclass
class Link:
    """Link with TE attributes"""
    source: str
    destination: str
    bandwidth_mbps: int
    available_bandwidth_mbps: int
    metric: int
    admin_group: int
    max_reservable_bw: int


class TETopology:
    """Traffic Engineering topology"""

    def __init__(self):
        self.links: List[Link] = []
        self.routers: Set[str] = set()

    def add_link(self, source: str, dest: str, bandwidth: int,
                available_bw: int, metric: int, admin_group: int = 0):
        """Add a TE link"""
        link = Link(
            source=source,
            destination=dest,
            bandwidth_mbps=bandwidth,
            available_bandwidth_mbps=available_bw,
            metric=metric,
            admin_group=admin_group,
            max_reservable_bw=bandwidth
        )

        self.links.append(link)
        self.routers.add(source)
        self.routers.add(dest)

    def get_links_from(self, router: str) -> List[Link]:
        """Get all links originating from a router"""
        return [link for link in self.links if link.source == router]


class CSPFEngine:
    """Constrained Shortest Path First algorithm"""

    def __init__(self, topology: TETopology):
        self.topology = topology

    def calculate_cspf(self, source: str, destination: str,
                      required_bw: int,
                      exclude_admin_groups: int = 0,
                      include_any_admin_groups: int = 0) -> Tuple[List[str], int, int]:
        """
        Calculate CSPF path with constraints
        Returns: (path, total_metric, bottleneck_bandwidth)
        """
        distances: Dict[str, int] = {router: float('inf')
                                    for router in self.topology.routers}
        distances[source] = 0

        previous: Dict[str, str] = {}
        bandwidth: Dict[str, int] = {router: float('inf')
                                    for router in self.topology.routers}
        bandwidth[source] = float('inf')

        visited: Set[str] = set()
        pq = [(0, source)]

        while pq:
            current_dist, current_router = heapq.heappop(pq)

            if current_router in visited:
                continue

            visited.add(current_router)

            if current_router == destination:
                break

            if current_dist > distances[current_router]:
                continue

            for link in self.topology.get_links_from(current_router):
                if link.available_bandwidth_mbps < required_bw:
                    continue

                if exclude_admin_groups and (link.admin_group & exclude_admin_groups):
                    continue

                if include_any_admin_groups and not (link.admin_group & include_any_admin_groups):
                    continue

                distance = current_dist + link.metric
                bottleneck_bw = min(bandwidth[current_router], link.available_bandwidth_mbps)

                if distance < distances[link.destination]:
                    distances[link.destination] = distance
                    previous[link.destination] = current_router
                    bandwidth[link.destination] = bottleneck_bw
                    heapq.heappush(pq, (distance, link.destination))

        if distances[destination] == float('inf'):
            return [], float('inf'), 0

        path = []
        current = destination

        while current != source:
            path.append(current)
            if current not in previous:
                return [], float('inf'), 0
            current = previous[current]

        path.append(source)
        path.reverse()

        return path, distances[destination], bandwidth[destination]

    def reserve_bandwidth(self, path: List[str], bandwidth: int):
        """Reserve bandwidth along a path"""
        for i in range(len(path) - 1):
            source = path[i]
            dest = path[i + 1]

            for link in self.topology.links:
                if link.source == source and link.destination == dest:
                    link.available_bandwidth_mbps -= bandwidth
                    break


class RSVPTETunnel:
    """RSVP-TE Tunnel"""

    def __init__(self, name: str, source: str, destination: str,
                bandwidth: int, priority: int = 4):
        self.name = name
        self.source = source
        self.destination = destination
        self.bandwidth = bandwidth
        self.priority = priority
        self.path: List[str] = []
        self.metric: int = 0
        self.established: bool = False


class RSVPTEPathOptimizer:
    """RSVP-TE path optimizer"""

    def __init__(self, topology: TETopology):
        self.topology = topology
        self.cspf = CSPFEngine(topology)
        self.tunnels: List[RSVPTETunnel] = []

    def add_tunnel(self, tunnel: RSVPTETunnel):
        """Add an RSVP-TE tunnel"""
        self.tunnels.append(tunnel)

    def optimize_tunnel(self, tunnel: RSVPTETunnel) -> bool:
        """Optimize a single tunnel path"""
        print(f"\n{'─'*80}")
        print(f"Optimizing Tunnel: {tunnel.name}")
        print(f"  Source: {tunnel.source}")
        print(f"  Destination: {tunnel.destination}")
        print(f"  Required Bandwidth: {tunnel.bandwidth} Mbps")

        path, metric, bottleneck_bw = self.cspf.calculate_cspf(
            tunnel.source,
            tunnel.destination,
            tunnel.bandwidth
        )

        if not path:
            print(f"  ⚠ No path found meeting constraints")
            return False

        tunnel.path = path
        tunnel.metric = metric
        tunnel.established = True

        self.cspf.reserve_bandwidth(path, tunnel.bandwidth)

        print(f"  ✓ Path established: {' → '.join(path)}")
        print(f"  Metric: {metric}")
        print(f"  Bottleneck BW: {bottleneck_bw} Mbps")

        return True

    def optimize_all_tunnels(self):
        """Optimize all tunnels"""
        print(f"\n{'='*80}")
        print("RSVP-TE Path Optimization")
        print(f"{'='*80}")

        sorted_tunnels = sorted(self.tunnels, key=lambda t: t.priority)

        for tunnel in sorted_tunnels:
            self.optimize_tunnel(tunnel)

    def display_tunnel_status(self):
        """Display status of all tunnels"""
        print(f"\n{'='*80}")
        print("RSVP-TE Tunnel Status")
        print(f"{'='*80}\n")

        print(f"{'Tunnel':<20} {'Source':<12} {'Dest':<12} {'BW (Mbps)':<12} {'Status':<15} {'Metric'}")
        print(f"{'-'*80}")

        for tunnel in self.tunnels:
            status = "Established" if tunnel.established else "Failed"
            metric_str = str(tunnel.metric) if tunnel.established else "N/A"

            print(f"{tunnel.name:<20} {tunnel.source:<12} {tunnel.destination:<12} "
                  f"{tunnel.bandwidth:<12} {status:<15} {metric_str}")


def demo_rsvp_te_optimization():
    """Demo: RSVP-TE path optimization"""
    print("\n" + "="*80)
    print("RSVP-TE Path Optimization Demo")
    print("="*80)

    topology = TETopology()

    topology.add_link("R1", "R2", 10000, 10000, 10)
    topology.add_link("R1", "R3", 10000, 10000, 20)
    topology.add_link("R2", "R4", 10000, 10000, 10)
    topology.add_link("R3", "R4", 10000, 10000, 10)
    topology.add_link("R4", "R5", 10000, 10000, 10)
    topology.add_link("R2", "R5", 1000, 1000, 30)

    optimizer = RSVPTEPathOptimizer(topology)

    optimizer.add_tunnel(RSVPTETunnel("Tunnel1", "R1", "R5", 5000, priority=4))
    optimizer.add_tunnel(RSVPTETunnel("Tunnel2", "R1", "R5", 3000, priority=4))
    optimizer.add_tunnel(RSVPTETunnel("Tunnel3", "R1", "R5", 500, priority=7))

    optimizer.optimize_all_tunnels()
    optimizer.display_tunnel_status()


if __name__ == "__main__":
    demo_rsvp_te_optimization()
