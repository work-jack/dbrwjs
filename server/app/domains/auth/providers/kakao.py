import httpx

from app.config import settings


KAKAO_TOKEN_URL = "https://kauth.kakao.com/oauth/token"
KAKAO_USER_INFO_URL = "https://kapi.kakao.com/v2/user/me"


async def exchange_code(code: str, redirect_uri: str) -> str:
    """Exchange authorization code for access token from Kakao."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            KAKAO_TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "client_id": settings.KAKAO_CLIENT_ID,
                "client_secret": settings.KAKAO_CLIENT_SECRET,
                "redirect_uri": redirect_uri,
                "code": code,
            },
        )
        if response.status_code != 200:
            raise Exception(f"Kakao token exchange failed: {response.text}")
        data = response.json()
        return data["access_token"]


async def get_user_info(access_token: str) -> dict:
    """Get user profile from Kakao using access token."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            KAKAO_USER_INFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if response.status_code != 200:
            raise Exception(f"Kakao user info failed: {response.text}")

        data = response.json()
        kakao_account = data.get("kakao_account", {})
        profile = kakao_account.get("profile", {})

        return {
            "id": str(data["id"]),
            "nickname": profile.get("nickname", f"user_{data['id']}"),
            "email": kakao_account.get("email"),
            "profile_image": profile.get("profile_image_url"),
        }
