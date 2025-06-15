#!/usr/bin/env python3
"""
BGP Community Tagger
Translates high-level intent into BGP community strings for major providers
"""

from dataclasses import dataclass
from typing import List, Set, Dict
from enum import Enum


class Intent(Enum):
    """High-level traffic engineering intents"""
    LOW_LATENCY = "low_latency"
    BACKUP_PATH = "backup_path"
    COST_OPTIMIZE = "cost_optimize"
    PREFER_PEER = "prefer_peer"
    PREFER_TRANSIT = "prefer_transit"
    NO_EXPORT = "no_export"
    NO_ADVERTISE = "no_advertise"
    BLACKHOLE = "blackhole"
    PREPEND_1X = "prepend_1x"
    PREPEND_2X = "prepend_2x"
    PREPEND_3X = "prepend_3x"


@dataclass
class Community:
    """BGP Community string"""
    value: str
    description: str
    provider: str
    action: str


class ProviderCommunityLibrary:
    """Library of provider-specific BGP communities"""

    def __init__(self):
        self.communities: Dict[str, List[Community]] = {
            "HURRICANE_ELECTRIC": [
                Community("6939:100", "Prefer over peers", "HE (AS6939)", "Increase LOCAL_PREF to 120"),
                Community("6939:90", "Deprefer", "HE (AS6939)", "Decrease LOCAL_PREF to 90"),
                Community("6939:80", "Backup path", "HE (AS6939)", "Decrease LOCAL_PREF to 80"),
                Community("6939:666", "Blackhole", "HE (AS6939)", "Blackhole traffic"),
                Community("6939:1000", "Prepend 1x to peers", "HE (AS6939)", "AS-PATH prepend x1"),
                Community("6939:2000", "Prepend 2x to peers", "HE (AS6939)", "AS-PATH prepend x2"),
                Community("6939:3000", "Prepend 3x to peers", "HE (AS6939)", "AS-PATH prepend x3"),
            ],
            "COGENT": [
                Community("174:10", "Prepend 1x", "Cogent (AS174)", "AS-PATH prepend x1"),
                Community("174:20", "Prepend 2x", "Cogent (AS174)", "AS-PATH prepend x2"),
                Community("174:30", "Prepend 3x", "Cogent (AS174)", "AS-PATH prepend x3"),
                Community("174:100", "Prefer", "Cogent (AS174)", "Increase LOCAL_PREF"),
                Community("174:666", "Blackhole", "Cogent (AS174)", "Blackhole traffic"),
            ],
            "LEVEL3": [
                Community("3356:100", "North America routes", "Level3 (AS3356)", "Regional tag"),
                Community("3356:200", "Europe routes", "Level3 (AS3356)", "Regional tag"),
                Community("3356:300", "Asia routes", "Level3 (AS3356)", "Regional tag"),
                Community("3356:500", "Peer routes", "Level3 (AS3356)", "Learned from peer"),
                Community("3356:575", "Customer routes", "Level3 (AS3356)", "Learned from customer"),
                Community("3356:666", "Blackhole", "Level3 (AS3356)", "Blackhole traffic"),
                Community("3356:9001", "Prepend 1x", "Level3 (AS3356)", "AS-PATH prepend x1"),
                Community("3356:9002", "Prepend 2x", "Level3 (AS3356)", "AS-PATH prepend x2"),
                Community("3356:9003", "Prepend 3x", "Level3 (AS3356)", "AS-PATH prepend x3"),
            ],
            "TELIA": [
                Community("1299:1000", "Do not announce to peers", "Telia (AS1299)", "Filter export"),
                Community("1299:2000", "Do not announce to customers", "Telia (AS1299)", "Filter export"),
                Community("1299:3000", "Announce to peers only", "Telia (AS1299)", "Filter export"),
                Community("1299:5000", "Prepend 1x", "Telia (AS1299)", "AS-PATH prepend x1"),
                Community("1299:5010", "Prepend 2x", "Telia (AS1299)", "AS-PATH prepend x2"),
                Community("1299:5020", "Prepend 3x", "Telia (AS1299)", "AS-PATH prepend x3"),
                Community("1299:666", "Blackhole", "Telia (AS1299)", "Blackhole traffic"),
            ],
            "NTT": [
                Community("2914:410", "Prepend 1x to all", "NTT (AS2914)", "AS-PATH prepend x1"),
                Community("2914:420", "Prepend 2x to all", "NTT (AS2914)", "AS-PATH prepend x2"),
                Community("2914:430", "Prepend 3x to all", "NTT (AS2914)", "AS-PATH prepend x3"),
                Community("2914:150", "Higher LOCAL_PREF", "NTT (AS2914)", "Increase LOCAL_PREF"),
                Community("2914:140", "Lower LOCAL_PREF", "NTT (AS2914)", "Decrease LOCAL_PREF"),
                Community("2914:666", "Blackhole", "NTT (AS2914)", "Blackhole traffic"),
            ]
        }

        self.well_known_communities = [
            Community("NO_EXPORT", "Do not advertise to EBGP peers", "RFC1997", "Well-known"),
            Community("NO_ADVERTISE", "Do not advertise to any peer", "RFC1997", "Well-known"),
            Community("NO_EXPORT_SUBCONFED", "Do not send outside sub-confederation", "RFC1997", "Well-known"),
        ]

    def get_communities(self, provider: str) -> List[Community]:
        """Get communities for a specific provider"""
        return self.communities.get(provider.upper(), [])

    def search_by_intent(self, intent: Intent, provider: str = None) -> List[Community]:
        """Search communities by intent"""
        results = []
        search_providers = [provider.upper()] if provider else self.communities.keys()

        for prov in search_providers:
            communities = self.communities.get(prov, [])

            for community in communities:
                if intent == Intent.LOW_LATENCY and "Prefer" in community.description:
                    results.append(community)
                elif intent == Intent.BACKUP_PATH and ("Backup" in community.description or
                                                       "Decrease LOCAL_PREF" in community.action):
                    results.append(community)
                elif intent == Intent.BLACKHOLE and "Blackhole" in community.description:
                    results.append(community)
                elif intent == Intent.PREPEND_1X and "Prepend 1x" in community.description:
                    results.append(community)
                elif intent == Intent.PREPEND_2X and "Prepend 2x" in community.description:
                    results.append(community)
                elif intent == Intent.PREPEND_3X and "Prepend 3x" in community.description:
                    results.append(community)

        if intent == Intent.NO_EXPORT:
            results.extend([c for c in self.well_known_communities if "NO_EXPORT" in c.value])
        elif intent == Intent.NO_ADVERTISE:
            results.extend([c for c in self.well_known_communities if "NO_ADVERTISE" in c.value])

        return results


class CommunityTagger:
    """BGP Community tagging engine"""

    def __init__(self):
        self.library = ProviderCommunityLibrary()
        self.tagged_routes: Dict[str, Set[str]] = {}

    def tag_route(self, prefix: str, intent: Intent, providers: List[str]):
        """Tag a route with communities based on intent"""
        if prefix not in self.tagged_routes:
            self.tagged_routes[prefix] = set()

        print(f"\n{'='*80}")
        print(f"Tagging Route: {prefix}")
        print(f"Intent: {intent.value}")
        print(f"Providers: {', '.join(providers)}")
        print(f"{'='*80}\n")

        for provider in providers:
            communities = self.library.search_by_intent(intent, provider)

            if communities:
                print(f"{provider}:")
                for community in communities:
                    self.tagged_routes[prefix].add(community.value)
                    print(f"  ✓ {community.value} - {community.description}")
                    print(f"    Action: {community.action}")
            else:
                print(f"{provider}: No matching communities found for intent '{intent.value}'")

        return self.tagged_routes[prefix]

    def generate_config(self, prefix: str, router_type: str = "cisco"):
        """Generate router configuration for tagged routes"""
        if prefix not in self.tagged_routes:
            print(f"No communities tagged for {prefix}")
            return

        communities = self.tagged_routes[prefix]

        print(f"\n{'='*80}")
        print(f"Configuration for {prefix} ({router_type.upper()})")
        print(f"{'='*80}\n")

        if router_type.lower() == "cisco":
            print(f"ip prefix-list TAGGED_ROUTES permit {prefix}")
            print(f"!")
            print(f"route-map SET_COMMUNITIES permit 10")
            print(f" match ip address prefix-list TAGGED_ROUTES")
            for community in sorted(communities):
                print(f" set community {community} additive")
            print(f"!")

        elif router_type.lower() == "juniper":
            print(f"policy-statement SET_COMMUNITIES {{")
            print(f"  term {prefix.replace('/', '_').replace('.', '_')} {{")
            print(f"    from {{")
            print(f"      route-filter {prefix} exact;")
            print(f"    }}")
            print(f"    then {{")
            for community in sorted(communities):
                print(f"      community add {community};")
            print(f"      accept;")
            print(f"    }}")
            print(f"  }}")
            print(f"}}")

    def display_library(self, provider: str = None):
        """Display available communities"""
        print(f"\n{'='*80}")
        print("BGP Community Library")
        print(f"{'='*80}\n")

        if provider:
            communities = self.library.get_communities(provider)
            if communities:
                print(f"{provider}:")
                print(f"{'-'*80}")
                for comm in communities:
                    print(f"  {comm.value:<20} {comm.description:<40} {comm.action}")
        else:
            for prov, communities in self.library.communities.items():
                print(f"\n{prov}:")
                print(f"{'-'*80}")
                for comm in communities:
                    print(f"  {comm.value:<20} {comm.description:<40}")

            print(f"\nWell-Known Communities:")
            print(f"{'-'*80}")
            for comm in self.library.well_known_communities:
                print(f"  {comm.value:<20} {comm.description:<40}")


def demo_community_tagging():
    """Demo: Tag routes with intent-based communities"""
    tagger = CommunityTagger()

    print("\n" + "="*80)
    print("BGP Community Tagging Demo")
    print("="*80)

    tagger.tag_route(
        "10.0.0.0/8",
        Intent.LOW_LATENCY,
        ["HURRICANE_ELECTRIC", "COGENT", "LEVEL3"]
    )

    tagger.tag_route(
        "192.168.0.0/16",
        Intent.PREPEND_2X,
        ["TELIA", "NTT"]
    )

    tagger.tag_route(
        "172.16.0.0/12",
        Intent.BLACKHOLE,
        ["COGENT", "LEVEL3"]
    )

    tagger.generate_config("10.0.0.0/8", "cisco")
    tagger.generate_config("192.168.0.0/16", "juniper")

    tagger.display_library("HURRICANE_ELECTRIC")


if __name__ == "__main__":
    demo_community_tagging()
