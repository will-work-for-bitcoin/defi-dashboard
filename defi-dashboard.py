#!/usr/bin/env python3
"""DeFi Dashboard - Real-time DeFi protocol data and yields.

Track TVL, yields, and protocol health across major DeFi platforms.
Data from DefiLlama API.

Usage:
    python defi-dashboard.py                 # Dashboard mode
    python defi-dashboard.py --protocols      # List protocols
    python defi-dashboard.py --yields TOP    # Top yields
    python defi-dashboard.py --lending       # Lending protocols
    python defi-dashboard.py --dex          # DEX protocols
    python defi-dashboard.py --export        # JSON export

Support: https://github.com/will-work-for-bitcoin/defi-dashboard
BTC Tips: 1KPUa9Njq86NJwmwqVmdjZ4oC8eHrXKqf9
"""

import sys
import json
import urllib.request
import time
from datetime import datetime

API_BASE = "https://yields.llama.fi"
TVL_API = "https://api.llama.fi"

def fetch_defi_data(endpoint):
    """Fetch data from DefiLlama API"""
    url = f"{TVL_API}/{endpoint}"
    req = urllib.request.Request(url, headers={"User-Agent": "defi-dashboard/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e)}

def fetch_yields():
    """Fetch current DeFi yields"""
    url = f"{API_BASE}/top200yield"
    req = urllib.request.Request(url, headers={"User-Agent": "defi-dashboard/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e)}

def display_dashboard():
    """Display full DeFi dashboard"""
    print("🏦 DEFI DASHBOARD")
    print("=" * 60)
    print(f"  Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Fetch TVL data
    tvl = fetch_defi_data("protocols")
    if "error" not in tlv:
        print("📊 TOP PROTOCOLS BY TVL:")
        print("-" * 60)
        print(f"{'Protocol':<25} {'TVL':>15} {'Chain':<15}")
        print("-" * 60)
        top = [p for p in tlv if p.get('tvl', 0) > 0][:15]
        for p in top:
            name = p.get('name', 'Unknown')[:24]
            tlv = p.get('tvl', 0)
            chain = p.get('chain', 'Multi').replace('Multi-Chain', 'Multi')[12:]
            tlv_str = f"${tlv:,.0f}" if tlv >= 1e9 else f"${tlv/1e6:,.1f}M" if tlv >= 1e6 else f"${tlv/1e3:,.1f}K"
            print(f"{name:<25} {tlv_str:>15} {chain:<15}")
    else:
        print(f"  ⚠️ TVL data: {tlv.get('error', 'Unknown error')}")

    # Fetch yields
    yields = fetch_yields()
    if "error" not in yields:
        print(f"\n📈 TOP YIELDS (APY):")
        print("-" * 60)
        print(f"{'Protocol':<25} {'APY':>10} {'Chain':<15} {'Symbol':<10}")
        print("-" * 60)
        top_yields = sorted(yields, key=lambda x: x.get('meanYapy', 0), reverse=True)[:15]
        for y in top_yields:
            name = y.get('pool', 'Unknown')[:24]
            apy = y.get('meanYapy', 0)
            chain = y.get('chain', 'Multi')[:12]
            symbol = y.get('symbol', '')[:10]
            print(f"{name:<25} {apy:>9.2f}% {chain:<15} {symbol:<10}")
    else:
        print(f"  ⚠️ Yields data: {yields.get('error', 'Unknown error')}")

    print(f"\n  💰 BTC Tips: 1KPUa9Njq86NJwmwqVmdjZ4oC8eHrXKqf9")
    print(f"  📦 Source: https://github.com/will-work-for-bitcoin/defi-dashboard")

def export_data():
    """Export data as JSON"""
    data = {
        "timestamp": datetime.now().isoformat(),
        "tvl": fetch_defi_data("protocols"),
        "yields": fetch_yields()
    }
    print(json.dumps(data, indent=2, default=str))

def main():
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "--export":
            export_data()
        elif cmd == "--protocols":
            data = fetch_defi_data("protocols")
            print(json.dumps(data, indent=2, default=str))
        elif cmd == "--yields":
            data = fetch_yields()
            if "error" not in data:
                limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
                top = sorted(data, key=lambda x: x.get('meanYapy', 0), reverse=True)[:limit]
                print(json.dumps(top, indent=2, default=str))
            else:
                print(json.dumps(data, default=str))
        elif cmd in ["--lending", "--dex"]:
            yields = fetch_yields()
            if "error" not in yields:
                category = "lending" if cmd == "--lending" else "dex"
                filtered = [y for y in yields if y.get('category', '').lower() == category]
                top = sorted(filtered, key=lambda x: x.get('meanYapy', 0), reverse=True)[:20]
                print(json.dumps(top, indent=2, default=str))
            else:
                print(f"Error: {yields.get('error', 'Unknown')}")
        else:
            display_dashboard()
    else:
        display_dashboard()

if __name__ == "__main__":
    main()
