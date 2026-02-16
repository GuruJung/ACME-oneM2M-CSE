#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
COMPOSE_FILE="$PROJECT_DIR/docker-compose.dev.yml"
ENV_FILE="$PROJECT_DIR/.env.docker"

usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "개발/테스트 환경을 시작합니다."
    echo ""
    echo "Options:"
    echo "  -b, --build          이미지를 재빌드합니다"
    echo "  -f, --foreground     포그라운드에서 실행합니다 (로그 출력)"
    echo "  --fresh              볼륨을 삭제하고 완전히 새로 시작합니다"
    echo "  --service NAME       특정 서비스만 시작합니다"
    echo "  -h, --help           이 도움말을 표시합니다"
    exit 0
}

BUILD="" DETACH="-d" FRESH="" SERVICE=""
while [[ $# -gt 0 ]]; do
    case $1 in
        -b|--build)       BUILD="--build"; shift ;;
        -f|--foreground)  DETACH=""; shift ;;
        --fresh)          FRESH=1; shift ;;
        --service)        SERVICE="$2"; shift 2 ;;
        -h|--help)        usage ;;
        *)                echo "Unknown option: $1"; usage ;;
    esac
done

ENV_FLAG=""
if [ -f "$ENV_FILE" ]; then
    ENV_FLAG="--env-file $ENV_FILE"
fi

if [ -n "$FRESH" ]; then
    echo ">>> 기존 볼륨을 삭제합니다..."
    docker compose -f "$COMPOSE_FILE" $ENV_FLAG down -v 2>/dev/null || true
fi

echo ">>> 개발 환경을 시작합니다..."
docker compose -f "$COMPOSE_FILE" $ENV_FLAG up $BUILD $DETACH $SERVICE
