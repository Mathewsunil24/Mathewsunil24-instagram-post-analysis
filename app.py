"""
app.py
------
Flask web server for the Instagram Post Analysis frontend.
"""
from __future__ import annotations

from pathlib import Path

from flask import Flask, jsonify, render_template, request

from instagram_fetcher import fetch_post
from utils import extract_hashtags

app = Flask(__name__)
PROJECT_ROOT = Path(__file__).resolve().parent


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    body = request.get_json(silent=True) or {}
    urls_input = (body.get("urls") or "").strip()

    if not urls_input:
        return jsonify({"ok": False, "error": "No URLs provided."}), 400

    # Split URLs by newlines or commas
    urls = [url.strip() for url in urls_input.replace(',', '\n').split('\n') if url.strip()]
    # Removed limit to 10

    results = []
    for url in urls:
        result = fetch_post(url)
        if result["ok"]:
            results.append(result)
        else:
            results.append({"url": url, "error": result["error"]})

    # Aggregate stats
    total_likes = total_comments = total_hashtags = total_shares = total_reposts = 0
    avg_engagement = 0
    if results:
        total_likes = sum(r.get("likes", 0) for r in results if "likes" in r)
        total_comments = sum(r.get("comments", 0) for r in results if "comments" in r)
        total_hashtags = sum(r.get("hashtag_count", 0) for r in results if "hashtag_count" in r)
        total_shares = sum(r.get("shares_estimate", 0) for r in results if "shares_estimate" in r)
        total_reposts = sum(r.get("reposts_estimate", 0) for r in results if "reposts_estimate" in r)
        valid_engagements = [r.get("engagement_rate", 0) for r in results if "engagement_rate" in r]
        avg_engagement = sum(valid_engagements) / len(valid_engagements) if valid_engagements else 0

    return jsonify({
        "ok": True,
        "results": results,
        "summary": {
            "total_posts": len(results),
            "total_likes": total_likes,
            "total_comments": total_comments,
            "total_shares": total_shares,
            "total_reposts": total_reposts,
            "avg_engagement_rate": round(avg_engagement, 2),
            "total_hashtags": total_hashtags
        }
    })


if __name__ == "__main__":
    app.run(debug=True, port=5050)
