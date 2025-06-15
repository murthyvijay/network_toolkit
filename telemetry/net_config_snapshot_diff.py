#!/usr/bin/env python3
"""
Network Configuration Snapshot Diff Tool
Compares Before/After configuration snapshots and highlights actual logic changes
"""

import difflib
import re
from dataclasses import dataclass
from typing import List, Set


@dataclass
class ConfigChange:
    """Configuration change"""
    line_number: int
    change_type: str
    old_line: str
    new_line: str


class ConfigSnapshotDiff:
    """Configuration snapshot comparison engine"""

    def __init__(self):
        self.ignore_patterns = [
            r'.*uptime is.*',
            r'.*System image file is.*',
            r'.*\d{2}:\d{2}:\d{2}.*',
            r'.*last updated.*',
            r'.*[A-Z][a-z]{2}\s+[A-Z][a-z]{2}\s+\d{1,2}\s+\d{4}.*',
            r'.*Last configuration change at.*',
            r'.*NVRAM config last updated.*',
            r'.*Configuration last modified by.*',
            r'.*cisco.*bytes of.*memory.*',
            r'^\s*!\s*$',
            r'.*[0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4}$',
        ]

    def should_ignore_line(self, line: str) -> bool:
        """Check if line should be ignored"""
        line = line.strip()

        if not line or line.startswith('!'):
            return True

        for pattern in self.ignore_patterns:
            if re.match(pattern, line, re.IGNORECASE):
                return True

        return False

    def normalize_config(self, config: str) -> List[str]:
        """Normalize configuration for comparison"""
        lines = config.split('\n')
        normalized = []

        for line in lines:
            if not self.should_ignore_line(line):
                normalized.append(line.rstrip())

        return normalized

    def compare_configs(self, before_config: str, after_config: str) -> List[ConfigChange]:
        """Compare two configurations"""
        before_lines = self.normalize_config(before_config)
        after_lines = self.normalize_config(after_config)

        differ = difflib.unified_diff(
            before_lines,
            after_lines,
            lineterm='',
            n=0
        )

        changes = []
        line_num = 0

        for line in differ:
            if line.startswith('---') or line.startswith('+++') or line.startswith('@@'):
                continue

            if line.startswith('-'):
                changes.append(ConfigChange(
                    line_number=line_num,
                    change_type='REMOVED',
                    old_line=line[1:].strip(),
                    new_line=''
                ))
            elif line.startswith('+'):
                changes.append(ConfigChange(
                    line_number=line_num,
                    change_type='ADDED',
                    old_line='',
                    new_line=line[1:].strip()
                ))

            line_num += 1

        return changes

    def display_diff(self, changes: List[ConfigChange], context_name: str = ""):
        """Display configuration differences"""
        if context_name:
            print(f"\n{'='*90}")
            print(f"Configuration Diff: {context_name}")
            print(f"{'='*90}\n")

        if not changes:
            print("✓ No configuration changes detected\n")
            return

        print(f"Total Changes: {len(changes)}\n")

        added = [c for c in changes if c.change_type == 'ADDED']
        removed = [c for c in changes if c.change_type == 'REMOVED']

        if added:
            print(f"{'─'*90}")
            print(f"Added Lines ({len(added)}):")
            print(f"{'─'*90}")

            for change in added:
                print(f"  + {change.new_line}")

            print()

        if removed:
            print(f"{'─'*90}")
            print(f"Removed Lines ({len(removed)}):")
            print(f"{'─'*90}")

            for change in removed:
                print(f"  - {change.old_line}")

            print()

    def generate_change_report(self, changes: List[ConfigChange]) -> Dict[str, int]:
        """Generate summary statistics"""
        stats = {
            'total_changes': len(changes),
            'lines_added': sum(1 for c in changes if c.change_type == 'ADDED'),
            'lines_removed': sum(1 for c in changes if c.change_type == 'REMOVED'),
        }

        return stats


def demo_interface_changes():
    """Demo: Interface configuration changes"""
    print("\n" + "="*90)
    print("Demo 1: Interface Configuration Changes")
    print("="*90)

    before_config = """
!
version 15.2
!
hostname Router1
!
! Last configuration change at 12:34:56 UTC Mon Jan 1 2024
!
interface GigabitEthernet0/1
 description Uplink to Core
 ip address 10.1.1.1 255.255.255.0
 duplex auto
 speed auto
!
interface GigabitEthernet0/2
 description Server VLAN
 switchport mode access
 switchport access vlan 10
!
router ospf 1
 router-id 1.1.1.1
 network 10.1.1.0 0.0.0.255 area 0
!
end
"""

    after_config = """
!
version 15.2
!
hostname Router1
!
! Last configuration change at 15:45:23 UTC Mon Jan 2 2024
!
interface GigabitEthernet0/1
 description Uplink to Core - 10G
 ip address 10.1.1.1 255.255.255.0
 ip ospf cost 10
 duplex auto
 speed auto
!
interface GigabitEthernet0/2
 description Server VLAN - Production
 switchport mode access
 switchport access vlan 20
!
interface GigabitEthernet0/3
 description New Link to DC2
 ip address 192.168.1.1 255.255.255.252
!
router ospf 1
 router-id 1.1.1.1
 network 10.1.1.0 0.0.0.255 area 0
 network 192.168.1.0 0.0.0.3 area 0
!
end
"""

    differ = ConfigSnapshotDiff()
    changes = differ.compare_configs(before_config, after_config)
    differ.display_diff(changes, "Interface Configuration")

    stats = differ.generate_change_report(changes)
    print(f"{'='*90}")
    print(f"Change Summary:")
    print(f"  Lines Added: {stats['lines_added']}")
    print(f"  Lines Removed: {stats['lines_removed']}")
    print(f"  Total Changes: {stats['total_changes']}")
    print(f"{'='*90}\n")


def demo_bgp_changes():
    """Demo: BGP configuration changes"""
    print("\n" + "="*90)
    print("Demo 2: BGP Policy Changes")
    print("="*90)

    before_config = """
router bgp 65000
 bgp router-id 1.1.1.1
 bgp log-neighbor-changes
 neighbor 10.1.1.2 remote-as 65001
 neighbor 10.1.1.2 description ISP-A
 !
 address-family ipv4
  neighbor 10.1.1.2 activate
  neighbor 10.1.1.2 route-map RM-IN in
  neighbor 10.1.1.2 route-map RM-OUT out
 exit-address-family
!
"""

    after_config = """
router bgp 65000
 bgp router-id 1.1.1.1
 bgp log-neighbor-changes
 neighbor 10.1.1.2 remote-as 65001
 neighbor 10.1.1.2 description ISP-A-Primary
 neighbor 10.1.1.3 remote-as 65002
 neighbor 10.1.1.3 description ISP-B-Backup
 !
 address-family ipv4
  neighbor 10.1.1.2 activate
  neighbor 10.1.1.2 route-map RM-IN in
  neighbor 10.1.1.2 route-map RM-OUT out
  neighbor 10.1.1.3 activate
  neighbor 10.1.1.3 route-map RM-IN in
  neighbor 10.1.1.3 route-map RM-OUT-PREPEND out
 exit-address-family
!
"""

    differ = ConfigSnapshotDiff()
    changes = differ.compare_configs(before_config, after_config)
    differ.display_diff(changes, "BGP Configuration")


if __name__ == "__main__":
    demo_interface_changes()
    demo_bgp_changes()
