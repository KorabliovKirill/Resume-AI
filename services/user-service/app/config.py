from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL
from dotenv import find_dotenv
import base64


class AppBaseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=find_dotenv(),
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True
    )


class UserSettings(AppBaseSettings):
    db_host: str = Field(alias="USER_DB_HOST")
    db_port: int = Field(alias="USER_DB_PORT")
    db_name: str = Field(alias="USER_DB_NAME")
    db_user: str = Field(alias="USER_DB_USER")
    db_password: str = Field(alias="USER_DB_PASSWORD")

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name
        )


class JWTSettings(AppBaseSettings):
    jwt_private_key: str = Field(alias="JWT_PRIVATE_KEY_BASE64")
    jwt_public_key: str = Field(alias="JWT_PUBLIC_KEY_BASE64")

    @property
    def private_key(self) -> str:
        return base64.b64decode(self.jwt_private_key).decode("utf-8")
    
    @property
    def public_key(self) -> str:
        return base64.b64decode(self.jwt_public_key).decode("utf-8")


user_settings = UserSettings()
jwt_settings = JWTSettings()