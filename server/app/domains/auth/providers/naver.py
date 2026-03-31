import httpx

from app.config import settings


NAVER_TOKEN_URL = "https://nid.naver.com/oauth2.0/token"
NAVER_USER_INFO_URL = "https://openapi.naver.com/v1/nid/me"


async def exchange_code(code: str, state: str, redirect_uri: str) -> str:
    """Exchange authorization code for access token from Naver."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            NAVER_TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "client_id": settings.NAVER_CLIENT_ID,
                "client_secret": settings.NAVER_CLIENT_SECRET,
                "redirect_uri": redirect_uri,
                "code": code,
                "state": state,
            },
        )
        if response.status_code != 200:
            raise Exception(f"Naver token exchange failed: {response.text}")
        data = response.json()
        if "access_token" not in data:
            raise Exception(f"Naver token exchange failed: {data}")
        return data["access_token"]


async def get_user_info(access_token: str) -> dict:
    """Get user profile from Naver using access token."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            NAVER_USER_INFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if response.status_code != 200:
            raise Exception(f"Naver user info failed: {response.text}")

        data = response.json()
        profile = data.get("response", {})

        return {
            "id": profile.get("id", ""),
            "nickname": profile.get("nickname", profile.get("name", f"user_{profile.get('id', 'unknown')}")),
            "email": profile.get("email"),
            "profile_image": profile.get("profile_image"),
        }
