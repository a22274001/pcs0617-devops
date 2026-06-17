# FastAPI + Nginx 雲端原生 DevOps 範例專案 (GKE & VM Webhook 實戰)

這是一個特別為 **DevOps 實戰展示** 設計的生產級專案範本。結合了 **Python (FastAPI)**、**Nginx 反向代理**、**Docker / Docker Compose** 與 **Google Kubernetes Engine (GKE)** 部署架構。

本專案支援兩大核心 DevOps 情境：
1. **虛擬主機 (VM) 持續部署 (CD)**：透過安全驗證 (HMAC-SHA256) 的 **GitHub Webhook**，在推送代碼時自動在 VM 上拉取最新 code 並重啟服務。
2. **Kubernetes (GKE) 彈性調度**：透過無條件健康檢查 `/healthz` 整合 K8s 探針，並以 `/status` 配合精美的繁體中文首頁網頁，展示**多副本流量負載平衡**與**零停機滾動更新**。

---

## 📂 專案結構說明

```text
devops-demo/
├── app/                  # FastAPI 應用程式源碼
│   ├── config.py         # 設定檔（處理環境變數與 K8s 元數據）
│   └── main.py           # 路由入口（健康檢查、狀態顯示、Webhook 驗證、中文面板）
├── k8s/                  # Kubernetes 部署清單
│   ├── deployment.yaml   # 3 副本部署、Downward API、liveness/readiness 探針
│   └── service.yaml      # GCP 外網負載平衡服務 (LoadBalancer)
├── nginx/                # Nginx 設定檔目錄
│   └── nginx.conf        # Nginx 生產級反向代理設定
├── scripts/              # 腳本目錄
│   └── update.sh         # VM 上自動 git pull 且重啟服務的 Bash 指令稿
├── .gitignore            # Git 忽略設定
├── Dockerfile            # 多階段安全、輕量化建置 Dockerfile
├── docker-compose.yml    # VM 或本地快速一鍵聯調測試環境
└── requirements.txt      # Python 依賴套件定義檔
```

---

## 🚀 第一部分：本地一鍵開發聯調 (Docker Compose)

在本地或 VM 上，您可以直接使用 Docker Compose 啟動整合了 Nginx 與 FastAPI 的雙容器架構：

```bash
# 建置並啟動所有容器（背景執行）
docker compose up -d --build
```

* **反向代理入口 (Nginx)**：[http://localhost](http://localhost)（透過 80 埠存取，背後會代理至 FastAPI）
* **中文首頁監控面板**：存取 [http://localhost](http://localhost) 可看見動態毛玻璃效果的管理介面。
* **FastAPI 原始埠**：[http://localhost:8000](http://localhost:8000)
* **API 自動文件 (Swagger)**：[http://localhost/docs](http://localhost/docs)

---

## ⚡ 第二部分：VM 自動更新與 GitHub Webhook 對接

本專案實作了高效且安全的 `/webhook` 路由，當 GitHub 收到 Push 事件時會向 VM 發送 POST 請求，觸發 VM 自動拉取代碼並更新。

### 核心運作邏輯：
1. **非同步執行**：由於拉取程式碼與重建可能耗時，FastAPI 驗證通過後會將部署交給 `BackgroundTasks`，然後**立刻回傳 200 給 GitHub**，保證 GitHub 不會因為連線逾時而報錯。
2. **安全驗證**：利用 HMAC-SHA256 演算法比對 GitHub header 中的安全簽章，防止外人隨意調用您的更新路由。

### VM 實戰配置步驟：

1. **在您的 VM 上複製專案**：
   ```bash
   cd /home/test
   git clone <您的GitHub專案網址> devops-demo
   cd devops-demo
   ```
2. **設定環境變數密鑰**：
   在 `docker-compose.yml` 中，修改您專屬的安全密鑰：
   ```yaml
   - GITHUB_WEBHOOK_SECRET=your_super_secret_key_here
   ```
3. **啟動本機服務**：
   ```bash
   docker compose up -d
   ```
4. **於 GitHub 設定 Webhook**：
   * 進入您的 GitHub 儲存庫 -> **Settings** -> **Webhooks** -> **Add webhook**。
   * **Payload URL**：`http://<您的VM實體IP位址>/webhook`
   * **Content type**：`application/json`
   * **Secret**：填入您在步驟二設定的 `your_super_secret_key_here`。
   * **Which events**：勾選 `Just the push event`。
   * 點選 **Add webhook** 保存。

現在，只要您將本地的新 commit 推送到 GitHub，VM 就會立即自動執行 `scripts/update.sh` 拉取最新程式碼，完成自動部署！

---

## ☸️ 第三部分：GKE 部署與 K8s 實戰演示 (負載平衡、自動滾動)

本專案在 GKE 的整合上做了多項專屬設計，能完美展現 K8s 的調度優勢。

### 1. 探針與狀態設定說明
* **`/healthz` (健康檢查)**：一律回傳 200，在 [k8s/deployment.yaml](file:///home/test/devops-demo/k8s/deployment.yaml) 中設定為 Pod 啟動與存活的唯一標準。
* **`/status` (元數據面板)**：我們在部署檔中利用 K8s Downward API 將 **Pod 內部 IP (`status.podIP`)**、**實體節點名稱 (`spec.nodeName`)** 注入到容器環境變數中。這可以證明 K8s 的請求分配。

### 2. GKE 部署步驟：

1. **建置並推送映像檔至 GCP Artifact Registry (GAR) 或 GCR**：
   ```bash
   # 建置映像檔並標記 tag（請替換為您的 GCP Project ID 與儲存庫路徑）
   docker build -t gcr.io/my-gcp-project-id/devops-demo:1.0.0 .
   docker push gcr.io/my-gcp-project-id/devops-demo:1.0.0
   ```
2. **更換部署映像檔路徑**：
   修改 [k8s/deployment.yaml](file:///home/test/devops-demo/k8s/deployment.yaml) 中的 `image` 欄位為您推送成功的 GAR 路徑。
3. **套用 Kubernetes 部署清單**：
   ```bash
   kubectl apply -f k8s/deployment.yaml
   kubectl apply -f k8s/service.yaml
   ```
4. **獲取 GCP 負載平衡器的對外 IP**：
   ```bash
   # 監控 Pod 啟動狀態（共有 3 個副本）
   kubectl get pods -w
   
   # 取得 LoadBalancer Service 對外實體 IP
   kubectl get svc devops-demo-service
   ```

### 3. 如何向觀眾/主管 Demo 負載平衡與滾動更新：

* **情境 A：展示 K8s 多副本負載平衡 (Load Balancing)**
  當您存取對外 IP 時，請開啟多個不同的無痕瀏覽器，或是直接在終端機執行 `curl` 迴圈：
  ```bash
  while true; do curl -s http://<GCP_EXTERNAL_IP>/status | grep -E "hostname|pod_ip"; sleep 0.5; done
  ```
  您會看見回傳的 `hostname` 與 `pod_ip` 在 **3 個不同的 Pod** 之間切換，這非常直觀地證明了 GCP 負載平衡器正在將流量平均分流至不同的容器副本。

* **情境 B：展示 K8s 零停機滾動更新 (Rolling Update)**
  1. 修改您的程式代碼或變更 `k8s/deployment.yaml` 中的應用程式版本（例如將 `APP_VERSION` 改為 `1.0.1`）。
  2. 重新執行上面的 `curl` 偵測迴圈。
  3. 保持偵測迴圈運作的同時，套用新部署：
     ```bash
     kubectl apply -f k8s/deployment.yaml
     ```
  4. 觀察偵測迴圈：您會親眼見證 `version` 從 `1.0.0` 陸續安全地過渡為 `1.0.1`，其間**沒有發生任何一個失敗的請求**。這展示了 K8s 搭配 `/healthz` 探針能保障零中斷部署的驚人優勢！
