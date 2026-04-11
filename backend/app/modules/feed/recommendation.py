"""
naami/server/app/modules/feed/recommendation.py
────────────────────────────────────────────────
Recommendation engine for:
  • Main feed posts
  • Reels
  • Events
  • Accounts to follow (users / colleges / clubs)

Strategy
────────
1. Personalised (signal-based) – for users with enough history
   Score = Σ (signal_weight × recency_decay × interaction_score)

2. Cold-start / fallback – for new users or no signal
   - Trending in the user's college
   - Globally trending

3. Mutual-follows boost – content from users/clubs followed by
   people the current user follows gets a +0.3 bump.

All queries hit Supabase (Postgres). Redis caches the final ranked
lists per user for 5 minutes to avoid hammering the DB on every
scroll page.
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Literal
from uuid import UUID

from app.core.redis_client import get_redis
from app.core.supabase_client import get_supabase

logger = logging.getLogger(__name__)

# ─── Signal weights ───────────────────────────────────────────────────────────
SIGNAL_WEIGHTS: dict[str, float] = {
    "watch_complete":  2.0,
    "like":            1.5,
    "comment":         1.8,
    "share":           2.0,
    "save":            2.0,
    "register":        3.0,
    "follow":          2.5,
    "click":           0.8,
    "view":            0.3,
}

RECENCY_HALF_LIFE_HOURS = 48  # signal halves in weight every 48 h

# ─── Cache TTLs ──────────────────────────────────────────────────────────────
CACHE_TTL_FEED   = 300   # 5 min
CACHE_TTL_REELS  = 300
CACHE_TTL_EVENTS = 120   # 2 min (more dynamic)
CACHE_TTL_FOLLOW = 600   # 10 min


# ─────────────────────────────────────────────────────────────────────────────
# Internal helpers
# ─────────────────────────────────────────────────────────────────────────────

async def _get_user_college(user_id: UUID) -> UUID | None:
    sb = get_supabase()
    res = sb.table("users").select("college_id").eq("id", str(user_id)).single().execute()
    return res.data.get("college_id") if res.data else None


async def _get_followed_ids(user_id: UUID) -> dict[str, list[str]]:
    """Return lists of followed user_ids, club_ids, college_ids."""
    sb = get_supabase()
    rows = (
        sb.table("follows")
        .select("followee_id, followee_type")
        .eq("follower_id", str(user_id))
        .execute()
        .data
        or []
    )
    result: dict[str, list[str]] = {"user": [], "club": [], "college": []}
    for r in rows:
        t = r.get("followee_type", "user")
        if t in result:
            result[t].append(r["followee_id"])
    return result


async def _get_mutual_follow_ids(user_id: UUID) -> list[str]:
    """
    Users that are followed by people the current user follows
    (2nd-degree follows — classic 'people you may know' signal).
    """
    sb = get_supabase()
    followed = await _get_followed_ids(user_id)
    if not followed["user"]:
        return []

    rows = (
        sb.table("follows")
        .select("followee_id")
        .in_("follower_id", followed["user"])
        .eq("followee_type", "user")
        .neq("followee_id", str(user_id))
        .execute()
        .data
        or []
    )
    return list({r["followee_id"] for r in rows} - set(followed["user"]))


async def _get_user_tags(user_id: UUID) -> list[str]:
    sb = get_supabase()
    rows = (
        sb.table("user_interests")
        .select("tag")
        .eq("user_id", str(user_id))
        .order("score", desc=True)
        .limit(20)
        .execute()
        .data
        or []
    )
    return [r["tag"] for r in rows]


async def _record_signal(
    user_id: UUID,
    entity_type: str,
    entity_id: UUID,
    signal_type: str,
    metadata: dict | None = None,
) -> None:
    """Persist a recommendation signal. Fire-and-forget from routes."""
    sb = get_supabase()
    weight = SIGNAL_WEIGHTS.get(signal_type, 1.0)
    sb.table("recommendation_signals").insert(
        {
            "user_id": str(user_id),
            "entity_type": entity_type,
            "entity_id": str(entity_id),
            "signal_type": signal_type,
            "weight": weight,
            "metadata": metadata,
        }
    ).execute()


# ─────────────────────────────────────────────────────────────────────────────
# 1. MAIN FEED RECOMMENDATIONS
# ─────────────────────────────────────────────────────────────────────────────

async def get_recommended_feed(
    user_id: UUID,
    limit: int = 20,
    offset: int = 0,
    college_only: bool = False,  # True → My College tab
) -> list[dict]:
    """
    Returns ranked feed posts for the user.

    Ranking factors (in order of priority):
      1. Posts from directly followed accounts
      2. Posts from mutually-followed accounts
      3. Posts matching user interest tags
      4. Trending posts in user's college
      5. Globally trending posts
    """
    cache_key = f"rec:feed:{user_id}:{college_only}:{offset}"
    redis = await get_redis()

    cached = await redis.get(cache_key)
    if cached:
        return json.loads(cached)

    sb = get_supabase()
    user_college_id = await _get_user_college(user_id)
    followed = await _get_followed_ids(user_id)
    mutual_ids = await _get_mutual_follow_ids(user_id)
    tags = await _get_user_tags(user_id)

    all_followed_user_ids = followed["user"] + mutual_ids

    # Build base query
    query = sb.table("feed_posts").select(
        "*, users!creator_id(id, name, avatar_url, college_id)"
    ).eq("is_active", True)

    if college_only and user_college_id:
        # My College Feed: only posts from users in the same college
        # or posts tagged with this college
        query = query.or_(
            f"college_id.eq.{user_college_id},"
            f"users.college_id.eq.{user_college_id}"
        )
    elif all_followed_user_ids:
        # Personalised: prioritise followed + mutual
        query = query.in_("creator_id", all_followed_user_ids)

    posts = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute().data or []

    # Scoring pass
    scored = _score_posts(posts, user_id, followed, mutual_ids, tags, user_college_id)
    ranked = sorted(scored, key=lambda x: x["_score"], reverse=True)

    # Strip internal score before returning
    for p in ranked:
        p.pop("_score", None)

    await redis.setex(cache_key, CACHE_TTL_FEED, json.dumps(ranked, default=str))
    return ranked


def _score_posts(
    posts: list[dict],
    user_id: UUID,
    followed: dict,
    mutual_ids: list[str],
    tags: list[str],
    user_college_id: str | None,
) -> list[dict]:
    for p in posts:
        score = 0.0
        creator_id = str(p.get("creator_id", ""))

        # Direct follow boost
        if creator_id in followed["user"]:
            score += 3.0

        # Mutual follow boost
        if creator_id in mutual_ids:
            score += 1.5

        # Tag match
        post_tags = p.get("tags") or []
        score += 0.5 * len(set(tags) & set(post_tags))

        # Same college
        creator_college = (p.get("users") or {}).get("college_id")
        if user_college_id and creator_college == user_college_id:
            score += 1.0

        # Engagement signal
        score += 0.01 * (p.get("likes_count") or 0)
        score += 0.02 * (p.get("comments_count") or 0)

        p["_score"] = score
    return posts


# ─────────────────────────────────────────────────────────────────────────────
# 2. REELS RECOMMENDATIONS
# ─────────────────────────────────────────────────────────────────────────────

async def get_recommended_reels(
    user_id: UUID,
    limit: int = 10,
    after_id: str | None = None,
    college_only: bool = False,
) -> list[dict]:
    """
    Infinite-scroll reel feed.

    Factors:
      - Not yet seen by this user (excludes reel_views rows)
      - Creators the user follows → +3.0
      - Matching interest tags → +0.5 per tag
      - High watch_complete rate → strong positive signal
      - Same college → +1.0
    """
    cache_key = f"rec:reels:{user_id}:{college_only}:{after_id}"
    redis = await get_redis()
    cached = await redis.get(cache_key)
    if cached:
        return json.loads(cached)

    sb = get_supabase()
    user_college_id = await _get_user_college(user_id)
    followed = await _get_followed_ids(user_id)
    tags = await _get_user_tags(user_id)

    # Get IDs of reels already seen
    seen_rows = (
        sb.table("reel_views")
        .select("reel_id")
        .eq("user_id", str(user_id))
        .execute()
        .data
        or []
    )
    seen_ids = [r["reel_id"] for r in seen_rows]

    query = (
        sb.table("reels")
        .select("*, users!creator_id(id, name, avatar_url, college_id)")
        .eq("is_active", True)
    )

    if seen_ids:
        query = query.not_.in_("id", seen_ids)

    if college_only and user_college_id:
        query = query.eq("college_id", str(user_college_id))

    if after_id:
        # cursor-based pagination
        query = query.lt("created_at", _get_reel_created_at(after_id))

    reels = query.order("created_at", desc=True).limit(limit * 3).execute().data or []

    # Score
    for r in reels:
        score = 0.0
        creator_id = str(r.get("creator_id", ""))
        if creator_id in followed["user"]:
            score += 3.0
        reel_tags = r.get("tags") or []
        score += 0.5 * len(set(tags) & set(reel_tags))
        creator_college = (r.get("users") or {}).get("college_id")
        if user_college_id and creator_college == user_college_id:
            score += 1.0
        views = r.get("views_count") or 1
        likes = r.get("likes_count") or 0
        score += min(likes / views, 1.0) * 2.0   # like-to-view ratio, capped at 2
        r["_score"] = score

    ranked = sorted(reels, key=lambda x: x["_score"], reverse=True)[:limit]
    for r in ranked:
        r.pop("_score", None)

    await redis.setex(cache_key, CACHE_TTL_REELS, json.dumps(ranked, default=str))
    return ranked


def _get_reel_created_at(reel_id: str) -> str:
    sb = get_supabase()
    res = sb.table("reels").select("created_at").eq("id", reel_id).single().execute()
    return res.data["created_at"] if res.data else "9999-12-31"


# ─────────────────────────────────────────────────────────────────────────────
# 3. EVENT RECOMMENDATIONS
# ─────────────────────────────────────────────────────────────────────────────

async def get_recommended_events(
    user_id: UUID,
    limit: int = 20,
    offset: int = 0,
    college_only: bool = False,
    # Filters
    pricing: Literal["free", "paid", "all"] = "all",
    eligibility_filter: Literal["all", "college_only"] | None = None,
    college_id: UUID | None = None,
    tag: str | None = None,
    search: str | None = None,
) -> list[dict]:
    """
    Returns events ranked by relevance + filters.

    Eligibility enforcement:
      - Events with eligibility='college_only' are shown but
        flagged as can_register=false if the user's college doesn't match.
      - The filter eligibility_filter='college_only' narrows listing
        to events from the user's own college.
    """
    cache_key = f"rec:events:{user_id}:{college_only}:{pricing}:{eligibility_filter}:{college_id}:{tag}:{search}:{offset}"
    redis = await get_redis()
    cached = await redis.get(cache_key)
    if cached:
        return json.loads(cached)

    sb = get_supabase()
    user_college_id = await _get_user_college(user_id)
    followed = await _get_followed_ids(user_id)
    tags = await _get_user_tags(user_id)

    query = (
        sb.table("events")
        .select("*, colleges!college_id(id, name, logo_url), clubs!club_id(id, name, avatar_url)")
        .eq("status", "approved")
        .gte("end_at", "now()")   # only upcoming events
    )

    # ── Filters ──────────────────────────────────────────────────────────────

    if pricing == "free":
        query = query.eq("is_paid", False)
    elif pricing == "paid":
        query = query.eq("is_paid", True)

    if college_only and user_college_id:
        # My College tab: events from user's college OR eligible to their college
        query = query.or_(
            f"college_id.eq.{user_college_id},"
            f"eligible_college_id.eq.{user_college_id}"
        )
    elif college_id:
        query = query.eq("college_id", str(college_id))

    if eligibility_filter == "college_only":
        query = query.eq("eligibility", "college_only")

    if tag:
        query = query.contains("tags", [tag])

    if search:
        query = query.ilike("title", f"%{search}%")

    events = query.order("start_at", desc=False).range(offset, offset + limit - 1).execute().data or []

    # ── Scoring + eligibility annotation ─────────────────────────────────────

    for e in events:
        score = 0.0
        event_college = str(e.get("college_id") or "")
        event_club    = str(e.get("club_id") or "")

        if event_college in followed["college"]:
            score += 2.0
        if event_club in followed["club"]:
            score += 2.0
        if user_college_id and event_college == str(user_college_id):
            score += 1.5

        event_tags = e.get("tags") or []
        score += 0.5 * len(set(tags) & set(event_tags))

        # Popularity
        score += 0.005 * (e.get("registrations_count") or 0)

        # Eligibility flag for UI
        if e.get("eligibility") == "college_only":
            e["can_register"] = (
                user_college_id is not None
                and str(user_college_id) == str(e.get("eligible_college_id"))
            )
        else:
            e["can_register"] = True

        e["_score"] = score

    ranked = sorted(events, key=lambda x: x["_score"], reverse=True)
    for e in ranked:
        e.pop("_score", None)

    await redis.setex(cache_key, CACHE_TTL_EVENTS, json.dumps(ranked, default=str))
    return ranked


# ─────────────────────────────────────────────────────────────────────────────
# 4. ACCOUNT RECOMMENDATIONS (follow suggestions)
# ─────────────────────────────────────────────────────────────────────────────

async def get_recommended_accounts(
    user_id: UUID,
    entity_type: Literal["user", "college", "club"] = "user",
    limit: int = 10,
) -> list[dict]:
    """
    Returns accounts the user should consider following.

    Algorithm:
      users   → mutual follows > same college > popular
      clubs   → clubs from user's college > popular
      colleges → same state > popular
    """
    cache_key = f"rec:accounts:{user_id}:{entity_type}"
    redis = await get_redis()
    cached = await redis.get(cache_key)
    if cached:
        return json.loads(cached)

    sb = get_supabase()
    user_college_id = await _get_user_college(user_id)
    followed = await _get_followed_ids(user_id)
    already_following = followed.get(entity_type, [])

    results: list[dict] = []

    if entity_type == "user":
        mutual_ids = await _get_mutual_follow_ids(user_id)
        candidates = [uid for uid in mutual_ids if uid not in already_following][:limit * 2]

        if candidates:
            rows = (
                sb.table("users")
                .select("id, name, avatar_url, college_id, followers_count")
                .in_("id", candidates)
                .limit(limit)
                .execute()
                .data
                or []
            )
            results = sorted(rows, key=lambda x: x.get("followers_count") or 0, reverse=True)

        # Backfill with popular users from same college
        if len(results) < limit and user_college_id:
            extra = (
                sb.table("users")
                .select("id, name, avatar_url, college_id, followers_count")
                .eq("college_id", str(user_college_id))
                .neq("id", str(user_id))
                .not_.in_("id", already_following + [r["id"] for r in results])
                .order("followers_count", desc=True)
                .limit(limit - len(results))
                .execute()
                .data
                or []
            )
            results += extra

    elif entity_type == "club":
        query = sb.table("clubs").select("id, name, avatar_url, category, followers_count, college_id")
        if user_college_id:
            query = query.eq("college_id", str(user_college_id))
        if already_following:
            query = query.not_.in_("id", already_following)
        results = query.order("followers_count", desc=True).limit(limit).execute().data or []

    elif entity_type == "college":
        query = sb.table("colleges").select("id, name, logo_url, city, state, followers_count")
        if already_following:
            query = query.not_.in_("id", already_following)
        # Prioritise colleges in same state
        user_state = await _get_user_state(user_id)
        if user_state:
            same_state = (
                query.eq("state", user_state)
                .order("followers_count", desc=True)
                .limit(limit)
                .execute()
                .data
                or []
            )
            results = same_state

        if len(results) < limit:
            extra = (
                sb.table("colleges")
                .select("id, name, logo_url, city, state, followers_count")
                .not_.in_("id", already_following + [r["id"] for r in results])
                .order("followers_count", desc=True)
                .limit(limit - len(results))
                .execute()
                .data
                or []
            )
            results += extra

    await redis.setex(cache_key, CACHE_TTL_FOLLOW, json.dumps(results, default=str))
    return results


async def _get_user_state(user_id: UUID) -> str | None:
    sb = get_supabase()
    res = (
        sb.table("users")
        .select("colleges!college_id(state)")
        .eq("id", str(user_id))
        .single()
        .execute()
    )
    if res.data and res.data.get("colleges"):
        return res.data["colleges"].get("state")
    return None


# ─────────────────────────────────────────────────────────────────────────────
# 5. MY COLLEGE FEED (combined posts + events from user's college)
# ─────────────────────────────────────────────────────────────────────────────

async def get_my_college_feed(
    user_id: UUID,
    limit: int = 20,
    offset: int = 0,
) -> dict:
    """
    Returns a unified college-scoped feed with:
      - posts from the user's college
      - upcoming events of the user's college
      - clubs of the user's college
    """
    user_college_id = await _get_user_college(user_id)
    if not user_college_id:
        return {"posts": [], "events": [], "clubs": [], "college": None}

    sb = get_supabase()

    college_info, posts, events, clubs = await asyncio.gather(
        _fetch_college_info(user_college_id, sb),
        _fetch_college_posts(user_college_id, user_id, limit, offset, sb),
        get_recommended_events(
            user_id=user_id,
            limit=10,
            college_only=True,
        ),
        _fetch_college_clubs(user_college_id, sb),
    )

    return {
        "college": college_info,
        "posts": posts,
        "events": events[:5],
        "clubs": clubs,
    }


async def _fetch_college_info(college_id, sb) -> dict | None:
    res = (
        sb.table("colleges")
        .select("id, name, logo_url, city, state, followers_count, bio")
        .eq("id", str(college_id))
        .single()
        .execute()
    )
    return res.data


async def _fetch_college_posts(college_id, user_id, limit, offset, sb) -> list[dict]:
    res = (
        sb.table("feed_posts")
        .select("*, users!creator_id(id, name, avatar_url)")
        .eq("college_id", str(college_id))
        .eq("is_active", True)
        .order("created_at", desc=True)
        .range(offset, offset + limit - 1)
        .execute()
    )
    return res.data or []


async def _fetch_college_clubs(college_id, sb) -> list[dict]:
    res = (
        sb.table("clubs")
        .select("id, name, avatar_url, category, followers_count")
        .eq("college_id", str(college_id))
        .order("followers_count", desc=True)
        .limit(10)
        .execute()
    )
    return res.data or []


# ─────────────────────────────────────────────────────────────────────────────
# Public helper — called from routes to record signals
# ─────────────────────────────────────────────────────────────────────────────

async def record_signal(
    user_id: UUID,
    entity_type: str,
    entity_id: UUID,
    signal_type: str,
    metadata: dict | None = None,
) -> None:
    """Thin public wrapper so routes don't import _record_signal directly."""
    try:
        await _record_signal(user_id, entity_type, entity_id, signal_type, metadata)
    except Exception as exc:
        logger.warning("Failed to record signal: %s", exc)
