# 1️⃣ Python 기반 이미지
FROM python:3.13-slim

# 2️⃣ uv 설치 (초고속 패키지 매니저)
RUN pip install --no-cache-dir uv

# 3️⃣ 작업 디렉터리 설정
WORKDIR /app

# 4️⃣ 의존성 복사 및 설치
COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-cache

# 5️⃣ 소스 코드 복사
COPY . .

# 6️⃣ FastAPI 서버 실행 (uv로 관리)
CMD ["uv", "run", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "3000", "--reload"]
