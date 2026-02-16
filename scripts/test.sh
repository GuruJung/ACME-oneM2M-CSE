#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
COMPOSE_FILE="$PROJECT_DIR/docker-compose.dev.yml"
ENV_FILE="$PROJECT_DIR/.env.docker"

usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Docker 환경에서 테스트를 실행합니다."
    echo ""
    echo "Options:"
    echo "  --unit               유닛 테스트만 실행합니다"
    echo "  --integration        통합 테스트만 실행합니다"
    echo "  --coverage           커버리지 리포트를 포함합니다"
    echo "  -h, --help           이 도움말을 표시합니다"
    exit 0
}

TEST_ARGS=""
while [[ $# -gt 0 ]]; do
    case $1 in
        --unit)        TEST_ARGS="$TEST_ARGS -m unit"; shift ;;
        --integration) TEST_ARGS="$TEST_ARGS -m integration"; shift ;;
        --coverage)    TEST_ARGS="$TEST_ARGS --cov"; shift ;;
        -h|--help)     usage ;;
        *)             echo "Unknown option: $1"; usage ;;
    esac
done

ENV_FLAG=""
if [ -f "$ENV_FILE" ]; then
    ENV_FLAG="--env-file $ENV_FILE"
fi

echo ">>> 테스트 환경을 시작합니다..."
docker compose -f "$COMPOSE_FILE" $ENV_FLAG up -d --build

echo ">>> 서비스 준비 대기 중..."
sleep 5

echo ">>> 테스트를 실행합니다..."
docker compose -f "$COMPOSE_FILE" $ENV_FLAG exec -T app pytest $TEST_ARGS
EXIT_CODE=$?

echo ">>> 테스트 환경을 정리합니다..."
docker compose -f "$COMPOSE_FILE" $ENV_FLAG down

exit $EXIT_CODE
