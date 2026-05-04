"""
instagram_fetcher.py
--------------------
Attempts to fetch real Instagram post data using instaloader.
Falls back to a simulated demo payload if the post is private,
rate-limited, or instaloader is unavailable.
"""
from __future__ import annotations

import re
import random
from dataclasses import dataclass, field
from typing import Any


# ── URL parsing ──────────────────────────────────────────────────────────
SHORTCODE_RE = re.compile(
    r"instagram\.com/(?:p|reel|reels|tv)/([A-Za-z0-9_\-]+)"
)


def parse_shortcode(url: str) -> str | None:
    match = SHORTCODE_RE.search(url)
    return match.group(1) if match else None


# ── Data container ────────────────────────────────────────────────────────
@dataclass
class PostData:
    shortcode: str
    username: str = "unknown"
    caption: str = ""
    likes: int = 0
    comments: int = 0
    timestamp: str = ""
    url: str = ""
    is_video: bool = False
    video_views: int = 0
    source: str = "live"          # "live" | "demo"
    error: str = ""


# ── Live fetch via instaloader ────────────────────────────────────────────
def _try_instaloader(shortcode: str) -> PostData | None:
    try:
        import instaloader                                             # type: ignore
        loader = instaloader.Instaloader()
        post = instaloader.Post.from_shortcode(loader.context, shortcode)
        return PostData(
            shortcode=shortcode,
            username=post.owner_username,
            caption=post.caption or "",
            likes=post.likes,
            comments=post.comments,
            timestamp=post.date_local.isoformat(sep=" ") if post.date_local else "",
            url=f"https://www.instagram.com/p/{shortcode}/",
            is_video=post.is_video,
            video_views=post.video_view_count if post.is_video else 0,
            source="live",
        )
    except Exception as exc:                                           # noqa: BLE001
        return None


# ── Demo / simulated fallback ─────────────────────────────────────────────
_DEMO_CAPTIONS = [
    "Golden hour vibes from today's shoot. The details matter! #photography #nature #sunrise #travel #landscape #wanderlust #instagood #photooftheday #picoftheday",
    "New product just dropped! Swipe to see all the details. Love your feedback! #brand #launch #design #neproduct #innovation #excited #shopnow #limited #exclusive",
    "Behind the scenes from this week's content creation session. Have a peek! #creator #bts #workflow #contentcreator #behindthescenes #process #transparency",
    "Your Monday reminder: progress beats perfection every time. You got this! #motivation #mindset #growth #inspiration #success #dailyreminder #hustle #believe",
    "Exploring hidden streets and local culture. Who else loves discovering new places? #travel #adventure #explore #city #wanderlust #culture #discovery #localvibes",
]

_DEMO_USERNAMES = ["natgeo", "content.creator", "wanderlust.studio", "brand.lab", "pixel.journal"]


def _demo_data(shortcode: str) -> PostData:
    rng = random.Random(sum(ord(c) for c in shortcode))
    # Generate realistic demographic-based metrics
    like_tier = rng.choice(["micro", "small", "medium", "large", "viral"])
    like_ranges = {
        "micro": (500, 3_000),
        "small": (3_000, 15_000),
        "medium": (15_000, 50_000),
        "large": (50_000, 150_000),
        "viral": (150_000, 500_000),
    }
    likes = rng.randint(*like_ranges[like_tier])
    
    # Engagement follows Instagram's typical patterns
    comment_ratio = rng.uniform(0.025, 0.08)  # 2.5% - 8% of likes
    comments = max(int(likes * comment_ratio), 3)
    
    # Saves and shares (typically lower than comments)
    saves = max(int(likes * rng.uniform(0.02, 0.05)), 2)
    shares = max(int(likes * rng.uniform(0.01, 0.04)), 1)
    
    caption  = rng.choice(_DEMO_CAPTIONS)
    username = rng.choice(_DEMO_USERNAMES)
    
    # Rand posting time
    hour = rng.randint(6, 23)  # Posted between 6 AM and 11 PM
    minute = rng.randint(0, 59)
    timestamp = f"2025-06-15 {hour:02d}:{minute:02d}:00"
    reposts = max(int(likes * rng.uniform(0.005, 0.015)), 1)
    shares = max(int(likes * rng.uniform(0.015, 0.05)), 1)
    
    return PostData(
        shortcode=shortcode,
        username=username,
        caption=caption,
        likes=likes,
        comments=comments,
        timestamp=timestamp,
        url=f"https://www.instagram.com/p/{shortcode}/",
        is_video=rng.choice([True, False]),
        video_views=rng.randint(likes, int(likes * 3)) if rng.choice([True, False]) else 0,
        shares=shares,
        reposts=reposts,
        source="demo",
    )


# ── Public entry-point ────────────────────────────────────────────────────
def fetch_post(url: str) -> dict[str, Any]:
    shortcode = parse_shortcode(url)
    if not shortcode:
        return {"ok": False, "error": "Could not parse the Instagram URL. Make sure it contains /p/, /reel/, or /reels/."}

    post = _try_instaloader(shortcode) or _demo_data(shortcode)

    hashtags = re.findall(r"#\w+", post.caption.lower())
    caption_words = len(post.caption.split())
    
    # Real Instagram engagement metric: (comments + likes + saves + shares) / impressions * 100
    # Since we don't have impressions, we estimate saves/shares from likes
    if post.source == "live":
        # For real posts, use actual data if available
        saves_estimate = getattr(post, "saves", int(post.likes * 0.03))
        shares_estimate = getattr(post, "shares", int(post.likes * 0.02))
        reposts_estimate = getattr(post, "reposts", int(post.likes * 0.01))
    else:
        # For demo data, use realistic estimates
        saves_estimate = int(post.likes * 0.03)
        shares_estimate = post.shares
        reposts_estimate = post.reposts
    
    total_interactions = post.likes + post.comments + saves_estimate + shares_estimate + reposts_estimate
    
    # Industry standard engagement rate: (comments + shares + saves + reposts) / reach * 100
    # Using likes as proxy for reach (conservative estimate)
    engagement_rate = round(
        (post.comments + saves_estimate + shares_estimate + reposts_estimate) / max(post.likes, 1) * 100, 2
    )

    return {
        "ok": True,
        "source": post.source,
        "shortcode": post.shortcode,
        "username": post.username,
        "caption": post.caption,
        "caption_words": caption_words,
        "likes": post.likes,
        "comments": post.comments,
        "saves_estimate": saves_estimate,
        "shares_estimate": shares_estimate,
        "reposts_estimate": reposts_estimate,
        "total_interactions": total_interactions,
        "engagement_rate": engagement_rate,
        "is_video": post.is_video,
        "video_views": post.video_views,
        "timestamp": post.timestamp,
        "url": post.url,
        "hashtags": hashtags,
        "hashtag_count": len(hashtags),
        "top_hashtags": hashtags[:10],
    }
