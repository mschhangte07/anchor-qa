import tomllib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel


# ============================================================
# App Configuration Models
# ============================================================
class AppNameSettings(BaseModel):
    app_name: str

class MailSettings(BaseModel):
    mail_provider: Literal["sendgrid", "smtp", "console"]
    default_sender: str

class VerificationSettings(BaseModel):
    code_ttl_minutes: int
    daily_request_limit: int
    password_reset_code_ttl_minutes: int
    password_reset_daily_request_limit: int

class SecuritySettings(BaseModel):
    verification: VerificationSettings

class TomlConfigModel(BaseModel):
    app: AppNameSettings
    mail: MailSettings
    security: SecuritySettings

ROOT_DIR = Path(__file__).parent.parent.parent
TOML_FILE_PATH = ROOT_DIR / "anchorqa.toml"

def load_toml_file() -> TomlConfigModel:
    try:
        with open(TOML_FILE_PATH, "rb") as f:
            raw_dict = tomllib.load(f)
            return TomlConfigModel(**raw_dict)
    except FileNotFoundError as e:
        raise RuntimeError(f"File {TOML_FILE_PATH} not found.") from e
    except Exception as e:
        raise RuntimeError(f"Failed to parse anchorqa.toml: {e}") from e

app_config = load_toml_file()


