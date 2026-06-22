from rest_framework_simplejwt.tokens import RefreshToken


def issue_tokens(user):
    """LLD §3.1 — access (30 min) + refresh (7 days), role embedded as a custom claim."""
    refresh = RefreshToken.for_user(user)
    refresh['role'] = user.role
    access = refresh.access_token
    access['role'] = user.role
    return str(access), str(refresh)
