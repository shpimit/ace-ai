# ACE-AI

## 실행 환경 셋팅

### Windows에서 python 실행 권한 부여

- Powershell에서 실행함.

```shell
$ Set-ExecutionPolicy RemoteSigned -scope CurrentUser
```

### uv 설치

- Powershell에서 실행함.

```shell
$ powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Python 가상환경 설치

```shell
$ uv init ace-ai
$ cd ace-ai
$ uv venv --python 3.13.7
# 가상환경 접속(window).
$ .venv\Scripts\activate
# 가상환경 접속(mac, linux)
source ./venv/bin/activate
# 가상환경에서 탈출하는 방법
$ .venv\Scripts\deactivate
```

### gitlab 

```shell
$ git config --global user.name "***********"
$ git config --global user.email "************" 
```

### FastAPI & uvicorn 설치

```shell
$ uv add fastapi
$ uv add uvicorn
```

### 가상환경에 설치되어 있는 패키지들을 requirements.txt라는 파일에 버전과 함께 명시

```shell
# 현재 가상환경에 설치되어있는 패키지들을 requirements.txt라는 파일에 버전과 함께 명시해준다.
$ uv pip freeze > requirements.txt
# 만약, requirements.txt에 명시된 패키지들을 설치하고 싶으면 다음 명령을 입력하면 된다.
$ uv pip install -r requirements.txt
```

### 서버 실행

```shell
uvicorn main:app --reload

# app dir을 설정해주려면 다음과 같이 하면 되는데, 별로 선호하지는 않는다.
uvicorn main:app --app-dir [폴더명] --reload

# --host=0.0.0.0은 모든 ip에 대해서 요청을 허용하겠다는 의미이고
# --port=3000은 3000번 포트로 서버를 열겠다는 의미이다.
# --reload는 코드의 변경 사항을 저장하면 즉시 서버가 재실행되도록 하는 옵션이다.
uvicorn src.main:app --host=0.0.0.0 --port=3000 --reload
uvicorn main:app --host=127.0.0.1 --port=3000 --reload
uv run uvicorn src.main:app --app-dir . --host=127.0.0.1 --port=3000 --reload
```

### Python Code Fromatter 설정

```shell
# 현재 작업 환경(가상환경)에 black 패키지 설치
#uv add black
```

### model 라이브러리 설치

```shell
$ uv add xgboost
$ uv add pandas
$ uv add scikit-learn
```

### OpenAI 설치

```shell
$ uv add openai dotenv
# uv add openai python-dotenv
```

### Langchain 설치

```shell
$ uv add fastapi uvicorn xgboost pandas scikit-learn openai python-dotenv unstructured[md] langchain-community langchain langchain-text-splitters langchain-naver langchain_chroma sse-starlette
```

### Markdown 파일 업로드

```shell
$ uv run src/data_processor_clova_chroma.py
```

```shell
uv add langchain-naver
```

```shell
# 스트리밍 응답을 위해 필요한 패키지
$ uv add sse-starlette
```

```shell
# MCP Client
$ uv add fastmcp
```


```shell
<Global Setup>
$ git config --global user.name "shpimit"
$ git config --global user.email "shpimit@nate.com"
```


```shell
$ git init --initial-branch=main
$ git remote add origin http://000.000.000.000:8080/user_id/project_name.git
$ git remote add origin https://gitlab.com/itservices5954225/ace-ai.git
$ git add .
$ git commit -m "Initial commit"
$ git push --set-upstream origin main
```