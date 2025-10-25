# 규제 준수 관리 사용자 가이드

## 목차
1. [개요](#개요)
2. [K-ETS 관리](#k-ets-관리)
3. [EU-ETS 관리](#eu-ets-관리)
4. [CBAM 관리](#cbam-관리)
5. [규제 준수 모니터링](#규제-준수-모니터링)
6. [보고서 작성](#보고서-작성)
7. [알림 및 일정 관리](#알림-및-일정-관리)
8. [규제 변경 대응](#규제-변경-대응)

## 개요

ESG 탄소 관리 시스템의 규제 준수 관리는 K-ETS(한국 배출권거래제), EU-ETS(유럽연합 배출권거래제), CBAM(탄소국경조정메커니즘) 등 국내외 탄소 관련 규제를 체계적으로 관리하고 준수하기 위한 통합 관리 시스템입니다.

### 주요 특징
- 실시간 규제 준수 현황 모니터링
- 자동화된 보고서 생성 및 제출
- 규제 변경사항 추적 및 대응
- 다중 규제 체계 통합 관리

### 관리 대상 규제

```mermaid
graph TB
    subgraph "탄소 규제 체계"
        A[국내 규제] --> A1[K-ETS<br/>한국 배출권거래제]
        A --> A2[녹색분류체계<br/>K-Taxonomy]
        A --> A3[ESG 공시 의무<br/>K-TCFD]

        B[EU 규제] --> B1[EU-ETS<br/>유럽 배출권거래제]
        B --> B2[CBAM<br/>탄소국경조정메커니즘]
        B --> B3[CSRD<br/>기업 지속가능성 보고 지침]

        C[국제 규제] --> C1[TCFD<br/>기후변화 재무정보 공개]
        C --> C2[SBTi<br/>과학기반 감축목표]
        C --> C3[CDP<br/>탄소정보공개프로젝트]
    end
```

## K-ETS 관리

### 시스템 개요

한국 배출권거래제(K-ETS) 관리는 국내 온실가스 배출권 할당, 거래, 보고를 체계적으로 관리하는 시스템입니다.

**API 엔드포인트**: `GET /api/k-ets/status`

### K-ETS 관리 프로세스

```mermaid
graph TD
    A[할당량 관리] --> B[배출량 모니터링]
    B --> C[배출권 거래]
    C --> D[이행평가 준비]
    D --> E[명세서 제출]
    E --> F[검증 수검]
    F --> G[이행보고]
    G --> H[정부 승인]

    I[연중 관리 활동]
    I --> I1[월별 배출량 점검]
    I --> I2[분기별 거래 전략 수립]
    I --> I3[반기별 검증 준비]
    I --> I4[연말 이행평가]
```

#### 1. 할당량 및 배출권 관리

**할당량 현황 조회**
```json
{
  "allocatedAmount": 450000,
  "currentEmissions": 425000,
  "remainingAllowance": 25000,
  "complianceRate": 94.4,
  "riskLevel": "LOW"
}
```

#### 할당량 관리 워크플로우

```mermaid
sequenceDiagram
    participant U as 사용자
    participant K as K-ETS 시스템
    participant G as 정부시스템
    participant V as 검증기관

    U->>K: 할당량 정보 입력
    K->>G: 정부 할당량 연동
    G-->>K: 할당량 확정

    loop 월별 모니터링
        U->>K: 배출량 데이터 입력
        K->>K: 이행률 계산
        K-->>U: 위험도 알림
    end

    U->>K: 명세서 작성
    K->>V: 검증 요청
    V-->>K: 검증 완료
    K->>G: 명세서 제출
```

#### 2. 배출량 모니터링

**모니터링 지표**
- **할당 대비 배출률**: 현재 94.4%
- **월평균 배출량**: 35,417 tCO2eq
- **예상 연말 배출량**: 425,000 tCO2eq
- **부족/잉여 예상량**: +25,000 tCO2eq (잉여)

#### 3. 이행 계획 관리

```mermaid
gantt
    title K-ETS 연간 이행 일정
    dateFormat  YYYY-MM-DD
    section 할당량관리
    할당량 확정        :2025-01-31, 30d
    할당계획 수립      :2025-02-01, 60d
    section 모니터링
    월별배출량점검    :2025-01-01, 365d
    분기보고서작성    :2025-03-31, 7d
    분기보고서작성    :2025-06-30, 7d
    분기보고서작성    :2025-09-30, 7d
    section 이행평가
    명세서작성       :2025-01-01, 90d
    외부검증        :2025-04-01, 60d
    명세서제출       :2025-06-30, 1d
    section 보고
    이행보고서      :2025-07-31, 30d
```

## EU-ETS 관리

### 시스템 개요

유럽연합 배출권거래제(EU-ETS) 관리는 EU 역내 사업장 및 EU 수출 제품에 대한 탄소 배출권 관리를 담당합니다.

**API 엔드포인트**: `GET /api/eu-ets/compliance`

### EU-ETS 관리 체계

```mermaid
graph TB
    subgraph "EU-ETS 4기 (2021-2030)"
        A[배출권 할당] --> A1[무상할당<br/>Benchmark 기준]
        A --> A2[경매할당<br/>EUAA 경매]

        B[MSR 메커니즘] --> B1[시장안정화준비금<br/>Market Stability Reserve]

        C[적용 범위] --> C1[발전부문<br/>Power Generation]
        C --> C2[제조업<br/>Manufacturing]
        C --> C3[항공<br/>Aviation]
        C --> C4[해운<br/>Maritime]
    end
```

#### 1. EU-ETS 준수 현황

**준수 지표**
```json
{
  "installations": [
    {
      "id": "EU12345",
      "name": "EU Manufacturing Plant",
      "allocatedEUAs": 180000,
      "verifiedEmissions": 176500,
      "surplus": 3500,
      "complianceStatus": "COMPLIANT"
    }
  ],
  "totalAllocated": 180000,
  "totalEmissions": 176500,
  "overallCompliance": 97.8
}
```

#### 2. EU-ETS 보고 프로세스

```mermaid
sequenceDiagram
    participant P as 사업장
    participant N as 국가주관청
    participant E as EU Commission
    participant V as 인증검증기관

    P->>P: 배출량 모니터링
    P->>V: 연간 배출량 보고서
    V->>V: 검증 수행
    V->>N: 검증 보고서 제출
    N->>E: EU Registry 등록

    E->>E: 이행평가
    E-->>P: 이행 결과 통보

    alt 배출량 > 할당량
        P->>P: 배출권 구매
        P->>E: 배출권 제출
    else 배출량 < 할당량
        P->>P: 잉여분 이월/판매
    end
```

#### 3. Benchmark 및 할당 관리

**주요 Benchmark (제4기 기준)**
- 시멘트: 0.766 tCO2/t clinker
- 철강: 1.331 tCO2/t hot metal
- 알루미늄: 1.514 tCO2/t primary aluminium
- 정제: 0.0342 tCO2/GJ fuel input

## CBAM 관리

### 시스템 개요

탄소국경조정메커니즘(CBAM)은 EU로 수출하는 제품의 탄소 함량을 신고하고 CBAM 인증서를 구매하여 제출하는 시스템입니다.

**API 엔드포인트**: `POST /api/cbam/declaration`

### CBAM 적용 범위 및 일정

```mermaid
timeline
    title CBAM 단계별 시행 일정

    section 전환기 (2023-2026)
        2023.10.01 : 보고 의무만
                   : 시멘트, 철강, 알루미늄
                   : 비료, 전력, 수소
        2024.01.01 : 첫 번째 분기 보고
        2025.01.31 : 2024년 연간 보고

    section 본격 시행 (2026~)
        2026.01.01 : 재정적 의무 시작
                   : CBAM 인증서 구매 의무
        2027.01.01 : 추가 부문 확대 검토
                   : 플라스틱, 화학제품
```

#### 1. CBAM 신고 프로세스

```mermaid
graph TD
    A[제품 수출 계획] --> B[탄소 함량 계산]
    B --> C[직접배출 산정]
    C --> D[간접배출 산정]
    D --> E[CBAM 신고서 작성]
    E --> F[분기별 제출]
    F --> G[검증 및 승인]

    H[연간 정산] --> I[CBAM 인증서 구매]
    I --> J[최종 제출]

    G --> H
```

#### 2. 탄소 함량 계산 방법론

**계산 공식**
```
총 CBAM 배출량 = 직접배출량 + 간접배출량

직접배출량 = Σ(연료별 사용량 × 배출계수)
간접배출량 = 전력 사용량 × 전력 배출계수
```

#### CBAM 계산 예시

```mermaid
graph LR
    subgraph "철강 제품 (1톤)"
        A[원료] --> A1[철광석: 0.5t<br/>배출량: 0.15 tCO2]
        A --> A2[석탄: 0.3t<br/>배출량: 0.8 tCO2]

        B[에너지] --> B1[전력: 500kWh<br/>배출량: 0.35 tCO2]
        B --> B2[천연가스: 100m³<br/>배출량: 0.2 tCO2]

        C[총 CBAM 배출량] --> C1[1.5 tCO2/t 제품]
    end
```

#### 3. CBAM 신고서 관리

**신고서 구성 요소**
```json
{
  "declarationPeriod": "2024-Q1",
  "products": [
    {
      "cnCode": "72083000",
      "productName": "Steel Plates",
      "quantity": 500,
      "countryOfOrigin": "KR",
      "directEmissions": 750.5,
      "indirectEmissions": 175.2,
      "totalEmissions": 925.7
    }
  ],
  "totalCBAMEmissions": 925.7,
  "status": "SUBMITTED"
}
```

## 규제 준수 모니터링

### 통합 준수 현황 대시보드

```mermaid
graph TB
    subgraph "규제 준수 KPI"
        A[K-ETS] --> A1[94.2% 준수율]
        A1 --> A2[431/458 건 완료]

        B[EU-ETS] --> B1[97.8% 준수율]
        B1 --> B2[335/342 건 완료]

        C[CBAM] --> C1[87.5% 준수율]
        C1 --> C2[391/447 건 완료]

        D[전체 평균] --> D1[92.8% 준수율]
    end
```

### 위험 평가 매트릭스

```mermaid
graph TB
    subgraph "위험 수준별 대응 전략"
        A[낮음 35건] --> A1[정기 모니터링]
        B[중간 12건] --> B1[월간 검토]
        C[높음 3건] --> C1[즉시 조치]
    end

    subgraph "위험 요인"
        D[제출 지연] --> D1[일정 관리 강화]
        E[데이터 품질] --> E1[검증 프로세스 개선]
        F[법규 변경] --> F1[법무팀 협의]
    end
```

### 실시간 알림 시스템

```mermaid
sequenceDiagram
    participant S as 시스템
    participant M as 모니터링 엔진
    participant U as 사용자
    participant E as 외부 시스템

    S->>M: 일일 데이터 수집
    M->>M: 임계값 비교

    alt 위험 상황 감지
        M->>U: 즉시 알림 (HIGH)
        M->>E: 외부 시스템 연동
    else 주의 필요
        M->>U: 1시간 내 알림 (MEDIUM)
    else 정상 범위
        M->>M: 일일 요약 포함 (LOW)
    end
```

## 보고서 작성

### 자동화 보고서 생성

**API 엔드포인트**: `POST /api/reports/generate`

#### 1. K-ETS 명세서 자동 생성

```mermaid
flowchart TD
    A[데이터 수집] --> B[배출량 계산]
    B --> C[할당량 대비 분석]
    C --> D[명세서 템플릿 적용]
    D --> E[검증 데이터 포함]
    E --> F[최종 명세서 생성]

    G[품질 검증] --> G1[데이터 일관성 검사]
    G --> G2[계산식 검증]
    G --> G3[법적 요구사항 확인]

    F --> G
    G --> H[제출 준비 완료]
```

#### 2. CBAM 신고서 자동 생성

**신고서 생성 프로세스**
```json
{
  "reportRequest": {
    "period": "2024-Q1",
    "products": ["steel", "cement", "aluminum"],
    "includeVerification": true,
    "format": "XML"
  },
  "generatedReport": {
    "fileName": "CBAM_Q1_2024_KR_Company.xml",
    "submissionDeadline": "2024-04-30",
    "totalEmissions": 15750.5,
    "status": "READY_FOR_SUBMISSION"
  }
}
```

### 보고서 품질 관리

```mermaid
graph LR
    subgraph "품질 관리 프로세스"
        A[초안 생성] --> B[자동 검증]
        B --> C[전문가 검토]
        C --> D[최종 승인]
        D --> E[제출]

        F[품질 체크포인트]
        F --> F1[데이터 정확성]
        F --> F2[계산 검증]
        F --> F3[법적 요구사항]
        F --> F4[제출 기한]
    end
```

## 알림 및 일정 관리

### 규제 일정 통합 관리

```mermaid
gantt
    title 규제 준수 연간 일정표
    dateFormat  YYYY-MM-DD

    section K-ETS
    명세서 작성      :k1, 2025-01-01, 90d
    외부 검증       :k2, after k1, 60d
    명세서 제출      :k3, 2025-06-30, 1d
    이행 평가       :k4, after k3, 30d

    section EU-ETS
    연간 보고서     :e1, 2025-01-01, 75d
    검증 완료       :e2, after e1, 45d
    배출권 제출     :e3, 2025-04-30, 1d

    section CBAM
    Q1 신고        :c1, 2025-01-01, 30d
    Q2 신고        :c2, 2025-04-01, 30d
    Q3 신고        :c3, 2025-07-01, 30d
    Q4 신고        :c4, 2025-10-01, 30d
    연간 정산       :c5, 2025-12-01, 31d
```

### 스마트 알림 시스템

#### 알림 우선순위 매트릭스

| 우선순위 | 시나리오 | 알림 시간 | 대응 시간 |
|---------|---------|----------|----------|
| CRITICAL | 제출 마감 3일 전 | 즉시 | 24시간 |
| HIGH | 데이터 이상 감지 | 1시간 내 | 48시간 |
| MEDIUM | 월간 검토 알림 | 일일 요약 | 1주일 |
| LOW | 정보성 업데이트 | 주간 요약 | 해당없음 |

#### 알림 흐름도

```mermaid
flowchart TD
    A[이벤트 감지] --> B{우선순위 평가}

    B -->|CRITICAL| C[즉시 SMS + 이메일]
    B -->|HIGH| D[1시간 내 이메일]
    B -->|MEDIUM| E[일일 요약 포함]
    B -->|LOW| F[주간 요약 포함]

    C --> G[담당자 확인]
    D --> G
    E --> H[일괄 처리]
    F --> H

    G --> I{처리 완료?}
    I -->|Yes| J[알림 해제]
    I -->|No| K[에스컬레이션]

    K --> L[상위 관리자 알림]
```

## 규제 변경 대응

### 법규 모니터링 시스템

```mermaid
graph TB
    subgraph "법규 변경 감지"
        A[정부 고시] --> A1[환경부 고시]
        A --> A2[기재부 고시]
        A --> A3[산업부 고시]

        B[EU 법령] --> B1[EU Directive]
        B --> B2[EU Regulation]
        B --> B3[EU Commission Decisions]

        C[국제 기준] --> C1[ISO 14064 개정]
        C --> C2[GHG Protocol 업데이트]
        C --> C3[IPCC 가이드라인]
    end

    subgraph "변경사항 분석"
        D[영향도 평가] --> D1[시스템 영향]
        D --> D2[프로세스 영향]
        D --> D3[비용 영향]
    end

    A1 --> D
    B1 --> D
    C1 --> D
```

### 규제 변경 대응 프로세스

```mermaid
sequenceDiagram
    participant L as 법규 모니터링
    participant A as 분석팀
    participant M as 관리팀
    participant S as 시스템팀
    participant U as 사용자

    L->>A: 법규 변경 감지
    A->>A: 영향도 분석
    A->>M: 대응 계획 수립
    M->>S: 시스템 변경 요청
    S->>S: 시스템 업데이트
    S->>U: 변경사항 교육
    U->>M: 대응 완료 보고
```

### 변경사항 관리 매트릭스

| 변경 유형 | 대응 시간 | 영향도 | 대응 전략 |
|----------|----------|-------|----------|
| 법령 개정 | 6개월 | 높음 | 시스템 전면 개편 |
| 시행령 변경 | 3개월 | 중간 | 프로세스 수정 |
| 고시 개정 | 1개월 | 낮음 | 양식 업데이트 |
| 가이드라인 | 2주 | 낮음 | 매뉴얼 업데이트 |

## 사용 사례 및 모범 사례

### 일반적인 사용 시나리오

#### 1. 월간 규제 준수 점검

```mermaid
flowchart LR
    A[월초 데이터 수집] --> B[준수율 계산]
    B --> C[위험 요소 식별]
    C --> D[대응 계획 수립]
    D --> E[실행 및 모니터링]
    E --> F[월말 보고서 작성]
```

#### 2. CBAM 분기 신고 프로세스

```mermaid
graph TD
    A[분기 시작] --> B[수출 실적 집계]
    B --> C[탄소 함량 계산]
    C --> D[신고서 초안 작성]
    D --> E[내부 검토]
    E --> F[최종 제출]
    F --> G[확인증 수령]
```

### 주요 성과 지표 (KPI)

#### 규제 준수 KPI
- **전체 준수율**: 92.8%
- **제출 기한 준수율**: 98.5%
- **데이터 품질 점수**: 96.2%
- **평균 처리 시간**: 2.3일

#### 효율성 지표
- **자동화율**: 85%
- **수작업 시간 단축**: 70%
- **오류 발생률**: 0.8%
- **사용자 만족도**: 4.6/5.0

### 문제 해결 가이드

#### 일반적인 문제 및 해결책

| 문제 유형 | 증상 | 해결 방법 |
|----------|------|----------|
| 데이터 불일치 | 계산 결과 오차 | 원시 데이터 재검증 |
| 제출 지연 | 마감일 임박 | 우선순위 재조정 |
| 시스템 오류 | API 응답 실패 | 백업 프로세스 가동 |
| 법규 해석 | 요구사항 불명확 | 전문가 자문 요청 |

## 기술 사양

### API 엔드포인트

#### K-ETS 관리
- `GET /api/k-ets/status` - 현재 준수 현황
- `POST /api/k-ets/allocation` - 할당량 업데이트
- `GET /api/k-ets/emissions/{year}` - 연도별 배출량

#### EU-ETS 관리
- `GET /api/eu-ets/compliance` - 준수 현황
- `POST /api/eu-ets/report` - 보고서 제출
- `GET /api/eu-ets/benchmark` - 벤치마크 정보

#### CBAM 관리
- `POST /api/cbam/declaration` - 신고서 제출
- `GET /api/cbam/calculation` - 탄소 함량 계산
- `GET /api/cbam/status/{period}` - 신고 현황

### 데이터 형식 및 표준

#### 데이터 검증 규칙
- **K-ETS**: 환경부 명세서 양식 준수
- **EU-ETS**: EU Registry XML 스키마
- **CBAM**: EU Commission 신고 양식

### 보안 및 감사

#### 접근 권한 관리
- **규제 담당자**: 읽기/쓰기 권한
- **검토자**: 읽기 전용
- **관리자**: 전체 권한
- **감사관**: 로그 조회 권한

#### 감사 로그
- 모든 제출 이력 추적
- 데이터 변경 이력 기록
- 사용자 접근 로그 보관
- 7년간 데이터 보존