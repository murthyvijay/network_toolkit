#!/usr/bin/env python3
"""
BGP Best Path Selection Engine
Implements the complete Cisco BGP best path algorithm
"""

from dataclasses import dataclass
from typing import List, Optional
from enum import Enum


class Origin(Enum):
    """BGP Origin codes"""
    IGP = 0
    EGP = 1
    INCOMPLETE = 2


@dataclass
class BGPPath:
    """BGP path attributes"""
    prefix: str
    next_hop: str
    weight: int = 0
    local_pref: int = 100
    locally_originated: bool = False
    as_path: List[int] = None
    origin: Origin = Origin.IGP
    med: Optional[int] = None
    external: bool = True
    igp_metric: int = 0
    ebgp_over_ibgp: bool = False
    router_id: str = "0.0.0.0"
    neighbor_ip: str = "0.0.0.0"
    cluster_list_length: int = 0
    peer_as: Optional[int] = None

    def __post_init__(self):
        if self.as_path is None:
            self.as_path = []


class BGPBestPathEngine:
    """BGP Best Path Selection Algorithm"""

    def __init__(self):
        self.decision_steps = []

    def select_best_path(self, paths: List[BGPPath]) -> BGPPath:
        """
        Select best path using Cisco BGP decision process
        """
        if not paths:
            raise ValueError("No paths provided")

        if len(paths) == 1:
            self.decision_steps.append(("Single path", "Only one path available"))
            return paths[0]

        self.decision_steps = []
        candidates = paths.copy()

        candidates = self._step1_weight(candidates)
        if len(candidates) == 1:
            return candidates[0]

        candidates = self._step2_local_pref(candidates)
        if len(candidates) == 1:
            return candidates[0]

        candidates = self._step3_locally_originated(candidates)
        if len(candidates) == 1:
            return candidates[0]

        candidates = self._step4_as_path_length(candidates)
        if len(candidates) == 1:
            return candidates[0]

        candidates = self._step5_origin(candidates)
        if len(candidates) == 1:
            return candidates[0]

        candidates = self._step6_med(candidates)
        if len(candidates) == 1:
            return candidates[0]

        candidates = self._step7_ebgp_over_ibgp(candidates)
        if len(candidates) == 1:
            return candidates[0]

        candidates = self._step8_igp_metric(candidates)
        if len(candidates) == 1:
            return candidates[0]

        candidates = self._step9_oldest_route(candidates)
        if len(candidates) == 1:
            return candidates[0]

        candidates = self._step10_router_id(candidates)
        if len(candidates) == 1:
            return candidates[0]

        candidates = self._step11_neighbor_ip(candidates)

        return candidates[0]

    def _step1_weight(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 1: Prefer highest Weight (Cisco-specific)"""
        max_weight = max(p.weight for p in paths)
        filtered = [p for p in paths if p.weight == max_weight]

        self.decision_steps.append((
            "Step 1: Weight",
            f"Selected paths with Weight={max_weight} ({len(filtered)}/{len(paths)} paths)"
        ))

        return filtered

    def _step2_local_pref(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 2: Prefer highest Local Preference"""
        max_local_pref = max(p.local_pref for p in paths)
        filtered = [p for p in paths if p.local_pref == max_local_pref]

        self.decision_steps.append((
            "Step 2: Local Preference",
            f"Selected paths with LOCAL_PREF={max_local_pref} ({len(filtered)}/{len(paths)} paths)"
        ))

        return filtered

    def _step3_locally_originated(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 3: Prefer locally originated routes"""
        local_paths = [p for p in paths if p.locally_originated]

        if local_paths:
            self.decision_steps.append((
                "Step 3: Locally Originated",
                f"Found {len(local_paths)} locally originated paths"
            ))
            return local_paths

        self.decision_steps.append((
            "Step 3: Locally Originated",
            f"No locally originated paths, continuing with all {len(paths)} paths"
        ))

        return paths

    def _step4_as_path_length(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 4: Prefer shortest AS_PATH"""
        min_as_path = min(len(p.as_path) for p in paths)
        filtered = [p for p in paths if len(p.as_path) == min_as_path]

        self.decision_steps.append((
            "Step 4: AS_PATH Length",
            f"Selected paths with AS_PATH length={min_as_path} ({len(filtered)}/{len(paths)} paths)"
        ))

        return filtered

    def _step5_origin(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 5: Prefer lowest Origin (IGP < EGP < INCOMPLETE)"""
        min_origin = min(p.origin.value for p in paths)
        filtered = [p for p in paths if p.origin.value == min_origin]

        origin_name = Origin(min_origin).name
        self.decision_steps.append((
            "Step 5: Origin Code",
            f"Selected paths with Origin={origin_name} ({len(filtered)}/{len(paths)} paths)"
        ))

        return filtered

    def _step6_med(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 6: Prefer lowest MED (if from same AS)"""
        paths_by_as = {}
        for path in paths:
            peer_as = path.peer_as or (path.as_path[0] if path.as_path else None)
            if peer_as not in paths_by_as:
                paths_by_as[peer_as] = []
            paths_by_as[peer_as].append(path)

        result = []
        for peer_as, as_paths in paths_by_as.items():
            if len(as_paths) > 1:
                min_med = min((p.med if p.med is not None else 0) for p in as_paths)
                result.extend([p for p in as_paths if (p.med if p.med is not None else 0) == min_med])
            else:
                result.extend(as_paths)

        self.decision_steps.append((
            "Step 6: MED Comparison",
            f"Selected paths with lowest MED per AS ({len(result)}/{len(paths)} paths)"
        ))

        return result

    def _step7_ebgp_over_ibgp(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 7: Prefer eBGP over iBGP"""
        ebgp_paths = [p for p in paths if p.ebgp_over_ibgp]

        if ebgp_paths:
            self.decision_steps.append((
                "Step 7: eBGP vs iBGP",
                f"Preferring eBGP paths ({len(ebgp_paths)}/{len(paths)} paths)"
            ))
            return ebgp_paths

        self.decision_steps.append((
            "Step 7: eBGP vs iBGP",
            f"All paths are iBGP, continuing with {len(paths)} paths"
        ))

        return paths

    def _step8_igp_metric(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 8: Prefer lowest IGP metric to BGP next hop"""
        min_metric = min(p.igp_metric for p in paths)
        filtered = [p for p in paths if p.igp_metric == min_metric]

        self.decision_steps.append((
            "Step 8: IGP Metric",
            f"Selected paths with IGP metric={min_metric} ({len(filtered)}/{len(paths)} paths)"
        ))

        return filtered

    def _step9_oldest_route(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 9: Prefer oldest route (eBGP only)"""
        self.decision_steps.append((
            "Step 9: Oldest Route",
            f"Assuming first path is oldest ({len(paths)} paths remaining)"
        ))

        return paths

    def _step10_router_id(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 10: Prefer lowest BGP Router ID"""
        min_router_id = min(p.router_id for p in paths)
        filtered = [p for p in paths if p.router_id == min_router_id]

        self.decision_steps.append((
            "Step 10: Router ID",
            f"Selected path with Router ID={min_router_id} ({len(filtered)}/{len(paths)} paths)"
        ))

        return filtered

    def _step11_neighbor_ip(self, paths: List[BGPPath]) -> List[BGPPath]:
        """Step 11: Prefer lowest neighbor IP address"""
        min_neighbor_ip = min(p.neighbor_ip for p in paths)
        filtered = [p for p in paths if p.neighbor_ip == min_neighbor_ip]

        self.decision_steps.append((
            "Step 11: Neighbor IP",
            f"Selected path with Neighbor IP={min_neighbor_ip}"
        ))

        return filtered

    def display_decision_process(self, best_path: BGPPath):
        """Display the decision-making process"""
        print(f"\n{'='*80}")
        print("BGP Best Path Selection Process")
        print(f"{'='*80}\n")

        for step, description in self.decision_steps:
            print(f"✓ {step}")
            print(f"  {description}\n")

        print(f"{'='*80}")
        print("BEST PATH SELECTED:")
        print(f"{'='*80}")
        print(f"  Next Hop: {best_path.next_hop}")
        print(f"  Weight: {best_path.weight}")
        print(f"  Local Preference: {best_path.local_pref}")
        print(f"  AS Path: {' '.join(map(str, best_path.as_path)) if best_path.as_path else 'empty'}")
        print(f"  Origin: {best_path.origin.name}")
        print(f"  MED: {best_path.med if best_path.med is not None else 'N/A'}")
        print(f"  Router ID: {best_path.router_id}")
        print(f"{'='*80}\n")


def demo_best_path_selection():
    """Demo: Multiple paths with different attributes"""
    print("\n" + "="*80)
    print("BGP Best Path Selection Demo")
    print("="*80)

    paths = [
        BGPPath(
            prefix="10.0.0.0/8",
            next_hop="192.168.1.1",
            weight=0,
            local_pref=100,
            as_path=[65001, 65002],
            origin=Origin.IGP,
            med=50,
            ebgp_over_ibgp=True,
            igp_metric=10,
            router_id="1.1.1.1",
            neighbor_ip="192.168.1.1",
            peer_as=65001
        ),
        BGPPath(
            prefix="10.0.0.0/8",
            next_hop="192.168.1.2",
            weight=0,
            local_pref=150,
            as_path=[65003, 65004, 65002],
            origin=Origin.IGP,
            med=30,
            ebgp_over_ibgp=True,
            igp_metric=5,
            router_id="2.2.2.2",
            neighbor_ip="192.168.1.2",
            peer_as=65003
        ),
        BGPPath(
            prefix="10.0.0.0/8",
            next_hop="192.168.1.3",
            weight=0,
            local_pref=100,
            as_path=[65001, 65002],
            origin=Origin.INCOMPLETE,
            med=20,
            ebgp_over_ibgp=True,
            igp_metric=15,
            router_id="3.3.3.3",
            neighbor_ip="192.168.1.3",
            peer_as=65001
        )
    ]

    print(f"\nEvaluating {len(paths)} paths for prefix 10.0.0.0/8\n")

    for i, path in enumerate(paths, 1):
        print(f"Path {i}:")
        print(f"  Next Hop: {path.next_hop}")
        print(f"  Local Pref: {path.local_pref}")
        print(f"  AS Path: {' '.join(map(str, path.as_path))}")
        print(f"  MED: {path.med}")
        print()

    engine = BGPBestPathEngine()
    best_path = engine.select_best_path(paths)
    engine.display_decision_process(best_path)


if __name__ == "__main__":
    demo_best_path_selection()
