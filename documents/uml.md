# ACME oneM2M CSE - UML 다이어그램 문서

## C-1. 유스케이스 다이어그램

> 각 유스케이스(UC-XXX)는 요구사항 문서의 사용자 시나리오(US-XXX)와 1:1 매핑된다.

```mermaid
graph TB
    subgraph "액터"
        ADMIN["시스템 관리자<br/>(P-002)"]
        DEV["IoT 개발자<br/>(P-001)"]
        RESEARCHER["교육/연구자<br/>(P-003)"]
    end

    subgraph "ACME CSE 시스템"
        UC001["UC-001: CSE 서버 시작<br/>(US-001)"]
        UC002["UC-002: AE 등록<br/>(US-002)"]
        UC003["UC-003: 리소스 CRUD<br/>(US-003)"]
        UC004["UC-004: 구독 및 알림<br/>(US-004)"]
        UC005["UC-005: 리소스 검색<br/>(US-005)"]
        UC006["UC-006: 원격 CSE 연동<br/>(US-006)"]
        UC007["UC-007: 그룹 팬아웃<br/>(US-007)"]
        UC008["UC-008: 콘솔/TUI 조작<br/>(US-008)"]
        UC009["UC-009: 스크립트 실행<br/>(US-009)"]
        UC010["UC-010: CSE 리셋<br/>(US-010)"]
    end

    ADMIN --> UC001
    ADMIN --> UC006
    ADMIN --> UC008
    ADMIN --> UC010

    DEV --> UC002
    DEV --> UC003
    DEV --> UC004
    DEV --> UC005
    DEV --> UC007

    RESEARCHER --> UC008
    RESEARCHER --> UC009

    UC002 -.->|"include"| UC003
    UC004 -.->|"include"| UC003
    UC007 -.->|"include"| UC003
```

### 유스케이스-시나리오 매핑 표

| 유스케이스 ID | 시나리오 ID | 이름 | 주요 액터 |
|---|---|---|---|
| UC-001 | US-001 | CSE 서버 시작 | 시스템 관리자 (P-002) |
| UC-002 | US-002 | AE 등록 | IoT 개발자 (P-001) |
| UC-003 | US-003 | 리소스 CRUD 작업 | IoT 개발자 (P-001) |
| UC-004 | US-004 | 구독 및 알림 수신 | IoT 개발자 (P-001) |
| UC-005 | US-005 | 리소스 검색 | IoT 개발자 (P-001) |
| UC-006 | US-006 | 원격 CSE 연동 | 시스템 관리자 (P-002) |
| UC-007 | US-007 | 그룹 팬아웃 요청 | IoT 개발자 (P-001) |
| UC-008 | US-008 | 콘솔/TUI 조작 | 시스템 관리자 (P-002), 교육/연구자 (P-003) |
| UC-009 | US-009 | 스크립트 실행 | 교육/연구자 (P-003) |
| UC-010 | US-010 | CSE 리셋 | 시스템 관리자 (P-002) |

---

## C-2. 유스케이스별 소스 코드 콜 그래프

### UC-001: CSE 서버 시작 콜 그래프

```mermaid
flowchart TD
    A["acme/__main__.py:main()"] --> B["acme/__main__.py:parseArgs()"]
    B --> C["acme/runtime/CSE.py:startup(args)"]
    C --> D["acme/services/EventManager.py:EventManager.__init__()"]
    D --> E["acme/runtime/Configuration.py:Configuration.init(args)"]
    E --> F["acme/runtime/Logging.py:Logging.init()"]
    F --> G["acme/helpers/BackgroundWorker.py:BackgroundWorkerPool.setLogger()"]
    G --> H["acme/runtime/TextUI.py:TextUI.__init__()"]
    H --> I["acme/runtime/Console.py:Console.__init__()"]
    I --> J["acme/runtime/Storage.py:Storage.__init__()"]
    J --> K["acme/runtime/Statistics.py:Statistics.__init__()"]
    K --> L["acme/services/RegistrationManager.py:RegistrationManager.__init__()"]
    L --> M["acme/services/Validator.py:Validator.__init__()"]
    M --> N["acme/services/Dispatcher.py:Dispatcher.__init__()"]
    N --> O["acme/services/RequestManager.py:RequestManager.__init__()"]
    O --> P["acme/services/SecurityManager.py:SecurityManager.__init__()"]
    P --> Q["acme/protocols/HttpServer.py:HttpServer.__init__()"]
    Q --> R["acme/protocols/CoAPServer.py:CoAPServer.__init__()"]
    R --> S["acme/protocols/MQTTClient.py:MQTTClient.__init__()"]
    S --> T["acme/protocols/WebSocketServer.py:WebSocketServer.__init__()"]
    T --> U["acme/services/NotificationManager.py:NotificationManager.__init__()"]
    U --> V["acme/services/GroupManager.py:GroupManager.__init__()"]
    V --> W["acme/services/TimeSeriesManager.py:TimeSeriesManager.__init__()"]
    W --> X["acme/services/RemoteCSEManager.py:RemoteCSEManager.__init__()"]
    X --> Y["acme/services/AnnouncementManager.py:AnnouncementManager.__init__()"]
    Y --> Z["acme/services/SemanticManager.py:SemanticManager.__init__()"]
    Z --> AA["acme/services/LocationManager.py:LocationManager.__init__()"]
    AA --> AB["acme/services/TimeManager.py:TimeManager.__init__()"]
    AB --> AC["acme/runtime/ScriptManager.py:ScriptManager.__init__()"]
    AC --> AD["acme/services/ActionManager.py:ActionManager.__init__()"]
    AD --> AE["acme/runtime/Importer.py:Importer.__init__()"]
    AE --> AF["acme/runtime/Importer.py:Importer.doImport()"]
    AF --> AG["acme/protocols/HttpServer.py:HttpServer.run()"]
    AG --> AH["acme/protocols/CoAPServer.py:CoAPServer.run()"]
    AH --> AI["acme/protocols/MQTTClient.py:MQTTClient.run()"]
    AI --> AJ["acme/protocols/WebSocketServer.py:WebSocketServer.run()"]
    AJ --> AK["acme/runtime/CSE.py:run()"]
    AK --> AL["acme/runtime/Console.py:Console.run()"]
```

### UC-002: AE 등록 콜 그래프

```mermaid
flowchart TD
    A["acme/protocols/HttpServer.py:handlePOST()"] --> B["acme/services/RequestManager.py:RequestManager.handleRequest()"]
    B --> C["acme/services/Dispatcher.py:Dispatcher.processCreateRequest()"]
    C --> D["acme/services/SecurityManager.py:SecurityManager.hasAccess()"]
    D --> E["acme/services/RegistrationManager.py:RegistrationManager.checkResourceCreation()"]
    E --> F["acme/services/RegistrationManager.py:RegistrationManager.handleAERegistration()"]
    F --> G["acme/etc/IDUtils.py:uniqueAEI()"]
    G --> H["acme/resources/Factory.py:resourceFromDict()"]
    H --> I["acme/resources/AE.py:AE.__init__()"]
    I --> J["acme/resources/Resource.py:Resource.initialize()"]
    J --> K["acme/services/Validator.py:Validator.validateAttribute()"]
    K --> L["acme/runtime/Storage.py:Storage.createResource()"]
    L --> M["acme/services/EventManager.py:EventManager.createResource()"]
    M --> N["acme/services/EventManager.py:EventManager.aeHasRegistered()"]
```

### UC-003: 리소스 CRUD 콜 그래프

```mermaid
flowchart TD
    subgraph "CREATE"
        C1["protocols/HttpServer.py:handlePOST()"] --> C2["services/RequestManager.py:handleRequest()"]
        C2 --> C3["services/Dispatcher.py:processCreateRequest()"]
        C3 --> C4["services/SecurityManager.py:hasAccess()"]
        C4 --> C5["resources/Factory.py:resourceFromDict()"]
        C5 --> C6["runtime/Storage.py:createResource()"]
        C6 --> C7["services/EventManager.py:createResource()"]
    end

    subgraph "RETRIEVE"
        R1["protocols/HttpServer.py:handleGET()"] --> R2["services/RequestManager.py:handleRequest()"]
        R2 --> R3["services/Dispatcher.py:processRetrieveRequest()"]
        R3 --> R4["services/SecurityManager.py:hasAccess()"]
        R4 --> R5["services/Dispatcher.py:retrieveResource()"]
        R5 --> R6["runtime/Storage.py:retrieveResource()"]
    end

    subgraph "UPDATE"
        U1["protocols/HttpServer.py:handlePUT()"] --> U2["services/RequestManager.py:handleRequest()"]
        U2 --> U3["services/Dispatcher.py:processUpdateRequest()"]
        U3 --> U4["services/SecurityManager.py:hasAccess()"]
        U4 --> U5["services/Validator.py:validateAttribute()"]
        U5 --> U6["runtime/Storage.py:updateResource()"]
        U6 --> U7["services/EventManager.py:updateResource()"]
    end

    subgraph "DELETE"
        D1["protocols/HttpServer.py:handleDELETE()"] --> D2["services/RequestManager.py:handleRequest()"]
        D2 --> D3["services/Dispatcher.py:processDeleteRequest()"]
        D3 --> D4["services/SecurityManager.py:hasAccess()"]
        D4 --> D5["runtime/Storage.py:deleteResource()"]
        D5 --> D6["services/EventManager.py:deleteResource()"]
    end
```

### UC-004: 구독 및 알림 콜 그래프

```mermaid
flowchart TD
    A["protocols/HttpServer.py:handlePOST()"] --> B["services/RequestManager.py:handleRequest()"]
    B --> C["services/Dispatcher.py:processCreateRequest()"]
    C --> D["resources/SUB.py:SUB.activate()"]
    D --> E["services/NotificationManager.py:addSubscription()"]
    E --> F["services/NotificationManager.py:sendSubscriptionVerification()"]
    F --> G["services/RequestManager.py:sendRequest()"]

    H["리소스 변경 발생"] --> I["services/EventManager.py:changeResource()"]
    I --> J["services/NotificationManager.py:handleResourceChange()"]
    J --> K["services/NotificationManager.py:checkSubscriptions()"]
    K --> L{"알림 유형?"}
    L -->|Direct| M["services/RequestManager.py:sendRequest()"]
    L -->|Batch| N["services/NotificationManager.py:storeBatchNotification()"]
    L -->|Polling| O["services/RequestManager.py:addPollingRequest()"]
```

### UC-005: 리소스 검색 콜 그래프

```mermaid
flowchart TD
    A["protocols/HttpServer.py:handleGET()"] --> B["services/RequestManager.py:handleRequest()"]
    B --> C["services/Dispatcher.py:processRetrieveRequest()"]
    C --> D{"sqi 파라미터?"}
    D -->|"시맨틱 검색"| E["services/Dispatcher.py:discoverResources()<br/>(ty=SMD 필터)"]
    E --> F["services/SemanticManager.py:executeSemanticDiscoverySPARQLQuery()"]
    D -->|"일반 검색"| G["services/Dispatcher.py:discoverResources()"]
    G --> H["services/SecurityManager.py:hasAccess()<br/>(DISCOVERY 권한)"]
    H --> I["runtime/Storage.py:searchResources()"]
    I --> J["services/Dispatcher.py:_resourcesToURIList()"]
```

### UC-006: 원격 CSE 연동 콜 그래프

```mermaid
flowchart TD
    A["CSE 시작 완료"] --> B["services/EventManager.py:cseStartup()"]
    B --> C["services/RemoteCSEManager.py:start()"]
    C --> D["services/RemoteCSEManager.py:_connectToRegistrar()"]
    D --> E["services/RequestManager.py:sendCreateRequest()"]
    E --> F["원격 CSE에 CSR 생성"]
    F --> G["services/EventManager.py:registeredToRegistrarCSE()"]
    G --> H["services/AnnouncementManager.py:handleRegisteredToRegistrarCSE()"]

    I["주기적 모니터링"] --> J["helpers/BackgroundWorker.py:BackgroundWorker"]
    J --> K["services/RemoteCSEManager.py:connectionMonitor()"]
    K --> L{"연결 상태?"}
    L -->|"정상"| M["계속 모니터링"]
    L -->|"끊김"| N["재연결 시도"]
```

### UC-007: 그룹 팬아웃 콜 그래프

```mermaid
flowchart TD
    A["protocols/HttpServer.py:handleGET()"] --> B["services/RequestManager.py:handleRequest()"]
    B --> C["services/Dispatcher.py:processRetrieveRequest()"]
    C --> D["services/Dispatcher.py:_getFanoutPointResource()"]
    D --> E["resources/GRP_FOPT.py:GRP_FOPT.handleRetrieveRequest()"]
    E --> F["services/GroupManager.py:foptRequest()"]
    F --> G["멤버별 요청 생성"]
    G --> H["services/Dispatcher.py:processRetrieveRequest()<br/>(각 멤버에 대해)"]
    H --> I["결과 취합"]
    I --> J["Result 반환"]
```

### UC-008: 콘솔/TUI 조작 콜 그래프

```mermaid
flowchart TD
    A["acme/runtime/CSE.py:run()"] --> B["acme/runtime/Console.py:Console.run()"]
    B --> C["acme/helpers/KeyHandler.py:loop()"]
    C --> D{"키보드 입력"}
    D -->|"T"| E["Console:리소스 트리 표시"]
    D -->|"I"| F["Console:리소스 검사"]
    D -->|"S"| G["Console:통계 표시"]
    D -->|"C"| H["Console:설정 표시"]
    D -->|"Z"| I["Console:스크립트 실행"]
    D -->|"Q"| J["CSE.shutdown()"]
    D -->|"Ctrl+C"| J

    K["--textui 옵션"] --> L["acme/runtime/TextUI.py:TextUI.run()"]
    L --> M["acme/textui/ACMETuiApp.py:ACMETuiApp.run()"]
```

### UC-009: 스크립트 실행 콜 그래프

```mermaid
flowchart TD
    A["acme/runtime/Importer.py:doImport()"] --> B["acme/runtime/ScriptManager.py:loadScripts()"]
    B --> C[".as 파일 파싱"]
    C --> D["메타 태그 추출<br/>(@init, @onStartup 등)"]

    E["CSE 시작 완료"] --> F["services/EventManager.py:cseStartup()"]
    F --> G["runtime/ScriptManager.py:onStartup 스크립트 실행"]
    G --> H["helpers/interpreter/Interpreter.py:Interpreter.run()"]
    H --> I["helpers/interpreter/SExprParser.py:parse()"]
    I --> J["helpers/interpreter/PContext.py:PContext.execute()"]

    K["cron 스케줄 매칭"] --> L["helpers/BackgroundWorker.py:BackgroundWorker"]
    L --> M["runtime/ScriptManager.py:실행"]
    M --> H
```

### UC-010: CSE 리셋 콜 그래프

```mermaid
flowchart TD
    A["Console 명령 또는<br/>스크립트 호출"] --> B["acme/runtime/CSE.py:resetCSE()"]
    B --> C["CSEStatus = RESETTING"]
    C --> D["protocols/HttpServer.py:HttpServer.pause()"]
    D --> E["protocols/MQTTClient.py:MQTTClient.pause()"]
    E --> F["protocols/WebSocketServer.py:WebSocketServer.shutdown()"]
    F --> G["protocols/CoAPServer.py:CoAPServer.pause()"]
    G --> H["runtime/Storage.py:Storage.purge()"]
    H --> I["services/EventManager.py:cseReset()<br/>(동기 실행)"]
    I --> J["runtime/Importer.py:Importer.doImport()"]
    J --> K["services/RemoteCSEManager.py:RemoteCSEManager.restart()"]
    K --> L["protocols/CoAPServer.py:CoAPServer.unpause()"]
    L --> M["protocols/WebSocketServer.py:WebSocketServer.run()"]
    M --> N["protocols/MQTTClient.py:MQTTClient.unpause()"]
    N --> O["protocols/HttpServer.py:HttpServer.unpause()"]
    O --> P["services/EventManager.py:cseRestarted()"]
    P --> Q["CSEStatus = RUNNING"]
```

---

## C-3. 시퀀스 다이어그램

### UC-001: CSE 서버 시작 시퀀스

```mermaid
sequenceDiagram
    participant User as 사용자
    participant Main as __main__
    participant CSE as CSE 모듈
    participant Config as Configuration
    participant EVT as EventManager
    participant LOG as Logging
    participant Services as 서비스 매니저들
    participant IMP as Importer
    participant Protocols as 프로토콜 서버들
    participant Console as Console

    User->>Main: python -m acme [args]
    Main->>Main: parseArgs()
    Main->>CSE: startup(args)
    CSE->>EVT: EventManager()
    CSE->>Config: Configuration.init(args)
    Config-->>CSE: 설정 로드 완료
    CSE->>LOG: Logging.init()
    loop 서비스 매니저 초기화
        CSE->>Services: Manager.__init__()
        Services->>EVT: addHandler(이벤트, 핸들러)
    end
    CSE->>IMP: Importer.doImport()
    IMP-->>CSE: 임포트 완료
    CSE->>Protocols: httpServer.run()
    CSE->>Protocols: coapServer.run()
    CSE->>Protocols: mqttClient.run()
    CSE->>Protocols: webSocketServer.run()
    Note over CSE: BackgroundWorker로 지연 실행
    CSE->>EVT: cseStartup 이벤트 발행
    CSE->>CSE: CSEStatus = RUNNING
    Main->>CSE: CSE.run()
    CSE->>Console: Console.run()
    Note over Console: 메인 루프 (키보드 입력 대기)
```

### UC-002: AE 등록 시퀀스

```mermaid
sequenceDiagram
    participant Client as AE 클라이언트
    participant HTTP as HttpServer
    participant RM as RequestManager
    participant DISP as Dispatcher
    participant SEC as SecurityManager
    participant REG as RegistrationManager
    participant FAC as Factory
    participant STORE as Storage
    participant EVT as EventManager

    Client->>HTTP: POST /cse-id (AE 생성 요청)
    HTTP->>HTTP: CSERequest 생성
    HTTP->>RM: handleRequest(request)
    RM->>DISP: processCreateRequest(request)
    DISP->>SEC: hasAccess(originator, parent, CREATE)
    SEC-->>DISP: 권한 확인 OK
    DISP->>REG: checkResourceCreation(resource, originator)
    REG->>REG: handleAERegistration()
    REG-->>DISP: AE-ID 할당 완료
    DISP->>FAC: resourceFromDict(dct)
    FAC-->>DISP: AE 인스턴스
    DISP->>STORE: createResource(ae)
    STORE-->>DISP: 저장 완료
    DISP->>EVT: createResource(ae)
    DISP->>EVT: aeHasRegistered(ae)
    DISP-->>RM: Result(201 Created)
    RM-->>HTTP: Result
    HTTP-->>Client: 201 Created + AE JSON
```

### UC-003: 리소스 RETRIEVE 시퀀스

```mermaid
sequenceDiagram
    participant Client as 클라이언트
    participant HTTP as HttpServer
    participant RM as RequestManager
    participant DISP as Dispatcher
    participant SEC as SecurityManager
    participant STORE as Storage

    Client->>HTTP: GET /cse-id/ae-id/cnt-name
    HTTP->>HTTP: CSERequest 생성
    HTTP->>RM: handleRequest(request)
    RM->>DISP: processRetrieveRequest(request)
    DISP->>DISP: handleOperationExecutionTime()
    DISP->>DISP: checkRequestExpiration()
    DISP->>DISP: _checkHybridID() (SRN/RI 변환)
    alt 가상 리소스 (la/ol)
        DISP->>DISP: _latestOldestResource()
        DISP-->>RM: 가상 리소스 처리 결과
    else 일반 리소스
        DISP->>STORE: retrieveResource(id)
        STORE-->>DISP: Resource 객체
        DISP->>SEC: hasAccess(originator, resource, RETRIEVE)
        SEC-->>DISP: 권한 확인 OK
        DISP-->>RM: Result(200 OK, resource)
    end
    RM-->>HTTP: Result
    HTTP-->>Client: 200 OK + Resource JSON
```

### UC-004: 구독 및 알림 시퀀스

```mermaid
sequenceDiagram
    participant Client as 구독자
    participant HTTP as HttpServer
    participant DISP as Dispatcher
    participant NM as NotificationManager
    participant RM as RequestManager
    participant Target as 알림 대상

    Note over Client,Target: 1. 구독 생성
    Client->>HTTP: POST /resource (SUB 생성, ty=23)
    HTTP->>DISP: processCreateRequest()
    DISP->>NM: addSubscription()
    NM->>RM: sendSubscriptionVerification()
    RM->>Target: 구독 검증 알림
    Target-->>RM: 200 OK
    DISP-->>Client: 201 Created

    Note over Client,Target: 2. 알림 발생
    Client->>HTTP: PUT /resource (리소스 갱신)
    HTTP->>DISP: processUpdateRequest()
    DISP->>DISP: updateResource()
    DISP->>NM: 리소스 변경 이벤트 (changeResource)
    NM->>NM: checkSubscriptions()
    NM->>NM: 알림 내용 생성
    NM->>RM: sendNotification()
    RM->>Target: 알림 전송
    Target-->>RM: 200 OK
```

### UC-010: CSE 리셋 시퀀스

```mermaid
sequenceDiagram
    participant Admin as 관리자
    participant Console as Console
    participant CSE as CSE 모듈
    participant HTTP as HttpServer
    participant MQTT as MQTTClient
    participant WS as WebSocketServer
    participant CoAP as CoAPServer
    participant STORE as Storage
    participant EVT as EventManager
    participant IMP as Importer
    participant REM as RemoteCSEManager

    Admin->>Console: 리셋 명령
    Console->>CSE: resetCSE()
    CSE->>CSE: CSEStatus = RESETTING
    CSE->>HTTP: pause()
    CSE->>MQTT: pause()
    CSE->>WS: shutdown()
    CSE->>CoAP: pause()
    CSE->>STORE: purge()
    STORE-->>CSE: DB 초기화 완료
    CSE->>EVT: cseReset() (동기)
    Note over EVT: 모든 핸들러에 리셋 알림
    CSE->>IMP: doImport()
    IMP-->>CSE: 리소스 재임포트 완료
    CSE->>REM: restart()
    CSE->>CoAP: unpause()
    CSE->>WS: run()
    CSE->>MQTT: unpause()
    CSE->>HTTP: unpause()
    CSE->>EVT: cseRestarted()
    CSE->>CSE: CSEStatus = RUNNING
    CSE-->>Console: 리셋 완료
```

---

## C-4. 클래스 다이어그램

### 핵심 서비스 클래스

```mermaid
classDiagram
    class CSE {
        <<module>>
        +action: ActionManager
        +announce: AnnouncementManager
        +coapServer: CoAPServer
        +console: Console
        +dispatcher: Dispatcher
        +event: EventManager
        +groupResource: GroupManager
        +httpServer: HttpServer
        +importer: Importer
        +location: LocationManager
        +mqttClient: MQTTClient
        +notification: NotificationManager
        +registration: RegistrationManager
        +remote: RemoteCSEManager
        +request: RequestManager
        +script: ScriptManager
        +security: SecurityManager
        +semantic: SemanticManager
        +statistics: Statistics
        +storage: Storage
        +textUI: TextUI
        +time: TimeManager
        +timeSeries: TimeSeriesManager
        +validator: Validator
        +webSocketServer: WebSocketServer
        +startup(args) bool
        +shutdown()
        +run()
        +resetCSE()
        +restartCSE()
    }

    class Dispatcher {
        +sortDiscoveryResources: bool
        +processRetrieveRequest(request, originator) Result
        +processCreateRequest(request, originator) Result
        +processUpdateRequest(request, originator) Result
        +processDeleteRequest(request, originator) Result
        +retrieveResource(id, originator) Resource
        +discoverResources(id, originator, filterCriteria) list
        +shutdown() bool
    }

    class RequestManager {
        +requestHandlers: dict
        +flexBlockingBlocking: bool
        +requestRingBuffer: RingBuffer
        +handleRequest(request) Result
        +handleTransitRetrieveRequest(request) Result
        +sendRequest(url, originator, ...) Result
        +shutdown() bool
    }

    class SecurityManager {
        +httpBasicAuthData: dict
        +httpTokenAuthData: dict
        +requestCredentials: list
        +hasAccess(originator, resource, permission) bool
        +hasAccessToPollingChannel(originator, pcu) bool
        +shutdown() bool
    }

    class RegistrationManager {
        +expWorker: BackgroundWorker
        +checkResourceCreation(resource, originator) str
        +handleAERegistration(resource, originator) str
        +startExpirationMonitor()
        +stopExpirationMonitor()
        +shutdown() bool
    }

    class NotificationManager {
        +lockBatchNotification: Lock
        +lockNotificationEventStats: Lock
        +shutdown() bool
    }

    class Storage {
        +db: DBBinding
        +createResource(resource)
        +retrieveResource(ri) Resource
        +updateResource(resource)
        +deleteResource(resource)
        +purge()
        +shutdown() bool
    }

    CSE --> Dispatcher
    CSE --> RequestManager
    CSE --> SecurityManager
    CSE --> RegistrationManager
    CSE --> NotificationManager
    CSE --> Storage
    Dispatcher --> SecurityManager : 권한 검사
    Dispatcher --> Storage : 데이터 접근
    RequestManager --> Dispatcher : 요청 전달
```

### 리소스 클래스 계층

```mermaid
classDiagram
    class Resource {
        +dict: dict
        +typeShortname: str
        +_excludeFromUpdate: list
        +inheritACP: bool
        +initialize(pi, originator)
        +activate(parentResource, originator)
        +update(dct, originator)
        +deactivate(originator)
        +willBeRetrieved(originator, request)
        +selectAttributes(request, attrList)
        +ri: str
        +ty: int
        +pi: str
        +rn: str
        +ct: str
        +lt: str
        +et: str
    }

    class AnnounceableResource {
        +announceAttributes: list
        +announceTo: list
    }

    class AnnouncedResource {
        +lnk: str
    }

    class ContainerResource {
        +maxNrOfInstances: int
        +maxByteSize: int
        +currentNrOfInstances: int
        +currentByteSize: int
    }

    class VirtualResource {
        +isVirtual() bool
        +handleRetrieveRequest(request, originator) Result
        +handleCreateRequest(request, id, originator) Result
    }

    class MgmtObj {
        +mgd: int
    }

    class MgmtObjAnnc {
        +mgd: int
    }

    class CSEBase {
        +csi: str
        +cst: int
    }

    class AE {
        +aei: str
        +api: str
    }

    class CNT {
        +mni: int
        +mbs: int
    }

    class CIN {
        +con: str
        +cs: int
    }

    class SUB {
        +nu: list
        +enc: dict
    }

    class GRP {
        +mid: list
        +mnm: int
        +mt: int
    }

    class FCNT {
        +cnd: str
    }

    class ACP {
        +pv: dict
        +pvs: dict
    }

    Resource <|-- AnnounceableResource
    Resource <|-- AnnouncedResource
    Resource <|-- VirtualResource
    AnnounceableResource <|-- ContainerResource
    AnnounceableResource <|-- AE
    AnnounceableResource <|-- ACP
    AnnounceableResource <|-- GRP
    AnnounceableResource <|-- MgmtObj
    AnnouncedResource <|-- MgmtObjAnnc
    ContainerResource <|-- CNT
    ContainerResource <|-- FCNT
    Resource <|-- CSEBase
    Resource <|-- CIN
    Resource <|-- SUB
    MgmtObj <|-- FWR
    MgmtObj <|-- BAT
    MgmtObj <|-- MEM
```

### 프로토콜 서버 클래스

```mermaid
classDiagram
    class HttpServer {
        +flaskApp: Flask
        +webui: WebUI
        +isStopped: bool
        +serverID: str
        +run() bool
        +shutdown() bool
        +pause()
        +unpause()
        +handleGET(path) Response
        +handlePOST(path) Response
        +handlePUT(path) Response
        +handleDELETE(path) Response
        +addEndpoint(rule, handler, methods)
    }

    class CoAPServer {
        +run() bool
        +shutdown() bool
        +pause()
        +unpause()
    }

    class ACMECoAPHandler {
        +coapServer: ACMECoAPServer
    }

    class MQTTClient {
        +run() bool
        +shutdown() bool
        +pause()
        +unpause()
    }

    class MQTTClientHandler {
        +mqttClient: MQTTClient
        +topicPrefixCount: int
        +operationEvents: dict
        +onConnect(connection) bool
        +onDisconnect(connection) bool
    }

    class WebSocketServer {
        +websocketServer: WSServer
        +wsConnections: dict
        +associatedConnections: dict
        +connectionUsedCounter: dict
        +isPaused: bool
        +run() bool
        +shutdown() bool
    }

    class WebUI {
        +flaskApp: Flask
        +webuiRoot: str
        +defaultRI: str
        +defaultOriginator: str
    }

    CoAPServer --> ACMECoAPHandler
    MQTTClient --> MQTTClientHandler
    HttpServer --> WebUI
```

### 데이터베이스 바인딩 클래스

```mermaid
classDiagram
    class DBBinding {
        <<abstract>>
        +closeDB()*
        +purgeDB()*
        +backupDB(dir)* bool
        +insertResource(resource, ri)*
        +upsertResource(resource, ri)*
        +updateResource(resource, ri)*
        +deleteResource(ri)*
        +searchResources(ri, csi, srn, pi, ty, ...) list
        +hasResource(ri, srn) bool
        +countResources() int
        +searchByFragment(dct) list
    }

    class TinyDBBinding {
        -path: str
        -postfix: str
        -cacheSize: int
        +closeDB()
        +purgeDB()
        +backupDB(dir) bool
        +insertResource(resource, ri)
        +upsertResource(resource, ri)
        +updateResource(resource, ri)
        +deleteResource(ri)
    }

    class PostgreSQLBinding {
        -host: str
        -port: int
        -database: str
        -user: str
        -password: str
        +closeDB()
        +purgeDB()
        +backupDB(dir) bool
        +insertResource(resource, ri)
    }

    DBBinding <|-- TinyDBBinding
    DBBinding <|-- PostgreSQLBinding
```

---

## C-5. 컴포넌트 다이어그램

```mermaid
graph TB
    subgraph "ACME CSE"
        subgraph "프로토콜 바인딩 컴포넌트"
            HTTP_COMP["<<component>><br/>HttpServer<br/>(Flask + Waitress)"]
            COAP_COMP["<<component>><br/>CoAPServer<br/>(CoAPthon3)"]
            MQTT_COMP["<<component>><br/>MQTTClient<br/>(paho-mqtt)"]
            WS_COMP["<<component>><br/>WebSocketServer<br/>(websockets)"]
            WEBUI_COMP["<<component>><br/>WebUI<br/>(Flask)"]
        end

        subgraph "요청 처리 컴포넌트"
            REQ_COMP["<<component>><br/>RequestManager<br/>(요청 라우팅/전달)"]
            DISP_COMP["<<component>><br/>Dispatcher<br/>(CRUD 디스패치)"]
            SEC_COMP["<<component>><br/>SecurityManager<br/>(ACP/인증)"]
            VAL_COMP["<<component>><br/>Validator<br/>(속성 검증)"]
        end

        subgraph "도메인 서비스 컴포넌트"
            REG_COMP["<<component>><br/>RegistrationManager<br/>(등록/만료)"]
            NM_COMP["<<component>><br/>NotificationManager<br/>(구독/알림)"]
            GRP_COMP["<<component>><br/>GroupManager<br/>(그룹/팬아웃)"]
            REM_COMP["<<component>><br/>RemoteCSEManager<br/>(원격 CSE)"]
            ANN_COMP["<<component>><br/>AnnouncementManager<br/>(공지)"]
            ACT_COMP["<<component>><br/>ActionManager<br/>(액션)"]
            SEM_COMP["<<component>><br/>SemanticManager<br/>(시맨틱)"]
            TM_COMP["<<component>><br/>TimeManager<br/>(시간)"]
            TSM_COMP["<<component>><br/>TimeSeriesManager<br/>(시계열)"]
            LOC_COMP["<<component>><br/>LocationManager<br/>(위치)"]
        end

        subgraph "런타임 인프라 컴포넌트"
            CSE_COMP["<<component>><br/>CSE 모듈<br/>(라이프사이클)"]
            CFG_COMP["<<component>><br/>Configuration<br/>(설정)"]
            EVT_COMP["<<component>><br/>EventManager<br/>(이벤트 버스)"]
            LOG_COMP["<<component>><br/>Logging<br/>(로깅)"]
            IMP_COMP["<<component>><br/>Importer<br/>(임포트)"]
            SCR_COMP["<<component>><br/>ScriptManager<br/>(스크립트)"]
            STAT_COMP["<<component>><br/>Statistics<br/>(통계)"]
            CON_COMP["<<component>><br/>Console/TextUI<br/>(UI)"]
        end

        subgraph "데이터 컴포넌트"
            STORE_COMP["<<component>><br/>Storage<br/>(저장소 관리)"]
            TINY_COMP["<<component>><br/>TinyDBBinding<br/>(파일/메모리)"]
            PG_COMP["<<component>><br/>PostgreSQLBinding<br/>(PostgreSQL)"]
        end

        subgraph "리소스 모델 컴포넌트"
            RES_COMP["<<component>><br/>Resource 모델<br/>(40+ 리소스 타입)"]
            FAC_COMP["<<component>><br/>Factory<br/>(리소스 생성)"]
        end
    end

    subgraph "외부 시스템"
        EXT_AE["<<external>><br/>Application Entity"]
        EXT_CSE["<<external>><br/>원격 CSE"]
        EXT_MQTT["<<external>><br/>MQTT Broker"]
        EXT_ZK["<<external>><br/>Zookeeper"]
        EXT_PG["<<external>><br/>PostgreSQL DB"]
    end

    %% 프로토콜 -> 요청 처리
    HTTP_COMP --> REQ_COMP
    COAP_COMP --> REQ_COMP
    MQTT_COMP --> REQ_COMP
    WS_COMP --> REQ_COMP
    WEBUI_COMP --> HTTP_COMP

    %% 요청 처리 -> 도메인
    REQ_COMP --> DISP_COMP
    DISP_COMP --> SEC_COMP
    DISP_COMP --> VAL_COMP
    DISP_COMP --> REG_COMP
    DISP_COMP --> NM_COMP
    DISP_COMP --> GRP_COMP
    DISP_COMP --> SEM_COMP

    %% 도메인 -> 인프라
    DISP_COMP --> STORE_COMP
    DISP_COMP --> FAC_COMP
    REM_COMP --> REQ_COMP
    ANN_COMP --> REM_COMP
    ACT_COMP --> DISP_COMP

    %% 데이터
    STORE_COMP --> TINY_COMP
    STORE_COMP --> PG_COMP
    FAC_COMP --> RES_COMP

    %% 런타임
    CSE_COMP --> CFG_COMP
    CSE_COMP --> EVT_COMP
    CSE_COMP --> LOG_COMP
    CSE_COMP --> IMP_COMP

    %% 이벤트 버스 (핵심 연결)
    EVT_COMP -.-> STAT_COMP
    EVT_COMP -.-> NM_COMP
    EVT_COMP -.-> REM_COMP
    EVT_COMP -.-> ACT_COMP
    EVT_COMP -.-> SCR_COMP

    %% 외부 연결
    EXT_AE --> HTTP_COMP
    EXT_AE --> COAP_COMP
    EXT_AE --> WS_COMP
    EXT_CSE --> HTTP_COMP
    MQTT_COMP --> EXT_MQTT
    CFG_COMP -.-> EXT_ZK
    PG_COMP --> EXT_PG
```

(Source: [acme/runtime/CSE.py](acme/runtime/CSE.py), [startup](startup) - 컴포넌트 초기화 순서 및 의존성)
