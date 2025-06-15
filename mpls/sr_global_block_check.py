#!/usr/bin/env python3
"""
Segment Routing Global Block (SRGB) Validator
Validates SRGB ranges across multiple routers to ensure no overlap
"""

from dataclasses import dataclass
from typing import List, Set


@dataclass
class SRGB:
    """Segment Routing Global Block"""
    router_id: str
    start_label: int
    range_size: int

    @property
    def end_label(self) -> int:
        return self.start_label + self.range_size - 1

    def overlaps_with(self, other: 'SRGB') -> bool:
        """Check if this SRGB overlaps with another"""
        return not (self.end_label < other.start_label or other.end_label < self.start_label)

    def contains_label(self, label: int) -> bool:
        """Check if label is within this SRGB"""
        return self.start_label <= label <= self.end_label


@dataclass
class PrefixSID:
    """Prefix Segment ID"""
    prefix: str
    sid_index: int
    router_id: str


class SRGBValidator:
    """SRGB validation engine"""

    def __init__(self):
        self.srgbs: List[SRGB] = []
        self.prefix_sids: List[PrefixSID] = []

    def add_srgb(self, router_id: str, start_label: int, range_size: int):
        """Add an SRGB configuration"""
        srgb = SRGB(router_id, start_label, range_size)
        self.srgbs.append(srgb)
        return srgb

    def add_prefix_sid(self, prefix: str, sid_index: int, router_id: str):
        """Add a Prefix-SID"""
        prefix_sid = PrefixSID(prefix, sid_index, router_id)
        self.prefix_sids.append(prefix_sid)
        return prefix_sid

    def check_srgb_consistency(self) -> List[dict]:
        """Check SRGB consistency across all routers"""
        issues = []

        if not self.srgbs:
            return issues

        reference_srgb = self.srgbs[0]

        for srgb in self.srgbs[1:]:
            if srgb.start_label != reference_srgb.start_label:
                issues.append({
                    'type': 'SRGB Start Mismatch',
                    'severity': 'CRITICAL',
                    'router': srgb.router_id,
                    'expected': reference_srgb.start_label,
                    'actual': srgb.start_label,
                    'message': f"Router {srgb.router_id} SRGB starts at {srgb.start_label}, "
                              f"but {reference_srgb.router_id} starts at {reference_srgb.start_label}"
                })

            if srgb.range_size != reference_srgb.range_size:
                issues.append({
                    'type': 'SRGB Range Mismatch',
                    'severity': 'CRITICAL',
                    'router': srgb.router_id,
                    'expected': reference_srgb.range_size,
                    'actual': srgb.range_size,
                    'message': f"Router {srgb.router_id} SRGB range is {srgb.range_size}, "
                              f"but {reference_srgb.router_id} range is {reference_srgb.range_size}"
                })

        for i, srgb1 in enumerate(self.srgbs):
            for srgb2 in self.srgbs[i+1:]:
                if srgb1.overlaps_with(srgb2):
                    issues.append({
                        'type': 'SRGB Overlap',
                        'severity': 'CRITICAL',
                        'router1': srgb1.router_id,
                        'router2': srgb2.router_id,
                        'range1': f"{srgb1.start_label}-{srgb1.end_label}",
                        'range2': f"{srgb2.start_label}-{srgb2.end_label}",
                        'message': f"SRGB overlap detected between {srgb1.router_id} and {srgb2.router_id}"
                    })

        return issues

    def validate_prefix_sids(self) -> List[dict]:
        """Validate Prefix-SIDs against SRGBs"""
        issues = []

        for prefix_sid in self.prefix_sids:
            router_srgb = next((s for s in self.srgbs if s.router_id == prefix_sid.router_id), None)

            if not router_srgb:
                issues.append({
                    'type': 'Missing SRGB',
                    'severity': 'ERROR',
                    'router': prefix_sid.router_id,
                    'prefix': prefix_sid.prefix,
                    'message': f"No SRGB configured for router {prefix_sid.router_id}"
                })
                continue

            absolute_label = router_srgb.start_label + prefix_sid.sid_index

            if absolute_label > router_srgb.end_label:
                issues.append({
                    'type': 'SID Index Out of Range',
                    'severity': 'CRITICAL',
                    'router': prefix_sid.router_id,
                    'prefix': prefix_sid.prefix,
                    'sid_index': prefix_sid.sid_index,
                    'absolute_label': absolute_label,
                    'srgb_range': f"{router_srgb.start_label}-{router_srgb.end_label}",
                    'message': f"Prefix {prefix_sid.prefix} SID index {prefix_sid.sid_index} "
                              f"results in label {absolute_label}, outside SRGB range"
                })

        duplicate_sids = {}
        for prefix_sid in self.prefix_sids:
            key = prefix_sid.sid_index
            if key not in duplicate_sids:
                duplicate_sids[key] = []
            duplicate_sids[key].append(prefix_sid)

        for sid_index, sids in duplicate_sids.items():
            if len(sids) > 1:
                routers = [s.router_id for s in sids]
                issues.append({
                    'type': 'Duplicate SID Index',
                    'severity': 'WARNING',
                    'sid_index': sid_index,
                    'routers': routers,
                    'message': f"SID index {sid_index} used by multiple routers: {', '.join(routers)}"
                })

        return issues

    def display_srgb_table(self):
        """Display SRGB configuration table"""
        print(f"\n{'='*80}")
        print("Segment Routing Global Block (SRGB) Configuration")
        print(f"{'='*80}\n")

        print(f"{'Router ID':<20} {'Start Label':<15} {'End Label':<15} {'Range Size'}")
        print(f"{'-'*80}")

        for srgb in sorted(self.srgbs, key=lambda x: x.router_id):
            print(f"{srgb.router_id:<20} {srgb.start_label:<15} {srgb.end_label:<15} {srgb.range_size}")

    def display_prefix_sids(self):
        """Display Prefix-SID table"""
        print(f"\n{'='*80}")
        print("Prefix-SID Configuration")
        print(f"{'='*80}\n")

        print(f"{'Router ID':<20} {'Prefix':<20} {'SID Index':<12} {'Absolute Label'}")
        print(f"{'-'*80}")

        for psid in sorted(self.prefix_sids, key=lambda x: x.router_id):
            router_srgb = next((s for s in self.srgbs if s.router_id == psid.router_id), None)

            if router_srgb:
                absolute_label = router_srgb.start_label + psid.sid_index
                print(f"{psid.router_id:<20} {psid.prefix:<20} {psid.sid_index:<12} {absolute_label}")

    def validate(self):
        """Run complete validation"""
        self.display_srgb_table()
        self.display_prefix_sids()

        print(f"\n{'='*80}")
        print("SRGB Consistency Check")
        print(f"{'='*80}\n")

        srgb_issues = self.check_srgb_consistency()

        if srgb_issues:
            for issue in srgb_issues:
                print(f"⚠ [{issue['severity']}] {issue['type']}")
                print(f"  {issue['message']}\n")
        else:
            print("✓ All SRGBs are consistent\n")

        print(f"{'='*80}")
        print("Prefix-SID Validation")
        print(f"{'='*80}\n")

        sid_issues = self.validate_prefix_sids()

        if sid_issues:
            for issue in sid_issues:
                print(f"⚠ [{issue['severity']}] {issue['type']}")
                print(f"  {issue['message']}\n")
        else:
            print("✓ All Prefix-SIDs are valid\n")


def demo_consistent_srgb():
    """Demo: Consistent SRGB configuration"""
    print("\n" + "="*80)
    print("Demo: Consistent SRGB Configuration")
    print("="*80)

    validator = SRGBValidator()

    validator.add_srgb("Router-1", 16000, 8000)
    validator.add_srgb("Router-2", 16000, 8000)
    validator.add_srgb("Router-3", 16000, 8000)
    validator.add_srgb("Router-4", 16000, 8000)

    validator.add_prefix_sid("10.0.0.1/32", 1, "Router-1")
    validator.add_prefix_sid("10.0.0.2/32", 2, "Router-2")
    validator.add_prefix_sid("10.0.0.3/32", 3, "Router-3")
    validator.add_prefix_sid("10.0.0.4/32", 4, "Router-4")

    validator.validate()


def demo_inconsistent_srgb():
    """Demo: Inconsistent SRGB with errors"""
    print("\n" + "="*80)
    print("Demo: Inconsistent SRGB Configuration (Error Detection)")
    print("="*80)

    validator = SRGBValidator()

    validator.add_srgb("Router-1", 16000, 8000)
    validator.add_srgb("Router-2", 20000, 5000)
    validator.add_srgb("Router-3", 16000, 8000)
    validator.add_srgb("Router-4", 16000, 4000)

    validator.add_prefix_sid("10.0.0.1/32", 1, "Router-1")
    validator.add_prefix_sid("10.0.0.2/32", 2, "Router-2")
    validator.add_prefix_sid("10.0.0.3/32", 5000, "Router-3")
    validator.add_prefix_sid("10.0.0.4/32", 1, "Router-4")

    validator.validate()


if __name__ == "__main__":
    demo_consistent_srgb()
    demo_inconsistent_srgb()
