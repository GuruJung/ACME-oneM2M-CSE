# 문서-코드 정합성 상세 리포트

- 프로젝트: `ACME-oneM2M-CSE`
- 종합판정: 부분불일치
- 점검 문서: `documents/README.md`, `documents/requirements.md`, `documents/design.md`, `documents/uml.md`

## 주요 Findings

1. **[Major] 클래스/모듈 인용 불일치**
   - 문서: `documents/requirements.md`
   - 내용: `Interpreter`, `KeyHandler`, `GeoTools`를 클래스처럼 인용
   - 코드 근거: 각 파일은 모듈 레벨 함수 중심 구현
   - 권장 조치: 클래스 인용을 모듈/함수 인용으로 수정

2. **[Minor] Source 인용에 심볼 누락**
   - 문서: `documents/requirements.md`
   - 내용: `Dispatcher.py` 파일만 인용, 메서드 미명시
   - 코드 근거: `processUpdateRequest`, `processDeleteRequest` 등 메서드 존재
   - 권장 조치: 파일 + 메서드 심볼을 함께 표기

3. **[Info] 디렉토리 단위 Source 인용**
   - 문서: `documents/README.md`, `documents/design.md`
   - 내용: `tests/`, `configurations/`처럼 디렉토리만 인용
   - 권장 조치: 가능한 경우 파일/심볼 단위로 구체화

## 커버리지 요약

- 검토 문서 수: 4
- Source 인용: 약 80건
- 존재하지 않는 경로: 0건
- 존재하지 않는 심볼: 3건(클래스로 인용된 항목)

## 우선 수정 TOP3

1. `requirements.md`의 `Interpreter`, `KeyHandler`, `GeoTools` 인용 방식 수정
2. `Dispatcher` 관련 Source 인용에 구체 메서드 추가
3. 디렉토리 단위 Source 인용을 파일/심볼 중심으로 보강
