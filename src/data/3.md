# 배출 관리 사용자 가이드 (Scope 1, 2, 3)

## 목차
1. [개요](#개요)
2. [배출 범위 분류](#배출-범위-분류)
3. [Scope 1 직접 배출](#scope-1-직접-배출)
4. [Scope 2 간접 배출](#scope-2-간접-배출)
5. [Scope 3 기타 간접 배출](#scope-3-기타-간접-배출)
6. [배출량 계산 방법론](#배출량-계산-방법론)
7. [데이터 입력 및 관리](#데이터-입력-및-관리)
8. [모니터링 및 보고](#모니터링-및-보고)

## 개요

GHG 프로토콜에 따른 온실가스 배출량을 Scope 1, 2, 3으로 분류하여 체계적으로 관리하는 시스템입니다. 각 범위별 배출원을 식별하고, 정확한 측정 및 보고를 통해 탄소중립 목표 달성을 지원합니다.

### 배출 관리 전체 프로세스

```mermaid
graph TD
    A[배출원 식별] --> B[데이터 수집]
    B --> C[배출량 계산]
    C --> D[검증 및 품질관리]
    D --> E[보고서 생성]
    E --> F[목표 대비 분석]
    F --> G[개선계획 수립]
    G --> H[실행 및 모니터링]
    H --> A

    subgraph "Scope 분류"
        I[Scope 1<br/>직접 배출]
        J[Scope 2<br/>전력 구매]
        K[Scope 3<br/>가치사슬]
    end

    A --> I
    A --> J
    A --> K
```

## 배출 범위 분류

### GHG 프로토콜 기준 분류

```mermaid
graph TB
    subgraph "조직 경계"
        A[회사 소유/통제 시설]

        subgraph "Scope 1 - 직접 배출"
            B[고정연소<br/>보일러, 히터]
            C[이동연소<br/>차량, 선박]
            D[공정배출<br/>화학반응]
            E[탈루배출<br/>냉매 누출]
        end

        subgraph "Scope 2 - 간접 배출"
            F[구매전력]
            G[구매증기]
            H[구매냉방]
            I[구매난방]
        end
    end

    subgraph "Scope 3 - 기타 간접 배출"
        J[업스트림<br/>원료, 운송]
        K[다운스트림<br/>제품 사용, 폐기]
    end

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
```

### 범위별 책임과 관리 포인트

| 범위 | 책임 수준 | 관리 난이도 | 데이터 정확도 | 감축 가능성 |
|------|-----------|-------------|---------------|-------------|
| Scope 1 | 직접 통제 | 높음 | 높음 | 높음 |
| Scope 2 | 간접 통제 | 중간 | 높음 | 중간 |
| Scope 3 | 영향력만 | 낮음 | 낮음 | 낮음 |

## Scope 1 직접 배출

### 배출원 분류 및 관리

```mermaid
graph LR
    subgraph "Scope 1 배출원"
        A[고정연소원] --> A1[보일러]
        A --> A2[발전기]
        A --> A3[히터/건조기]
        A --> A4[소각로]

        B[이동연소원] --> B1[승용차]
        B --> B2[화물차]
        B --> B3[지게차]
        B --> B4[선박/항공기]

        C[공정배출] --> C1[화학반응]
        C --> C2[시멘트 소성]
        C --> C3[금속 제련]

        D[탈루배출] --> D1[냉매 누출]
        D --> D2[SF6 누출]
        D --> D3[용접 가스]
    end
```

### Scope 1 데이터 입력 프로세스

```mermaid
sequenceDiagram
    participant U as 사용자
    participant S1 as Scope1 Controller
    participant DB as 데이터베이스
    participant CALC as 계산 엔진

    U->>S1: 연료 사용량 입력
    Note over U,S1: API: POST /api/scope1/fuel-consumption

    S1->>DB: 데이터 저장
    S1->>CALC: 배출량 계산 요청

    CALC->>CALC: 배출계수 적용
    Note over CALC: CO2 = 연료량 × 배출계수 × 산화율

    CALC-->>S1: 계산 결과 반환
    S1->>DB: 배출량 저장
    S1-->>U: 결과 응답
```

### 주요 관리 대상

#### 1. 고정연소원
- **보일러**: 중유, 경유, LNG, 석탄
- **발전기**: 경유, 중유, LPG
- **히터**: 도시가스, LPG, 등유

#### 2. 이동연소원
- **차량 연료**: 휘발유, 경유, LPG, CNG
- **연료 소비량**: km당 연비 또는 직접 측정

#### 3. 공정 배출
- **화학 반응**: CO2 직접 배출
- **원료 사용**: 석회석, 소다회 등

#### 4. 탈루 배출
- **냉매**: R-22, R-134a, R-410A 등
- **절연가스**: SF6 변압기

### Scope 1 계산 공식

```mermaid
graph TD
    A[연료 사용량<br/>L, kg, m³] --> B[배출계수<br/>kgCO2/단위]
    B --> C[산화율<br/>0.95-1.0]
    C --> D[CO2 배출량<br/>kgCO2]

    E[활동도 데이터] --> F[계산식]
    F --> G[CO2 = 연료량 × 배출계수 × 산화율]
    G --> H[tCO2eq 변환]

    subgraph "배출계수 예시"
        I[경유: 2.58 kgCO2/L]
        J[휘발유: 2.19 kgCO2/L]
        K[도시가스: 2.23 kgCO2/m³]
        L[전력: 0.459 kgCO2/kWh]
    end
```

## Scope 2 간접 배출

### 전력 배출량 관리

```mermaid
graph LR
    subgraph "Scope 2 관리"
        A[전력 구매량<br/>kWh] --> B[배출계수 적용]
        B --> C[시간대별 계산]
        C --> D[월별 집계]
        D --> E[연간 총합]

        F[재생에너지<br/>인증서] --> G[배출량 차감]
        G --> H[순 배출량]
    end

    subgraph "배출계수 선택"
        I[Location-based<br/>지역 평균]
        J[Market-based<br/>공급업체별]
    end

    B --> I
    B --> J
```

### 전력 사용량 모니터링

#### 시간대별 전력 사용 패턴

```mermaid
gantt
    title 일일 전력 사용 패턴
    dateFormat HH:mm
    axisFormat %H:%M

    section 기저부하
    기본운영        :active, base, 00:00, 24:00

    section 업무시간
    사무실 운영     :active, office, 08:00, 18:00
    생산라인       :active, production, 06:00, 22:00

    section 피크시간
    최대부하       :crit, peak, 13:00, 17:00
```

### 재생에너지 관리

```mermaid
graph TD
    A[재생에너지 구매] --> B{인증서 유형}
    B -->|REC| C[재생에너지 인증서]
    B -->|PPA| D[전력구매계약]
    B -->|Green Premium| E[녹색요금제]

    C --> F[배출량 차감]
    D --> F
    E --> F

    F --> G[Net Zero 기여]
```

## Scope 3 기타 간접 배출

### 15개 카테고리 분류

```mermaid
graph TB
    subgraph "업스트림 활동"
        A1[1. 구매한 재화/서비스]
        A2[2. 자본재]
        A3[3. 연료/에너지 관련]
        A4[4. 운송/유통 업스트림]
        A5[5. 운영 중 폐기물]
        A6[6. 출장]
        A7[7. 직원 통근]
        A8[8. 업스트림 리스 자산]
    end

    subgraph "다운스트림 활동"
        B1[9. 운송/유통 다운스트림]
        B2[10. 판매제품 가공]
        B3[11. 판매제품 사용]
        B4[12. 판매제품 폐기]
        B5[13. 다운스트림 리스 자산]
        B6[14. 프랜차이즈]
        B7[15. 투자]
    end
```

### Scope 3 데이터 수집 전략

```mermaid
graph LR
    subgraph "데이터 수집 방법"
        A[1차 데이터<br/>직접 측정] --> A1[정확도 높음]
        B[2차 데이터<br/>업계 평균] --> B1[정확도 중간]
        C[추정 데이터<br/>모델 기반] --> C1[정확도 낮음]
    end

    subgraph "수집 우선순위"
        D[중요도 높음] --> D1[매출 기여도 >5%]
        E[중요도 중간] --> E1[매출 기여도 1-5%]
        F[중요도 낮음] --> F1[매출 기여도 <1%]
    end

    A1 --> D
    B1 --> E
    C1 --> F
```

### 주요 카테고리별 관리 방법

#### 1. 구매한 재화 및 서비스

```mermaid
sequenceDiagram
    participant P as 구매팀
    participant S as 공급업체
    participant SYS as 시스템
    participant CALC as 계산엔진

    P->>S: 탄소발자국 데이터 요청
    S-->>P: 제품별 배출량 정보
    P->>SYS: 구매 데이터 입력
    SYS->>CALC: 배출량 계산
    Note over CALC: 구매금액 × 배출원단위
    CALC-->>SYS: 결과 저장
```

#### 2. 직원 통근

```mermaid
pie title 통근 수단별 배출량 비중
    "자가용" : 60
    "대중교통" : 25
    "도보/자전거" : 10
    "재택근무" : 5
```

## 배출량 계산 방법론

### 계산 공식 체계

```mermaid
graph TD
    A[활동도 데이터<br/>Activity Data] --> B[배출계수<br/>Emission Factor]
    B --> C[기본 계산식]
    C --> D[CO2eq = 활동도 × 배출계수]

    E[연료 연소] --> E1[연료량 × 배출계수 × 산화율]
    F[전력 사용] --> F1[전력량 × 배출계수]
    G[공정 배출] --> G1[원료량 × 공정배출계수]
    H[운송] --> H1[거리 × 적재량 × 배출계수]

    D --> E1
    D --> F1
    D --> G1
    D --> H1
```

### 배출계수 데이터베이스

#### 국가별 전력 배출계수 (2024년 기준)

| 국가 | 배출계수 (kgCO2/kWh) | 적용 범위 |
|------|---------------------|-----------|
| 한국 | 0.4781 | 전력 구매 |
| 중국 | 0.5810 | 해외 사업장 |
| 미국 | 0.4210 | 북미 지역 |
| 독일 | 0.3110 | 유럽 지역 |
| 일본 | 0.4440 | 아시아 지역 |

#### 연료별 배출계수

```mermaid
graph LR
    subgraph "연료 배출계수 (kgCO2/단위)"
        A[경유<br/>2.58/L]
        B[휘발유<br/>2.19/L]
        C[LNG<br/>2.23/m³]
        D[LPG<br/>3.00/kg]
        E[중유<br/>3.17/L]
        F[무연탄<br/>2.33/kg]
    end

    subgraph "바이오 연료"
        G[바이오디젤<br/>0.00/L]
        H[바이오가스<br/>0.00/m³]
    end
```

## 데이터 입력 및 관리

### 데이터 입력 워크플로우

```mermaid
graph TD
    A[데이터 수집] --> B[품질 검증]
    B --> C{검증 통과?}
    C -->|Yes| D[시스템 입력]
    C -->|No| E[수정 요청]
    E --> A

    D --> F[자동 계산]
    F --> G[결과 검토]
    G --> H{승인?}
    H -->|Yes| I[최종 저장]
    H -->|No| J[재검토]
    J --> G

    I --> K[보고서 생성]
```

### 데이터 품질 관리

#### 검증 체크리스트

```mermaid
mindmap
    root((데이터 품질))
        완전성
            필수 필드 입력
            누락 데이터 확인
            기간별 연속성
        정확성
            범위 검증
            논리적 일관성
            이상값 탐지
        적시성
            입력 기한 준수
            실시간 업데이트
            지연 사유 관리
        일관성
            단위 통일
            계산 방식 일치
            기준 연도 동일
```

### 데이터 입력 화면 구성

#### Scope별 입력 인터페이스

```mermaid
graph LR
    subgraph "Scope 1 입력"
        A[연료 종류 선택] --> B[사용량 입력]
        B --> C[사용 기간 설정]
        C --> D[배출량 자동 계산]
    end

    subgraph "Scope 2 입력"
        E[전력 사용량] --> F[요금서 업로드]
        F --> G[시간대별 분석]
        G --> H[재생에너지 차감]
    end

    subgraph "Scope 3 입력"
        I[카테고리 선택] --> J[활동도 입력]
        J --> K[배출원단위 적용]
        K --> L[추정 배출량 계산]
    end
```

### 자동화된 데이터 수집

#### 시스템 연동을 통한 자동 수집

```mermaid
sequenceDiagram
    participant ERP as ERP 시스템
    participant SCADA as SCADA/IoT
    participant EMO as 배출관리시스템
    participant DB as 데이터베이스

    SCADA->>EMO: 실시간 에너지 사용량
    ERP->>EMO: 연료 구매 데이터
    EMO->>EMO: 데이터 검증 및 변환
    EMO->>DB: 배출량 계산 및 저장

    Note over EMO,DB: 자동 계산 및 이상값 감지
```

## 모니터링 및 보고

### 실시간 모니터링 대시보드

```mermaid
graph TD
    subgraph "실시간 모니터링"
        A[Scope별 배출량] --> A1[일일 추이]
        A --> A2[월간 누적]
        A --> A3[연간 목표 대비]

        B[배출원별 분석] --> B1[상위 10개 배출원]
        B --> B2[증감률 분석]
        B --> B3[이상값 알림]

        C[성과 지표] --> C1[원단위 배출량]
        C --> C2[목표 달성률]
        C --> C3[벤치마킹]
    end
```

### 보고서 생성 자동화

#### 월간 배출량 보고서

```mermaid
gantt
    title 월간 보고서 생성 일정
    dateFormat YYYY-MM-DD

    section 데이터 수집
    데이터 마감        :milestone, m1, 2024-01-31, 0d
    검증 완료         :2024-02-01, 3d

    section 보고서 작성
    초안 작성         :2024-02-04, 2d
    검토 및 승인      :2024-02-06, 2d

    section 배포
    보고서 배포       :milestone, m2, 2024-02-08, 0d
```

### 성과 평가 및 목표 관리

#### 목표 설정 및 추적

```mermaid
graph LR
    A[기준연도 배출량] --> B[감축 목표 설정]
    B --> C[연도별 목표 배분]
    C --> D[월별 목표 설정]
    D --> E[실적 모니터링]
    E --> F{목표 달성?}
    F -->|Yes| G[성과 인정]
    F -->|No| H[개선계획 수립]
    H --> I[추가 감축 조치]
    I --> E
```

#### KPI 관리

| 지표명 | 계산식 | 목표값 | 현재값 |
|--------|--------|--------|--------|
| 총 배출량 | Scope 1+2+3 | 45,000 tCO2eq | 45,789 tCO2eq |
| 원단위 배출량 | 배출량/매출액 | 5.0 tCO2eq/억원 | 5.2 tCO2eq/억원 |
| Scope 1 비중 | Scope 1/총 배출량 | <30% | 28% |
| 재생에너지 비율 | 재생E/총 전력 | 50% | 35% |

### 검증 및 인증 프로세스

#### 제3자 검증 프로세스

```mermaid
sequenceDiagram
    participant ORG as 조직
    participant VER as 검증기관
    participant ACC as 인정기구

    ORG->>VER: 검증 의뢰
    VER->>VER: 검증 계획 수립
    VER->>ORG: 데이터 및 문서 요청
    ORG-->>VER: 배출량 데이터 제출

    VER->>VER: 문서 검토
    VER->>ORG: 현장 검증
    VER->>VER: 검증 의견서 작성

    VER-->>ORG: 검증 보고서 발행
    ORG->>ACC: 인증서 신청
    ACC-->>ORG: 인증서 발급
```

### API 활용 가이드

#### Scope별 API 엔드포인트

```bash
# Scope 1 배출량 조회
curl -X GET "/api/scope1/emissions?startDate=2024-01-01&endDate=2024-12-31"

# Scope 2 전력 사용량 입력
curl -X POST "/api/scope2/electricity" \
  -H "Content-Type: application/json" \
  -d '{
    "consumptionKwh": 10000,
    "billingMonth": "2024-01",
    "facilityId": "MAIN_PLANT"
  }'

# Scope 3 카테고리별 배출량
curl -X GET "/api/scope3/emissions/category/1?year=2024"
```

#### 데이터 형식 예시

```json
{
  "scope1": {
    "totalEmissions": 15678.5,
    "fuelTypes": [
      {
        "fuelType": "DIESEL",
        "consumption": 5000,
        "unit": "L",
        "emissions": 12900
      }
    ]
  },
  "scope2": {
    "totalEmissions": 8934.2,
    "electricity": {
      "consumption": 19450,
      "unit": "kWh",
      "emissionFactor": 0.4781
    }
  },
  "scope3": {
    "totalEmissions": 21176.8,
    "categories": [
      {
        "categoryId": 1,
        "categoryName": "구매한 재화 및 서비스",
        "emissions": 12450.3
      }
    ]
  }
}
```

## 모범 사례 및 개선 방향

### 배출량 감축 전략

```mermaid
graph TD
    A[배출량 감축 로드맵] --> B[단기 목표<br/>2025년]
    A --> C[중기 목표<br/>2030년]
    A --> D[장기 목표<br/>2050년]

    B --> B1[에너지 효율 개선 10%]
    B --> B2[재생에너지 30%]
    B --> B3[공정 개선 5%]

    C --> C1[재생에너지 70%]
    C --> C2[전기화 진행 50%]
    C --> C3[CCUS 도입]

    D --> D1[Net Zero 달성]
    D --> D2[Scope 3 포함 중립]
    D --> D3[네거티브 배출]
```

### 시스템 고도화 계획

```mermaid
timeline
    title 배출관리 시스템 발전 계획

    2024 : 기초 시스템 구축
         : Scope 1,2 자동화
         : 기본 보고서 생성

    2025 : Scope 3 고도화
         : AI 기반 예측
         : 실시간 모니터링

    2026 : 공급망 연계
         : 블록체인 검증
         : 탄소회계 연동

    2027 : 글로벌 표준 대응
         : TCFD 완전 대응
         : SBTi 목표 설정
```