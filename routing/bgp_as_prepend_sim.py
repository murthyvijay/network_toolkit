#!/usr/bin/env python3
"""
BGP AS-PATH Prepending Simulator
Predicts traffic engineering impact of AS prepending
"""

from dataclasses import dataclass
from typing import List, Dict
import random


@dataclass
class ISPConnection:
    """Connection to an upstream ISP"""
    isp_name: str
    isp_asn: int
    bandwidth_mbps: int
    current_utilization: float
    cost_per_mbps: float
    local_pref: int = 100
    prepend_count: int = 0

    def calculate_traffic_share(self, total_as_path_weight: float) -> float:
        """Calculate expected traffic share based on AS path prepending"""
        as_path_length = 1 + self.prepend_count
        attractiveness = 1.0 / as_path_length
        return attractiveness / total_as_path_weight

    def get_monthly_cost(self, traffic_mbps: float) -> float:
        """Calculate monthly cost for traffic"""
        return traffic_mbps * self.cost_per_mbps * 730


class ASPrependSimulator:
    """Simulates AS prepending for traffic engineering"""

    def __init__(self, local_asn: int, total_inbound_traffic_mbps: float):
        self.local_asn = local_asn
        self.total_inbound_traffic = total_inbound_traffic_mbps
        self.isp_connections: List[ISPConnection] = []

    def add_isp_connection(self, isp: ISPConnection):
        """Add an ISP connection"""
        self.isp_connections.append(isp)

    def calculate_traffic_distribution(self) -> Dict[str, Dict]:
        """Calculate traffic distribution across all ISPs"""
        total_weight = sum(
            1.0 / (1 + isp.prepend_count)
            for isp in self.isp_connections
        )

        results = {}

        for isp in self.isp_connections:
            traffic_share = isp.calculate_traffic_share(total_weight)
            traffic_mbps = self.total_inbound_traffic * traffic_share
            utilization = (traffic_mbps / isp.bandwidth_mbps) * 100
            monthly_cost = isp.get_monthly_cost(traffic_mbps)

            results[isp.isp_name] = {
                'prepend_count': isp.prepend_count,
                'as_path_length': 1 + isp.prepend_count,
                'traffic_share_pct': traffic_share * 100,
                'traffic_mbps': traffic_mbps,
                'utilization_pct': utilization,
                'monthly_cost': monthly_cost,
                'bandwidth_mbps': isp.bandwidth_mbps,
                'oversubscribed': utilization > 100
            }

        return results

    def simulate_prepend_scenarios(self, scenarios: List[Dict[str, int]]):
        """Simulate multiple prepending scenarios"""
        print(f"\n{'='*90}")
        print(f"AS Prepending Traffic Engineering Simulation")
        print(f"Local ASN: AS{self.local_asn} | Total Inbound Traffic: {self.total_inbound_traffic} Mbps")
        print(f"{'='*90}\n")

        for scenario_num, prepend_config in enumerate(scenarios, 1):
            print(f"\n{'─'*90}")
            print(f"Scenario {scenario_num}: {prepend_config}")
            print(f"{'─'*90}")

            for isp in self.isp_connections:
                isp.prepend_count = prepend_config.get(isp.isp_name, 0)

            results = self.calculate_traffic_distribution()

            print(f"\n{'ISP':<15} {'Prepend':<10} {'Traffic':<15} {'Util %':<10} {'Cost/mo':<15} {'Status'}")
            print(f"{'-'*90}")

            for isp_name, data in results.items():
                status = "⚠ OVER" if data['oversubscribed'] else "✓ OK"
                print(f"{isp_name:<15} "
                      f"x{data['prepend_count']:<9} "
                      f"{data['traffic_mbps']:.1f} Mbps{'':<5} "
                      f"{data['utilization_pct']:.1f}%{'':<5} "
                      f"${data['monthly_cost']:.2f}{'':<6} "
                      f"{status}")

            total_cost = sum(data['monthly_cost'] for data in results.values())
            print(f"\nTotal Monthly Cost: ${total_cost:,.2f}")

    def recommend_optimal_prepend(self) -> Dict[str, int]:
        """Recommend optimal prepending configuration"""
        print(f"\n{'='*90}")
        print("Analyzing Optimal Prepending Configuration...")
        print(f"{'='*90}\n")

        best_config = {}
        best_score = float('-inf')
        best_results = None

        for scenario_num in range(100):
            test_config = {
                isp.isp_name: random.randint(0, 3)
                for isp in self.isp_connections
            }

            for isp in self.isp_connections:
                isp.prepend_count = test_config[isp.isp_name]

            results = self.calculate_traffic_distribution()

            cost_penalty = sum(data['monthly_cost'] for data in results.values())
            oversubscription_penalty = sum(
                max(0, data['utilization_pct'] - 80) * 100
                for data in results.values()
            )

            score = -cost_penalty - oversubscription_penalty

            if score > best_score:
                best_score = score
                best_config = test_config.copy()
                best_results = results

        print("Recommended Configuration:")
        print(f"{'-'*90}")
        for isp_name, prepend_count in best_config.items():
            data = best_results[isp_name]
            print(f"{isp_name}: Prepend x{prepend_count} "
                  f"→ {data['traffic_mbps']:.1f} Mbps ({data['utilization_pct']:.1f}% utilization)")

        total_cost = sum(data['monthly_cost'] for data in best_results.values())
        print(f"\nTotal Monthly Cost: ${total_cost:,.2f}")

        return best_config


def demo_multi_isp_prepending():
    """Demo: Traffic engineering across multiple ISPs"""
    sim = ASPrependSimulator(
        local_asn=65000,
        total_inbound_traffic_mbps=8000
    )

    sim.add_isp_connection(ISPConnection(
        isp_name="ISP-A",
        isp_asn=174,
        bandwidth_mbps=5000,
        current_utilization=60.0,
        cost_per_mbps=0.50
    ))

    sim.add_isp_connection(ISPConnection(
        isp_name="ISP-B",
        isp_asn=3356,
        bandwidth_mbps=10000,
        current_utilization=40.0,
        cost_per_mbps=0.45
    ))

    sim.add_isp_connection(ISPConnection(
        isp_name="ISP-C",
        isp_asn=1299,
        bandwidth_mbps=3000,
        current_utilization=70.0,
        cost_per_mbps=0.55
    ))

    scenarios = [
        {"ISP-A": 0, "ISP-B": 0, "ISP-C": 0},
        {"ISP-A": 2, "ISP-B": 0, "ISP-C": 0},
        {"ISP-A": 2, "ISP-B": 0, "ISP-C": 2},
        {"ISP-A": 3, "ISP-B": 0, "ISP-C": 1},
    ]

    sim.simulate_prepend_scenarios(scenarios)
    sim.recommend_optimal_prepend()


if __name__ == "__main__":
    demo_multi_isp_prepending()
