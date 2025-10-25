from fastapi import APIRouter
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, confloat
import numpy as np
import pandas as pd
import xgboost as xgb

# -------------------------
# 1) Pydantic 입력/출력 모델
# -------------------------
# 모든 필드는 음수 입력을 막기 위해 confloat(ge=0.0)로 지정 (>=0)
FloatNonNeg = confloat(ge=0.0)

class ModelInput(BaseModel):
    ENG_CNSM: FloatNonNeg = Field(0.0, description="에너지 소비량")
    SCOPE1_SCS: FloatNonNeg = Field(0.0)
    SCOPE1_MCS: FloatNonNeg = Field(0.0)
    SCOPE1_PRC: FloatNonNeg = Field(0.0)
    SCOPE1_ELEC: FloatNonNeg = Field(0.0)
    SCOPE1_HEAT: FloatNonNeg = Field(0.0)
    SCOPE1_DSL: FloatNonNeg = Field(0.0)
    SCOPE1_GAS: FloatNonNeg = Field(0.0)
    SCOPE1_NG: FloatNonNeg = Field(0.0)
    SCOPE1_PWR: FloatNonNeg = Field(0.0)
    SCOPE1_OTH: FloatNonNeg = Field(0.0)
    SCOPE2_SCS: FloatNonNeg = Field(0.0)
    SCOPE2_MCS: FloatNonNeg = Field(0.0)
    SCOPE2_PRC: FloatNonNeg = Field(0.0)
    SCOPE2_ELEC: FloatNonNeg = Field(0.0)
    SCOPE2_HEAT: FloatNonNeg = Field(0.0)
    SCOPE2_DSL: FloatNonNeg = Field(0.0)
    SCOPE2_GAS: FloatNonNeg = Field(0.0)
    SCOPE2_NG: FloatNonNeg = Field(0.0)
    SCOPE2_PWR: FloatNonNeg = Field(0.0)
    SCOPE2_OTH: FloatNonNeg = Field(0.0)
    SCOPE3_SCS: FloatNonNeg = Field(0.0)
    SCOPE3_MCS: FloatNonNeg = Field(0.0)
    SCOPE3_PRC: FloatNonNeg = Field(0.0)
    SCOPE3_ELEC: FloatNonNeg = Field(0.0)
    SCOPE3_HEAT: FloatNonNeg = Field(0.0)
    SCOPE3_DSL: FloatNonNeg = Field(0.0)
    SCOPE3_GAS: FloatNonNeg = Field(0.0)
    SCOPE3_NG: FloatNonNeg = Field(0.0)
    SCOPE3_PWR: FloatNonNeg = Field(0.0)
    SCOPE3_OTH: FloatNonNeg = Field(0.0)

class ModelPrediction(BaseModel):
    predicted_tCO2eq: float
    SCOPE1_TOTAL: float
    SCOPE2_TOTAL: float
    SCOPE3_TOTAL: float
    SCOPE1_RATIO: float
    SCOPE2_RATIO: float
    SCOPE3_RATIO: float

# -------------------------
# 2) FastAPI 앱 및 모델 로드
# ------------------------
# app = FastAPI(title="Carbon Prediction API")
carbon_router = router = APIRouter()    

# 전역 모델 변수 (애플리케이션 시작 시 로드)
MODEL_FILEPATH = "src/models/carbon_total_model.json"

model: Optional[xgb.XGBRegressor] = None

# @router.on_event("startup")
# @asynccontextmanager
# def load_model_at_startup():
#     global model
#     try:
#         m = xgb.XGBRegressor()
#         m.load_model(MODEL_FILEPATH)
#         model = m
#         # 모델 로드 성공 로그 (콘솔)
#         print(f"Loaded model from {MODEL_FILEPATH}")
#     except Exception as e:
#         # 모델 로드 실패는 런타임 에러로 이어질 수 있으므로 경고 로그 남김
#         print(f"Warning: failed to load model at startup: {e}")
#         model = None

# -------------------------
# 3) 유틸: feature engineering
# -------------------------
def prepare_features_from_input(inp: ModelInput) -> pd.DataFrame:
    # 1) dict -> DF (한 행)
    data = inp.dict()
    df = pd.DataFrame([data])

    # 2) scope 컬럼 리스트 생성
    scope1_cols = [c for c in df.columns if c.startswith("SCOPE1_")]
    scope2_cols = [c for c in df.columns if c.startswith("SCOPE2_")]
    scope3_cols = [c for c in df.columns if c.startswith("SCOPE3_")]

    # 3) 집계 컬럼 추가
    df["SCOPE1_TOTAL"] = df[scope1_cols].sum(axis=1)
    df["SCOPE2_TOTAL"] = df[scope2_cols].sum(axis=1)
    df["SCOPE3_TOTAL"] = df[scope3_cols].sum(axis=1)

    # 4) 비율 계산(분모 0 방지)
    total_sum = df["SCOPE1_TOTAL"] + df["SCOPE2_TOTAL"] + df["SCOPE3_TOTAL"]
    # 분모가 0이면 0으로 처리
    df["SCOPE1_RATIO"] = np.where(total_sum > 0, df["SCOPE1_TOTAL"] / total_sum, 0.0)
    df["SCOPE2_RATIO"] = np.where(total_sum > 0, df["SCOPE2_TOTAL"] / total_sum, 0.0)
    df["SCOPE3_RATIO"] = np.where(total_sum > 0, df["SCOPE3_TOTAL"] / total_sum, 0.0)

    # 5) inf, -inf, NaN 처리
    df.replace([np.inf, -np.inf], np.nan, inplace=True)
    df.fillna(0, inplace=True)

    return df

# -------------------------
# 4) 예측 엔드포인트
# -------------------------
# @app.post("/runModel", response_model=ModelPrediction)
# 원래는 body로 받으려고 post로 했지만.. query로 간단하게 crim과 room만 받는걸로 계획을 수정했다.
@router.post("/predict")
async def run_model_endpoint(payload: ModelInput):
    global model
    if model is None:
        try:
            m = xgb.XGBRegressor()
            m.load_model(MODEL_FILEPATH)
            model = m
            # 모델 로드 성공 로그 (콘솔)
            print(f"Loaded model from {MODEL_FILEPATH}")
        except Exception as e:
            # 모델 로드 실패는 런타임 에러로 이어질 수 있으므로 경고 로그 남김
            print(f"Warning: failed to load model at startup: {e}")
            model = None
            raise HTTPException(status_code=503, detail="Model not loaded on server.")

    # 1) feature 준비
    df = prepare_features_from_input(payload)

    # 2) 모델 예측
    try:
        # XGBoost expects numpy/pandas, shape (n_samples, n_features)
        y_pred = model.predict(df)
    except Exception as e:
        # 예측 중 에러가 나면 500 반환
        raise HTTPException(status_code=500, detail=f"Prediction failed: {e}")

    # y_pred는 배열 형태 (여기선 한 행) — float로 반환
    pred_value = float(y_pred[0])

    # 3) 중간값(총합 및 비율) 응답에 포함
    resp = ModelPrediction(
        predicted_tCO2eq=pred_value,
        SCOPE1_TOTAL=float(df["SCOPE1_TOTAL"].iloc[0]),
        SCOPE2_TOTAL=float(df["SCOPE2_TOTAL"].iloc[0]),
        SCOPE3_TOTAL=float(df["SCOPE3_TOTAL"].iloc[0]),
        SCOPE1_RATIO=float(df["SCOPE1_RATIO"].iloc[0]),
        SCOPE2_RATIO=float(df["SCOPE2_RATIO"].iloc[0]),
        SCOPE3_RATIO=float(df["SCOPE3_RATIO"].iloc[0]),
    )
    return resp

# -------------------------
# 5) 간단한 health 체크
# -------------------------
@router.get("/health")
async def health():
    return {"ok": True, "model_loaded": model is not None}