import os
import socket
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # 應用程式基本設定
    APP_NAME: str = "DevOps FastAPI 監控面板"
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    ENV: str = os.getenv("ENV", "development")
    
    # GKE / K8s 的 Pod 狀態元數據 (Metadata)
    # 這些欄位將透過 K8s Downward API 動態注入
    HOSTNAME: str = socket.gethostname()
    POD_IP: str = os.getenv("POD_IP", "127.0.0.1")
    NODE_NAME: str = os.getenv("NODE_NAME", "unknown-node")
    NAMESPACE: str = os.getenv("NAMESPACE", "default")

    # GitHub Webhook 設定
    # 若在環境變數配置了此 Secret，Webhook 就會啟動安全比對
    GITHUB_WEBHOOK_SECRET: str = os.getenv("GITHUB_WEBHOOK_SECRET", "")
    # VM 上自動更新的 Bash 腳本路徑
    UPDATE_SCRIPT_PATH: str = os.getenv("UPDATE_SCRIPT_PATH", "./scripts/update.sh")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
