#!/usr/bin/env python3
"""
LDP Session Monitor
Multi-threaded mock monitor for LDP neighbor state machine
(Discovery → TCP → Session → Operational)
"""

import threading
import time
from dataclasses import dataclass
from enum import Enum
from typing import List, Dict
import random


class LDPState(Enum):
    """LDP Session States"""
    NON_EXISTENT = "Non-Existent"
    DISCOVERY = "Discovery"
    TCP_CONNECTION = "TCP Connection"
    INITIALIZATION = "Initialization"
    OPENREC = "OpenRec"
    OPENSENT = "OpenSent"
    OPERATIONAL = "Operational"


@dataclass
class LDPNeighbor:
    """LDP Neighbor"""
    neighbor_id: str
    transport_address: str
    local_id: str
    state: LDPState = LDPState.NON_EXISTENT
    hold_time: int = 180
    labels_exchanged: int = 0


class LDPSessionMonitor:
    """LDP Session state machine monitor"""

    def __init__(self):
        self.neighbors: Dict[str, LDPNeighbor] = {}
        self.monitoring = False
        self.lock = threading.Lock()

    def add_neighbor(self, neighbor: LDPNeighbor):
        """Add an LDP neighbor to monitor"""
        with self.lock:
            self.neighbors[neighbor.neighbor_id] = neighbor

    def simulate_state_machine(self, neighbor_id: str):
        """Simulate LDP state machine progression"""
        neighbor = self.neighbors.get(neighbor_id)

        if not neighbor:
            return

        print(f"\n[{neighbor_id}] Starting LDP session establishment...")

        neighbor.state = LDPState.DISCOVERY
        print(f"[{neighbor_id}] State: {neighbor.state.value} - Sending Hello packets")
        time.sleep(1)

        if random.random() > 0.1:
            neighbor.state = LDPState.TCP_CONNECTION
            print(f"[{neighbor_id}] State: {neighbor.state.value} - Establishing TCP connection")
            time.sleep(1)
        else:
            print(f"[{neighbor_id}] ⚠ Hello packet lost, retrying...")
            time.sleep(2)
            neighbor.state = LDPState.TCP_CONNECTION
            print(f"[{neighbor_id}] State: {neighbor.state.value} - Establishing TCP connection")
            time.sleep(1)

        neighbor.state = LDPState.INITIALIZATION
        print(f"[{neighbor_id}] State: {neighbor.state.value} - Sending Initialization message")
        time.sleep(1)

        neighbor.state = LDPState.OPENREC
        print(f"[{neighbor_id}] State: {neighbor.state.value} - Received Open message")
        time.sleep(0.5)

        neighbor.state = LDPState.OPENSENT
        print(f"[{neighbor_id}] State: {neighbor.state.value} - Sent Open message")
        time.sleep(0.5)

        neighbor.state = LDPState.OPERATIONAL
        neighbor.labels_exchanged = random.randint(100, 1000)
        print(f"[{neighbor_id}] ✓ State: {neighbor.state.value} - Session established!")
        print(f"[{neighbor_id}] Labels exchanged: {neighbor.labels_exchanged}")

    def monitor_session_health(self, neighbor_id: str):
        """Monitor session health with periodic keepalives"""
        neighbor = self.neighbors.get(neighbor_id)

        if not neighbor:
            return

        while self.monitoring and neighbor.state == LDPState.OPERATIONAL:
            time.sleep(5)
            print(f"[{neighbor_id}] Keepalive sent (Hold time: {neighbor.hold_time}s)")

            if random.random() < 0.05:
                print(f"[{neighbor_id}] ⚠ Keepalive timeout! Session down.")
                neighbor.state = LDPState.NON_EXISTENT
                break

    def start_monitoring(self):
        """Start monitoring all neighbors"""
        self.monitoring = True
        threads = []

        for neighbor_id in self.neighbors:
            thread = threading.Thread(target=self.simulate_state_machine, args=(neighbor_id,))
            thread.start()
            threads.append(thread)

        for thread in threads:
            thread.join()

        health_threads = []
        for neighbor_id in self.neighbors:
            if self.neighbors[neighbor_id].state == LDPState.OPERATIONAL:
                thread = threading.Thread(target=self.monitor_session_health, args=(neighbor_id,))
                thread.start()
                health_threads.append(thread)

        time.sleep(15)
        self.monitoring = False

        for thread in health_threads:
            thread.join()

    def display_status(self):
        """Display current status of all neighbors"""
        print(f"\n{'='*80}")
        print("LDP Neighbor Status")
        print(f"{'='*80}\n")

        print(f"{'Neighbor ID':<20} {'Transport Addr':<20} {'State':<20} {'Labels'}")
        print(f"{'-'*80}")

        with self.lock:
            for neighbor_id, neighbor in sorted(self.neighbors.items()):
                print(f"{neighbor.neighbor_id:<20} "
                      f"{neighbor.transport_address:<20} "
                      f"{neighbor.state.value:<20} "
                      f"{neighbor.labels_exchanged if neighbor.labels_exchanged > 0 else 'N/A'}")


def demo_ldp_monitoring():
    """Demo: LDP session monitoring"""
    print("\n" + "="*80)
    print("LDP Session Monitor Demo")
    print("="*80)

    monitor = LDPSessionMonitor()

    monitor.add_neighbor(LDPNeighbor(
        neighbor_id="10.0.0.1",
        transport_address="10.0.0.1",
        local_id="10.0.0.10",
        hold_time=180
    ))

    monitor.add_neighbor(LDPNeighbor(
        neighbor_id="10.0.0.2",
        transport_address="10.0.0.2",
        local_id="10.0.0.10",
        hold_time=180
    ))

    monitor.add_neighbor(LDPNeighbor(
        neighbor_id="10.0.0.3",
        transport_address="10.0.0.3",
        local_id="10.0.0.10",
        hold_time=180
    ))

    monitor.start_monitoring()
    monitor.display_status()


if __name__ == "__main__":
    demo_ldp_monitoring()
