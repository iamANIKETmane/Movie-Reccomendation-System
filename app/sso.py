"""Authlib OAuth client registration for enterprise SSO providers.

Purpose:
    Centralize the configuration required to perform OpenID Connect login
    against the institution's identity provider.

Usage:
    from app.sso import oauth
    client = oauth.create_client("enterprise_sso")

Key Sections:
    - oauth.register: wires environment-driven client credentials and scopes.
"""
from authlib.integrations.starlette_client import OAuth
import os

oauth = OAuth()

oauth.register(
    name="enterprise_sso",
    client_id=os.getenv("SSO_CLIENT_ID"),
    client_secret=os.getenv("SSO_CLIENT_SECRET"),
    server_metadata_url=os.getenv("SSO_METADATA_URL"),  # e.g. from Okta or Azure
    client_kwargs={"scope": "openid email profile"},
)

