# src/data_processor_clova_chroma.py

import os
import time
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_community.vectorstores import Chroma
from langchain_chroma import Chroma
from langchain_naver import ClovaXEmbeddings # ⭐️ ClovaXEmbeddings 임포트

# --- 설정 (Configuration) ---
load_dotenv()

DOCUMENT_DIR = "data/documents/md"  # 마크다운 파일이 저장된 디렉토리 경로
CHROMA_DB_DIR = "./chroma"
COLLECTION_NAME = "carbon_collection"

# ⭐️ Clova Studio 임베딩 모델 이름 (사용하는 모델에 따라 변경 가능)
# EMBEDDING_MODEL_CLOVA = "clir-emb-dolphin" 
EMBEDDING_MODEL_CLOVA = "bge-m3" 

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# 환경 변수 (Clova Studio에 맞춰 변경)
CLOVASTUDIO_API_KEY = os.getenv("CLOVA_API_KEY") 
# CLOVASTUDIO_APIGW_API_KEY = os.getenv("CLOVASTUDIO_APIGW_API_KEY")
CLOVASTUDIO_APP_ID = os.getenv("CLOVASTUDIO-REQUEST-ID") 

# 배치 크기 설정 (API 제한에 맞게 조정)
BATCH_SIZE = 10
DELAY_SECONDS = 1.1  # 배치 간 딜레이 시간 (초)


# --- 함수 정의 ---

def load_and_split_documents():
    """지정된 디렉토리에서 마크다운 파일을 로드하고 청크로 분할합니다."""
    print(f"'{DOCUMENT_DIR}' 디렉토리에서 마크다운 파일 로드를 시작합니다...")

    # 디렉토리 존재 확인
    if not os.path.exists(DOCUMENT_DIR):
        raise ValueError(f"Directory not found: {DOCUMENT_DIR}")
    
    # 파일 검색
    # pattern = "**/*.md"
    # markdown_files = list(Path(DOCUMENT_DIR).glob(pattern))
    
    # if not markdown_files:
    #     print(f"No markdown files found in {DOCUMENT_DIR}")
    #     return []        
    
    # print(f"Found {len(markdown_files)} markdown file(s)")    
    
    try:

        loader = DirectoryLoader(
            path=DOCUMENT_DIR,
            glob="**/*.md",
            loader_cls=UnstructuredMarkdownLoader,
            use_multithreading=False,  # 안정성을 위해 멀티스레딩 비활성화
        )
        
        raw_documents = loader.load()
        print(f"총 {len(raw_documents)}개의 원본 파일을 로드했습니다.")

    except Exception as e:
        print(f"Error loading documents: {str(e)}")
        return []        
    
    
    text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", " ", ""]
    )
    
    chunks = text_splitter.split_documents(raw_documents)
    print(f"총 {len(chunks)}개의 청크(Chunk)로 분할되었습니다.")
    
    return chunks

def process_and_upsert_data():
    """전체 데이터 처리 파이프라인을 실행합니다."""
    try:
        chunks = load_and_split_documents()
        
        if not chunks:
            print("처리할 문서 청크가 없습니다. 프로세스를 종료합니다.")
            return

        # ⭐️ Clova Studio 인증 정보 확인
        # if not (CLOVASTUDIO_API_KEY and CLOVASTUDIO_APIGW_API_KEY and CLOVASTUDIO_APP_ID):
        if not (CLOVASTUDIO_API_KEY and CLOVASTUDIO_APP_ID):
            raise ValueError(
                "CLOVASTUDIO_API_KEY, CLOVASTUDIO_APP_ID "
                "환경 변수가 모두 설정되어야 합니다."
            )
            
        # 1. 임베딩 모델 초기화 (ClovaXEmbeddings 사용)
        embeddings = ClovaXEmbeddings(
            model=EMBEDDING_MODEL_CLOVA
            #  ,
            # 환경 변수가 자동으로 감지되지만, 명시적으로 전달할 수도 있습니다.
            # clovastudio_api_key=CLOVASTUDIO_API_KEY, 
            # clovastudio_apigw_api_key=CLOVASTUDIO_APIGW_API_KEY,
            # clovastudio_app_id=CLOVASTUDIO_APP_ID 
        )
        print(f"임베딩 모델: {EMBEDDING_MODEL_CLOVA} (Clova Studio)")
        
        # 2. ChromaDB 초기화 및 데이터 저장
        print(f"'{CHROMA_DB_DIR}'에 ChromaDB를 초기화하고 데이터를 저장합니다...")
        
        # Chroma.from_documents를 사용하여 문서를 임베딩하고 저장합니다.
        # vectorstore = Chroma.from_documents(
        #     documents=chunks,
        #     embedding=embeddings,
        #     persist_directory=CHROMA_DB_DIR,
        #     collection_name=COLLECTION_NAME
        # )

        # 먼저 빈 vectorstore 생성
        vectorstore = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=CHROMA_DB_DIR
        )

        # 배치로 나누어 처리
        for i in range(0, len(chunks), BATCH_SIZE):
            batch = chunks[i:i + BATCH_SIZE]
            
            print(f"Processing batch {i//BATCH_SIZE + 1}/{(len(chunks)-1)//BATCH_SIZE + 1}")
            
            # 배치 추가
            vectorstore.add_documents(batch)
            
            # 마지막 배치가 아니면 딜레이
            if i + BATCH_SIZE < len(chunks):
                time.sleep(DELAY_SECONDS)

        print("All documents added successfully!")        
        
        print("✅ 데이터 임베딩 및 ChromaDB 저장이 성공적으로 완료되었습니다!")
        print(f"데이터베이스는 '{CHROMA_DB_DIR}'에 저장되었습니다.")
        
    except Exception as e:
        print(f"❌ 데이터 처리 중 오류가 발생했습니다: {e}")

# --- 메인 실행 ---
if __name__ == "__main__":
    if not os.path.exists(DOCUMENT_DIR):
        print(f"경고: 데이터 디렉토리 '{DOCUMENT_DIR}'가 존재하지 않습니다. 생성합니다.")
        os.makedirs(DOCUMENT_DIR)
        print(f"테스트를 위해 '{DOCUMENT_DIR}/sample.md' 파일을 생성해주세요.")
    
    process_and_upsert_data()