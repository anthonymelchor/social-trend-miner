import os
import json
import yt_dlp
from datetime import datetime

# SEARCH CONFIGURATION
# You can easily expand this dictionary with new niches and keywords
SEARCH_CONFIG = {
    "Personal_Development": [
        "rutina estoica", 
        "hábitos para el éxito", 
        "mentalidad de guerrero",
        "hopecore motivation"
    ],
    "Business_Marketing": [
        "growth hacking 2024",
        "automatización con IA",
        "marketing directo estrategias"
    ]
}

def hunt_youtube(query, max_results=10):
    """
    Searches YouTube for a query and extracts metadata for potential viral videos.
    Focuses on 'flat' extraction to be fast and safe.
    """
    print(f"🔍 Searching YouTube for: '{query}'...")
    
    ydl_opts = {
        'quiet': True,
        'extract_flat': True,
        'force_generic_extractor': False,
        'max_downloads': 0, # Don't download anything
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        search_query = f"ytsearch{max_results}:{query}"
        try:
            results = ydl.extract_info(search_query, download=False)
            
            finds = []
            if 'entries' in results:
                for entry in results['entries']:
                    # Basic metadata extraction
                    video_id = entry.get('id')
                    video_url = f"https://www.youtube.com/watch?v={video_id}"
                    
                    finds.append({
                        "platform": "YouTube",
                        "id": video_id,
                        "url": video_url,
                        "title": entry.get('title'),
                        "duration": entry.get('duration'),
                        "uploader": entry.get('uploader'),
                        "view_count": entry.get('view_count', 0),
                        "detected_at": datetime.now().isoformat()
                    })
            return finds
        except Exception as e:
            print(f"❌ Error searching for '{query}': {e}")
            return []

def save_reports(new_videos):
    """
    Saves or updates the gold_reports.json file.
    """
    report_path = "dashboard/public/data/gold_reports.json"
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    existing_data = []
    if os.path.exists(report_path):
        try:
            with open(report_path, "r", encoding="utf-8") as f:
                existing_data = json.load(f)
        except json.JSONDecodeError:
            existing_data = []

    # Simple de-duplication by URL
    existing_urls = {v["url"] for v in existing_data}
    added_count = 0
    
    for v in new_videos:
        if v["url"] not in existing_urls:
            existing_data.append(v)
            added_count += 1
            
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, indent=4, ensure_ascii=False)
        
    print(f"✅ Saved/Updated reports. Added {added_count} new potential gold mines.")

if __name__ == "__main__":
    all_findings = []
    
    for niche, queries in SEARCH_CONFIG.items():
        print(f"\n📂 Niche: {niche}")
        for q in queries:
            vids = hunt_youtube(q)
            # Add niche tag to each video
            for v in vids:
                v["niche"] = niche
            all_findings.extend(vids)
            
    save_reports(all_findings)
