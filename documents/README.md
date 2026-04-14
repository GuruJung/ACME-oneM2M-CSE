# ACME oneM2M CSE

## 프로젝트 설명

ACME CSE(Common Services Entity)는 **oneM2M 표준**을 구현한 오픈 소스 CSE 미들웨어이다. 교육 및 개발 목적으로 설계되었으며, IoT 디바이스와 애플리케이션 간의 표준화된 통신을 제공한다. Python으로 작성되어 다양한 플랫폼에서 실행할 수 있다.

- **버전**: 2025.11
- **저자**: Andreas Kraft
- **라이선스**: BSD 3-Clause License
- **웹사이트**: [https://acmecse.net](https://acmecse.net)

(Source: [acme/etc/Constants.py](acme/etc/Constants.py), [Constants](Constants))
(Source: [setup.py](setup.py))

---

## 주요 기능

### oneM2M 표준 구현
- **40개 이상의 리소스 타입** 지원 (CSEBase, AE, CNT, CIN, SUB, GRP, FCNT, TS 등)
- **CRUD 연산**: Create, Retrieve, Update, Delete + Discovery
- **구독 및 알림**: 리소스 변경 시 자동 알림 전송
- **그룹 팬아웃**: 그룹 멤버 전체에 요청 전달
- **리소스 공지(Announcement)**: 원격 CSE에 리소스 공지
- **시맨틱 디스커버리**: RDF/SPARQL 기반 시맨틱 검색

### 다중 프로토콜 바인딩
- **HTTP/HTTPS**: Flask + Waitress (WSGI) 기반
- **CoAP**: CoAPthon3 기반 UDP 통신
- **MQTT**: paho-mqtt 기반 메시지 브로커 연동
- **WebSocket**: websockets 기반 양방향 통신

### 데이터 저장소
- **TinyDB**: 파일 기반 경량 문서 DB (개발/교육용)
- **인메모리**: 휘발성 메모리 저장 (테스트용)
- **PostgreSQL**: 프로덕션급 관계형 DB

### 사용자 인터페이스
- **콘솔 인터페이스**: 키보드 단축키 기반 대화형 관리
- **Text UI**: Textual 프레임워크 기반 고급 터미널 UI
- **Web UI**: 웹 브라우저 기반 리소스 탐색

### 스크립팅
- **ACMEScript**: 내장 스크립트 언어 (S-Expression 기반)
- cron 기반 스케줄 실행
- 리소스 CRUD, HTTP 요청 등 내장 함수

### 보안
- **ACP(Access Control Policy)** 기반 접근 제어
- HTTP Basic Auth / Token Auth 지원
- TLS/HTTPS, DTLS 지원

(Source: [acme/protocols/HttpServer.py](acme/protocols/HttpServer.py))
(Source: [acme/protocols/CoAPServer.py](acme/protocols/CoAPServer.py))
(Source: [acme/protocols/MQTTClient.py](acme/protocols/MQTTClient.py))
(Source: [acme/protocols/WebSocketServer.py](acme/protocols/WebSocketServer.py))

---

## 기술 스택

| 구분 | 기술 |
|---|---|
| 언어 | Python 3.11+ |
| HTTP 서버 | Flask 3.x, Waitress |
| CORS | flask-cors |
| CoAP | coapthon3-acme-cse |
| MQTT | paho-mqtt 2.x |
| WebSocket | websockets |
| 경량 DB | TinyDB |
| 프로덕션 DB | PostgreSQL (psycopg2-binary) |
| 직렬화 | cbor2 (CBOR), JSON (표준) |
| 시맨틱 | rdflib |
| 지리 연산 | shapely, numpy |
| 날짜 처리 | isodate |
| TUI | textual, textual-plotext, rich |
| 분산 설정 | kazoo (Zookeeper) |
| 환경 변수 | python-dotenv |
| 차트 | plotext |
| HTTP 클라이언트 | requests |

(Source: [requirements.txt](requirements.txt))
(Source: [setup.py](setup.py))

---

## 사전 요구사항

- **Python 3.11** 이상
- **pip** (패키지 관리자)
- (선택) **PostgreSQL 16+** - 프로덕션 DB 사용 시
- (선택) **MQTT Broker** (예: Eclipse Mosquitto) - MQTT 바인딩 사용 시
- (선택) **Docker / Docker Compose** - 컨테이너 환경 배포 시
- (선택) **Apache Zookeeper** - 분산 설정 관리 시

---

## 설치

### 사전 요구사항

- Docker
- Docker Compose v2

### 준비

```bash
git clone <repository-url>
cd ACME-oneM2M-CSE

# 기본 포트 및 DB/MQTT 설정 확인
vi .env.docker
```

현재 표준 워크플로는 호스트에 Python 패키지를 직접 설치하거나 `pip install`로 실행하지 않는다. 개발, 실행, 테스트는 모두 `docker-compose.dev.yml`, `docker-compose.prod.yml`, `scripts/*.sh`를 통해 수행한다.

(Source: [.env.docker](../.env.docker), [scripts/dev-up.sh](../scripts/dev-up.sh), [scripts/prod-up.sh](../scripts/prod-up.sh))

---

## 실행

### 개발 환경

```bash
./scripts/dev-up.sh                 # 백그라운드 시작
./scripts/dev-up.sh -b             # 이미지 재빌드 후 시작
./scripts/dev-up.sh -f             # 포그라운드 실행
./scripts/dev-up.sh --service app  # 특정 서비스만 시작
./scripts/dev-down.sh              # 종료
./scripts/dev-down.sh -v           # 볼륨까지 삭제
```

### 운영 환경

```bash
./scripts/prod-up.sh
./scripts/prod-up.sh -b
./scripts/prod-up.sh -f
./scripts/prod-down.sh
./scripts/prod-down.sh -v
```

### 컨테이너 내부 점검

```bash
docker compose -f docker-compose.dev.yml --env-file .env.docker exec app python -m acme --help
docker compose -f docker-compose.dev.yml --env-file .env.docker exec app python -m acme --config myconfig.ini
```

### 실행 후 접근

| 항목 | 주소 |
|---|---|
| HTTP CSE | `http://localhost:8080` |
| HTTPS CSE | `https://localhost:8180` |
| Adminer (개발 환경) | `http://localhost:8081` |

(Source: [scripts/dev-up.sh](../scripts/dev-up.sh), [scripts/prod-up.sh](../scripts/prod-up.sh), [.env.docker](../.env.docker))

---

## 테스트

### 테스트 실행

```bash
# 전체 테스트
python -m tests.runTests

# 개별 테스트
python -m pytest tests/testAE.py
python -m pytest tests/testCNT.py
python -m pytest tests/testSUB.py
```

### 테스트 구조

테스트 파일은 `tests/` 디렉토리에 위치하며 각 리소스 타입별로 분리되어 있다:

- `testAE.py` - Application Entity 테스트
- `testCNT.py` - Container 테스트
- `testCIN.py` - ContentInstance 테스트
- `testSUB.py` - Subscription 테스트
- `testGRP.py` - Group 테스트
- `testDiscovery.py` - Discovery 테스트
- `testRemote.py` - 원격 CSE 테스트
- 기타 리소스별 테스트 파일

WebSocket 관련 테스트는 `tests/websocket/` 디렉토리에 별도로 위치한다.

(Source: [tests/](tests/))

---

## API

### oneM2M 요청 형식

ACME CSE는 oneM2M 표준 HTTP 바인딩을 지원한다.

**필수 HTTP 헤더:**

| 헤더 | 설명 | 예시 |
|---|---|---|
| `X-M2M-Origin` | 오리지네이터 | `CAdmin` |
| `X-M2M-RI` | 요청 식별자 | `req-12345` |
| `X-M2M-RVI` | 릴리스 버전 | `4` |
| `Content-Type` | 콘텐츠 타입 | `application/json;ty=2` |

**예시: AE 등록**

```bash
curl -X POST http://localhost:8080/cse-in \
  -H "X-M2M-Origin: CAdmin" \
  -H "X-M2M-RI: req-001" \
  -H "X-M2M-RVI: 4" \
  -H "Content-Type: application/json;ty=2" \
  -d '{
    "m2m:ae": {
      "rn": "myAE",
      "api": "NmyApp",
      "rr": true,
      "srv": ["4"]
    }
  }'
```

**예시: Container 생성**

```bash
curl -X POST http://localhost:8080/cse-in/myAE \
  -H "X-M2M-Origin: CmyAE" \
  -H "X-M2M-RI: req-002" \
  -H "X-M2M-RVI: 4" \
  -H "Content-Type: application/json;ty=3" \
  -d '{
    "m2m:cnt": {
      "rn": "myContainer"
    }
  }'
```

**예시: ContentInstance 추가**

```bash
curl -X POST http://localhost:8080/cse-in/myAE/myContainer \
  -H "X-M2M-Origin: CmyAE" \
  -H "X-M2M-RI: req-003" \
  -H "X-M2M-RVI: 4" \
  -H "Content-Type: application/json;ty=4" \
  -d '{
    "m2m:cin": {
      "con": "Hello, oneM2M!"
    }
  }'
```

(Source: [acme/etc/Constants.py](acme/etc/Constants.py) - HTTP 헤더 상수)
(Source: [acme/protocols/HttpServer.py](acme/protocols/HttpServer.py), [HttpServer](HttpServer))

---

## 문서 링크

| 문서 | 경로 | 설명 |
|---|---|---|
| 요구사항 문서 | [documents/requirements.md](requirements.md) | 기능적/비기능적 요구사항, 사용자 시나리오 |
| 고수준 설계 문서 | [documents/design.md](design.md) | 아키텍처, 데이터베이스 설계, 컴포넌트 구조 |
| UML 다이어그램 | [documents/uml.md](uml.md) | 유스케이스, 시퀀스, 클래스, 컴포넌트 다이어그램 |
| 변경 이력 | [CHANGELOG.md](../CHANGELOG.md) | 버전별 변경 사항 |

---

## 프로젝트 구조

```
ACME-oneM2M-CSE/
├── acme/                          # 메인 소스 코드
│   ├── __init__.py                # 패키지 초기화
│   ├── __main__.py                # 엔트리포인트
│   ├── databases/                 # 데이터베이스 바인딩
│   │   ├── DBBinding.py           # 추상 인터페이스
│   │   ├── TinyDBBinding.py       # TinyDB 구현
│   │   └── PostgreSQLBinding.py   # PostgreSQL 구현
│   ├── etc/                       # 유틸리티, 타입, 상수
│   │   ├── Constants.py           # 상수 정의
│   │   ├── Types.py               # 타입 정의 (ResourceTypes 등)
│   │   ├── ResponseStatusCodes.py # oneM2M 응답 코드
│   │   └── ...                    # 기타 유틸리티
│   ├── helpers/                   # 헬퍼 라이브러리
│   │   ├── BackgroundWorker.py    # 비동기 워커 풀
│   │   ├── EventManager.py        # 이벤트 매니저 기본 클래스
│   │   └── interpreter/           # ACMEScript 인터프리터
│   ├── init/                      # 초기화 데이터
│   │   ├── acme.ini.default       # 기본 설정
│   │   ├── attributePolicies.ap   # 속성 정책
│   │   └── *.as                   # ACMEScript 스크립트
│   ├── protocols/                 # 프로토콜 바인딩
│   │   ├── HttpServer.py          # HTTP/HTTPS
│   │   ├── CoAPServer.py          # CoAP
│   │   ├── MQTTClient.py          # MQTT
│   │   └── WebSocketServer.py     # WebSocket
│   ├── resources/                 # oneM2M 리소스 모델
│   │   ├── Resource.py            # 기본 클래스
│   │   ├── Factory.py             # 리소스 팩토리
│   │   ├── AE.py, CNT.py, ...    # 개별 리소스 타입
│   │   └── mgmtobjs/             # 관리 객체 특화
│   ├── runtime/                   # 런타임 관리
│   │   ├── CSE.py                 # CSE 라이프사이클
│   │   ├── Configuration.py       # 설정 관리
│   │   ├── Console.py             # 콘솔 인터페이스
│   │   ├── Storage.py             # 저장소 관리
│   │   └── configurations/        # 개별 설정 모듈
│   ├── services/                  # 서비스 매니저
│   │   ├── Dispatcher.py          # 요청 디스패처
│   │   ├── RequestManager.py      # 요청 관리
│   │   ├── SecurityManager.py     # 보안
│   │   ├── NotificationManager.py # 알림
│   │   └── ...                    # 기타 서비스
│   ├── textui/                    # Text UI 위젯
│   └── webui/                     # Web UI
├── tests/                         # 테스트 코드
├── tools/                         # 유틸리티 도구
│   ├── hashcreds/                 # 자격 증명 해시 도구
│   └── notificationServer/        # 알림 테스트 서버
├── docker/                        # Docker 설정 파일
├── docker-compose.dev.yml         # 개발 환경 Docker Compose
├── docker-compose.prod.yml        # 프로덕션 환경 Docker Compose
├── setup.py                       # 패키지 설정
├── requirements.txt               # 의존성 목록
└── documents/                     # 프로젝트 문서
    ├── README.md                  # 이 문서
    ├── requirements.md            # 요구사항 문서
    ├── design.md                  # 설계 문서
    └── uml.md                     # UML 다이어그램
```

---

## 용어 설명

| 용어 | 설명 |
|---|---|
| **oneM2M** | 사물인터넷(IoT)을 위한 글로벌 표준 플랫폼. M2M(Machine-to-Machine) 통신의 표준화된 서비스 계층을 정의한다. |
| **CSE (Common Services Entity)** | oneM2M 아키텍처에서 공통 서비스를 제공하는 핵심 엔티티. 리소스 관리, 등록, 구독/알림 등의 기능을 제공한다. |
| **AE (Application Entity)** | CSE에 등록하여 서비스를 이용하는 애플리케이션. IoT 디바이스나 서버 측 애플리케이션이 해당된다. |
| **CSEBase** | CSE의 루트 리소스. 모든 리소스 트리의 최상위 노드이다. |
| **CNT (Container)** | 데이터를 저장하는 컨테이너 리소스. ContentInstance(CIN)의 부모 역할을 한다. |
| **CIN (ContentInstance)** | 실제 데이터를 담는 리소스. Container 하위에 생성된다. |
| **SUB (Subscription)** | 리소스 변경을 감시하는 구독 리소스. 변경 시 알림을 지정된 대상에 전송한다. |
| **ACP (Access Control Policy)** | 리소스에 대한 접근 권한을 정의하는 정책 리소스. |
| **GRP (Group)** | 여러 리소스를 그룹화하는 리소스. FanOutPoint(fopt)를 통해 그룹 전체에 요청을 전달할 수 있다. |
| **CSR (Remote CSE)** | 원격 CSE를 나타내는 리소스. CSE 간 연동에 사용된다. |
| **FCNT (FlexContainer)** | 유연한 스키마를 가진 컨테이너. 사용자 정의 속성을 가질 수 있다. |
| **TS (TimeSeries)** | 시계열 데이터를 관리하는 리소스. TimeSeriesInstance(TSI)를 포함한다. |
| **SMD (SemanticDescriptor)** | RDF 기반 시맨틱 설명을 포함하는 리소스. |
| **PCH (PollingChannel)** | 폴링 방식으로 알림을 수신하기 위한 채널 리소스. |
| **ACTR (Action)** | 리소스 변경에 따른 자동 액션을 정의하는 리소스. |
| **Originator** | 요청을 보내는 엔티티의 식별자. X-M2M-Origin 헤더로 전달된다. |
| **Structured Resource Name (SRN)** | 리소스의 계층적 경로명 (예: `/cse-in/myAE/myContainer`). |
| **Resource Identifier (RI)** | 리소스의 고유 식별자. |
| **RSC (Response Status Code)** | oneM2M 표준 응답 상태 코드 (예: 2000=OK, 2001=Created, 4103=Access Denied). |
| **RVI (Release Version Indicator)** | oneM2M 릴리스 버전을 나타내는 헤더 값. |
| **Mcx (Mcc) 바인딩** | CSE 간 또는 AE-CSE 간 통신 인터페이스 바인딩 (HTTP, CoAP, MQTT, WS). |
| **FanOutPoint (fopt)** | 그룹의 가상 자식 리소스. 이 리소스에 대한 요청은 그룹의 모든 멤버에게 전달된다. |
| **BackgroundWorkerPool** | 비동기 백그라운드 작업을 관리하는 스레드 풀. |
| **ACMEScript** | ACME CSE 내장 스크립트 언어. S-Expression 기반으로 리소스 CRUD 등을 자동화할 수 있다. |

---

## 현재는 필요 없는 파일

- `tools/Docker/Dockerfile`: 현재 표준 `scripts/*.sh` + `docker-compose.dev.yml` / `docker-compose.prod.yml` 흐름에서는 사용하지 않는다.
