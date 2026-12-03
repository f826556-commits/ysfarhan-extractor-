from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp

app = FastAPI()

# क्रॉस-ओरिजिन रिक्वेस्ट की अनुमति (ताकि आपकी वेबसाइट डेटा फेच कर सके)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# YouTube बॉट डिटेक्शन बायपास सेटिंग्स
YT_OPTIONS = {
    'quiet': True,
    'skip_download': True,
    'no_warnings': True,
    'extractor_args': {
        'youtube': {
            'player_client': ['android', 'ios'],
            'skip': ['webpage', 'configs']
        }
    },
    'http_headers': {
        'User-Agent': 'com.google.android.youtube/19.09.37 (Linux; U; Android 14) gzip'
    }
}

@app.get("/")
def home():
    return {"status": "active", "service": "YSFarhan⚡ Extractor API"}

# 1. सर्च एंडपॉइंट
@app.get("/search")
def search(q: str = Query(...), limit: int = 15):
    opts = {
        **YT_OPTIONS,
        'extract_flat': True,
        'default_search': f'ytsearch{limit}'
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        try:
            info = ydl.extract_info(q, download=False)
            results = []
            if 'entries' in info:
                for item in info['entries']:
                    if not item:
                        continue
                    results.append({
                        "id": item.get("id"),
                        "title": item.get("title"),
                        "uploader": item.get("uploader", "Unknown"),
                        "thumbnail": item.get("thumbnail") or f"https://i.ytimg.com/vi/{item.get('id')}/hqdefault.jpg",
                        "duration": item.get("duration", 0)
                    })
            return {"status": "success", "results": results}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

# 2. डायरेक्ट मीडिया लिंक एक्सट्रैक्टर
@app.get("/extract")
def extract(v: str = Query(...)):
    url = f"https://www.youtube.com/watch?v={v}"
    opts = {
        **YT_OPTIONS,
        'format': 'best[ext=mp4]/best'
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            return {
                "status": "success",
                "id": v,
                "title": info.get("title"),
                "thumbnail": info.get("thumbnail"),
                "duration": info.get("duration"),
                "stream_url": info.get("url")
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
          
