import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
import time

# Load API Key from environment or .env file
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("⚠️ WARNING: GEMINI_API_KEY not found. Analysis phase will be skipped.")
    exit(1)

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash") # Fastest for high-volume analysis

def analyze_video(video_data):
    """
    Uses Gemini to analyze video metadata and provide marketing insights.
    """
    prompt = f"""
    Eres un experto en marketing viral y análisis de tendencias. 
    Analiza la siguiente información de un video encontrado en {video_data['platform']}:
    
    Título: {video_data.get('title', 'N/A')}
    Nicho: {video_data.get('niche', 'N/A')}
    Vistas: {video_data.get('view_count', 'N/A')}
    Uploader: {video_data.get('uploader', video_data.get('author', 'N/A'))}

    ---
    PROPORCIONA LO SIGUIENTE EN FORMATO JSON:
    1. "viral_score": Puntaje del 1 al 100 de potencial viral (basado en título y contexto).
    2. "hook_detected": El gancho principal del video (máximo 15 palabras).
    3. "value_proposition": Por qué crees que la gente está viendo este video.
    4. "replicate_difficulty": Difícil (High), Medio (Medium), Fácil (Low).
    5. "tags": 3 hashtags optimizados.
    
    Responde ÚNICAMENTE con el objeto JSON puro, sin markdown ni explicaciones.
    """
    
    try:
        response = model.generate_content(prompt)
        # Clean response text if it contains markdown markers
        text = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
    except Exception as e:
        print(f"  ❌ AI Error for '{video_data.get('title')}': {e}")
        return None

def main():
    report_path = "dashboard/public/data/gold_reports.json"
    if not os.path.exists(report_path):
        print("No data to analyze.")
        return

    with open(report_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"🧠 Starting AI Analysis for {len(data)} items...")
    
    updated_items = 0
    for item in data:
        # Only analyze if not already analyzed
        if "analysis" not in item:
            print(f"  ✨ Analyzing: {item.get('title', 'Unknown Title')[:50]}...")
            analysis_result = analyze_video(item)
            if analysis_result:
                item["analysis"] = analysis_result
                updated_items += 1
                # Small delay to respect rate limits
                time.sleep(1)

    if updated_items > 0:
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"✅ AI Analysis complete. Updated {updated_items} items.")
    else:
        print("Everything is already up-to-date.")

if __name__ == "__main__":
    main()
