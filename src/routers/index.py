from fastapi import APIRouter

from src.routers.rag_clovastream_chroma import chat_clovastream_router

from src.routers.carbon_model import carbon_router

index_router = router = APIRouter()

router.include_router(chat_clovastream_router, prefix="/ai", tags=["ai"])

router.include_router(carbon_router, prefix="/carbon", tags=["carbon"])

