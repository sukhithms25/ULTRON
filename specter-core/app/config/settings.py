from pydantic import BaseModel, Field
import os

class ModelSettings(BaseModel):
    default_model: str = Field(default="qwen2.5-coder:7b")
    coder_model: str = Field(default="deepseek-coder")
    general_model: str = Field(default="llama3")

class DatabaseSettings(BaseModel):
    url: str = Field(default="postgresql://postgres:postgres@localhost:5432/specter")
    redis_url: str = Field(default="redis://localhost:6379/0")

class VoiceSettings(BaseModel):
    provider: str = Field(default="whisper")
    enabled: bool = Field(default=False)

class VisionSettings(BaseModel):
    provider: str = Field(default="llava")
    enabled: bool = Field(default=False)

class PermissionSettings(BaseModel):
    require_approval: bool = Field(default=True)
    sandbox_mode: bool = Field(default=True)

class Settings(BaseModel):
    profile: str = Field(default="development")
    models: ModelSettings = Field(default_factory=ModelSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    voice: VoiceSettings = Field(default_factory=VoiceSettings)
    vision: VisionSettings = Field(default_factory=VisionSettings)
    permissions: PermissionSettings = Field(default_factory=PermissionSettings)
    logging_level: str = Field(default="INFO")
    developer_mode: bool = Field(default=True)
    debug_mode: bool = Field(default=False)

    def apply_profile(self) -> None:
        """
        Dynamically applies parameters based on active profile.
        """
        profile = self.profile.lower()
        if profile == "development":
            self.developer_mode = True
            self.debug_mode = True
            self.permissions.require_approval = False
            self.logging_level = "DEBUG"
        elif profile == "testing":
            self.developer_mode = True
            self.debug_mode = False
            self.permissions.require_approval = False
            self.database.url = "sqlite:///:memory:"
        elif profile == "production":
            self.developer_mode = False
            self.debug_mode = False
            self.permissions.require_approval = True
        elif profile == "offline":
            self.developer_mode = False
            self.debug_mode = False
            self.permissions.require_approval = True
        elif profile == "safe_mode":
            self.developer_mode = False
            self.debug_mode = False
            self.permissions.require_approval = True
            self.permissions.sandbox_mode = True

# Global singleton Settings
settings = Settings()
settings.apply_profile()
