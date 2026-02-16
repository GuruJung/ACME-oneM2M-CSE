#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
COMPOSE_FILE="$PROJECT_DIR/docker-compose.dev.yml"
ENV_FILE="$PROJECT_DIR/.env.docker"

usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "개발/테스트 환경을 중지합니다."
    echo ""
    echo "Options:"
    echo "  -v, --volumes        볼륨도 함께 삭제합니다"
    echo "  --rmi                이미지도 함께 삭제합니다"
    echo "  --all                볼륨 + 이미지 + 네트워크 모두 삭제합니다"
    echo "  -h, --help           이 도움말을 표시합니다"
    exit 0
}

VOLUMES="" RMI=""
while [[ $# -gt 0 ]]; do
    case $1 in
        -v|--volumes) VOLUMES="-v"; shift ;;
        --rmi)        RMI="--rmi all"; shift ;;
        --all)        VOLUMES="-v"; RMI="--rmi all"; shift ;;
        -h|--help)    usage ;;
        *)            echo "Unknown option: $1"; usage ;;
    esac
done

ENV_FLAG=""
if [ -f "$ENV_FILE" ]; then
    ENV_FLAG="--env-file $ENV_FILE"
fi

echo ">>> 개발 환경을 중지합니다..."
docker compose -f "$COMPOSE_FILE" $ENV_FLAG down $VOLUMES $RMI
