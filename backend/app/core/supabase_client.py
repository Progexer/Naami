from supabase import create_client, Client
from app.core.config import settings

# Admin client — bypasses RLS, use only in server-side logic
supabase: Client = create_client(
    settings.SUPABASE_URL,
    settings.SUPABASE_SERVICE_ROLE_KEY
)

# Anon client — respects RLS, use when acting on behalf of a user
supabase_anon: Client = create_client(
    settings.SUPABASE_URL,
    settings.SUPABASE_ANON_KEY
)


def get_supabase() -> Client:
    """Dependency injection — returns admin client."""
    return supabase


def get_user_client(access_token: str) -> Client:
    """Returns a client scoped to the authenticated user."""
    client = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
    client.auth.set_session(access_token, "")
    return client


def get_anon_client() -> Client:
    """Returns a fresh anon client for per-request auth operations."""
    return create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
