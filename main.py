from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp
import os

app = Flask(__name__)
CORS(app)

@app.route('/api/download', methods=['POST'])
def download_video():
    data = request.json
    url = data.get('url')

    if not url or "tiktok.com" not in url:
        return jsonify({'error': 'Invalid TikTok URL'}), 400

    try:
        ydl_opts = {
            'quiet': True,
            'skip_download': True,
            'forcejson': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            formats = info.get('formats', [])
            
            video = max(
                [f for f in formats if f['ext'] == 'mp4'],
                key=lambda x: x.get('height', 0),
                default=None
            )

            audio = next(
                (f for f in formats if f.get('acodec') != 'none' and f.get('vcodec') == 'none'),
                None
            )

            return jsonify({
                'title': info.get('title'),
                'thumbnail': info.get('thumbnail'),
                'video_url': video['url'] if video else None,
                'audio_url': audio['url'] if audio else None
            })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ✅ This makes it work on Render:
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
