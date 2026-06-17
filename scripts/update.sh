#!/bin/bash

# 當任何指令失敗時（回傳非零），立即中斷腳本執行
set -e

# 定義日誌輸出格式的函式
log() {
    echo -e "\033[1;34m[$(date +'%Y-%m-%dT%H:%M:%S%z')] $1\033[0m"
}

log "=== GitHub Webhook 自動更新指令稿已啟動 ==="

# VM 上的專案根目錄路徑（請根據您的 VM 實際路徑作微調）
REPO_DIR="/home/test/devops-demo"

# 切換至專案目錄
if [ -d "$REPO_DIR" ]; then
    cd "$REPO_DIR"
    log "已成功切換至專案目錄: $REPO_DIR"
else
    log "錯誤：找不到目錄 $REPO_DIR，請檢查路徑設定。"
    exit 1
fi

# 1. 向 GitHub 遠端儲存庫拉取最新異動
log "正在從 GitHub 取得最新代碼資訊..."
git fetch origin

# 2. 取得當前分支名稱（例如 main 或 master），並進行強制重設，避免 merge conflict 衝突
CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)
log "當前專案分支為：$CURRENT_BRANCH"

log "正在將本地代碼強制重設至 origin/$CURRENT_BRANCH 狀態..."
git reset --hard "origin/$CURRENT_BRANCH"

# 3. 重建並重啟服務
if [ -f "docker-compose.yml" ]; then
    log "偵測到 docker-compose.yml，正在透過 Docker Compose 重建並重啟容器..."
    
    # 執行重編譯與背景重啟
    docker compose up -d --build
    
    log "Docker Compose 容器已成功重置且更新完成。"
    
elif systemctl is-active --quiet fastapi.service; then
    log "偵測到活動中的 Systemd 服務 (fastapi.service)，正在執行服務重啟..."
    
    # 若有 Python 虛擬環境，可先更新套件
    if [ -d "venv" ]; then
        source venv/bin/activate
        pip install -r requirements.txt
    fi
    
    sudo systemctl restart fastapi.service
    log "fastapi.service 已順利重啟。"
else
    log "提醒：未偵測到運作中的 docker-compose 或 fastapi.service 系統服務。"
    log "代碼已成功更新，若您是手動運行服務，請手動重啟進程。"
fi

log "=== Webhook 自動更新完成 ==="
