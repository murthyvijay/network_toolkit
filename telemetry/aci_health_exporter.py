#!/usr/bin/env python3
"""
ACI Health Score Exporter
Mocks API calls to APIC to pull health scores for Tenants, EPGs, and Bridge Domains
"""

from dataclasses import dataclass
from typing import List, Dict
import random
import json


@dataclass
class HealthScore:
    """Health score for an ACI object"""
    object_name: str
    object_type: str
    health_score: int
    faults_critical: int
    faults_major: int
    faults_minor: int
    faults_warning: int

    @property
    def health_status(self) -> str:
        """Get health status based on score"""
        if self.health_score >= 90:
            return "Excellent"
        elif self.health_score >= 75:
            return "Good"
        elif self.health_score >= 50:
            return "Fair"
        elif self.health_score >= 25:
            return "Poor"
        else:
            return "Critical"


class APICHealthExporter:
    """Mock APIC health data exporter"""

    def __init__(self, apic_url: str = "https://apic1.example.com"):
        self.apic_url = apic_url
        self.health_data: List[HealthScore] = []

    def mock_api_call(self, endpoint: str) -> Dict:
        """Simulate API call to APIC"""
        print(f"[API] GET {self.apic_url}{endpoint}")

        if "tenant" in endpoint:
            return self._generate_tenant_health()
        elif "epg" in endpoint:
            return self._generate_epg_health()
        elif "BD" in endpoint:
            return self._generate_bd_health()
        else:
            return {}

    def _generate_tenant_health(self) -> Dict:
        """Generate mock tenant health data"""
        tenants = ["Production", "Development", "QA", "DMZ"]
        return {
            "imdata": [
                {
                    "healthInst": {
                        "attributes": {
                            "dn": f"uni/tn-{tenant}",
                            "cur": random.randint(50, 100),
                            "chng": random.randint(-5, 5)
                        }
                    }
                }
                for tenant in tenants
            ]
        }

    def _generate_epg_health(self) -> Dict:
        """Generate mock EPG health data"""
        epgs = ["Web-EPG", "App-EPG", "DB-EPG", "Cache-EPG"]
        return {
            "imdata": [
                {
                    "healthInst": {
                        "attributes": {
                            "dn": f"uni/tn-Production/ap-3Tier/epg-{epg}",
                            "cur": random.randint(60, 100),
                            "chng": random.randint(-10, 10)
                        }
                    }
                }
                for epg in epgs
            ]
        }

    def _generate_bd_health(self) -> Dict:
        """Generate mock Bridge Domain health data"""
        bds = ["BD-Web", "BD-App", "BD-DB", "BD-Management"]
        return {
            "imdata": [
                {
                    "healthInst": {
                        "attributes": {
                            "dn": f"uni/tn-Production/BD-{bd}",
                            "cur": random.randint(70, 100),
                            "chng": random.randint(-5, 5)
                        }
                    }
                }
                for bd in bds
            ]
        }

    def fetch_tenant_health(self):
        """Fetch health scores for all tenants"""
        response = self.mock_api_call("/api/class/fvTenant.json?rsp-subtree-include=health")

        for item in response.get("imdata", []):
            health_inst = item.get("healthInst", {}).get("attributes", {})
            dn = health_inst.get("dn", "")
            tenant_name = dn.split("tn-")[-1] if "tn-" in dn else "Unknown"

            health_score = HealthScore(
                object_name=tenant_name,
                object_type="Tenant",
                health_score=health_inst.get("cur", 0),
                faults_critical=random.randint(0, 2),
                faults_major=random.randint(0, 5),
                faults_minor=random.randint(0, 10),
                faults_warning=random.randint(0, 15)
            )

            self.health_data.append(health_score)

    def fetch_epg_health(self):
        """Fetch health scores for all EPGs"""
        response = self.mock_api_call("/api/class/fvAEPg.json?rsp-subtree-include=health")

        for item in response.get("imdata", []):
            health_inst = item.get("healthInst", {}).get("attributes", {})
            dn = health_inst.get("dn", "")
            epg_name = dn.split("epg-")[-1] if "epg-" in dn else "Unknown"

            health_score = HealthScore(
                object_name=epg_name,
                object_type="EPG",
                health_score=health_inst.get("cur", 0),
                faults_critical=random.randint(0, 1),
                faults_major=random.randint(0, 3),
                faults_minor=random.randint(0, 8),
                faults_warning=random.randint(0, 12)
            )

            self.health_data.append(health_score)

    def fetch_bd_health(self):
        """Fetch health scores for all Bridge Domains"""
        response = self.mock_api_call("/api/class/fvBD.json?rsp-subtree-include=health")

        for item in response.get("imdata", []):
            health_inst = item.get("healthInst", {}).get("attributes", {})
            dn = health_inst.get("dn", "")
            bd_name = dn.split("BD-")[-1] if "BD-" in dn else "Unknown"

            health_score = HealthScore(
                object_name=bd_name,
                object_type="Bridge Domain",
                health_score=health_inst.get("cur", 0),
                faults_critical=random.randint(0, 1),
                faults_major=random.randint(0, 2),
                faults_minor=random.randint(0, 5),
                faults_warning=random.randint(0, 8)
            )

            self.health_data.append(health_score)

    def fetch_all_health(self):
        """Fetch all health data"""
        print(f"\n{'='*90}")
        print(f"Fetching Health Data from APIC: {self.apic_url}")
        print(f"{'='*90}\n")

        self.fetch_tenant_health()
        self.fetch_epg_health()
        self.fetch_bd_health()

    def display_health_report(self):
        """Display health report"""
        print(f"\n{'='*90}")
        print("ACI Health Score Report")
        print(f"{'='*90}\n")

        by_type = {}
        for health in self.health_data:
            if health.object_type not in by_type:
                by_type[health.object_type] = []
            by_type[health.object_type].append(health)

        for obj_type, items in sorted(by_type.items()):
            print(f"\n{obj_type}s:")
            print(f"{'-'*90}")
            print(f"{'Name':<25} {'Score':<10} {'Status':<12} {'Crit':<6} {'Major':<6} {'Minor':<6} {'Warn'}")
            print(f"{'-'*90}")

            for item in sorted(items, key=lambda x: x.health_score):
                status_indicator = "✓" if item.health_score >= 75 else "⚠" if item.health_score >= 50 else "⚠"

                print(f"{item.object_name:<25} "
                      f"{item.health_score:<10} "
                      f"{status_indicator} {item.health_status:<10} "
                      f"{item.faults_critical:<6} "
                      f"{item.faults_major:<6} "
                      f"{item.faults_minor:<6} "
                      f"{item.faults_warning}")

        avg_health = sum(h.health_score for h in self.health_data) / len(self.health_data)
        total_critical = sum(h.faults_critical for h in self.health_data)
        total_major = sum(h.faults_major for h in self.health_data)

        print(f"\n{'='*90}")
        print(f"Summary:")
        print(f"  Average Health Score: {avg_health:.1f}")
        print(f"  Total Critical Faults: {total_critical}")
        print(f"  Total Major Faults: {total_major}")
        print(f"  Objects Monitored: {len(self.health_data)}")
        print(f"{'='*90}\n")

    def export_to_json(self, filename: str):
        """Export health data to JSON"""
        data = {
            "apic_url": self.apic_url,
            "objects": [
                {
                    "name": h.object_name,
                    "type": h.object_type,
                    "health_score": h.health_score,
                    "health_status": h.health_status,
                    "faults": {
                        "critical": h.faults_critical,
                        "major": h.faults_major,
                        "minor": h.faults_minor,
                        "warning": h.faults_warning
                    }
                }
                for h in self.health_data
            ]
        }

        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)

        print(f"✓ Health data exported to {filename}")


def demo_aci_health_monitoring():
    """Demo: ACI health monitoring"""
    print("\n" + "="*90)
    print("ACI Health Score Exporter Demo")
    print("="*90)

    exporter = APICHealthExporter("https://apic-prod.example.com")

    exporter.fetch_all_health()
    exporter.display_health_report()


if __name__ == "__main__":
    demo_aci_health_monitoring()
