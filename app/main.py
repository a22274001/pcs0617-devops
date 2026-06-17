import hmac
import hashlib
import asyncio
import logging
import time
import os
from typing import Optional
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks, Header
from fastapi.responses import JSONResponse, HTMLResponse
from app.config import settings

# 設定日誌記錄
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("devops-demo")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Python + FastAPI + Nginx DevOps 範例專案，支援 GitHub Webhook 與 GKE 健康檢查"
)

# 記錄啟動時間與累計請求次數
START_TIME = time.time()
REQUEST_COUNT = 0

@app.middleware("http")
async def count_requests(request: Request, call_next):
    global REQUEST_COUNT
    REQUEST_COUNT += 1
    return await call_next(request)

# 1. 繁體中文高質感首頁網頁 UI（用於展示與監控狀態）
@app.get("/", response_class=HTMLResponse)
async def root():
    uptime_seconds = int(time.time() - START_TIME)
    uptime_str = f"{uptime_seconds // 3600}小時 {(uptime_seconds % 3600) // 60}分鐘 {uptime_seconds % 60}秒"
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="zh-TW">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{settings.APP_NAME}</title>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Noto+Sans+TC:wght@300;400;700;900&display=swap" rel="stylesheet">
        <style>
            :root {{
                --bg-primary: #0a0f1d;
                --bg-secondary: #121829;
                --accent-blue: #00f2fe;
                --accent-purple: #4facfe;
                --text-main: #f3f4f6;
                --text-muted: #9ca3af;
                --success: #10b981;
                --border-color: rgba(255, 255, 255, 0.08);
            }}
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            body {{
                font-family: 'Outfit', 'Noto Sans TC', sans-serif;
                background-color: var(--bg-primary);
                color: var(--text-main);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                overflow-x: hidden;
                position: relative;
            }}
            body::before {{
                content: '';
                position: absolute;
                top: -10%;
                left: -10%;
                width: 50%;
                height: 50%;
                background: radial-gradient(circle, rgba(79, 172, 254, 0.15) 0%, rgba(0,0,0,0) 70%);
                z-index: 0;
            }}
            body::after {{
                content: '';
                position: absolute;
                bottom: -10%;
                right: -10%;
                width: 50%;
                height: 50%;
                background: radial-gradient(circle, rgba(0, 242, 254, 0.15) 0%, rgba(0,0,0,0) 70%);
                z-index: 0;
            }}
            .container {{
                background: rgba(18, 24, 41, 0.7);
                backdrop-filter: blur(16px);
                -webkit-backdrop-filter: blur(16px);
                border: 1px solid var(--border-color);
                border-radius: 24px;
                padding: 40px;
                max-width: 600px;
                width: 90%;
                box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
                z-index: 10;
                text-align: center;
                transition: transform 0.3s ease, box-shadow 0.3s ease;
            }}
            .container:hover {{
                transform: translateY(-5px);
                box-shadow: 0 30px 60px rgba(0, 242, 254, 0.15);
            }}
            .logo-area {{
                display: flex;
                justify-content: center;
                align-items: center;
                margin-bottom: 24px;
            }}
            .logo {{
                width: 80px;
                height: 80px;
                background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue));
                border-radius: 20px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 32px;
                color: #fff;
                box-shadow: 0 10px 20px rgba(0, 242, 254, 0.3);
                font-weight: 800;
                animation: pulse 3s infinite alternate;
            }}
            @keyframes pulse {{
                0% {{ transform: scale(1); box-shadow: 0 10px 20px rgba(0, 242, 254, 0.3); }}
                100% {{ transform: scale(1.05); box-shadow: 0 15px 30px rgba(79, 172, 254, 0.5); }}
            }}
            h1 {{
                font-size: 2.2rem;
                font-weight: 800;
                background: linear-gradient(to right, #ffffff, #a5f3fc);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 8px;
            }}
            .tagline {{
                color: var(--text-muted);
                font-size: 1.05rem;
                margin-bottom: 32px;
            }}
            .grid {{
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 16px;
                margin-bottom: 32px;
            }}
            .card {{
                background: rgba(255, 255, 255, 0.03);
                border: 1px solid var(--border-color);
                border-radius: 16px;
                padding: 16px;
                text-align: left;
                transition: background 0.2s;
            }}
            .card:hover {{
                background: rgba(255, 255, 255, 0.06);
            }}
            .card-title {{
                font-size: 0.8rem;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                color: var(--text-muted);
                margin-bottom: 6px;
            }}
            .card-value {{
                font-size: 1.1rem;
                font-weight: 600;
                color: var(--text-main);
                word-break: break-all;
            }}
            .badge {{
                display: inline-flex;
                align-items: center;
                gap: 6px;
                background: rgba(16, 185, 129, 0.1);
                color: var(--success);
                padding: 6px 14px;
                border-radius: 100px;
                font-weight: 600;
                font-size: 0.85rem;
                margin-bottom: 24px;
            }}
            .badge-dot {{
                width: 8px;
                height: 8px;
                background-color: var(--success);
                border-radius: 50%;
                animation: blink 1.5s infinite;
            }}
            @keyframes blink {{
                0%, 100% {{ opacity: 0.3; }}
                50% {{ opacity: 1; }}
            }}
            .links {{
                display: flex;
                justify-content: center;
                gap: 16px;
                flex-wrap: wrap;
            }}
            .btn {{
                text-decoration: none;
                color: var(--text-main);
                padding: 10px 20px;
                border-radius: 12px;
                font-size: 0.9rem;
                font-weight: 600;
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid var(--border-color);
                transition: all 0.2s;
            }}
            .btn:hover {{
                background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue));
                border-color: transparent;
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(0, 242, 254, 0.2);
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="logo-area">
                <div class="logo">🚀</div>
            </div>
            <h1>{settings.APP_NAME}</h1>
            <p class="tagline">高效能 FastAPI + Nginx 雲端原生微服務範例</p>
            
            <div class="badge">
                <span class="badge-dot"></span>
                <span>系統正常運行中 (SYSTEM ONLINE)</span>
            </div>

            <div class="grid">
                <div class="card">
                    <div class="card-title">Pod / 主機名稱 (Hostname)</div>
                    <div class="card-value" style="color: var(--accent-blue);">{settings.HOSTNAME}</div>
                </div>
                <div class="card">
                    <div class="card-title">應用程式版本 (Version)</div>
                    <div class="card-value">{settings.APP_VERSION}</div>
                </div>
                <div class="card">
                    <div class="card-title">執行環境 (Environment)</div>
                    <div class="card-value" style="text-transform: capitalize;">{settings.ENV}</div>
                </div>
                <div class="card">
                    <div class="card-title">運行時間 (Uptime)</div>
                    <div class="card-value">{uptime_str}</div>
                </div>
                <div class="card">
                    <div class="card-title">累計服務請求數 (Requests)</div>
                    <div class="card-value">{REQUEST_COUNT}</div>
                </div>
                <div class="card">
                    <div class="card-title">K8s Pod IP 位址</div>
                    <div class="card-value">{settings.POD_IP}</div>
                </div>
            </div>

            <div class="links">
                <a href="/status" class="btn">檢視 JSON 狀態</a>
                <a href="/healthz" class="btn">健康檢查</a>
                <a href="/docs" class="btn">API 互動文件</a>
            </div>
        </div>
    </body>
    </html>
    """
    return html_content

# 2. 健康檢查路由 (/healthz) - 專門給 K8s Liveness/Readiness Probe 使用
@app.get("/healthz", tags=["Kubernetes"])
async def healthz():
    """
    Kubernetes 存活與就緒探針專用端點。
    當應用程式存活時，一律回傳 HTTP 200。
    """
    return JSONResponse(
        status_code=200,
        content={"status": "healthy", "timestamp": time.time()}
    )

# 3. 狀態顯示路由 (/status) - 用於 Demo 負載平衡與顯示 Pod 元數據
@app.get("/status", tags=["Kubernetes"])
async def get_status():
    """
    回傳完整的應用程式中介資料與 K8s Pod 設定，
    便於在 GKE 展示負載平衡、副本擴縮與滾動更新。
    """
    uptime = time.time() - START_TIME
    return {
        "status": "online",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENV,
        "uptime_seconds": round(uptime, 2),
        "total_requests": REQUEST_COUNT,
        "kubernetes": {
            "hostname": settings.HOSTNAME,
            "pod_ip": settings.POD_IP,
            "node_name": settings.NODE_NAME,
            "namespace": settings.NAMESPACE
        },
        "python_info": {
            "platform": os.name,
            "cwd": os.getcwd()
        }
    }

async def execute_update_script():
    """
    非同步背景執行更新指令稿，用以重啟 VM 上的程式碼
    """
    script_path = settings.UPDATE_SCRIPT_PATH
    logger.info(f"開始非同步執行自動更新指令稿：{script_path}")
    
    if not os.path.exists(script_path):
        logger.error(f"自動更新指令稿不存在：{script_path}")
        return

    try:
        # 非同步調用 bash 執行更新腳本
        process = await asyncio.create_subprocess_exec(
            "bash", script_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            logger.info(f"更新指令稿執行成功！輸出結果：\n{stdout.decode().strip()}")
        else:
            logger.error(f"更新指令稿執行失敗，錯誤代碼：{process.returncode}。錯誤資訊：\n{stderr.decode().strip()}")
            
    except Exception as e:
        logger.error(f"執行更新指令稿時發生異常：{str(e)}")

# 4. GitHub Webhook 專用接收路由 (/webhook)
@app.post("/webhook", tags=["Deployment"])
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_hub_signature_256: Optional[str] = Header(None)
):
    """
    GitHub Webhook 接收端點。
    如果設定了安全密鑰，將會驗證 X-Hub-Signature-256。
    驗證成功後，在背景觸發更新腳本，並立即回傳 200 OK，防止 GitHub 連線超時。
    """
    payload_body = await request.body()
    
    # 若在設定中配置了密鑰，才進行 SHA256 驗證
    if settings.GITHUB_WEBHOOK_SECRET:
        if not x_hub_signature_256:
            logger.warning("收到 Webhook 請求，但遺失 X-Hub-Signature-256 簽章標頭")
            raise HTTPException(status_code=401, detail="缺少簽章標頭")
        
        if not x_hub_signature_256.startswith("sha256="):
            logger.warning("簽章格式不正確")
            raise HTTPException(status_code=400, detail="簽章格式錯誤")
        
        expected_sig = x_hub_signature_256.split("sha256=")[1]
        
        # 計算本機的 HMAC-SHA256
        mac = hmac.new(
            settings.GITHUB_WEBHOOK_SECRET.encode(),
            msg=payload_body,
            digestmod=hashlib.sha256
        )
        calculated_sig = mac.hexdigest()
        
        # 採用防時序攻擊的安全比對
        if not hmac.compare_digest(calculated_sig, expected_sig):
            logger.warning("Webhook 驗證失敗：簽章不符")
            raise HTTPException(status_code=403, detail="簽章驗證不合法")
            
        logger.info("Webhook 簽章驗證成功")
    else:
        logger.info("未偵測到 GITHUB_WEBHOOK_SECRET，跳過簽章驗證")

    # 記錄事件類型
    event_type = request.headers.get("X-GitHub-Event", "push")
    logger.info(f"收到 Webhook 事件類型：{event_type}")

    # 將更新任務派發至 FastAPI 背景工作執行，以立即返回回應避免超時
    background_tasks.add_task(execute_update_script)
    
    return {
        "status": "success",
        "message": "Webhook 已接收，自動更新背景任務已啟動。",
        "event": event_type
    }
