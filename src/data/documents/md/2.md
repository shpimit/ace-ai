# 인증 및 로그인 사용자 가이드

## 목차
1. [개요](#개요)
2. [로그인 프로세스](#로그인-프로세스)
3. [보안 기능](#보안-기능)
4. [사용자 권한 관리](#사용자-권한-관리)
5. [세션 관리](#세션-관리)
6. [문제 해결](#문제-해결)

## 개요

ESG 탄소 관리 시스템은 강화된 보안 인증 시스템을 통해 사용자의 데이터와 시스템 접근을 보호합니다. Spring Security 기반의 다층 보안 아키텍처를 구현하고 있습니다.

### 보안 아키텍처

```mermaid
graph TB
    subgraph "보안 계층"
        A[Rate Limiting Filter] --> B[CSRF Protection]
        B --> C[JWT Authentication]
        C --> D[Session Management]
        D --> E[Authorization Filter]
    end

    subgraph "사용자 인증"
        F[로그인 요청] --> G[사용자 검증]
        G --> H[권한 확인]
        H --> I[세션 생성]
    end

    E --> F
    I --> J[대시보드 접근]
```

## 로그인 프로세스

### 로그인 화면 접근

**URL**: `/login`

#### 로그인 플로우

```mermaid
sequenceDiagram
    participant U as 사용자
    participant L as 로그인 페이지
    participant S as Spring Security
    participant D as 데이터베이스
    participant DASH as 대시보드

    U->>L: 로그인 페이지 접근
    L->>U: 로그인 폼 표시 (CSRF 토큰 포함)

    U->>L: 사용자명/비밀번호 입력
    L->>S: POST /perform-login

    S->>D: 사용자 인증 정보 확인
    D-->>S: 인증 결과 반환

    alt 인증 성공
        S->>S: 세션 생성
        S->>DASH: 리다이렉트 (/dashboard)
        DASH-->>U: 대시보드 표시
    else 인증 실패
        S->>L: 리다이렉트 (/login?error=true)
        L-->>U: 오류 메시지 표시
    end
```

### 로그인 폼 구성

#### 입력 필드
1. **사용자명 (Username)**
   - 필수 입력 필드
   - 영문, 숫자, 일부 특수문자 허용

2. **비밀번호 (Password)**
   - 필수 입력 필드
   - 최소 8자 이상 권장
   - 숨김 처리 (password type)

3. **로그인 상태 유지 (Remember Me)**
   - 선택적 체크박스
   - 세션 연장 옵션

4. **CSRF 토큰**
   - 자동 생성 및 포함
   - 보안 공격 방지

### 데모 계정

시스템에 포함된 데모 계정 정보:

```mermaid
graph LR
    subgraph "데모 계정"
        A[관리자<br/>admin/admin] --> A1[전체 권한]
        B[매니저<br/>manager/manager] --> B1[관리 권한]
        C[사용자<br/>user/user] --> C1[기본 권한]
        D[감사관<br/>auditor/auditor] --> D1[감사 권한]
    end
```

## 보안 기능

### 1. Rate Limiting (요청 제한)

```mermaid
graph TD
    A[사용자 요청] --> B[IP 주소 확인]
    B --> C{일반 요청 제한<br/>100회/분}
    C -->|초과| D[429 Too Many Requests]
    C -->|통과| E{로그인 요청?}
    E -->|Yes| F{로그인 제한<br/>5회/분}
    F -->|초과| G[로그인 차단]
    F -->|통과| H[요청 처리]
    E -->|No| H
```

#### Rate Limiting 설정
- **일반 요청**: 분당 100회
- **로그인 시도**: 분당 5회
- **시간 윈도우**: 60초

### 2. CSRF 보호

#### CSRF 토큰 처리 흐름

```mermaid
sequenceDiagram
    participant B as 브라우저
    participant S as 서버
    participant F as 로그인 폼

    B->>S: GET /login
    S->>S: CSRF 토큰 생성
    S->>F: 폼 + CSRF 토큰
    F-->>B: 로그인 폼 표시

    B->>S: POST /perform-login (CSRF 토큰 포함)
    S->>S: CSRF 토큰 검증

    alt 토큰 유효
        S-->>B: 인증 처리
    else 토큰 무효
        S-->>B: 403 Forbidden
    end
```

### 3. 비밀번호 보안

#### BCrypt 암호화
- **강도**: BCrypt 12 라운드
- **솔트**: 자동 생성
- **해시**: 안전한 저장

```mermaid
graph LR
    A[평문 비밀번호] --> B[BCrypt 해싱]
    B --> C[솔트 추가]
    C --> D[12라운드 암호화]
    D --> E[데이터베이스 저장]
```

## 사용자 권한 관리

### 권한 체계

```mermaid
graph TB
    subgraph "권한 계층"
        A[ROLE_ADMIN] --> A1[시스템 관리]
        A --> A2[사용자 관리]
        A --> A3[전체 데이터 접근]

        B[ROLE_MANAGER] --> B1[운영 관리]
        B --> B2[보고서 관리]
        B --> B3[설정 변경]

        C[ROLE_USER] --> C1[데이터 조회]
        C --> C2[기본 기능 사용]

        D[ROLE_AUDITOR] --> D1[감사 로그 조회]
        D --> D2[규제 준수 검토]
    end
```

### API 접근 권한

#### 개발 환경 vs 운영 환경

```mermaid
graph TD
    subgraph "개발 환경"
        A[모든 API] --> A1[인증 없이 접근 허용]
        A1 --> A2[빠른 개발 및 테스트]
    end

    subgraph "운영 환경"
        B[API 접근] --> B1[인증 필수]
        B1 --> B2[권한별 접근 제어]
        B2 --> B3[감사 로그 기록]
    end
```

#### 주요 권한별 접근 범위

| 권한 | 접근 가능 API | 제한 사항 |
|------|---------------|-----------|
| ADMIN | 전체 API | 없음 |
| MANAGER | 운영 관리 API | 시스템 설정 제외 |
| USER | 기본 조회 API | 수정 권한 제한 |
| AUDITOR | 감사 관련 API | 데이터 수정 불가 |

## 세션 관리

### 세션 설정

```mermaid
graph LR
    A[로그인 성공] --> B[세션 생성]
    B --> C[세션 ID 변경]
    C --> D{환경 확인}
    D -->|개발| E[최대 10개 세션]
    D -->|운영| F[최대 1개 세션]

    E --> G[세션 레지스트리 등록]
    F --> G
    G --> H[세션 만료 설정]
```

#### 세션 보안 설정
- **세션 ID 변경**: 로그인 시 자동 변경
- **최대 세션 수**:
  - 개발 환경: 10개
  - 운영 환경: 1개
- **세션 만료**: 비활성 상태 30분
- **만료 시 리다이렉트**: `/login?expired=true`

### 로그아웃 프로세스

```mermaid
sequenceDiagram
    participant U as 사용자
    participant S as 시스템
    participant DB as 세션 저장소

    U->>S: 로그아웃 요청 (/logout)
    S->>DB: 세션 무효화
    S->>S: JSESSIONID 쿠키 삭제
    S->>S: 인증 정보 클리어
    S-->>U: 리다이렉트 (/login?logout=true)
```

## 문제 해결

### 일반적인 로그인 문제

#### 1. 로그인 실패 시나리오

```mermaid
graph TD
    A[로그인 시도] --> B{인증 실패 원인}
    B -->|잘못된 자격증명| C[사용자명/비밀번호 확인]
    B -->|계정 잠금| D[관리자 문의]
    B -->|세션 만료| E[페이지 새로고침]
    B -->|CSRF 토큰 오류| F[브라우저 쿠키 확인]
    B -->|Rate Limit 초과| G[잠시 후 재시도]

    C --> H[재시도]
    D --> I[계정 상태 확인]
    E --> H
    F --> J[쿠키 설정 확인]
    G --> K[대기 후 재시도]
```

#### 2. 오류 메시지별 대응방법

| 오류 유형 | 메시지 | 해결방법 |
|-----------|--------|----------|
| 인증 실패 | "Bad credentials" | 사용자명/비밀번호 재확인 |
| 세션 만료 | "Session expired" | 페이지 새로고침 후 재로그인 |
| CSRF 오류 | "CSRF token mismatch" | 브라우저 새로고침 |
| Rate Limit | "Too many requests" | 1분 후 재시도 |
| 권한 없음 | "Access denied" | 관리자에게 권한 요청 |

### 브라우저별 호환성

#### 지원 브라우저

```mermaid
graph LR
    A[Chrome 90+] --> E[완전 지원]
    B[Firefox 88+] --> E
    C[Safari 14+] --> E
    D[Edge 90+] --> E

    F[IE 11] --> G[제한적 지원]
    H[모바일 브라우저] --> I[반응형 지원]
```

#### 브라우저 설정 요구사항
- **쿠키 허용**: 필수 (세션 관리)
- **JavaScript 활성화**: 필수 (동적 기능)
- **로컬 스토리지**: 권장 (사용자 설정)

### 보안 모범 사례

#### 사용자 측 보안 수칙

```mermaid
mindmap
    root((보안 수칙))
        비밀번호 관리
            강력한 비밀번호 사용
            정기적 변경
            재사용 금지
        브라우저 보안
            자동 로그인 비활성화
            공용 PC 사용 주의
            로그아웃 후 브라우저 종료
        네트워크 보안
            HTTPS 연결 확인
            VPN 사용 권장
            공용 WiFi 주의
```

#### 관리자 모니터링 항목
- 로그인 실패 시도 횟수
- 비정상적인 접근 패턴
- 다중 세션 생성 시도
- 권한 상승 시도

### API 인증 (개발자용)

#### JWT 토큰 사용 (선택적)

```mermaid
sequenceDiagram
    participant C as 클라이언트
    participant A as Auth API
    participant R as Resource API

    C->>A: POST /api/auth/login
    A-->>C: JWT 토큰 반환

    C->>R: API 요청 (Bearer 토큰)
    R->>R: 토큰 검증
    R-->>C: 데이터 반환
```

#### 토큰 기반 인증 설정
- **토큰 유효시간**: 1시간
- **리프레시 토큰**: 24시간
- **헤더 형식**: `Authorization: Bearer <token>`

## 로그인 테스트 가이드

### 기본 로그인 테스트

```bash
# 로그인 페이지 접근 테스트
curl -c cookies.txt http://localhost:8604/login

# CSRF 토큰 추출
CSRF_TOKEN=$(curl -s -c cookies.txt http://localhost:8604/login | grep "_csrf" | grep -oP 'value="\K[^"]*')

# 로그인 요청
curl -b cookies.txt -c cookies.txt \
  -X POST \
  -d "username=admin&password=admin&_csrf=${CSRF_TOKEN}" \
  http://localhost:8604/perform-login

# 대시보드 접근 확인
curl -b cookies.txt http://localhost:8604/dashboard
```

### 자동화된 로그인 스크립트

```javascript
// JavaScript를 이용한 자동 로그인 (개발/테스트용)
async function login(username, password) {
    // CSRF 토큰 획득
    const loginPage = await fetch('/login');
    const html = await loginPage.text();
    const csrfToken = html.match(/name="_csrf" value="([^"]*)"/)［1］;

    // 로그인 요청
    const loginResponse = await fetch('/perform-login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: `username=${username}&password=${password}&_csrf=${csrfToken}`
    });

    return loginResponse.ok;
}
```

## 보안 설정 상세

### SecurityConfig 주요 설정

```java
// 개발 환경 설정 예시
http
    .authorizeHttpRequests(authz -> {
        // 개발 환경에서는 API 접근 허용
        if (!isProduction) {
            authz.requestMatchers("/api/dashboard/**").permitAll()
                 .requestMatchers("/dashboard/*/api/**").permitAll();
        }
        // 운영 환경에서는 인증 필요
        else {
            authz.requestMatchers("/api/dashboard/**").authenticated()
                 .requestMatchers("/dashboard/*/api/**").authenticated();
        }
    })
```

### 접근 제어 매트릭스

| 경로 | 개발 환경 | 운영 환경 | 필요 권한 |
|------|-----------|-----------|-----------|
| `/login` | 허용 | 허용 | 없음 |
| `/dashboard` | 인증 필요 | 인증 필요 | 기본 사용자 |
| `/api/dashboard/**` | 허용 | 인증 필요 | 기본 사용자 |
| `/api/admin/**` | 허용 | ADMIN | ROLE_ADMIN |
| `/api/users/**` | 허용 | ADMIN | ROLE_ADMIN |
| `/actuator/**` | 허용 | 제한 | 시스템 권한 |