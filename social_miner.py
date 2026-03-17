import os
import requests
import json
from datetime import datetime
import time

# CONFIGURATION
# List of stable public RSS-Bridge instances to avoid single-point failure
BRIDGES = [
    "https://rss-bridge.org/bridge01/",
    "https://bridge.nezumi.nu/",
    "https://rssbridge.mousset.org/"
]

SOCIAL_CONFIG = {
    "TikTok": {
        "bridge": "TikTokBridge",
        "params_key": "h", # 'h' for hashtag
        "queries": ["metas", "disciplina", "hopecore", "desarrollopersonal"]
    },
    "Instagram": {
        "bridge": "InstagramBridge",
        "params_key": "h",
        "queries": ["mentalidadganadora", "estoicismo", "hábitos"]
    }
}

def scout_platform(platform, config):
    """
    Attempts to fetch data from a platform using multiple bridge instances as fallback.
    """
    findings = []
    
    for query in config["queries"]:
        success = False
        print(f"🕵️ Searching {platform} for: #{query}...")
        
        for bridge in BRIDGES:
            params = {
                "action": "display",
                "bridge": config["bridge"],
                "context": "Hashtag",
                "format": "Json",
                config["params_key"]: query
            }
            
            try:
                response = requests.get(bridge, params=params, timeout=20)
                if response.status_code == 200:
                    data = response.json()
                    items = data.get("items", [])
                    
                    for item in items:
                        findings.append({
                            "platform": platform,
                            "query": query,
                            "url": item.get("url"),
                            "title": item.get("title"),
                            "author": item.get("author"),
                            "detected_at": datetime.now().isoformat()
                        })
                    print(f"  ✅ Success via {bridge}")
                    success = True
                    break # Success for this query, move to next
                else:
                    print(f"  ⚠️ Bridge {bridge} returned status {response.status_code}")
            except Exception as e:
                print(f"  ❌ Error with bridge {bridge}: {e}")
        
        if not success:
            print(f"  🛑 All bridges failed for {platform} #{query}")
            
        # Small sleep to be respectful to the public instances
        time.sleep(1)
            
    return findings

def save_reports(new_data):
    """
    Saves or updates the gold_reports.json file.
    """
    report_path = "dashboard/public/data/gold_reports.json"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    existing_data = []
    if os.path.exists(report_path):
        try:
            with open(report_path, "r", encoding="utf-8") as f:
                existing_data = json.load(f)
        except json.JSONDecodeError:
            existing_data = []

    # De-duplication by URL
    existing_urls = {v["url"] for v in existing_data}
    added_count = 0
    
    for v in new_data:
        if v["url"] not in existing_urls:
            existing_data.append(v)
            added_count += 1
            
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, indent=4, ensure_ascii=False)
        
    print(f"✨ Social Hunt Complete. Added {added_count} new potential viral videos.")

if __name__ == "__main__":
    all_findings = []
    
    for platform, config in SOCIAL_CONFIG.items():
        all_findings.extend(scout_platform(platform, config))
            
    save_reports(all_findings)
