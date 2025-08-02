from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)  # 🔥 This enables CORS for all routes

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
            
            # Best video
            video_format = max(
                [f for f in formats if f['ext'] == 'mp4'],
                key=lambda x: x.get('height', 0),
                default=None
            )

            # Best audio
            audio_format = next(
                (f for f in formats if f.get('acodec') != 'none' and f.get('vcodec') == 'none'),
                None
            )

            return jsonify({
                'title': info.get('title'),
                'thumbnail': info.get('thumbnail'),
                'video_url': video_format['url'] if video_format else None,
                'audio_url': audio_format['url'] if audio_format else None
            })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=8000)
