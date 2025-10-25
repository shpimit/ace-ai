from fastapi import APIRouter
from openai import OpenAI
import os
from dotenv import load_dotenv
from typing import AsyncGenerator
import json

# FastAPI 및 스트리밍 관련
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse

# LangChain 및 VectorDB
# from langchain_community.vectorstores import Chroma
from langchain_chroma import Chroma
from langchain_naver import ClovaXEmbeddings, ChatClovaX # Clova Studio 임베딩 및 LLM 사용
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
# from langchain import BaseCallbackHandler
# from langchain import ChatGenerationChunk
# from langchain import HumanMessage

# --- 1. 설정 및 환경 변수 로드 ---
load_dotenv()

# ChromaDB 설정
CHROMA_DB_DIR = "./chroma"
COLLECTION_NAME = "carbon_collection"

# Clova Studio 모델 설정
EMBEDDING_MODEL_CLOVA_EMB = "bge-m3" 
LLM_MODEL_CLOVA = "HCX-005" # 스트리밍을 지원하는 LLM 모델 사용

# 환경 변수 (인증 정보)
CLOVASTUDIO_API_KEY = os.getenv("CLOVASTUDIO_API_KEY") 
# CLOVASTUDIO_APIGW_API_KEY = os.getenv("CLOVASTUDIO_APIGW_API_KEY")
CLOVASTUDIO_APP_ID = os.getenv("CLOVASTUDIO-REQUEST-ID") 

# --- 2. ChromaDB 및 LLM 초기화 (전역 또는 FastAPI 시작 시) ---
try:
    if not (CLOVASTUDIO_API_KEY and CLOVASTUDIO_APP_ID):
        # Embeddings를 로드하는 데 필요합니다.
        raise ValueError(
            "CLOVASTUDIO_* 환경 변수가 모두 설정되지 않았습니다."
        )

    # ClovaXEmbeddings 모델 초기화
    embeddings = ClovaXEmbeddings(
        model=EMBEDDING_MODEL_CLOVA_EMB
    )
    
    # ChromaDB에서 벡터스토어 로드
    vectorstore = Chroma(
        persist_directory=CHROMA_DB_DIR,
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME
    )
    retriever = vectorstore.as_retriever(k=3)
    
    # Clova Studio LLM 초기화 (스트리밍을 위해 `streaming=True` 설정)
    llm = ChatClovaX(
        model=LLM_MODEL_CLOVA,
        streaming=True # ⭐️ 스트리밍 설정
    )

except Exception as e:
    # DB가 없거나 키가 잘못된 경우 애플리케이션 시작을 막습니다.
    print(f"❌ 서비스 초기화 오류: {e}")
    print(f"💡 ChromaDB 경로: {CHROMA_DB_DIR} 확인 및 환경 변수를 설정하세요.")
    # 실제 서비스에서는 이 코드를 제거하고, 초기화 오류가 발생하도록 두는 것이 좋습니다.
    # raise e 

# --- 3. 프롬프트 정의 ---
prompt_template = """
당신은 사용자에게 ESG 탄소 관리 시스템에 대해 친절하게 설명해주는 AI 어시스턴트입니다.
제공된 '참조 문서'의 내용을 기반으로 하여 사용자의 '질문'에 대해 한국어로 자세하고 정확하게 답변해주세요.
만약 참조 문서에 답변할 수 있는 정보가 없다면, "참조 문서에 해당 내용이 없어 정확한 답변을 드릴 수 없습니다."라고 답변해주세요.

[참조 문서]
{context}

[질문]
{question}

[답변]
"""
PROMPT = PromptTemplate(
    template=prompt_template,
    input_variables=["context", "question"]
)

# --- 4. FastAPI 앱 초기화 ---
# app = FastAPI()
chat_clovastream_router = router = APIRouter()

# --- 5. RAG 체인 구성 (Runnable 형식) ---

# 검색된 문서를 하나의 문자열로 합치는 함수
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# RAG 체인
rag_chain = (
    {"context": retriever | RunnableLambda(format_docs), "question": RunnablePassthrough()}
    | PROMPT
    | llm
    | StrOutputParser()    
)

# --- 6. 스트리밍 엔드포인트 ---

# @app.get("/api/stream_rag_answer")
# 추가된 코드. post 요청으로 model을 돌린다.
@router.post("/chat-rag-clovastream", summary="RAG Clova Studio 스트리밍 답변 API")
async def stream_rag_answer(query: str = "ESG 탄소 관리 시스템의 주요목적을 가르켜주세요"):
    """
    사용자 질의에 대해 RAG 파이프라인을 실행하고 스트리밍 응답을 반환합니다.
    """
    if not os.path.exists(CHROMA_DB_DIR):
        raise HTTPException(
            status_code=503, 
            detail=f"VectorDB를 찾을 수 없습니다. 경로: {CHROMA_DB_DIR} 확인 필요"
        )

    async def event_generator(q: str) -> AsyncGenerator[str, None]:
        # 스트리밍 결과 처리
        try:
            # invoke 대신 stream을 사용하여 실시간으로 결과를 받습니다.
            async for chunk in rag_chain.astream(q):
                # Clova Studio LLM의 응답에서 텍스트 조각을 추출합니다.
                # ChatGenerationChunk 대신 ChatMessageChunk가 반환될 수 있습니다.
                content = chunk.content
                if content:
                    # 'data: {content}\n\n' 형식으로 스트리밍
                    yield f"data: {content}\n\n"
                    
        except Exception as e:
            error_message = f"RAG 처리 중 오류 발생: {e}"
            print(f"❌ {error_message}")
            # 오류 메시지를 클라이언트에게 전달
            yield f"data: {{ \"error\": \"{error_message}\" }}\n\n"
        
        # 스트리밍 종료
        yield "data: [DONE]\n\n"


    # EventSourceResponse를 사용하여 SSE(Server-Sent Events) 형식으로 응답
    return EventSourceResponse(event_generator(query))

# --- 7. 서버 실행 방법 ---
# 이 파일을 app.py로 저장하고 터미널에서 실행합니다:
# uvicorn app:app --reload --port 8000

# API 테스트 URL:
# http://127.0.0.1:8000/api/stream_rag_answer?query=ESG 탄소 관리 시스템의 주요목적을 가르켜주세요