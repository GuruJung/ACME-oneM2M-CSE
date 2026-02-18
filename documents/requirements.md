# ACME oneM2M CSE - 요구사항 문서

## 1. 프로젝트 개요

ACME CSE(Common Services Entity)는 oneM2M 표준을 구현한 오픈 소스 CSE 미들웨어로, 교육 및 개발 목적으로 설계되었다. Python 3.11 이상에서 동작하며, IoT 디바이스와 애플리케이션 간의 표준화된 통신을 제공한다.

- **버전**: 2025.11
- **라이선스**: BSD 3-Clause License
- **저자**: Andreas Kraft
- **엔트리포인트**: `acme/__main__.py` -> `main()`

(Source: [acme/__main__.py](acme/__main__.py), [main](main))
(Source: [acme/etc/Constants.py](acme/etc/Constants.py), [Constants](Constants))

---

## 2. 사용자 페르소나

### P-001: IoT 개발자
- oneM2M 표준 기반의 IoT 시스템을 개발하는 소프트웨어 엔지니어
- AE(Application Entity) 등록, 리소스 CRUD, 구독/알림 기능을 활용한다

### P-002: 시스템 관리자
- CSE를 배포하고 운영하며, 설정 관리 및 모니터링을 수행한다
- Docker 환경 또는 직접 설치 환경에서 서버를 관리한다

### P-003: 교육/연구자
- oneM2M 표준을 학습하고 실험하는 학생 또는 연구원
- Text UI, Web UI를 통해 리소스 트리를 탐색하고, 스크립트를 실행한다

---

## 3. 기능적 요구사항

### 3.1 서버 시작 및 생명주기 관리

#### FR-001: CSE 서버 시작
- **설명**: 커맨드라인 인자를 파싱하고, 설정을 로드하여 CSE를 초기화한다
- **입력**: 커맨드라인 인자 (--config, --http-port, --db-type, --headless 등)
- **출력**: CSE가 RUNNING 상태로 전환
- **비즈니스 규칙**:
  - Python 3.11 이상이어야 한다
  - 설정 파일이 유효해야 한다
  - 모든 필수 모듈이 임포트 가능해야 한다
- **에러 처리**:
  - Python 버전 불일치 시 종료
  - 모듈 임포트 실패 시 pip install 제안
  - 설정 초기화 실패 시 CSEStatus.STOPPED로 전환
- **의존성**: Configuration, EventManager, 모든 서비스/프로토콜 매니저
- (Source: [acme/__main__.py](acme/__main__.py), [main](main), [parseArgs](parseArgs))
- (Source: [acme/runtime/CSE.py](acme/runtime/CSE.py), [startup](startup))

#### FR-002: CSE 서버 실행 (메인 루프)
- **설명**: CSE가 시작 완료 후 콘솔 메인 루프에 진입하여 사용자 입력을 기다린다
- **입력**: 없음 (시작 후 자동 진입)
- **출력**: 콘솔 입력 루프 실행
- **비즈니스 규칙**:
  - CSE가 RUNNING 상태가 될 때까지 최대 `cseStartupDelay * 3`초 대기
  - 대기 시간 초과 시 TimeoutError 발생
- **에러 처리**: TimeoutError 발생 시 에러 메시지 출력 후 종료
- **의존성**: Console
- (Source: [acme/runtime/CSE.py](acme/runtime/CSE.py), [run](run))

#### FR-003: CSE 서버 종료
- **설명**: 등록된 모든 서비스를 역순으로 종료하고 데이터베이스를 닫는다
- **입력**: SIGINT, 프로그래밍적 호출, 또는 콘솔 명령
- **출력**: CSEStatus.STOPPED 상태 전환
- **비즈니스 규칙**:
  - 이미 SHUTTINGDOWN/STOPPED 상태면 무시
  - atexit 핸들러로 등록되어 자동 호출
  - 재시작용 종료 시 exit code 82 사용
- **에러 처리**: 각 서비스의 shutdown 메서드가 개별적으로 에러 처리
- **의존성**: 모든 서비스 매니저
- (Source: [acme/runtime/CSE.py](acme/runtime/CSE.py), [shutdown](shutdown), [_shutdown](_shutdown))

#### FR-004: CSE 리셋
- **설명**: 데이터베이스를 초기화하고 리소스를 재임포트한다
- **입력**: 콘솔 명령 또는 프로그래밍적 호출
- **출력**: CSE가 초기 상태로 복원
- **비즈니스 규칙**:
  - HTTP/MQTT/CoAP/WebSocket 서버를 일시정지 후 재개
  - `storage.purge()`로 DB 전체 삭제
  - `importer.doImport()`로 리소스 재임포트
  - cseReset 이벤트를 동기적으로 발행
- **에러 처리**: 임포트 실패 시 `sys.exit()`
- **의존성**: Storage, Importer, 모든 프로토콜 서버
- (Source: [acme/runtime/CSE.py](acme/runtime/CSE.py), [resetCSE](resetCSE))

#### FR-005: CSE 재시작
- **설명**: CSE를 완전히 종료 후 재시작한다
- **입력**: 콘솔 명령
- **출력**: 프로세스가 exit code 82로 종료 (외부 스크립트에서 재시작)
- **비즈니스 규칙**: RUNNING 상태에서만 호출 가능
- (Source: [acme/runtime/CSE.py](acme/runtime/CSE.py), [restartCSE](restartCSE))

---

### 3.2 설정 관리

#### FR-006: 설정 파일 로드 및 관리
- **설명**: INI 형식의 설정 파일을 읽어 CSE 설정을 초기화한다
- **입력**: `acme.ini.default` (기본값), `acme.ini` (사용자 설정)
- **출력**: Configuration 클래스의 정적 속성에 값 설정
- **비즈니스 규칙**:
  - 환경 변수(.env) 지원 (python-dotenv)
  - Zookeeper를 통한 분산 설정 관리 지원
  - 커맨드라인 인자가 설정 파일보다 우선
  - 런타임 중 설정 변경 시 configUpdate 이벤트 발행
- **에러 처리**: ConfigurationError 예외
- **의존성**: python-dotenv, Zookeeper (선택)
- (Source: [acme/runtime/Configuration.py](acme/runtime/Configuration.py), [Configuration.init](Configuration.init))

---

### 3.3 프로토콜 바인딩

#### FR-007: HTTP/HTTPS 서버
- **설명**: Flask 기반 HTTP 서버를 통해 oneM2M 요청을 수신/처리한다
- **입력**: HTTP GET/POST/PUT/DELETE 요청
- **출력**: oneM2M 응답 (JSON/CBOR)
- **비즈니스 규칙**:
  - CORS 지원 (flask-cors)
  - TLS/HTTPS 지원
  - WSGI 모드 지원 (Waitress)
  - Basic Auth / Token Auth 지원
  - 요청 헤더에서 X-M2M-Origin, X-M2M-RI 등 추출
  - 엔드포인트: `{http_root}/<path:path>` (GET/POST/PUT/DELETE)
- **에러 처리**: BAD_REQUEST, INTERNAL_SERVER_ERROR 등 oneM2M RSC 반환
- **의존성**: Flask, Waitress, flask-cors
- (Source: [acme/protocols/HttpServer.py](acme/protocols/HttpServer.py), [HttpServer](HttpServer))

#### FR-008: CoAP 서버
- **설명**: CoAPthon3 기반 CoAP 프로토콜 바인딩을 제공한다
- **입력**: CoAP GET/POST/PUT/DELETE 요청
- **출력**: CoAP 응답
- **비즈니스 규칙**:
  - UDP 기반 통신
  - oneM2M CoAP 콘텐츠 타입 등록
  - 설정으로 활성화/비활성화 가능 (`--coap` / `--no-coap`)
- **에러 처리**: CoAP 에러 코드로 매핑
- **의존성**: coapthon3-acme-cse
- (Source: [acme/protocols/CoAPServer.py](acme/protocols/CoAPServer.py), [CoAPServer](CoAPServer))

#### FR-009: MQTT 클라이언트
- **설명**: MQTT 브로커를 통한 Mcx 바인딩을 구현한다
- **입력**: MQTT 토픽을 통한 oneM2M 요청
- **출력**: MQTT 토픽을 통한 oneM2M 응답
- **비즈니스 규칙**:
  - 요청 토픽: `{prefix}/oneM2M/req/+/{cseCsi}/#`
  - 등록 요청 토픽: `{prefix}/oneM2M/reg_req/+/{cseCsi}/#`
  - 응답 토픽: `{prefix}/oneM2M/resp/{cseCsi}/+/#`
  - paho-mqtt v2.0+ 사용
  - 설정으로 활성화/비활성화 가능 (`--mqtt` / `--no-mqtt`)
- **에러 처리**: 연결 실패 시 재시도
- **의존성**: paho-mqtt
- (Source: [acme/protocols/MQTTClient.py](acme/protocols/MQTTClient.py), [MQTTClient](MQTTClient), [MQTTClientHandler](MQTTClientHandler))

#### FR-010: WebSocket 서버
- **설명**: WebSocket 프로토콜 바인딩을 제공한다
- **입력**: WebSocket 메시지를 통한 oneM2M 요청
- **출력**: WebSocket 메시지를 통한 oneM2M 응답
- **비즈니스 규칙**:
  - 오리지네이터별 연결 관리 (associatedConnections)
  - 연결 사용 횟수 추적
  - 리소스 삭제 시 연결 정리
  - 설정으로 활성화/비활성화 가능 (`--ws` / `--no-ws`)
- **에러 처리**: ConnectionClosedError 처리
- **의존성**: websockets
- (Source: [acme/protocols/WebSocketServer.py](acme/protocols/WebSocketServer.py), [WebSocketServer](WebSocketServer))

---

### 3.4 리소스 관리 (CRUD)

#### FR-011: 리소스 생성 (CREATE)
- **설명**: oneM2M 리소스를 생성한다
- **입력**: CSERequest (대상 부모 리소스, 리소스 속성)
- **출력**: 생성된 리소스 (Result 객체)
- **비즈니스 규칙**:
  - 리소스 팩토리로 적절한 타입의 리소스 인스턴스화
  - ACP 권한 검사 (CREATE 퍼미션)
  - 부모 리소스에 허용된 자식 타입 검증
  - 리소스 ID(ri), 이름(rn) 자동 생성
  - 생성 시간(ct), 수정 시간(lt) 자동 설정
  - createResource / createChildResource 이벤트 발행
- **에러 처리**: INVALID_CHILD_RESOURCE_TYPE, ORIGINATOR_HAS_NO_PRIVILEGE, CONFLICT
- **의존성**: Dispatcher, SecurityManager, Validator, Storage
- (Source: [acme/services/Dispatcher.py](acme/services/Dispatcher.py), [Dispatcher.processCreateRequest](Dispatcher.processCreateRequest))

#### FR-012: 리소스 조회 (RETRIEVE)
- **설명**: oneM2M 리소스를 조회한다
- **입력**: CSERequest (대상 리소스 ID, 필터 조건)
- **출력**: 조회된 리소스 (Result 객체)
- **비즈니스 규칙**:
  - Structured/Unstructured ID 지원
  - 가상 리소스 (la/ol/fopt/pcu) 리다이렉트 처리
  - ResultContentType에 따른 다양한 반환 형식
  - 부분 조회 (attributeList, m2m:atrl) 지원
  - Operation Execution Time 처리
  - CSE 스케줄 확인
  - 요청/결과 만료 시간 확인
- **에러 처리**: NOT_FOUND, ORIGINATOR_HAS_NO_PRIVILEGE, BAD_REQUEST, REQUEST_TIMEOUT
- **의존성**: Dispatcher, SecurityManager, Storage
- (Source: [acme/services/Dispatcher.py](acme/services/Dispatcher.py), [Dispatcher.processRetrieveRequest](Dispatcher.processRetrieveRequest))

#### FR-013: 리소스 갱신 (UPDATE)
- **설명**: 기존 oneM2M 리소스의 속성을 갱신한다
- **입력**: CSERequest (대상 리소스 ID, 변경할 속성)
- **출력**: 갱신된 리소스 (Result 객체)
- **비즈니스 규칙**:
  - ri, ty, pi, ct, lt, st, rn, mgd 등 읽기 전용 속성은 갱신 제외
  - ACP 권한 검사 (UPDATE 퍼미션)
  - updateResource 이벤트 발행
  - 수정 시간(lt) 자동 갱신
- **에러 처리**: ORIGINATOR_HAS_NO_PRIVILEGE, BAD_REQUEST
- **의존성**: Dispatcher, SecurityManager, Validator, Storage
- (Source: [acme/services/Dispatcher.py](acme/services/Dispatcher.py))
- (Source: [acme/resources/Resource.py](acme/resources/Resource.py), [Resource._excludeFromUpdate](Resource._excludeFromUpdate))

#### FR-014: 리소스 삭제 (DELETE)
- **설명**: oneM2M 리소스를 삭제한다
- **입력**: CSERequest (대상 리소스 ID)
- **출력**: 삭제 결과 (Result 객체)
- **비즈니스 규칙**:
  - ACP 권한 검사 (DELETE 퍼미션)
  - 자식 리소스 연쇄 삭제
  - deleteResource 이벤트 발행
- **에러 처리**: NOT_FOUND, ORIGINATOR_HAS_NO_PRIVILEGE
- **의존성**: Dispatcher, SecurityManager, Storage
- (Source: [acme/services/Dispatcher.py](acme/services/Dispatcher.py))

#### FR-015: 리소스 검색 (DISCOVERY)
- **설명**: 필터 조건을 기반으로 리소스를 검색한다
- **입력**: CSERequest (필터 조건 FilterCriteria)
- **출력**: 검색된 리소스 목록 (URI 리스트)
- **비즈니스 규칙**:
  - FilterUsage.discoveryCriteria 사용 시 DISCOVERY 권한 확인
  - DesiredIdentifierResultType에 따른 결과 형식
  - 시맨틱 검색 (SPARQL) 지원 (sqi 파라미터)
  - 리소스 정렬 옵션
- **에러 처리**: BAD_REQUEST
- **의존성**: Dispatcher, SecurityManager, SemanticManager
- (Source: [acme/services/Dispatcher.py](acme/services/Dispatcher.py), [Dispatcher.discoverResources](Dispatcher.discoverResources))

---

### 3.5 요청 처리

#### FR-016: 요청 라우팅 및 전달
- **설명**: 외부 요청을 적절한 핸들러로 라우팅한다
- **입력**: 각 프로토콜에서 수신된 CSERequest
- **출력**: Result 객체
- **비즈니스 규칙**:
  - 로컬/리모트 요청 구분
  - 트랜짓 요청 처리 (원격 CSE로 전달)
  - 논블로킹 요청 지원 (REQ 리소스 생성)
  - 폴링 채널을 통한 비동기 요청 처리
  - 요청 기록 (RingBuffer 기반)
  - 만료된 폴링 요청 주기적 정리
- **에러 처리**: REQUEST_TIMEOUT, TARGET_NOT_REACHABLE, RELEASE_VERSION_NOT_SUPPORTED
- **의존성**: RequestManager, Dispatcher
- (Source: [acme/services/RequestManager.py](acme/services/RequestManager.py), [RequestManager](RequestManager))

---

### 3.6 등록 관리

#### FR-017: AE 등록
- **설명**: 애플리케이션 엔티티(AE)를 CSE에 등록한다
- **입력**: AE 리소스 생성 요청
- **출력**: 등록된 AE 리소스
- **비즈니스 규칙**:
  - 고유한 AE-ID 자동 생성
  - 오리지네이터 검증
  - 중복 등록 방지
  - aeHasRegistered 이벤트 발행
- **에러 처리**: ORIGINATOR_HAS_ALREADY_REGISTERED, APP_RULE_VALIDATION_FAILED
- **의존성**: RegistrationManager
- (Source: [acme/services/RegistrationManager.py](acme/services/RegistrationManager.py), [RegistrationManager.handleAERegistration](RegistrationManager.handleAERegistration))

#### FR-018: CSE 등록 (원격 CSE 연동)
- **설명**: 원격 CSE에 등록/해제하고, 원격 CSE의 등록을 관리한다
- **입력**: CSR(RemoteCSE) 리소스 생성 요청
- **출력**: 등록된 CSR 리소스
- **비즈니스 규칙**:
  - CSE 시작 시 원격 CSE에 자동 등록 (cseStartup 이벤트 핸들러)
  - 주기적 연결 모니터링 (BackgroundWorker)
  - 하위 CSE 매핑 관리 (descendantCSR 딕셔너리)
  - registeredToRegistrarCSE / registreeCSEHasRegistered 이벤트
- **에러 처리**: TARGET_NOT_REACHABLE, CONFLICT
- **의존성**: RemoteCSEManager, RegistrationManager
- (Source: [acme/services/RemoteCSEManager.py](acme/services/RemoteCSEManager.py), [RemoteCSEManager](RemoteCSEManager))
- (Source: [acme/services/RegistrationManager.py](acme/services/RegistrationManager.py), [RegistrationManager.checkResourceCreation](RegistrationManager.checkResourceCreation))

---

### 3.7 리소스 만료 관리

#### FR-019: 리소스 만료 모니터링
- **설명**: 만료된 리소스를 주기적으로 확인하고 삭제한다
- **입력**: 없음 (BackgroundWorker에 의해 주기적 실행)
- **출력**: 만료된 리소스 삭제
- **비즈니스 규칙**:
  - `cse.checkExpirationsInterval` 설정에 따른 주기
  - expireResource 이벤트 발행
  - `cse.enableResourceExpiration` 설정으로 활성화/비활성화
- **의존성**: RegistrationManager, BackgroundWorkerPool
- (Source: [acme/services/RegistrationManager.py](acme/services/RegistrationManager.py), [RegistrationManager.startExpirationMonitor](RegistrationManager.startExpirationMonitor))

---

### 3.8 구독 및 알림

#### FR-020: 구독 관리 (Subscription)
- **설명**: 리소스 변경에 대한 구독을 관리한다
- **입력**: SUB 리소스 생성 요청
- **출력**: 생성된 SUB 리소스, 알림 발송
- **비즈니스 규칙**:
  - NotificationEventType에 따른 알림 트리거
  - NotificationContentType에 따른 알림 내용
  - 배치 알림 지원 (lockBatchNotification)
  - 알림 대상 정책 (NTP) 지원
  - 교차 리소스 구독 (CRS) 지원
  - TimeWindowType 기반 시간 윈도우 알림
- **에러 처리**: TARGET_NOT_SUBSCRIBABLE, TARGET_NOT_REACHABLE
- **의존성**: NotificationManager
- (Source: [acme/services/NotificationManager.py](acme/services/NotificationManager.py), [NotificationManager](NotificationManager))

#### FR-021: 알림 전송
- **설명**: 구독 조건 충족 시 알림을 전송한다
- **입력**: 알림 트리거 이벤트
- **출력**: HTTP/CoAP/MQTT/WebSocket을 통한 알림 메시지
- **비즈니스 규칙**:
  - 대상 URL 프로토콜에 따른 전송 방식 선택
  - 알림 검증 (Subscription Verification)
  - 실패 시 재시도 정책
  - `acme://` URL 스킴을 통한 내부 알림 지원
- **에러 처리**: SUBSCRIPTION_VERIFICATION_INITIATION_FAILED, REMOTE_ENTITY_NOT_REACHABLE
- **의존성**: NotificationManager, RequestManager
- (Source: [acme/services/NotificationManager.py](acme/services/NotificationManager.py))

---

### 3.9 보안

#### FR-022: 접근 제어 (ACP)
- **설명**: 리소스에 대한 접근 권한을 ACP(Access Control Policy) 기반으로 검증한다
- **입력**: 오리지네이터, 대상 리소스, 요청 작업 (Permission)
- **출력**: 접근 허용/거부 (ACPResult: allowed, attributes, authenticated)
- **비즈니스 규칙**:
  - RETRIEVE, CREATE, UPDATE, DELETE, DISCOVERY, NOTIFY 퍼미션
  - 오리지네이터별 세부 권한 관리
  - 시간 기반 접근 제어 (cron 스케줄, cronMatchesTimestamp)
  - `cse.security.enableACPChecks` 설정으로 ACP 검사 비활성화 가능
- **에러 처리**: ORIGINATOR_HAS_NO_PRIVILEGE, SECURITY_ASSOCIATION_REQUIRED
- **의존성**: SecurityManager
- (Source: [acme/services/SecurityManager.py](acme/services/SecurityManager.py), [SecurityManager](SecurityManager))

#### FR-023: HTTP 인증
- **설명**: HTTP Basic Auth 및 Token Auth를 지원한다
- **입력**: HTTP 요청 헤더 (Authorization)
- **출력**: 인증 성공/실패
- **비즈니스 규칙**:
  - Basic Auth 파일 기반 인증 (httpBasicAuthData)
  - Token Auth 지원 (httpTokenAuthData)
  - WebSocket 인증 지원 (wsBasicAuthData, wsTokenAuthData)
  - 허용된 CSI 오리지네이터 목록 관리
- **의존성**: SecurityManager
- (Source: [acme/services/SecurityManager.py](acme/services/SecurityManager.py), [SecurityManager._initAuthInformation](SecurityManager._initAuthInformation))

---

### 3.10 그룹 관리

#### FR-024: 그룹 리소스 관리
- **설명**: 리소스 그룹을 생성하고 팬아웃(FanOut) 요청을 처리한다
- **입력**: GRP 리소스 생성/조회/갱신/삭제 요청
- **출력**: 그룹 연산 결과
- **비즈니스 규칙**:
  - 멤버 타입 일관성 검증 (ConsistencyStrategy)
  - FanOutPoint(GRP_FOPT)를 통한 그룹 전체 요청
  - 최대 멤버 수 제한
  - 멤버 삭제 시 그룹에서 자동 제거 (deleteResource 이벤트 핸들러)
- **에러 처리**: MAX_NUMBER_OF_MEMBER_EXCEEDED, GROUP_MEMBER_TYPE_INCONSISTENT
- **의존성**: GroupManager
- (Source: [acme/services/GroupManager.py](acme/services/GroupManager.py), [GroupManager](GroupManager))

---

### 3.11 데이터 저장소

#### FR-025: 다중 데이터베이스 지원
- **설명**: TinyDB (파일/메모리), PostgreSQL 등 다양한 저장소를 지원한다
- **입력**: 리소스 CRUD 요청
- **출력**: 데이터베이스 조작 결과
- **비즈니스 규칙**:
  - DBBinding 추상 클래스 기반 플러그인 아키텍처
  - TinyDB: 파일 기반 또는 인메모리 모드, 캐시 크기 설정 가능
  - PostgreSQL: 프로덕션 환경용 (`psycopg2-binary`)
  - `--db-type` 옵션: memory, tinydb, postgresql
  - 테이블: resources, identifiers, children, subscriptions, batchNotifications, statistics, actions, requests, schedules
- **에러 처리**: INTERNAL_SERVER_ERROR, CONFLICT
- **의존성**: Storage, DBBinding, TinyDBBinding, PostgreSQLBinding
- (Source: [acme/runtime/Storage.py](acme/runtime/Storage.py), [Storage](Storage))
- (Source: [acme/databases/DBBinding.py](acme/databases/DBBinding.py), [DBBinding](DBBinding))
- (Source: [acme/databases/TinyDBBinding.py](acme/databases/TinyDBBinding.py), [TinyDBBinding](TinyDBBinding))
- (Source: [acme/databases/PostgreSQLBinding.py](acme/databases/PostgreSQLBinding.py), [PostgreSQLBinding](PostgreSQLBinding))

---

### 3.12 리소스 검증

#### FR-026: 리소스 속성 검증
- **설명**: 리소스 속성의 유효성을 정책(Policy) 기반으로 검증한다
- **입력**: 리소스 딕셔너리, 리소스 타입
- **출력**: 검증 결과 (유효/무효)
- **비즈니스 규칙**:
  - AttributePolicy에 따른 타입, 카디널리티(Cardinality), 필수성(RequestOptionality) 검증
  - FlexContainer 특화 정책(flexContainerAttributes) 지원
  - Enum 타입 정책(enumTypesPolicies.ep) 지원
  - 복합 타입 정책(complexTypePolicies.ap) 지원
- **에러 처리**: BAD_REQUEST, CONTENTS_UNACCEPTABLE
- **의존성**: Validator
- (Source: [acme/services/Validator.py](acme/services/Validator.py), [Validator](Validator))

---

### 3.13 리소스 임포트

#### FR-027: 초기 리소스 및 정책 임포트
- **설명**: CSE 시작 시 초기 리소스, 속성 정책, FlexContainer 정책을 임포트한다
- **입력**: init 디렉토리의 JSON/AP/FCP/EP 파일
- **출력**: 리소스 및 정책 데이터 로드
- **비즈니스 규칙**:
  - `csebase.json` 우선 임포트 (_firstImporters)
  - 매크로 치환 지원 (`${변수명}`)
  - Enum 정책 -> 속성 정책 -> FlexContainer 정책 순서로 로드
  - 추가 스크립트(.as 파일) 로드
  - 임포트 전 기존 구조 제거 (removeImports)
- **에러 처리**: 임포트 실패 시 CSE 시작 중단 (doImport -> False)
- **의존성**: Importer
- (Source: [acme/runtime/Importer.py](acme/runtime/Importer.py), [Importer.doImport](Importer.doImport))

---

### 3.14 스크립트 관리

#### FR-028: 스크립트 실행 관리
- **설명**: ACMEScript(.as)를 로드하고 실행한다
- **입력**: .as 스크립트 파일
- **출력**: 스크립트 실행 결과
- **비즈니스 규칙**:
  - 메타 태그: `@init`, `@onStartup`, `@onRestart`, `@onShutdown`
  - cron 기반 스케줄 실행
  - 키보드 단축키(FunctionKey) 매핑
  - 내장 함수를 통한 리소스 CRUD, HTTP 요청 등
  - S-Expression 기반 인터프리터 (PContext, SExprParser)
- **의존성**: ScriptManager, Interpreter
- (Source: [acme/runtime/ScriptManager.py](acme/runtime/ScriptManager.py), [ScriptManager](ScriptManager))
- (Source: [acme/helpers/interpreter/Interpreter.py](acme/helpers/interpreter/Interpreter.py), [Interpreter](Interpreter))

---

### 3.15 리소스 공지 (Announcement)

#### FR-029: 리소스 공지
- **설명**: 리소스를 원격 CSE에 공지(announce)한다
- **입력**: AnnounceableResource의 announceTo 속성
- **출력**: 원격 CSE에 AnnouncedResource 생성
- **비즈니스 규칙**:
  - 등록된 원격 CSE에만 공지 가능
  - 공지 해제(un-announce) 지원
  - registeredToRegistrarCSE / registreeCSEHasRegistered 이벤트 핸들러
- **의존성**: AnnouncementManager, RemoteCSEManager
- (Source: [acme/services/AnnouncementManager.py](acme/services/AnnouncementManager.py), [AnnouncementManager](AnnouncementManager))

---

### 3.16 시맨틱 처리

#### FR-030: 시맨틱 디스크립터 관리
- **설명**: RDF 기반 시맨틱 디스크립션을 관리하고 SPARQL 쿼리를 지원한다
- **입력**: SemanticDescriptor(SMD) 리소스
- **출력**: 시맨틱 검증/검색 결과
- **비즈니스 규칙**:
  - SemanticHandler 추상 클래스 기반
  - RDF/XML, Turtle 등 시맨틱 포맷(SemanticFormat) 지원
  - SPARQL 기반 시맨틱 디스커버리 (executeSemanticDiscoverySPARQLQuery)
- **의존성**: SemanticManager, rdflib
- (Source: [acme/services/SemanticManager.py](acme/services/SemanticManager.py), [SemanticManager](SemanticManager))

---

### 3.17 시계열 관리

#### FR-031: 시계열 데이터 관리
- **설명**: TimeSeries 리소스의 데이터 도착 모니터링 및 누락 감지를 수행한다
- **입력**: TSI(TimeSeriesInstance) 리소스 생성
- **출력**: 누락 데이터(MissingData) 알림
- **비즈니스 규칙**:
  - 주기적 데이터 도착 모니터링 (BackgroundWorkerPool)
  - 활성 TimeSeries 추적 (runningTimeserieses 딕셔너리)
  - CSE 재시작 시 구조 복원 (_restoreTimeSeriesStructures)
- **의존성**: TimeSeriesManager, BackgroundWorkerPool
- (Source: [acme/services/TimeSeriesManager.py](acme/services/TimeSeriesManager.py), [TimeSeriesManager](TimeSeriesManager))

---

### 3.18 위치 관리

#### FR-032: 위치 정책 관리
- **설명**: 위치 기반 서비스(지오펜싱 등)를 제공한다
- **입력**: LocationPolicy(LCP) 리소스
- **출력**: 지오펜싱 이벤트 알림
- **비즈니스 규칙**:
  - 지오펜싱: Inside/Outside 판단 (GeofenceEventCriteria)
  - 폴리곤 기반 영역 정의
  - 주기적 위치 확인 (BackgroundWorker)
  - GeoTools: geoWithin, geoContains, geoIntersects 함수
- **의존성**: LocationManager, shapely
- (Source: [acme/services/LocationManager.py](acme/services/LocationManager.py), [LocationManager](LocationManager))
- (Source: [acme/etc/GeoTools.py](acme/etc/GeoTools.py))

---

### 3.19 시간 관리

#### FR-033: 시간 동기화 비콘
- **설명**: TimeSyncBeacon(TSB) 리소스를 통한 시간 동기화를 관리한다
- **입력**: TSB 리소스
- **출력**: 주기적 시간 동기화 비콘
- **비즈니스 규칙**:
  - 주기적 비콘 전송 (periodicTimeSyncBeacons)
  - Loss-of-Synchronization 비콘 (losTimeSyncBeacons)
  - CSE 활성 스케줄 관리 (cseActiveSchedule)
- **의존성**: TimeManager
- (Source: [acme/services/TimeManager.py](acme/services/TimeManager.py), [TimeManager](TimeManager))

---

### 3.20 액션 관리

#### FR-034: 액션 트리거 관리
- **설명**: 리소스 변경에 따른 액션을 평가하고 실행한다
- **입력**: 리소스 변경 이벤트 (changeResource)
- **출력**: 액션 실행 결과
- **비즈니스 규칙**:
  - ACTR 리소스의 EvalCriteria 평가
  - EvalMode에 따른 실행 조건 (EvalCriteriaOperator)
  - 의존성(DEPR) 리소스 지원
  - CriticalSection(ResourceSemaphore)을 통한 동시성 제어
- **의존성**: ActionManager
- (Source: [acme/services/ActionManager.py](acme/services/ActionManager.py), [ActionManager](ActionManager))

---

### 3.21 이벤트 시스템

#### FR-035: 이벤트 관리
- **설명**: 발행-구독(Pub/Sub) 패턴의 내부 이벤트 시스템을 제공한다
- **입력**: 이벤트 발행 호출
- **출력**: 등록된 핸들러 실행
- **비즈니스 규칙**:
  - **프로토콜 이벤트**: HTTP/CoAP/MQTT/WS별 Retrieve/Create/Update/Delete/Notify 수신 및 송신
  - **리소스 이벤트**: createResource, updateResource, deleteResource, expireResource, changeResource, createChildResource
  - **시스템 이벤트**: cseStartup, cseShutdown(동기), cseReset(동기), cseRestarted(동기)
  - **등록 이벤트**: registeredToRegistrarCSE, deregisteredFromRegistrarCSE, registreeCSEHasRegistered, registreeCSEHasDeregistered, aeHasRegistered, aeHasDeregistered
  - **기타**: requestReceived, responseReceived, notification, configUpdate(동기), keyboard(동기), acmeNotification(동기)
  - 동기/비동기 실행 선택 가능 (runInBackground 파라미터)
- **의존성**: EventManager (acme/services), EventManager (acme/helpers)
- (Source: [acme/services/EventManager.py](acme/services/EventManager.py), [EventManager](EventManager))
- (Source: [acme/helpers/EventManager.py](acme/helpers/EventManager.py))

---

### 3.22 사용자 인터페이스

#### FR-036: 콘솔 인터페이스
- **설명**: 키보드 기반 대화형 콘솔을 제공한다
- **입력**: 키보드 입력 (FunctionKey)
- **출력**: 리소스 트리, 통계, 설정 정보 등 출력
- **비즈니스 규칙**:
  - `--headless` 모드 지원
  - 리소스 트리 탐색 (TreeMode)
  - 스크립트 실행
  - 통계 조회, 설정 변경
  - 이전 조회 기록 유지 (previousTreeRi 등)
- **의존성**: Console, KeyHandler
- (Source: [acme/runtime/Console.py](acme/runtime/Console.py), [Console](Console))
- (Source: [acme/helpers/KeyHandler.py](acme/helpers/KeyHandler.py))

#### FR-037: Text UI
- **설명**: Textual 프레임워크 기반의 고급 텍스트 사용자 인터페이스를 제공한다
- **입력**: TUI 이벤트
- **출력**: 리소스 트리, 요청/응답 뷰, 설정, 다이어그램 등
- **비즈니스 규칙**:
  - `--textui` 옵션으로 활성화
  - 탭 기반 UI: Tree, Requests, Registrations, Tools, Configurations, About 등
  - 리소스 생성/수정/삭제 다이얼로그
- **의존성**: TextUI, Textual, textual-plotext
- (Source: [acme/runtime/TextUI.py](acme/runtime/TextUI.py), [TextUI](TextUI))
- (Source: [acme/textui/ACMETuiApp.py](acme/textui/ACMETuiApp.py), [ACMETuiApp](ACMETuiApp))

#### FR-038: Web UI
- **설명**: 웹 브라우저 기반 사용자 인터페이스를 제공한다
- **입력**: 웹 브라우저 요청
- **출력**: HTML/JS 기반 리소스 탐색 UI
- **비즈니스 규칙**:
  - Flask 앱에 내장
  - `{webui_root}` 경로로 접근 (기본: `/webui`)
  - OAuth 토큰 지원
  - 리디렉션 URL 설정
- **의존성**: WebUI, Flask
- (Source: [acme/webui/webUI.py](acme/webui/webUI.py), [WebUI](WebUI))

---

### 3.23 통계 및 모니터링

#### FR-039: 통계 수집
- **설명**: CSE의 운영 통계를 수집하고 관리한다
- **입력**: 각 프로토콜의 요청/응답 이벤트
- **출력**: 프로토콜별 CRUD 요청 횟수, 로그 에러/경고 횟수 등
- **비즈니스 규칙**:
  - HTTP/CoAP/MQTT/WS별 Retrieve/Create/Update/Delete/Notify 카운트
  - 송신 요청 별도 카운트 (Send Retrieve, Send Create 등)
  - `--statistics` / `--no-statistics` 옵션으로 활성화/비활성화
- **의존성**: Statistics
- (Source: [acme/runtime/Statistics.py](acme/runtime/Statistics.py), [Statistics](Statistics))

---

### 3.24 지원하는 oneM2M 리소스 타입

#### FR-040: oneM2M 리소스 타입 지원
- **설명**: 다양한 oneM2M 리소스 타입을 지원한다
- **지원 타입**:
  | 카테고리 | 리소스 타입 |
  |---|---|
  | 기본 | CSEBase(5), AE(2), CNT(3), CIN(4), ACP(1), SUB(23) |
  | 그룹 | GRP(9), GRP_FOPT |
  | 원격 | CSR(16), REQ(17) |
  | FlexContainer | FCNT(28), FCI(58) |
  | 시계열 | TS(29), TSI(30), TSB(60) |
  | 관리 객체 | NOD(14), MgmtObj 특화: FWR(1001), SWR(1002), MEM(1003), ANI(1004), ANDI(1005), BAT(1006), DVI(1007), DVC(1008), RBO(1009), EVL(1010), DATC(1011), NYCFC(1023), SIM(1024), MNWK(1025), WIFIC(1026), CRDS(1027) |
  | 구독/알림 | SUB(23), CRS(48), NTP(26), NTPR(25), NTSR, PDR(27) |
  | 스케줄 | SCH(18) |
  | 시맨틱 | SMD(24) |
  | 위치 | LCP(10) |
  | 폴링 | PCH(15), PCH_PCU |
  | 액션 | ACTR(65), DEPR(66) |
  | 프리미티브 프로파일 | PRP(62), PRMR(63), STTE(64) |
  | 가상 리소스 | CNT_LA, CNT_OL, FCNT_LA, FCNT_OL, TS_LA, TS_OL |
  | 공지(Announced) | 각 리소스의 Annc 변형 (ACPAnnc, AEAnnc, CNTAnnc 등) |
- (Source: [acme/etc/Types.py](acme/etc/Types.py), [ResourceTypes](ResourceTypes))
- (Source: [acme/resources/Factory.py](acme/resources/Factory.py))

---

## 4. 비기능적 요구사항

### NFR-001: 성능
- BackgroundWorkerPool을 통한 비동기 처리 및 백그라운드 작업 관리
- Job 밸런싱 (balanceTarget, balanceLatency, balanceReduceFactor 설정)
- LRU 캐시 지원 (ACMELRUCache)
- TinyDB 버퍼링된 스토리지 (TinyDBBufferedStorage)
- (Source: [acme/helpers/BackgroundWorker.py](acme/helpers/BackgroundWorker.py))
- (Source: [acme/helpers/ACMELRUCache.py](acme/helpers/ACMELRUCache.py))

### NFR-002: 확장성
- 플러그인 가능한 데이터베이스 바인딩 (DBBinding 추상 클래스)
- FlexContainer 정책 기반 리소스 확장
- 스크립트 기반 기능 확장 (ACMEScript)
- 리소스 팩토리 콜백 등록 (addResourceFactoryCallback)
- (Source: [acme/databases/DBBinding.py](acme/databases/DBBinding.py))
- (Source: [acme/resources/Factory.py](acme/resources/Factory.py))

### NFR-003: 보안
- TLS/HTTPS 지원 (ssl)
- HTTP Basic/Token 인증
- ACP 기반 접근 제어
- WebSocket 인증
- 자격 증명 해시 도구 (tools/hashcreds/hashcreds.py)
- (Source: [acme/services/SecurityManager.py](acme/services/SecurityManager.py))

### NFR-004: 호환성
- Python 3.11+ 필수 (버전 검사: `sys.version_info < (3, 11)`)
- oneM2M Release Version Indicator(RVI) 지원
- JSON, CBOR 직렬화 지원 (cbor2)
- (Source: [acme/__main__.py](acme/__main__.py))

### NFR-005: 운영성
- Docker/Docker Compose 지원 (dev/prod 환경 분리)
- 분산 설정 관리 (Zookeeper, kazoo 라이브러리)
- 다양한 로그 레벨 (info, error, warn, debug, off)
- 헤드리스 모드 (--headless)
- 런타임 데이터 디렉토리 분리 (--base-directory)
- (Source: [docker-compose.dev.yml](docker-compose.dev.yml))
- (Source: [docker-compose.prod.yml](docker-compose.prod.yml))

### NFR-006: 다중 프로토콜
- HTTP, HTTPS, CoAP, MQTT, WebSocket 동시 지원
- 각 프로토콜 독립적 활성화/비활성화
- (Source: [acme/runtime/CSE.py](acme/runtime/CSE.py), [startup](startup))

---

## 5. 사용자 시나리오

### US-001: CSE 서버 시작 (-> UC-001)
- **액터**: 시스템 관리자 (P-002)
- **전제조건**: Python 3.11+, 의존성 설치 완료
- **기본 흐름**:
  1. `python -m acme` 실행
  2. 커맨드라인 인자 파싱 (parseArgs)
  3. 설정 파일 로드 (Configuration.init)
  4. 이벤트 매니저 초기화 (EventManager)
  5. 모든 서비스 매니저 순차 초기화 (TextUI -> Console -> Storage -> ... -> ActionManager)
  6. 초기 리소스 및 정책 임포트 (Importer.doImport)
  7. HTTP/CoAP/MQTT/WebSocket 서버 시작
  8. RUNNING 상태 전환 (BackgroundWorker로 지연 실행)
  9. 콘솔 메인 루프 진입 (Console.run)
- **대안 흐름**: 설정 오류 시 종료, 포트 충돌 시 에러, 임포트 실패 시 중단

### US-002: AE 등록 (-> UC-002)
- **액터**: IoT 개발자 (P-001)
- **전제조건**: CSE가 RUNNING 상태
- **기본 흐름**:
  1. HTTP POST로 CSEBase 하위에 AE 리소스 생성 요청
  2. HttpServer.handlePOST에서 CSERequest 생성
  3. RequestManager가 요청 라우팅
  4. Dispatcher.processCreateRequest 호출
  5. RegistrationManager.handleAERegistration으로 AE 등록 처리
  6. AE-ID 생성, 리소스 저장
  7. 201 Created 응답 반환
- **대안 흐름**: 중복 등록 시 ORIGINATOR_HAS_ALREADY_REGISTERED

### US-003: 리소스 CRUD 작업 (-> UC-003)
- **액터**: IoT 개발자 (P-001)
- **전제조건**: AE 등록 완료
- **기본 흐름**:
  1. Container 생성: POST /cse-id/ae-id (ty=3)
  2. ContentInstance 추가: POST /cse-id/ae-id/container-name (ty=4)
  3. 리소스 조회: GET /cse-id/ae-id/container-name
  4. 리소스 갱신: PUT /cse-id/ae-id/container-name
  5. 리소스 삭제: DELETE /cse-id/ae-id/container-name
- **대안 흐름**: 권한 부족 시 ORIGINATOR_HAS_NO_PRIVILEGE

### US-004: 구독 및 알림 수신 (-> UC-004)
- **액터**: IoT 개발자 (P-001)
- **전제조건**: 대상 리소스 존재, 알림 수신 서버 가동
- **기본 흐름**:
  1. SUB 리소스 생성 (POST, ty=23)
  2. NotificationManager에서 구독 검증 알림 발송
  3. 대상 리소스 변경 발생 (UPDATE/CREATE child)
  4. NotificationManager에서 알림 전송
  5. 수신측에서 알림 수신 및 처리
- **대안 흐름**: 알림 대상 불가 시 TARGET_NOT_REACHABLE

### US-005: 리소스 검색 (-> UC-005)
- **액터**: IoT 개발자 (P-001)
- **전제조건**: 리소스 존재
- **기본 흐름**:
  1. 필터 조건 포함 GET 요청 (fu=1, ty, lbl 등 파라미터)
  2. Dispatcher에서 FilterCriteria 기반 검색
  3. DISCOVERY 권한 확인
  4. URI 리스트 반환
- **대안 흐름**: 시맨틱 검색 시 SPARQL 쿼리 실행

### US-006: 원격 CSE 연동 (-> UC-006)
- **액터**: 시스템 관리자 (P-002)
- **전제조건**: 원격 CSE 구동 중
- **기본 흐름**:
  1. CSE 설정 파일에 원격 CSE 정보 입력 (registrar 설정)
  2. CSE 시작 시 RemoteCSEManager가 cseStartup 이벤트에서 연결 시작
  3. 원격 CSE에 CSR 리소스 생성으로 등록
  4. 주기적 연결 모니터링 (connectionMonitor BackgroundWorker)
  5. 트랜짓 요청 수신 시 원격 CSE로 전달
- **대안 흐름**: 원격 CSE 불가 시 TARGET_NOT_REACHABLE, 재시도

### US-007: 그룹 팬아웃 요청 (-> UC-007)
- **액터**: IoT 개발자 (P-001)
- **전제조건**: 그룹 리소스 및 멤버 존재
- **기본 흐름**:
  1. GRP 리소스 생성 (POST, ty=9, mid=멤버 목록)
  2. fopt 가상 리소스를 통한 요청 (GET/POST/PUT/DELETE /grp-name/fopt)
  3. GroupManager에서 각 멤버에 요청 팬아웃
  4. 결과 취합하여 응답 반환
- **대안 흐름**: 멤버 타입 불일치 시 GROUP_MEMBER_TYPE_INCONSISTENT

### US-008: 콘솔/TUI 조작 (-> UC-008)
- **액터**: 시스템 관리자 (P-002), 교육/연구자 (P-003)
- **전제조건**: CSE 실행 중, headless 모드가 아닌 경우
- **기본 흐름**:
  1. 키보드 단축키로 리소스 트리 조회
  2. 통계 확인
  3. 설정 변경
  4. 스크립트 실행
  5. --textui 옵션 시 Textual 기반 TUI 사용
- **대안 흐름**: headless 모드에서는 콘솔 비활성화

### US-009: 스크립트 실행 (-> UC-009)
- **액터**: 교육/연구자 (P-003)
- **전제조건**: .as 스크립트 파일이 init 디렉토리에 존재
- **기본 흐름**:
  1. init 디렉토리에 스크립트 배치
  2. CSE 시작 시 ScriptManager가 자동 로드
  3. @init 메타 태그가 있는 스크립트 초기화 시 실행
  4. @onStartup 메타 태그가 있는 스크립트 CSE 시작 후 실행
  5. cron 기반 또는 수동으로 스크립트 실행
- **대안 흐름**: 스크립트 오류 시 PError 예외

### US-010: CSE 리셋 (-> UC-010)
- **액터**: 시스템 관리자 (P-002)
- **전제조건**: CSE 실행 중
- **기본 흐름**:
  1. 콘솔에서 리셋 명령 실행
  2. CSEStatus.RESETTING으로 전환
  3. 모든 프로토콜 서버 일시정지 (pause)
  4. storage.purge()로 데이터베이스 초기화
  5. cseReset 이벤트 발행 (동기)
  6. importer.doImport()로 리소스 재임포트
  7. remote.restart()로 원격 CSE 재연결
  8. 프로토콜 서버 재개 (unpause)
  9. cseRestarted 이벤트 발행
  10. CSEStatus.RUNNING으로 전환
- **대안 흐름**: 임포트 실패 시 sys.exit()
