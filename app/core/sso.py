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
