"""Fetch new YouTube review videos into latest.json. Runs daily; needs YOUTUBE_API_KEY."""
import datetime as dt, html, json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path

# Change these to steer what gets picked up. Each uses one search a day.
SEARCHES = {
    "Home appliances": ["air fryer review", "robot vacuum review", "coffee machine review",
                        "home appliance review"],
    "Fun gadgets": ["fun gadgets review", "cool tech gadget review", "smart home gadget review"],
}
PER_CATEGORY = 3        # new videos added per category each day
KEEP_DAYS = 29          # older entries are dropped (YouTube limits how long data is kept)
BLOCKED_CHANNELS = []   # channel names you never want to show
OUT = Path(__file__).with_name("latest.json")

def search(query, key, since):
    params = {"part": "snippet", "q": query, "type": "video", "maxResults": 10,
              "videoEmbeddable": "true", "videoDuration": "medium", "safeSearch": "strict",
              "regionCode": "GB", "relevanceLanguage": "en", "publishedAfter": since, "key": key}
    url = "https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)["items"]

def wanted(title):
    """Single-product reviews in English: no top-10 lists, no other alphabets."""
    letters = [c for c in title if c.isalpha()]
    english = letters and sum(c.isascii() for c in letters) / len(letters) > 0.9
    roundup = re.search(r"(?i)\b(top|best)\s+\d+|\b\d+\s+(\w+\s+){0,3}(gadgets|devices|appliances)\b", title)
    off_topic = re.search(r"(?i)\b(tamil|hindi|telugu|urdu|toys?|kids|dolls?|asmr)\b", title)
    return bool(english) and not off_topic and not roundup and "review" in title.lower()

def product_guess(title):
    """Rough product name from a video title, used for the Amazon search link."""
    parts = re.split(r"[|:(\[!?]| - | – ", title)
    t = next((x for x in parts if re.search(r"(?i)\breview", x) and len(x.split()) > 1), parts[0])
    t = re.sub(r"(?i)\b(review(ed)?|unboxing|honest|full|test(ed)?|i tried|worth it)\b", "", t)
    return " ".join(t.split()) or title

def build(old, key, today, fetch=search):
    cutoff = (today - dt.timedelta(days=KEEP_DAYS)).isoformat()
    kept = [v for v in old if v["added"] > cutoff]
    seen = {v["youtube"] for v in kept}
    since = (today - dt.timedelta(days=14)).isoformat() + "T00:00:00Z"
    new = []
    for category, queries in SEARCHES.items():
        results = [fetch(q, key, since) for q in queries]
        # take the first result of each search, then the second, and so on
        mixed = [r[i] for i in range(10) for r in results if i < len(r)]
        count = 0
        for item in mixed:
            vid, s = item["id"]["videoId"], item["snippet"]
            title, channel = html.unescape(s["title"]), html.unescape(s["channelTitle"])
            if count == PER_CATEGORY or vid in seen or channel in BLOCKED_CHANNELS:
                continue
            if not wanted(title):
                continue
            new.append({"youtube": vid, "title": title, "creator": channel, "category": category,
                        "product": product_guess(title), "added": today.isoformat()})
            seen.add(vid)
            count += 1
    return new + kept

if __name__ == "__main__":
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Set YOUTUBE_API_KEY first.")
    old = json.loads(OUT.read_text()) if OUT.exists() else []
    try:
        videos = build(old, key, dt.date.today())
    except urllib.error.HTTPError as e:
        sys.exit(f"YouTube refused the request: HTTP {e.code}. Check the key and quota.")
    OUT.write_text(json.dumps(videos, indent=1))
    print(len(videos), "videos saved")
