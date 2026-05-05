import feedparser
import urllib.request
import json
import datetime
import sys
import re

# Configuration
SOURCES = [
    "https://news.ycombinator.com/rss",
    "https://www.reddit.com/r/sysadmin/newstories.rss",
    "httpshttps://www.reddit.com/r/devops/newstories.rss"
]
SOURCES = [s.replace('httpshttps://', 'https://') for s in SOURCES]

SIGNAL_KEYWORDS = ["outage", "downtime", "broken", "failure", "down", "incident", "security breach", "vulnerability", "exploit", "compromised"]

# High-value entities we want to investigate when detected in headlines
# This "Dictionary" approach turns a random headline into a searchable Wiki subject
KNOWN_ENTITIES = [
    "GitHub", "Cloudflare", "AWS", "Amazon Web Services", "Google Cloud", 
    "Azure", "Microsoft", "GitLab", "Atlassian", "Okta", "Auth0", 
    "Stripe", "PayPal", "DigitalOcean", "Heroku", "Fastly", "Akamai"
]

def extract_investigation_subject(headline):
    """
    Heuristic to extract a searchable entity from a headline.
    1. Check against KNOWN_ENTITIES.
    2. Fallback to regex-based proper noun detection (simplified).
    """
    headline_lower = headline.lower()
    
    # Step 1: Direct Match (Highest Confidence)
    for entity in KNOWN_ENTITIES:
        if entity.lower() in headline_lower:
            return entity
            
    # Step 2: Fallback - Look for capitalized words that are not at the start of the sentence
    # (Very basic heuristic for "Proper Nouns" in a headline)
    words = headline.split()
    if len(words) > 2:
        # Look for words starting with capital letters that aren'append to the first word
        proper_nouns = [w.strip('.,!?:') for w in words[1:] if w[0].isupper() and len(w) > 2]
        if proper_nouns:
            return proper_nouns[0]

    # Step 3: Ultimate Fallback - the first 2 words
    return " ".join(words[:2]).strip('.,!?:')

def investigate_subject(subject):
    """Performs a deep-dive investigation using Wikipedia API."""
    # Clean subject for URL: remove non-alphanumeric
    clean_subject = re.sub(r'[^a-zA-Z0-9\s]', '', subject).replace(' ', '_')
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{clean_subject}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
    }
    
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                return {
                    "investigation_status": "SUCCESS",
                    "subject_context": data.get("description", "N/A"),
                    "detailed_summary": data.get("extract"),
                    "source_wiki": data.get("content_urls", {}).get("desktop", {}).get("page")
                }
            else:
                return {"investigation_status": "ERROR", "error": f"HTTP {response.status}"}
    except Exception as e:
        return {"investigation_status": "ERROR", "error": str(e)}

def run_autonomous_agent():
    """The core loop: Radar (Detect) -> Investigator (Analyze)."""
    all_intelligence = []
    print(f"--- Autonomous Intel Agent Active: {datetime.datetime.now()} ---")
    
    for url in SOURCES:
        print(f"📡 Scanning Radar Source: {url}")
        try:
            feed = feedparser.parse(
                url, 
                agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            for entry in feed.entries:
                title = entry.get('title', '')
                summary = entry.get('summary', '')
                
                # Step 1: Detection (The Radar)
                if any(kw in title.lower() or kw in summary.lower() for kw in SIGNAL_KEYWORDS):
                    print(f"⚠️  SIGNAL DETECTED: {title}")
                    
                    # Step 2: Intelligent Extraction (The Brain)
                    subject_query = extract_investigation_subject(title)
                    print(f"🔍 Entity Identified: '{subject_query}'. Triggering Investigation...")
                    
                    # Step 3: Automated Investigation (The Investigator)
                    investigation_result = investigate_subject(subject_query)
                    
                    # Step 4: Synthesis
                    all_intelligence.append({
                        "signal_detected": {
                            "source_url": entry.get('link'),
                            "headline": title,
                            "timestamp": entry.get('published', 'N/A')
                        },
                        "deep_dive_analysis": investigation_result
                    })
                    
        except Exception as e:
            print(f"❌ Error scanning {url}: {str(e)}")
            
    print(f"--- Agent Cycle Complete. Found {len(all_intelligence)} actionable intelligence reports. ---")
    
    print("---INTELLIGENCE_REPORT_BEGIN---")
    print(json.dumps(all_intelligence, indent=2))
    print("---INTELLIGENCE_REPORT_END---")

if __name__ == "__main__":
    run_autonomous_agent()
