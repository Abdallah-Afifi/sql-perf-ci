import base64
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "SQL Performance CI"
    GITHUB_APP_ID: str = ""
    GITHUB_PRIVATE_KEY_BASE64: str = ""
    GITHUB_WEBHOOK_SECRET: str = ""
    REDIS_URL: str = "redis://localhost:6379/0"
    
    @property
    def github_private_key_bytes(self) -> bytes:
        """
        Decodes the base64 encoded private key.
        """
        if not self.GITHUB_PRIVATE_KEY_BASE64:
            return b""
        return base64.b64decode(self.GITHUB_PRIVATE_KEY_BASE64)

    class Config:
        env_file = ".env"

settings = Settings()
