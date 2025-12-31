#!/bin/bash

# Development helper script

case "$1" in
    backend)
        cd backend
        source venv/bin/activate
        uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
        ;;
    frontend)
        cd frontend
        npm run dev
        ;;
    db)
        docker-compose exec postgres psql -U helpdesk_user -d helpdesk360
        ;;
    redis)
        docker-compose exec redis redis-cli
        ;;
    logs)
        docker-compose logs -f "${2:-backend}"
        ;;
    shell)
        docker-compose exec "${2:-backend}" /bin/bash
        ;;
    *)
        echo "Usage: $0 {backend|frontend|db|redis|logs|shell}"
        exit 1
        ;;
esac
