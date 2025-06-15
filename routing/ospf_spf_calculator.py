#!/usr/bin/env python3
"""
OSPF SPF (Shortest Path First) Calculator
Implements Dijkstra's algorithm for OSPF area SPT calculation
"""

import heapq
from typing import Dict, List, Tuple, Set
from dataclasses import dataclass


@dataclass
class Link:
    """Represents an OSPF link between routers"""
    destination: str
    cost: int
    interface: str


class OSPFRouter:
    """Represents an OSPF router in the topology"""

    def __init__(self, router_id: str, reference_bandwidth: int = 100000):
        self.router_id = router_id
        self.links: List[Link] = []
        self.reference_bandwidth = reference_bandwidth

    def add_link(self, dest_id: str, bandwidth_mbps: int, interface: str):
        """Add a link with automatic cost calculation"""
        cost = max(1, self.reference_bandwidth // bandwidth_mbps)
        self.links.append(Link(dest_id, cost, interface))

    def add_link_with_cost(self, dest_id: str, cost: int, interface: str):
        """Add a link with explicit cost"""
        self.links.append(Link(dest_id, cost, interface))


class OSPFArea:
    """Represents an OSPF area with routers"""

    def __init__(self, area_id: str, reference_bandwidth: int = 100000):
        self.area_id = area_id
        self.routers: Dict[str, OSPFRouter] = {}
        self.reference_bandwidth = reference_bandwidth

    def add_router(self, router_id: str) -> OSPFRouter:
        """Add a router to the area"""
        if router_id not in self.routers:
            self.routers[router_id] = OSPFRouter(router_id, self.reference_bandwidth)
        return self.routers[router_id]

    def calculate_spt(self, root_router_id: str) -> Tuple[Dict[str, int], Dict[str, str]]:
        """
        Calculate Shortest Path Tree using Dijkstra's algorithm
        Returns: (distances, previous_hops)
        """
        if root_router_id not in self.routers:
            raise ValueError(f"Router {root_router_id} not found in area")

        distances: Dict[str, int] = {rid: float('inf') for rid in self.routers}
        distances[root_router_id] = 0
        previous: Dict[str, str] = {}
        visited: Set[str] = set()

        priority_queue = [(0, root_router_id)]

        while priority_queue:
            current_dist, current_router = heapq.heappop(priority_queue)

            if current_router in visited:
                continue

            visited.add(current_router)

            if current_dist > distances[current_router]:
                continue

            router = self.routers[current_router]

            for link in router.links:
                if link.destination not in self.routers:
                    continue

                distance = current_dist + link.cost

                if distance < distances[link.destination]:
                    distances[link.destination] = distance
                    previous[link.destination] = current_router
                    heapq.heappush(priority_queue, (distance, link.destination))

        return distances, previous

    def get_path(self, source: str, destination: str) -> List[str]:
        """Get the SPF path from source to destination"""
        _, previous = self.calculate_spt(source)

        path = []
        current = destination

        if destination not in previous and destination != source:
            return []

        while current != source:
            path.append(current)
            if current not in previous:
                return []
            current = previous[current]

        path.append(source)
        path.reverse()
        return path

    def display_spt(self, root_router_id: str):
        """Display the Shortest Path Tree in human-readable format"""
        distances, previous = self.calculate_spt(root_router_id)

        print(f"\n{'='*60}")
        print(f"OSPF SPT for Area {self.area_id} (Root: {root_router_id})")
        print(f"Reference Bandwidth: {self.reference_bandwidth} Mbps")
        print(f"{'='*60}\n")

        print(f"{'Router ID':<15} {'Cost':<10} {'Next Hop':<15} {'Path'}")
        print(f"{'-'*60}")

        for router_id in sorted(self.routers.keys()):
            if router_id == root_router_id:
                print(f"{router_id:<15} {0:<10} {'(root)':<15} {router_id}")
            else:
                cost = distances[router_id]
                cost_str = str(cost) if cost != float('inf') else 'Unreachable'
                next_hop = previous.get(router_id, 'N/A')
                path = self.get_path(root_router_id, router_id)
                path_str = ' -> '.join(path) if path else 'No path'
                print(f"{router_id:<15} {cost_str:<10} {next_hop:<15} {path_str}")


def demo_datacenter_fabric():
    """Demo: 3-tier data center topology"""
    area = OSPFArea("0.0.0.0", reference_bandwidth=100000)

    core1 = area.add_router("Core-1")
    core2 = area.add_router("Core-2")
    dist1 = area.add_router("Dist-1")
    dist2 = area.add_router("Dist-2")
    access1 = area.add_router("Access-1")
    access2 = area.add_router("Access-2")

    core1.add_link("Core-2", 100000, "Eth1/1")
    core1.add_link("Dist-1", 40000, "Eth1/2")
    core1.add_link("Dist-2", 40000, "Eth1/3")

    core2.add_link("Core-1", 100000, "Eth1/1")
    core2.add_link("Dist-1", 40000, "Eth1/2")
    core2.add_link("Dist-2", 40000, "Eth1/3")

    dist1.add_link("Core-1", 40000, "Eth1/1")
    dist1.add_link("Core-2", 40000, "Eth1/2")
    dist1.add_link("Access-1", 10000, "Eth1/3")
    dist1.add_link("Access-2", 10000, "Eth1/4")

    dist2.add_link("Core-1", 40000, "Eth1/1")
    dist2.add_link("Core-2", 40000, "Eth1/2")
    dist2.add_link("Access-1", 10000, "Eth1/3")
    dist2.add_link("Access-2", 10000, "Eth1/4")

    access1.add_link("Dist-1", 10000, "Eth1/1")
    access1.add_link("Dist-2", 10000, "Eth1/2")

    access2.add_link("Dist-1", 10000, "Eth1/1")
    access2.add_link("Dist-2", 10000, "Eth1/2")

    area.display_spt("Core-1")

    print("\n\nImpact of Reference Bandwidth Change (40Mbps -> 400Gbps):")
    area_new = OSPFArea("0.0.0.0", reference_bandwidth=400000)

    core1_new = area_new.add_router("Core-1")
    core1_new.add_link("Dist-1", 400000, "Eth1/2")
    dist1_new = area_new.add_router("Dist-1")
    dist1_new.add_link("Core-1", 400000, "Eth1/1")

    print(f"\n40G Link Cost (ref-bw 100000): {100000 // 40000}")
    print(f"400G Link Cost (ref-bw 400000): {400000 // 400000}")


if __name__ == "__main__":
    demo_datacenter_fabric()
