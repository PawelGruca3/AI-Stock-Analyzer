from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "ai-service"
    host: str = "0.0.0.0"
    port: int = 8001

    # ML model
    model_path: str = "models/lstm_price_predictor.pt"
    models_dir: str = "models/experiments"
    device: str = "cpu"
    default_lookback: int = 30
    shap_background_samples: int = 32


settings = Settings()

