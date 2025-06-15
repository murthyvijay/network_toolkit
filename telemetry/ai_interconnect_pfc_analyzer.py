#!/usr/bin/env python3
"""
AI Interconnect PFC Analyzer
Analyzes Priority Flow Control (PFC) and ECN statistics
Identifies Head-of-Line Blocking in AI/ML GPU clusters
"""

from dataclasses import dataclass
from typing import List, Dict
import random


@dataclass
class InterfaceStats:
    """Network interface statistics"""
    interface_name: str
    pfc_rx_frames: int
    pfc_tx_frames: int
    ecn_marked_packets: int
    queue_drops: int
    pause_duration_ms: float
    utilization_percent: float
    priority_queue: int


class PFCAnalyzer:
    """PFC and ECN analysis engine"""

    def __init__(self, cluster_name: str):
        self.cluster_name = cluster_name
        self.interfaces: List[InterfaceStats] = []
        self.hol_blocking_threshold = 100
        self.ecn_threshold = 1000
        self.pause_duration_threshold_ms = 10.0

    def add_interface_stats(self, stats: InterfaceStats):
        """Add interface statistics"""
        self.interfaces.append(stats)

    def detect_hol_blocking(self) -> List[Dict]:
        """Detect Head-of-Line blocking"""
        issues = []

        for intf in self.interfaces:
            if intf.pfc_rx_frames > self.hol_blocking_threshold:
                severity = "CRITICAL" if intf.pfc_rx_frames > 1000 else "WARNING"

                issues.append({
                    'interface': intf.interface_name,
                    'type': 'High PFC RX Frames',
                    'severity': severity,
                    'pfc_rx_frames': intf.pfc_rx_frames,
                    'pause_duration_ms': intf.pause_duration_ms,
                    'message': f"Excessive PFC pause frames received on {intf.interface_name}"
                })

            if intf.pause_duration_ms > self.pause_duration_threshold_ms:
                issues.append({
                    'interface': intf.interface_name,
                    'type': 'Excessive Pause Duration',
                    'severity': 'CRITICAL',
                    'pause_duration_ms': intf.pause_duration_ms,
                    'message': f"Interface paused for {intf.pause_duration_ms:.2f}ms - HOL blocking likely"
                })

            if intf.queue_drops > 0:
                issues.append({
                    'interface': intf.interface_name,
                    'type': 'Queue Drops',
                    'severity': 'MAJOR',
                    'queue_drops': intf.queue_drops,
                    'priority_queue': intf.priority_queue,
                    'message': f"{intf.queue_drops} packets dropped in priority queue {intf.priority_queue}"
                })

        return issues

    def analyze_ecn_marking(self) -> Dict:
        """Analyze ECN marking rates"""
        total_ecn_marked = sum(intf.ecn_marked_packets for intf in self.interfaces)
        avg_ecn_per_interface = total_ecn_marked / len(self.interfaces) if self.interfaces else 0

        interfaces_with_high_ecn = [
            intf for intf in self.interfaces
            if intf.ecn_marked_packets > self.ecn_threshold
        ]

        return {
            'total_ecn_marked': total_ecn_marked,
            'avg_ecn_per_interface': avg_ecn_per_interface,
            'interfaces_with_high_ecn': interfaces_with_high_ecn,
            'ecn_marking_rate': (total_ecn_marked / sum(intf.utilization_percent for intf in self.interfaces))
                               if self.interfaces else 0
        }

    def generate_recommendations(self, issues: List[Dict]) -> List[str]:
        """Generate recommendations based on detected issues"""
        recommendations = []

        has_pfc_issues = any(i['type'] == 'High PFC RX Frames' for i in issues)
        has_hol_blocking = any(i['type'] == 'Excessive Pause Duration' for i in issues)
        has_drops = any(i['type'] == 'Queue Drops' for i in issues)

        if has_hol_blocking:
            recommendations.append(
                "🔧 CRITICAL: Head-of-Line blocking detected. Consider:"
                "\n   - Increasing buffer sizes for lossless priorities"
                "\n   - Reviewing PFC threshold configuration"
                "\n   - Checking for slow receivers in the cluster"
            )

        if has_pfc_issues:
            recommendations.append(
                "🔧 Excessive PFC activity detected. Consider:"
                "\n   - Implementing ECN with DCQCN for congestion control"
                "\n   - Adjusting PFC generation thresholds"
                "\n   - Balancing traffic across multiple paths (ECMP)"
            )

        if has_drops:
            recommendations.append(
                "🔧 Packet drops detected. Consider:"
                "\n   - Increasing queue buffer allocation"
                "\n   - Verifying proper QoS classification"
                "\n   - Checking for traffic microbursts"
            )

        ecn_analysis = self.analyze_ecn_marking()
        if ecn_analysis['avg_ecn_per_interface'] > self.ecn_threshold:
            recommendations.append(
                "🔧 High ECN marking rate. Consider:"
                "\n   - Verifying ECN threshold configuration"
                "\n   - Implementing proper congestion control (DCQCN/TIMELY)"
                "\n   - Analyzing traffic patterns for optimization"
            )

        if not recommendations:
            recommendations.append("✓ No critical issues detected. Network performing within normal parameters.")

        return recommendations

    def display_analysis(self):
        """Display complete analysis report"""
        print(f"\n{'='*90}")
        print(f"AI/ML Interconnect PFC Analysis: {self.cluster_name}")
        print(f"{'='*90}\n")

        print(f"{'Interface':<20} {'PFC RX':<12} {'PFC TX':<12} {'ECN Marked':<12} {'Drops':<10} {'Util %'}")
        print(f"{'-'*90}")

        for intf in sorted(self.interfaces, key=lambda x: x.pfc_rx_frames, reverse=True):
            print(f"{intf.interface_name:<20} "
                  f"{intf.pfc_rx_frames:<12} "
                  f"{intf.pfc_tx_frames:<12} "
                  f"{intf.ecn_marked_packets:<12} "
                  f"{intf.queue_drops:<10} "
                  f"{intf.utilization_percent:.1f}%")

        issues = self.detect_hol_blocking()

        if issues:
            print(f"\n{'='*90}")
            print("⚠ Issues Detected:")
            print(f"{'='*90}\n")

            for issue in issues:
                print(f"[{issue['severity']}] {issue['type']}: {issue['interface']}")
                print(f"  {issue['message']}\n")

        ecn_analysis = self.analyze_ecn_marking()

        print(f"{'='*90}")
        print("ECN Marking Analysis:")
        print(f"{'='*90}\n")
        print(f"  Total ECN Marked Packets: {ecn_analysis['total_ecn_marked']:,}")
        print(f"  Average per Interface: {ecn_analysis['avg_ecn_per_interface']:.1f}")
        print(f"  Interfaces with High ECN: {len(ecn_analysis['interfaces_with_high_ecn'])}")

        if ecn_analysis['interfaces_with_high_ecn']:
            print(f"\n  High ECN Interfaces:")
            for intf in ecn_analysis['interfaces_with_high_ecn']:
                print(f"    - {intf.interface_name}: {intf.ecn_marked_packets:,} packets")

        recommendations = self.generate_recommendations(issues)

        print(f"\n{'='*90}")
        print("Recommendations:")
        print(f"{'='*90}\n")

        for rec in recommendations:
            print(f"{rec}\n")


def generate_mock_gpu_cluster_stats(num_gpus: int = 8) -> List[InterfaceStats]:
    """Generate mock statistics for GPU cluster"""
    stats = []

    for i in range(num_gpus):
        utilization = random.uniform(70, 99)
        pfc_rx = int(random.expovariate(1/500) if random.random() > 0.3 else random.randint(0, 50))
        pfc_tx = int(random.expovariate(1/400) if random.random() > 0.4 else random.randint(0, 40))
        ecn_marked = int(random.expovariate(1/2000))
        queue_drops = int(random.expovariate(1/100)) if random.random() > 0.7 else 0
        pause_duration = random.uniform(0.1, 25.0) if pfc_rx > 100 else random.uniform(0.1, 5.0)

        stats.append(InterfaceStats(
            interface_name=f"GPU-{i+1}-NIC",
            pfc_rx_frames=pfc_rx,
            pfc_tx_frames=pfc_tx,
            ecn_marked_packets=ecn_marked,
            queue_drops=queue_drops,
            pause_duration_ms=pause_duration,
            utilization_percent=utilization,
            priority_queue=3
        ))

    return stats


def demo_healthy_cluster():
    """Demo: Healthy AI cluster"""
    print("\n" + "="*90)
    print("Demo 1: Healthy AI/ML Cluster")
    print("="*90)

    analyzer = PFCAnalyzer("GPU-Cluster-A")

    for i in range(8):
        analyzer.add_interface_stats(InterfaceStats(
            interface_name=f"GPU-{i+1}-NIC",
            pfc_rx_frames=random.randint(10, 50),
            pfc_tx_frames=random.randint(10, 50),
            ecn_marked_packets=random.randint(100, 500),
            queue_drops=0,
            pause_duration_ms=random.uniform(0.5, 2.0),
            utilization_percent=random.uniform(85, 95),
            priority_queue=3
        ))

    analyzer.display_analysis()


def demo_congested_cluster():
    """Demo: Congested cluster with HOL blocking"""
    print("\n" + "="*90)
    print("Demo 2: Congested Cluster with HOL Blocking")
    print("="*90)

    analyzer = PFCAnalyzer("GPU-Cluster-B")

    stats = generate_mock_gpu_cluster_stats(8)
    for stat in stats:
        analyzer.add_interface_stats(stat)

    analyzer.display_analysis()


if __name__ == "__main__":
    demo_healthy_cluster()
    demo_congested_cluster()
