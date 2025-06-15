#!/usr/bin/env python3
"""
IS-IS Metric Optimizer for Data Center Fabrics
Calculates Wide Metrics for high-speed links (400G/800G)
Identifies suboptimal paths in multi-level IS-IS hierarchies
"""

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple
from enum import Enum
import heapq


class ISISLevel(Enum):
    """IS-IS routing levels"""
    L1 = "Level-1"
    L2 = "Level-2"
    L1L2 = "Level-1-2"


@dataclass
class ISISLink:
    """IS-IS link with wide metric support"""
    source: str
    destination: str
    bandwidth_gbps: int
    wide_metric: int
    level: ISISLevel
    interface: str

    def calculate_metric(self, reference_bandwidth: int = 40000000) -> int:
        """
        Calculate wide metric based on bandwidth
        Wide metrics support up to 2^24-2 (16,777,214)
        """
        bandwidth_kbps = self.bandwidth_gbps * 1000000
        metric = max(1, reference_bandwidth // bandwidth_kbps)
        return min(metric, 16777214)


class ISISTopology:
    """IS-IS network topology"""

    def __init__(self, reference_bandwidth: int = 40000000):
        self.routers: Set[str] = set()
        self.links: List[ISISLink] = []
        self.reference_bandwidth = reference_bandwidth
        self.adjacencies: Dict[str, List[Tuple[str, int, ISISLevel]]] = {}

    def add_link(self, source: str, dest: str, bandwidth_gbps: int,
                 level: ISISLevel, interface: str):
        """Add a link to the topology"""
        link = ISISLink(
            source=source,
            destination=dest,
            bandwidth_gbps=bandwidth_gbps,
            wide_metric=0,
            level=level,
            interface=interface
        )
        link.wide_metric = link.calculate_metric(self.reference_bandwidth)

        self.links.append(link)
        self.routers.add(source)
        self.routers.add(dest)

        if source not in self.adjacencies:
            self.adjacencies[source] = []
        self.adjacencies[source].append((dest, link.wide_metric, level))

    def calculate_shortest_path(self, source: str, dest: str,
                                level: ISISLevel = None) -> Tuple[List[str], int]:
        """Calculate shortest path using wide metrics"""
        distances = {router: float('inf') for router in self.routers}
        distances[source] = 0
        previous = {}
        visited = set()

        pq = [(0, source)]

        while pq:
            current_dist, current = heapq.heappop(pq)

            if current in visited:
                continue

            visited.add(current)

            if current == dest:
                break

            if current not in self.adjacencies:
                continue

            for neighbor, metric, link_level in self.adjacencies[current]:
                if level and link_level != level and link_level != ISISLevel.L1L2:
                    continue

                distance = current_dist + metric

                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous[neighbor] = current
                    heapq.heappush(pq, (distance, neighbor))

        path = []
        current = dest
        while current in previous:
            path.append(current)
            current = previous[current]
        path.append(source)
        path.reverse()

        return path, distances[dest]

    def find_suboptimal_paths(self) -> List[Dict]:
        """Identify suboptimal routing paths"""
        issues = []

        for link in self.links:
            path, cost = self.calculate_shortest_path(
                link.source, link.destination, link.level
            )

            direct_cost = link.wide_metric

            if len(path) > 2:
                path_without_direct = [link for link in self.links
                                      if not (link.source == path[0] and
                                             link.destination == path[-1])]

                temp_topology = ISISTopology(self.reference_bandwidth)
                for l in path_without_direct:
                    temp_topology.add_link(l.source, l.destination,
                                          l.bandwidth_gbps, l.level, l.interface)

                alt_path, alt_cost = temp_topology.calculate_shortest_path(
                    link.source, link.destination, link.level
                )

                if alt_cost != float('inf') and alt_cost < direct_cost * 1.5:
                    issues.append({
                        'link': f"{link.source} -> {link.destination}",
                        'direct_metric': direct_cost,
                        'alternate_metric': alt_cost,
                        'bandwidth': f"{link.bandwidth_gbps}G",
                        'issue': 'Potentially suboptimal metric configuration'
                    })

        return issues

    def display_topology(self):
        """Display IS-IS topology with wide metrics"""
        print(f"\n{'='*80}")
        print(f"IS-IS Wide Metric Topology (Reference BW: {self.reference_bandwidth} Kbps)")
        print(f"{'='*80}\n")

        print(f"{'Source':<15} {'Destination':<15} {'BW':<10} {'Metric':<10} {'Level':<15} {'Interface'}")
        print(f"{'-'*80}")

        for link in sorted(self.links, key=lambda x: x.wide_metric):
            print(f"{link.source:<15} {link.destination:<15} "
                  f"{link.bandwidth_gbps}G{'':<7} {link.wide_metric:<10} "
                  f"{link.level.value:<15} {link.interface}")

    def compare_metric_configurations(self):
        """Compare different reference bandwidth settings"""
        print(f"\n{'='*80}")
        print("Impact of Reference Bandwidth on Wide Metrics")
        print(f"{'='*80}\n")

        bandwidths = [10, 40, 100, 400, 800]
        ref_bws = [10000000, 40000000, 100000000]

        print(f"{'Link Speed':<15} ", end='')
        for ref_bw in ref_bws:
            print(f"Ref-BW {ref_bw//1000000}T{'':<8}", end='')
        print()
        print(f"{'-'*80}")

        for bw in bandwidths:
            print(f"{bw}G{'':<12}", end='')
            for ref_bw in ref_bws:
                metric = max(1, ref_bw // (bw * 1000000))
                print(f"{metric:<20}", end='')
            print()


def demo_spine_leaf_fabric():
    """Demo: Modern spine-leaf fabric with 400G/800G links"""
    print("\n" + "="*80)
    print("Data Center Spine-Leaf Fabric with IS-IS Wide Metrics")
    print("="*80)

    topology = ISISTopology(reference_bandwidth=100000000)

    topology.add_link("Spine-1", "Leaf-1", 400, ISISLevel.L2, "Et1/1")
    topology.add_link("Spine-1", "Leaf-2", 400, ISISLevel.L2, "Et1/2")
    topology.add_link("Spine-1", "Leaf-3", 800, ISISLevel.L2, "Et1/3")
    topology.add_link("Spine-1", "Leaf-4", 800, ISISLevel.L2, "Et1/4")

    topology.add_link("Spine-2", "Leaf-1", 400, ISISLevel.L2, "Et1/1")
    topology.add_link("Spine-2", "Leaf-2", 400, ISISLevel.L2, "Et1/2")
    topology.add_link("Spine-2", "Leaf-3", 800, ISISLevel.L2, "Et1/3")
    topology.add_link("Spine-2", "Leaf-4", 800, ISISLevel.L2, "Et1/4")

    topology.add_link("Leaf-1", "Spine-1", 400, ISISLevel.L2, "Et1/1")
    topology.add_link("Leaf-1", "Spine-2", 400, ISISLevel.L2, "Et1/2")

    topology.add_link("Leaf-3", "Spine-1", 800, ISISLevel.L2, "Et1/1")
    topology.add_link("Leaf-3", "Spine-2", 800, ISISLevel.L2, "Et1/2")

    topology.display_topology()

    print("\n\nShortest Path Analysis:")
    print(f"{'-'*80}")
    path, cost = topology.calculate_shortest_path("Leaf-1", "Leaf-3", ISISLevel.L2)
    print(f"Path from Leaf-1 to Leaf-3: {' -> '.join(path)}")
    print(f"Total Metric: {cost}")

    topology.compare_metric_configurations()

    print("\n\nSuboptimal Path Detection:")
    print(f"{'-'*80}")
    issues = topology.find_suboptimal_paths()
    if issues:
        for issue in issues:
            print(f"\n⚠ {issue['link']}")
            print(f"  Direct Metric: {issue['direct_metric']}")
            print(f"  Alternate Metric: {issue['alternate_metric']}")
            print(f"  Bandwidth: {issue['bandwidth']}")
    else:
        print("✓ No suboptimal paths detected")


if __name__ == "__main__":
    demo_spine_leaf_fabric()
