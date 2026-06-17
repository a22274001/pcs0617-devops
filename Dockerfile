# 階段一：編譯與安裝依賴套件
FROM python:3.11-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# 將套件安裝到本地用戶目錄
RUN pip install --no-cache-dir --user -r requirements.txt

# 階段二：最終輕量化運行映像檔
FROM python:3.11-slim AS runner

WORKDIR /app

# 從第一階段複製已編譯好的套件與環境
COPY --from=builder /root/.local /root/.local
COPY . /app

ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

# 啟動 FastAPI Uvicorn 服務
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
