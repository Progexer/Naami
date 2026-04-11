from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class FeedPost(BaseModel):
    id: str
    author_id: str
    author_name: str
    author_avatar: Optional[str] = None
    event_id: Optional[str] = None
    club_id: Optional[str] = None
    college_id: Optional[str] = None
    content: str
    media_urls: List[str] = []
    likes_count: int = 0
    is_liked: bool = False
    is_saved: bool = False
    created_at: Optional[datetime] = None


class CreatePostRequest(BaseModel):
    content: str
    event_id: Optional[str] = None
    club_id: Optional[str] = None
    media_urls: List[str] = []


# ── Extended Post Model for Home Page ────────────────────────────────
class PostAuthor(BaseModel):
    id: str
    name: str
    username: str
    profile_photo: Optional[str] = None
    college: Optional[str] = None
    club: Optional[str] = None


class PostEvent(BaseModel):
    id: str
    title: str
    location: str
    category: str
    attendee_count: int


class Mention(BaseModel):
    user_id: str
    username: str


class ExtendedFeedPost(BaseModel):
    id: str
    author: PostAuthor
    content: str
    images: List[str] = []
    
    # Event details
    event: Optional[PostEvent] = None
    
    # Tags
    mentions: List[Mention] = []
    hashtags: List[str] = []
    
    # Engagement
    likes_count: int = 0
    comments_count: int = 0
    
    # User state
    is_liked: bool = False
    is_saved: bool = False
    
    created_at: datetime


# ── Post Comment Model ───────────────────────────────────────────────
class PostComment(BaseModel):
    id: str
    post_id: str
    user_id: str
    username: str
    user_photo: Optional[str] = None
    text: str
    mentions: List[Mention] = []
    likes_count: int = 0
    is_liked: bool = False
    created_at: datetime


class CreateCommentRequest(BaseModel):
    text: str
    mentions: List[Mention] = []


class CommentThread(BaseModel):
    comments: List[PostComment]
    total: int


# ── Highlight Feed Model ────────────────────────────────────────────
class HighlightStory(BaseModel):
    id: str
    image_url: str
    caption: Optional[str] = None
    duration: int  # seconds display time
    created_at: datetime


class HighlightUser(BaseModel):
    id: str
    name: str
    username: str
    profile_photo: Optional[str] = None
    is_seen: bool


class HighlightFeed(BaseModel):
    user: HighlightUser
    stories: List[HighlightStory]


class CreateHighlightRequest(BaseModel):
    image_url: str
    caption: Optional[str] = None
    duration: int = 24  # hours
