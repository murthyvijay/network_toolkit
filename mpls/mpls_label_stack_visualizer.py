#!/usr/bin/env python3
"""
MPLS Label Stack Visualizer
Calculates label stack depth for L3VPN over Segment Routing
Shows Top/Bottom labels and Penultimate Hop Popping (PHP) behavior
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class MPLSLabel:
    """MPLS Label"""
    value: int
    ttl: int = 255
    bottom_of_stack: bool = False
    label_type: str = ""

    def __str__(self):
        bos = " (BoS)" if self.bottom_of_stack else ""
        return f"Label {self.value} ({self.label_type}) TTL={self.ttl}{bos}"


class LabelStack:
    """MPLS Label Stack"""

    def __init__(self):
        self.labels: List[MPLSLabel] = []

    def push(self, label: MPLSLabel):
        """Push a label onto the stack"""
        for lbl in self.labels:
            lbl.bottom_of_stack = False

        label.bottom_of_stack = True
        self.labels.insert(0, label)

    def pop(self) -> Optional[MPLSLabel]:
        """Pop the top label"""
        if self.labels:
            popped = self.labels.pop(0)

            if self.labels:
                self.labels[0].bottom_of_stack = False
                if len(self.labels) > 0:
                    self.labels[0].bottom_of_stack = True if len(self.labels) == 1 else False

            return popped
        return None

    def swap(self, new_label: MPLSLabel):
        """Swap the top label"""
        if self.labels:
            self.labels[0] = new_label

    def depth(self) -> int:
        """Get stack depth"""
        return len(self.labels)

    def display(self, hop_name: str = ""):
        """Display the label stack"""
        if hop_name:
            print(f"\n{hop_name}:")

        if not self.labels:
            print("  [Empty Stack - IP Forwarding]")
            return

        print(f"  Stack Depth: {self.depth()}")

        for i, label in enumerate(self.labels):
            position = "Top" if i == 0 else f"Depth {i+1}"
            print(f"    [{position}] {label}")


class SR_L3VPN_Path:
    """Segment Routing L3VPN path simulator"""

    def __init__(self, path_name: str):
        self.path_name = path_name
        self.hops: List[tuple] = []

    def add_hop(self, router_name: str, action: str, label_value: Optional[int] = None,
                label_type: str = "", php: bool = False):
        """Add a hop to the path"""
        self.hops.append((router_name, action, label_value, label_type, php))

    def simulate(self):
        """Simulate label stack operations along the path"""
        print(f"\n{'='*80}")
        print(f"SR-MPLS L3VPN Path Simulation: {self.path_name}")
        print(f"{'='*80}")

        stack = LabelStack()

        print("\n[Ingress PE] Packet enters L3VPN")

        stack.push(MPLSLabel(value=24001, label_type="VPN Label"))
        stack.push(MPLSLabel(value=16003, label_type="SR Prefix-SID (Egress PE)"))
        stack.push(MPLSLabel(value=16002, label_type="SR Prefix-SID (P Router)"))

        stack.display("Initial Stack at Ingress PE")

        for router_name, action, label_value, label_type, php in self.hops:
            print(f"\n{'─'*80}")
            print(f"Router: {router_name}")
            print(f"Action: {action}")

            if action == "POP":
                popped = stack.pop()
                if popped:
                    print(f"  Popped: {popped}")

            elif action == "SWAP":
                if label_value:
                    new_label = MPLSLabel(value=label_value, label_type=label_type)
                    stack.swap(new_label)
                    print(f"  Swapped to: {new_label}")

            elif action == "PHP":
                popped = stack.pop()
                print(f"  PHP (Penultimate Hop Popping): Removed {popped}")

            elif action == "PUSH":
                if label_value:
                    new_label = MPLSLabel(value=label_value, label_type=label_type)
                    stack.push(new_label)
                    print(f"  Pushed: {new_label}")

            elif action == "IP_LOOKUP":
                print("  Final label popped, performing IP lookup")

            stack.display(f"Stack after {action}")

        print(f"\n{'='*80}")
        print("Packet delivered to destination")
        print(f"{'='*80}\n")


def demo_sr_l3vpn():
    """Demo: L3VPN over Segment Routing"""
    path = SR_L3VPN_Path("Customer Site A → Customer Site B")

    path.add_hop("P-Router-1", "POP")

    path.add_hop("P-Router-2", "PHP")

    path.add_hop("Egress-PE", "POP")

    path.add_hop("Egress-PE", "IP_LOOKUP")

    path.simulate()


def demo_sr_te():
    """Demo: SR Traffic Engineering with multiple segments"""
    print("\n" + "="*80)
    print("SR-TE Path with Multiple Segment IDs")
    print("="*80)

    stack = LabelStack()

    stack.push(MPLSLabel(value=16005, label_type="SR Prefix-SID (Destination)"))
    stack.push(MPLSLabel(value=9001, label_type="SR Adj-SID (Explicit Path 1)"))
    stack.push(MPLSLabel(value=9002, label_type="SR Adj-SID (Explicit Path 2)"))

    stack.display("SR-TE Label Stack (Low Latency Path)")

    print(f"\nTotal Label Stack Overhead: {stack.depth() * 4} bytes")
    print(f"Maximum supported depth: 12 labels (48 bytes)")


if __name__ == "__main__":
    demo_sr_l3vpn()
    demo_sr_te()
