# ACME oneM2M CSE - 고수준 설계 문서

## 1. 시스템 아키텍처 개요

ACME CSE는 oneM2M 표준을 구현한 계층형 아키텍처로 설계되어 있다. 프로토콜 바인딩 계층, 서비스 계층, 런타임 계층, 데이터 계층으로 구성된다.

### 1.1 시스템 아키텍처 다이어그램

```mermaid
graph TB
    subgraph "외부 클라이언트"
        AE_Client["AE (Application Entity)"]
        Remote_CSE["원격 CSE"]
        Browser["웹 브라우저"]
    end

    subgraph "프로토콜 바인딩 계층"
        HTTP["HttpServer<br/>(Flask + Waitress)"]
        CoAP["CoAPServer<br/>(CoAPthon3)"]
        MQTT["MQTTClient<br/>(paho-mqtt)"]
        WS["WebSocketServer<br/>(websockets)"]
        WebUI["WebUI<br/>(Flask)"]
    end

    subgraph "서비스 계층"
        RM["RequestManager<br/>(요청 라우팅)"]
        DISP["Dispatcher<br/>(CRUD 처리)"]
        SEC["SecurityManager<br/>(ACP/인증)"]
        REG["RegistrationManager<br/>(AE/CSE 등록)"]
        NM["NotificationManager<br/>(구독/알림)"]
        GM["GroupManager<br/>(그룹 팬아웃)"]
        REM["RemoteCSEManager<br/>(원격 CSE)"]
        AM["AnnouncementManager<br/>(공지)"]
        VAL["Validator<br/>(속성 검증)"]
        ACT["ActionManager<br/>(액션)"]
        SEM["SemanticManager<br/>(시맨틱)"]
        TM["TimeManager<br/>(시간 동기화)"]
        TSM["TimeSeriesManager<br/>(시계열)"]
        LM["LocationManager<br/>(위치)"]
    end

    subgraph "런타임 계층"
        CSE_MOD["CSE 모듈<br/>(라이프사이클)"]
        CONFIG["Configuration<br/>(설정 관리)"]
        EVT["EventManager<br/>(이벤트 버스)"]
        LOG["Logging<br/>(로깅)"]
        IMP["Importer<br/>(리소스 임포트)"]
        SCRIPT["ScriptManager<br/>(스크립트)"]
        STAT["Statistics<br/>(통계)"]
        STORE["Storage<br/>(저장소 관리)"]
        CON["Console<br/>(콘솔)"]
        TUI["TextUI<br/>(텍스트 UI)"]
    end

    subgraph "데이터 계층"
        TINY["TinyDBBinding<br/>(파일/메모리)"]
        PG["PostgreSQLBinding<br/>(PostgreSQL)"]
    end

    subgraph "리소스 모델"
        RES["Resource 기본 클래스"]
        FACTORY["Resource Factory"]
    end

    AE_Client -->|HTTP/CoAP/MQTT/WS| HTTP & CoAP & MQTT & WS
    Remote_CSE -->|HTTP/CoAP/MQTT/WS| HTTP & CoAP & MQTT & WS
    Browser --> WebUI

    HTTP --> RM
    CoAP --> RM
    MQTT --> RM
    WS --> RM
    WebUI --> HTTP

    RM --> DISP
    RM --> SEC
    DISP --> SEC
    DISP --> VAL
    DISP --> REG
    DISP --> NM
    DISP --> GM
    DISP --> REM
    DISP --> SEM
    DISP --> STORE
    DISP --> FACTORY

    REG --> EVT
    NM --> RM
    REM --> RM
    AM --> REM
    ACT --> DISP
    TSM --> NM
    LM --> NM

    CSE_MOD --> CONFIG
    CSE_MOD --> EVT
    CSE_MOD --> LOG
    CSE_MOD --> IMP
    CSE_MOD --> STORE

    STORE --> TINY
    STORE --> PG

    FACTORY --> RES
```

(Source: [acme/runtime/CSE.py](acme/runtime/CSE.py), [startup](startup))

---

## 2. 기술 스택

| 구분 | 기술 | 선정 이유 |
|---|---|---|
| **언어** | Python 3.11+ | 교육 목적에 적합한 가독성, 풍부한 라이브러리 생태계 |
| **HTTP 서버** | Flask + Waitress | 가벼운 WSGI 프레임워크, 프로덕션급 WSGI 서버 |
| **CORS** | flask-cors | Flask에 대한 간편한 CORS 지원 |
| **CoAP** | coapthon3-acme-cse | Python CoAP 구현체 (ACME CSE 커스텀 포크) |
| **MQTT** | paho-mqtt 2.x | 검증된 MQTT 클라이언트 라이브러리 |
| **WebSocket** | websockets | Python 표준 WebSocket 라이브러리 |
| **DB (경량)** | TinyDB | 설치 불필요 파일 기반 문서 DB, 교육/개발용 |
| **DB (프로덕션)** | PostgreSQL (psycopg2-binary) | 프로덕션 환경 지원, ACID 보장 |
| **직렬화** | cbor2 | CBOR 바이너리 직렬화 (oneM2M 표준) |
| **시맨틱** | rdflib | RDF 그래프 처리, SPARQL 쿼리 |
| **지리** | shapely + numpy | 지오펜싱 연산 (폴리곤 포함 판정) |
| **날짜** | isodate | ISO 8601 기간/날짜 파싱 |
| **TUI** | textual + textual-plotext + rich | 현대적 터미널 UI 프레임워크 |
| **분산 설정** | kazoo (Zookeeper) | 분산 환경 설정 관리 |
| **환경 변수** | python-dotenv | .env 파일 로드 |
| **HTTP 클라이언트** | requests | 외부 요청 전송 |
| **클립보드** | pyperclip | 콘솔에서 클립보드 복사 |
| **차트** | plotext | 터미널 차트 렌더링 |

(Source: [setup.py](setup.py))
(Source: [requirements.txt](requirements.txt))

---

## 3. 서버 부트스트랩 흐름

### 3.1 부트스트랩 시퀀스

```mermaid
flowchart TD
    A["python -m acme"] --> B["__main__.py: main()"]
    B --> C["parseArgs()<br/>커맨드라인 인자 파싱"]
    C --> D["CSE.startup(args)"]
    D --> E["CSEStatus = STARTING"]
    E --> F["EventManager() 초기화"]
    F --> G["Configuration.init(args)<br/>설정 파일 로드"]
    G --> H{"설정 로드 성공?"}
    H -->|No| I["CSEStatus = STOPPED<br/>return False"]
    H -->|Yes| J["Logging.init()<br/>로깅 초기화"]
    J --> K["BackgroundWorkerPool 설정"]
    K --> L["서비스 매니저 순차 초기화"]

    L --> L1["TextUI()"]
    L1 --> L2["Console()"]
    L2 --> L3["Storage()"]
    L3 --> L4["Statistics()"]
    L4 --> L5["RegistrationManager()"]
    L5 --> L6["Validator()"]
    L6 --> L7["Dispatcher()"]
    L7 --> L8["RequestManager()"]
    L8 --> L9["SecurityManager()"]
    L9 --> L10["HttpServer()"]
    L10 --> L11["CoAPServer()"]
    L11 --> L12["MQTTClient()"]
    L12 --> L13["WebSocketServer()"]
    L13 --> L14["NotificationManager()"]
    L14 --> L15["GroupManager()"]
    L15 --> L16["TimeSeriesManager()"]
    L16 --> L17["RemoteCSEManager()"]
    L17 --> L18["AnnouncementManager()"]
    L18 --> L19["SemanticManager()"]
    L19 --> L20["LocationManager()"]
    L20 --> L21["TimeManager()"]
    L21 --> L22["ScriptManager()"]
    L22 --> L23["ActionManager()"]

    L23 --> M["Importer().doImport()<br/>리소스/정책 임포트"]
    M --> N{"임포트 성공?"}
    N -->|No| I
    N -->|Yes| O["httpServer.run()"]
    O --> P["coapServer.run()"]
    P --> Q["mqttClient.run()"]
    Q --> R["webSocketServer.run()"]
    R --> S["Logging.queueOn()"]
    S --> T["BackgroundWorker: _startUpFinished()<br/>(지연 실행)"]
    T --> U["CSEStatus = RUNNING<br/>event.cseStartup()"]
    U --> V["CSE.run()<br/>Console.run()<br/>메인 루프 진입"]
```

(Source: [acme/runtime/CSE.py](acme/runtime/CSE.py), [startup](startup))
(Source: [acme/__main__.py](acme/__main__.py), [main](main))

### 3.2 종료 시퀀스

```mermaid
flowchart TD
    A["shutdown() 호출<br/>(SIGINT / 콘솔 / 프로그래밍)"] --> B["CSEStatus = SHUTTINGDOWN"]
    B --> C["Console.stop()<br/>메인 루프 종료"]
    C --> D["_shutdown() atexit 핸들러"]
    D --> E["Logging.queueOff()"]
    E --> F["event.cseShutdown()"]
    F --> G["서비스 역순 종료"]

    G --> G1["TextUI.shutdown()"]
    G1 --> G2["Console.shutdown()"]
    G2 --> G3["TimeManager.shutdown()"]
    G3 --> G4["LocationManager.shutdown()"]
    G4 --> G5["SemanticManager.shutdown()"]
    G5 --> G6["RemoteCSEManager.shutdown()"]
    G6 --> G7["CoAPServer.shutdown()"]
    G7 --> G8["WebSocketServer.shutdown()"]
    G8 --> G9["MQTTClient.shutdown()"]
    G9 --> G10["HttpServer.shutdown()"]
    G10 --> G11["ScriptManager.shutdown()"]
    G11 --> G12["AnnouncementManager.shutdown()"]
    G12 --> G13["TimeSeriesManager.shutdown()"]
    G13 --> G14["GroupManager.shutdown()"]
    G14 --> G15["NotificationManager.shutdown()"]
    G15 --> G16["RequestManager.shutdown()"]
    G16 --> G17["Dispatcher.shutdown()"]
    G17 --> G18["SecurityManager.shutdown()"]
    G18 --> G19["Validator.shutdown()"]
    G19 --> G20["RegistrationManager.shutdown()"]
    G20 --> G21["Statistics.shutdown()"]
    G21 --> G22["EventManager.shutdown()"]
    G22 --> G23["Storage.shutdown()"]

    G23 --> H["Logging.finit()"]
    H --> I["CSEStatus = STOPPED"]
    I --> J{"재시작 요청?"}
    J -->|Yes| K["os._exit(82)"]
    J -->|No| L["정상 종료"]
```

(Source: [acme/runtime/CSE.py](acme/runtime/CSE.py), [_shutdown](_shutdown))

---

## 4. 데이터베이스 설계

### 4.1 저장소 구조

```mermaid
erDiagram
    RESOURCES {
        string ri PK "리소스 ID"
        int ty "리소스 타입"
        string pi "부모 리소스 ID"
        string rn "리소스 이름"
        string ct "생성 시간"
        string lt "수정 시간"
        string et "만료 시간"
        json attributes "리소스 속성 (JSON)"
    }

    IDENTIFIERS {
        string ri PK "리소스 ID"
        string srn "Structured Resource Name"
        int ty "리소스 타입"
    }

    CHILDREN {
        string pi PK "부모 리소스 ID"
        string ri "자식 리소스 ID"
        int ty "자식 리소스 타입"
    }

    SUBSCRIPTIONS {
        string ri PK "구독 리소스 ID"
        string pi "부모 (감시 대상) 리소스 ID"
        json subscription_data "구독 세부 정보"
    }

    BATCH_NOTIFICATIONS {
        string ri PK "구독 리소스 ID"
        json notifications "배치 알림 데이터"
    }

    STATISTICS {
        string key PK "통계 키"
        json value "통계 값"
    }

    ACTIONS {
        string ri PK "액션 리소스 ID"
        string subject "감시 대상 리소스 ID"
        json action_data "액션 세부 정보"
    }

    REQUESTS {
        string ri PK "요청 ID"
        json request_data "요청 데이터"
    }

    SCHEDULES {
        string ri PK "스케줄 리소스 ID"
        json schedule_data "스케줄 데이터"
    }

    RESOURCES ||--o{ CHILDREN : "has children"
    RESOURCES ||--o| IDENTIFIERS : "mapped to"
    RESOURCES ||--o{ SUBSCRIPTIONS : "subscribed by"
    SUBSCRIPTIONS ||--o{ BATCH_NOTIFICATIONS : "batches"
    RESOURCES ||--o{ ACTIONS : "triggers"
    RESOURCES ||--o{ SCHEDULES : "scheduled by"
```

(Source: [acme/runtime/Storage.py](acme/runtime/Storage.py))

### 4.2 데이터베이스 바인딩 아키텍처

```mermaid
classDiagram
    class DBBinding {
        <<abstract>>
        +closeDB()
        +purgeDB()
        +backupDB(dir) bool
        +insertResource(resource, ri)
        +upsertResource(resource, ri)
        +updateResource(resource, ri)
        +deleteResource(ri)
        +searchResources(...)
    }

    class TinyDBBinding {
        -path: str
        -cacheSize: int
        +closeDB()
        +purgeDB()
        +insertResource(resource, ri)
        ...
    }

    class PostgreSQLBinding {
        -host: str
        -port: int
        -database: str
        +closeDB()
        +purgeDB()
        +insertResource(resource, ri)
        ...
    }

    class Storage {
        -db: DBBinding
        +shutdown()
        +purge()
    }

    DBBinding <|-- TinyDBBinding
    DBBinding <|-- PostgreSQLBinding
    Storage --> DBBinding : uses
```

(Source: [acme/databases/DBBinding.py](acme/databases/DBBinding.py), [DBBinding](DBBinding))
(Source: [acme/databases/TinyDBBinding.py](acme/databases/TinyDBBinding.py), [TinyDBBinding](TinyDBBinding))
(Source: [acme/databases/PostgreSQLBinding.py](acme/databases/PostgreSQLBinding.py), [PostgreSQLBinding](PostgreSQLBinding))
(Source: [acme/runtime/Storage.py](acme/runtime/Storage.py), [Storage](Storage))

---

## 5. 컴포넌트 구조 및 데이터 흐름

### 5.1 요청 처리 데이터 흐름

```mermaid
flowchart LR
    A["외부 요청<br/>(HTTP/CoAP/MQTT/WS)"] --> B["프로토콜 서버<br/>CSERequest 생성"]
    B --> C["RequestManager<br/>요청 라우팅"]
    C --> D{"로컬 요청?"}
    D -->|Yes| E["Dispatcher"]
    D -->|No| F["트랜짓 전달<br/>(원격 CSE)"]
    E --> G["SecurityManager<br/>ACP 권한 검사"]
    G --> H{"권한 있음?"}
    H -->|No| I["ORIGINATOR_HAS_NO_PRIVILEGE"]
    H -->|Yes| J{"Operation?"}
    J -->|RETRIEVE| K["processRetrieveRequest"]
    J -->|CREATE| L["processCreateRequest"]
    J -->|UPDATE| M["processUpdateRequest"]
    J -->|DELETE| N["processDeleteRequest"]
    K & L & M & N --> O["Storage<br/>DB 조작"]
    O --> P["EventManager<br/>이벤트 발행"]
    P --> Q["Result 생성"]
    Q --> R["프로토콜 서버<br/>응답 직렬화/전송"]
```

(Source: [acme/services/RequestManager.py](acme/services/RequestManager.py))
(Source: [acme/services/Dispatcher.py](acme/services/Dispatcher.py))

### 5.2 알림 데이터 흐름

```mermaid
flowchart LR
    A["리소스 변경<br/>(CREATE/UPDATE/DELETE)"] --> B["EventManager<br/>changeResource 이벤트"]
    B --> C["NotificationManager<br/>구독 확인"]
    C --> D{"매칭 구독<br/>존재?"}
    D -->|No| E["종료"]
    D -->|Yes| F["알림 내용 생성<br/>(NotificationContentType)"]
    F --> G{"전송 방식?"}
    G -->|Direct| H["RequestManager<br/>HTTP/CoAP/MQTT/WS 전송"]
    G -->|Batch| I["배치 저장<br/>타이머 만료 시 전송"]
    G -->|Polling| J["PollingChannel<br/>대기열에 추가"]
    H --> K["대상 엔드포인트"]
```

(Source: [acme/services/NotificationManager.py](acme/services/NotificationManager.py))

### 5.3 패키지 구조

```
acme/
├── __init__.py                    # 패키지 설명
├── __main__.py                    # 엔트리포인트 (main, parseArgs)
├── onboarding.py                  # 온보딩 스크립트
│
├── databases/                     # 데이터 계층
│   ├── DBBinding.py               # DB 추상 인터페이스
│   ├── TinyDBBinding.py           # TinyDB 구현
│   └── PostgreSQLBinding.py       # PostgreSQL 구현
│
├── etc/                           # 유틸리티/타입/상수
│   ├── Constants.py               # 상수 정의 (버전, 헤더, 속성명)
│   ├── Types.py                   # 타입 정의 (ResourceTypes, CSERequest 등)
│   ├── ResponseStatusCodes.py     # oneM2M 응답 상태 코드
│   ├── ACMEUtils.py               # ACME 유틸리티
│   ├── DateUtils.py               # 날짜/시간 유틸리티
│   ├── GeoTools.py                # 지오 연산 유틸리티
│   ├── IDUtils.py                 # ID 생성/변환 유틸리티
│   ├── RequestUtils.py            # 요청 유틸리티
│   ├── RichUtils.py               # Rich 콘솔 유틸리티
│   └── Utils.py                   # 일반 유틸리티
│
├── helpers/                       # 헬퍼 라이브러리
│   ├── ACMEConfiguration.py       # 설정 헬퍼
│   ├── ACMEIntEnum.py             # 확장 IntEnum
│   ├── ACMELRUCache.py            # LRU 캐시
│   ├── BackgroundWorker.py        # 백그라운드 워커 풀
│   ├── CoAPthonTools.py           # CoAP 헬퍼
│   ├── EventManager.py            # 이벤트 매니저 기본 클래스
│   ├── KeyHandler.py              # 키보드 입력 처리
│   ├── MQTTConnection.py          # MQTT 연결 관리
│   ├── MultiDict.py               # 멀티 딕셔너리
│   ├── NetworkTools.py            # 네트워크 유틸리티
│   ├── OAuth.py                   # OAuth 헬퍼
│   ├── OrderedSet.py              # 순서 보장 Set
│   ├── PerfTimer.py               # 성능 타이머
│   ├── ReadWriteLock.py           # 읽기/쓰기 락
│   ├── ResourceSemaphore.py       # 리소스 세마포어
│   ├── RingBuffer.py              # 링 버퍼
│   ├── TextTools.py               # 텍스트 유틸리티
│   ├── ThreadSafeCounter.py       # 스레드 안전 카운터
│   ├── TinyDBBetterTable.py       # TinyDB 확장 테이블
│   ├── TinyDBBufferedStorage.py   # TinyDB 버퍼 스토리지
│   ├── Zookeeper.py               # Zookeeper 클라이언트
│   └── interpreter/               # ACMEScript 인터프리터
│       ├── Interpreter.py         # 메인 인터프리터
│       ├── PContext.py             # 실행 컨텍스트
│       ├── SExprParser.py         # S-Expression 파서
│       ├── Types.py               # 인터프리터 타입
│       ├── Constants.py           # 인터프리터 상수
│       └── Exceptions.py          # 인터프리터 예외
│
├── protocols/                     # 프로토콜 바인딩 계층
│   ├── HttpServer.py              # HTTP/HTTPS 서버
│   ├── CoAPServer.py              # CoAP 서버
│   ├── MQTTClient.py              # MQTT 클라이언트
│   └── WebSocketServer.py         # WebSocket 서버
│
├── resources/                     # oneM2M 리소스 모델
│   ├── Resource.py                # 기본 리소스 클래스
│   ├── AnnounceableResource.py    # 공지 가능 리소스
│   ├── AnnouncedResource.py       # 공지된 리소스
│   ├── ContainerResource.py       # 컨테이너 기본 클래스
│   ├── VirtualResource.py         # 가상 리소스 기본 클래스
│   ├── MgmtObj.py                 # 관리 객체 기본 클래스
│   ├── Factory.py                 # 리소스 팩토리
│   ├── ACP.py, AE.py, CNT.py ... # 개별 리소스 타입 구현
│   └── mgmtobjs/                  # 관리 객체 특화
│       ├── ANI.py, BAT.py ...     # 개별 관리 객체
│       └── ...Annc.py             # 관리 객체 공지 변형
│
├── runtime/                       # 런타임 계층
│   ├── CSE.py                     # CSE 라이프사이클 관리
│   ├── Configuration.py           # 설정 관리
│   ├── Console.py                 # 콘솔 인터페이스
│   ├── Importer.py                # 리소스/정책 임포터
│   ├── Logging.py                 # 로깅
│   ├── Management.py              # 관리 기능
│   ├── Onboarding.py              # 온보딩
│   ├── ScriptManager.py           # 스크립트 매니저
│   ├── Statistics.py              # 통계
│   ├── Storage.py                 # 저장소 매니저
│   ├── TextUI.py                  # Text UI
│   └── configurations/            # 개별 설정 모듈
│       ├── CSEConfiguration.py
│       ├── HTTPServerConfiguration.py
│       └── ...Configuration.py
│
├── services/                      # 서비스 계층
│   ├── ActionManager.py           # 액션 관리
│   ├── AnnouncementManager.py     # 공지 관리
│   ├── Dispatcher.py              # 요청 디스패처
│   ├── EventManager.py            # 이벤트 관리
│   ├── GroupManager.py            # 그룹 관리
│   ├── LocationManager.py         # 위치 관리
│   ├── NotificationManager.py     # 알림 관리
│   ├── RegistrationManager.py     # 등록 관리
│   ├── RemoteCSEManager.py        # 원격 CSE 관리
│   ├── RequestManager.py          # 요청 관리
│   ├── SecurityManager.py         # 보안 관리
│   ├── SemanticManager.py         # 시맨틱 관리
│   ├── TimeManager.py             # 시간 관리
│   ├── TimeSeriesManager.py       # 시계열 관리
│   └── Validator.py               # 검증
│
├── textui/                        # Text UI 위젯
│   ├── ACMETuiApp.py              # 메인 TUI 앱
│   ├── ACMEContainerTree.py       # 리소스 트리 뷰
│   ├── ACMEContainerRequests.py   # 요청 뷰
│   └── ...                        # 기타 UI 컴포넌트
│
├── webui/                         # Web UI
│   └── webUI.py                   # Flask 기반 웹 UI
│
└── init/                          # 초기화 데이터
    ├── acme.ini.default           # 기본 설정 파일
    ├── attributePolicies.ap       # 속성 정책
    ├── complexTypePolicies.ap     # 복합 타입 정책
    ├── enumTypesPolicies.ep       # Enum 타입 정책
    ├── *.fcp                      # FlexContainer 정책
    ├── *.as                       # ACMEScript 스크립트
    └── system.scripts/            # 시스템 스크립트
```

(Source: 프로젝트 디렉토리 구조 전체)

---

## 6. 이벤트 버스 아키텍처

### 6.1 이벤트 흐름

```mermaid
flowchart TB
    subgraph "이벤트 발행자"
        P1["프로토콜 서버"]
        P2["Dispatcher"]
        P3["RegistrationManager"]
        P4["CSE 모듈"]
    end

    subgraph "EventManager (Pub/Sub 버스)"
        EB["addEvent / addHandler<br/>이벤트 등록/구독"]
    end

    subgraph "이벤트 구독자"
        S1["Statistics<br/>(카운트 증가)"]
        S2["NotificationManager<br/>(알림 전송)"]
        S3["RemoteCSEManager<br/>(원격 등록)"]
        S4["AnnouncementManager<br/>(공지)"]
        S5["GroupManager<br/>(멤버 정리)"]
        S6["ActionManager<br/>(액션 평가)"]
        S7["ScriptManager<br/>(스크립트 실행)"]
        S8["WebSocketServer<br/>(연결 정리)"]
    end

    P1 -->|"httpRetrieve, coapCreate,<br/>mqttUpdate, wsDelete"| EB
    P2 -->|"createResource, updateResource,<br/>deleteResource, changeResource"| EB
    P3 -->|"aeHasRegistered,<br/>registreeCSEHasRegistered"| EB
    P4 -->|"cseStartup, cseShutdown,<br/>cseReset, configUpdate"| EB

    EB --> S1
    EB --> S2
    EB --> S3
    EB --> S4
    EB --> S5
    EB --> S6
    EB --> S7
    EB --> S8
```

(Source: [acme/services/EventManager.py](acme/services/EventManager.py), [EventManager.__init__](EventManager.__init__))
(Source: [acme/helpers/EventManager.py](acme/helpers/EventManager.py))

---

## 7. 설정 관리 아키텍처

### 7.1 설정 로드 순서

```mermaid
flowchart TD
    A["1. acme.ini.default<br/>(기본 설정)"] --> B["2. acme.ini<br/>(사용자 설정, 덮어쓰기)"]
    B --> C["3. .env 파일<br/>(환경 변수, python-dotenv)"]
    C --> D["4. 커맨드라인 인자<br/>(최우선)"]
    D --> E["Configuration 클래스<br/>정적 속성으로 접근"]
    E --> F["configUpdate 이벤트<br/>(런타임 변경 시)"]

    Z["Zookeeper<br/>(--config-zk-host)"] -.->|"대안 경로"| E
```

(Source: [acme/runtime/Configuration.py](acme/runtime/Configuration.py), [Configuration](Configuration))
(Source: [acme/__main__.py](acme/__main__.py), [parseArgs](parseArgs))

### 7.2 주요 설정 영역

| 설정 영역 | 설명 | 설정 모듈 |
|---|---|---|
| CSE | CSE ID, 타입, 리소스 경로, 만료 간격 등 | CSEConfiguration |
| HTTP | 주소, 포트, TLS, CORS, WSGI, Basic Auth | HTTPServerConfiguration |
| CoAP | 주소, 포트, DTLS, 타임아웃 | CoAPServerConfiguration |
| MQTT | 브로커 주소, 포트, 토픽 프리픽스 | MQTTConfiguration |
| WebSocket | 주소, 포트, 활성화 여부 | WebSocketConfiguration |
| Database | 타입(tinydb/postgresql/memory), 경로, 캐시 크기 | StorageConfiguration, TinyDBBindingConfiguration, PostgreSQLBindingConfiguration |
| Logging | 레벨, 파일 로깅, 스크린 로깅 | LoggingConfiguration |
| Security | ACP 검사, 인증 파일 | SecurityServiceConfiguration |
| Console/TUI | 헤드리스, 리프레시 간격, 숨김 리소스 | ConsoleConfiguration, TextUIConfiguration |
| Scripting | 스크립트 경로, 활성화 여부 | ScriptingConfiguration |

(Source: [acme/runtime/configurations/](acme/runtime/configurations/))

---

## 8. 리소스 모델 설계

### 8.1 리소스 상속 구조

```mermaid
classDiagram
    class Resource {
        +dict: dict
        +typeShortname: str
        +initialize(pi, originator)
        +activate(parentResource, originator)
        +update(dct, originator)
        +deactivate(originator)
        +willBeRetrieved(originator, request)
        +selectAttributes(request, attributeList)
    }

    class AnnounceableResource {
        +announceAttributes: list
    }

    class AnnouncedResource {
        +lnk: str
    }

    class ContainerResource {
        +maxNrOfInstances
        +maxByteSize
    }

    class VirtualResource {
        +isVirtual() bool
        +handleRetrieveRequest()
        +handleCreateRequest()
    }

    class MgmtObj {
        +mgd: int
    }

    Resource <|-- AnnounceableResource
    Resource <|-- AnnouncedResource
    Resource <|-- VirtualResource
    AnnounceableResource <|-- ContainerResource
    AnnounceableResource <|-- MgmtObj
    AnnounceableResource <|-- AE
    AnnounceableResource <|-- ACP
    AnnounceableResource <|-- GRP
    ContainerResource <|-- CNT
    ContainerResource <|-- FCNT
    ContainerResource <|-- TS
    VirtualResource <|-- CNT_LA
    VirtualResource <|-- CNT_OL
    VirtualResource <|-- GRP_FOPT
    VirtualResource <|-- PCH_PCU
    MgmtObj <|-- FWR
    MgmtObj <|-- BAT
    MgmtObj <|-- MEM
```

(Source: [acme/resources/Resource.py](acme/resources/Resource.py), [Resource](Resource))
(Source: [acme/resources/AnnounceableResource.py](acme/resources/AnnounceableResource.py))
(Source: [acme/resources/VirtualResource.py](acme/resources/VirtualResource.py))
(Source: [acme/resources/ContainerResource.py](acme/resources/ContainerResource.py))
(Source: [acme/resources/MgmtObj.py](acme/resources/MgmtObj.py))

### 8.2 리소스 팩토리 패턴

리소스 생성 시 `Factory.resourceFromDict()` 함수가 JSON 딕셔너리에서 리소스 타입을 판별하여 적절한 클래스를 인스턴스화한다. 각 리소스 타입은 `ResourceTypes` enum에 매핑되며, 팩토리 콜백 등록을 통해 확장이 가능하다.

(Source: [acme/resources/Factory.py](acme/resources/Factory.py), [resourceFromDict](resourceFromDict))

---

## 9. Docker 배포 아키텍처

### 9.1 개발 환경 (docker-compose.dev.yml)

```mermaid
graph TB
    subgraph "Docker Compose - Development"
        APP["ACME CSE App<br/>Port: 8080(HTTP), 8180(HTTPS),<br/>5683/udp(CoAP)"]
        PG["PostgreSQL 16<br/>Port: 5432"]
        MOSQ["Mosquitto MQTT 2<br/>Port: 1883, 9001"]
        ZK["Zookeeper 7.4<br/>Port: 2181"]
        ADM["Adminer 4<br/>Port: 8081"]
    end

    APP -->|"POSTGRES_HOST"| PG
    APP -->|"MQTT_HOST"| MOSQ
    APP -->|"ZK_HOST"| ZK
    ADM -->|"DB 관리"| PG
```

(Source: [docker-compose.dev.yml](docker-compose.dev.yml))

---

## 10. 동시성 및 스레딩 모델

ACME CSE는 **BackgroundWorkerPool**을 통해 비동기 작업을 관리한다. 주요 동시성 패턴은 다음과 같다.

| 패턴 | 구현체 | 용도 |
|---|---|---|
| 백그라운드 워커 | BackgroundWorker / BackgroundWorkerPool | 주기적 작업 (만료 체크, 연결 모니터링 등) |
| 락 | threading.Lock | 폴링 요청 딕셔너리, 배치 알림, 통계 카운터 |
| 읽기/쓰기 락 | ReadWriteLock | 동시 읽기 허용, 쓰기 배타적 |
| 리소스 세마포어 | ResourceSemaphore (CriticalSection) | 리소스별 동시 접근 제어 (액션 평가 등) |
| 스레드 안전 카운터 | ThreadSafeCounter | WebSocket 연결 카운터 |

(Source: [acme/helpers/BackgroundWorker.py](acme/helpers/BackgroundWorker.py))
(Source: [acme/helpers/ReadWriteLock.py](acme/helpers/ReadWriteLock.py))
(Source: [acme/helpers/ResourceSemaphore.py](acme/helpers/ResourceSemaphore.py))
(Source: [acme/helpers/ThreadSafeCounter.py](acme/helpers/ThreadSafeCounter.py))
