#!/bin/bash

################################################################################
# HelpDesk360 - Complete Setup and Deployment Script
# This script automates the entire setup process for HelpDesk360
################################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="helpdesk360"
BACKEND_DIR="backend"
FRONTEND_DIR="frontend"
LOG_FILE="setup.log"

################################################################################
# Helper Functions
################################################################################

print_header() {
    echo -e "\n${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

log_message() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

check_command() {
    if command -v "$1" &> /dev/null; then
        print_success "$1 is installed"
        return 0
    else
        print_error "$1 is not installed"
        return 1
    fi
}

################################################################################
# Main Functions
################################################################################

show_banner() {
    clear
    cat << "EOF"
╦ ╦┌─┐┬  ┌─┐╔╦╗┌─┐┌─┐┬┌─  ╔═╗╔═╗╔═╗
╠═╣├┤ │  ├─┘ ║║├┤ └─┐├┴┐  ╔═╝║╣ ║ ║
╩ ╩└─┘┴─┘┴  ═╩╝└─┘└─┘┴ ┴  ╚═╝╚═╝╚═╝
                                    
    IT Service Management Platform
    Complete Setup & Deployment Script
    
EOF
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
}

check_prerequisites() {
    print_header "Checking Prerequisites"
    
    local all_installed=true
    
    # Check required commands
    check_command "docker" || all_installed=false
    check_command "docker-compose" || all_installed=false
    check_command "git" || all_installed=false
    
    if [ "$all_installed" = false ]; then
        print_error "Missing required dependencies. Please install them first."
        echo ""
        print_info "Install Docker: https://docs.docker.com/get-docker/"
        print_info "Install Docker Compose: https://docs.docker.com/compose/install/"
        exit 1
    fi
    
    print_success "All prerequisites installed"
}

create_directory_structure() {
    print_header "Creating Directory Structure"
    
    mkdir -p "$BACKEND_DIR/app/models"
    mkdir -p "$BACKEND_DIR/app/routers"
    mkdir -p "$BACKEND_DIR/app/schemas"
    mkdir -p "$BACKEND_DIR/app/services"
    mkdir -p "$BACKEND_DIR/app/utils"
    mkdir -p "$BACKEND_DIR/alembic/versions"
    mkdir -p "$BACKEND_DIR/scripts"
    mkdir -p "$BACKEND_DIR/sql"
    mkdir -p "$BACKEND_DIR/tests"
    
    mkdir -p "$FRONTEND_DIR/src/api"
    mkdir -p "$FRONTEND_DIR/src/components/common"
    mkdir -p "$FRONTEND_DIR/src/components/tickets"
    mkdir -p "$FRONTEND_DIR/src/components/catalog"
    mkdir -p "$FRONTEND_DIR/src/components/knowledge"
    mkdir -p "$FRONTEND_DIR/src/components/change"
    mkdir -p "$FRONTEND_DIR/src/components/dashboard"
    mkdir -p "$FRONTEND_DIR/src/pages"
    mkdir -p "$FRONTEND_DIR/src/store/slices"
    mkdir -p "$FRONTEND_DIR/src/utils"
    mkdir -p "$FRONTEND_DIR/public"
    
    mkdir -p logs uploads backups
    
    print_success "Directory structure created"
}

setup_environment() {
    print_header "Setting Up Environment Variables"
    
    # Backend .env
    if [ ! -f "$BACKEND_DIR/.env" ]; then
        SECRET_KEY=$(openssl rand -hex 32 2>/dev/null || echo "change-this-secret-key-in-production")
        
        cat > "$BACKEND_DIR/.env" << EOF
# Application
APP_NAME=HelpDesk360
APP_VERSION=1.0.0
DEBUG=False

# Server
HOST=0.0.0.0
PORT=8000

# Database
DATABASE_URL=postgresql://helpdesk_user:helpdesk_pass@postgres:5432/helpdesk360

# Redis
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0

# Elasticsearch
ELASTICSEARCH_URL=http://elasticsearch:9200
ELASTICSEARCH_USER=elastic
ELASTICSEARCH_PASSWORD=changeme

# Security
SECRET_KEY=${SECRET_KEY}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Email (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=noreply@helpdesk360.com

# File Upload
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760

# CORS
CORS_ORIGINS=["http://localhost:3000","http://localhost:80","http://localhost:5173"]
EOF
        print_success "Backend .env created"
    else
        print_warning "Backend .env already exists, skipping"
    fi
    
    # Frontend .env
    if [ ! -f "$FRONTEND_DIR/.env" ]; then
        cat > "$FRONTEND_DIR/.env" << EOF
VITE_API_URL=http://localhost:8000
VITE_WS_URL=http://localhost:8000
EOF
        print_success "Frontend .env created"
    else
        print_warning "Frontend .env already exists, skipping"
    fi
}

setup_docker() {
    print_header "Setting Up Docker Configuration"
    
    if [ ! -f "docker-compose.yml" ]; then
        print_error "docker-compose.yml not found!"
        exit 1
    fi
    
    print_success "Docker configuration ready"
}

build_services() {
    print_header "Building Docker Services"
    
    print_info "This may take several minutes..."
    
    if docker-compose build --no-cache 2>&1 | tee -a "$LOG_FILE"; then
        print_success "Services built successfully"
    else
        print_error "Failed to build services"
        exit 1
    fi
}

start_services() {
    print_header "Starting Services"
    
    if docker-compose up -d; then
        print_success "Services started successfully"
    else
        print_error "Failed to start services"
        exit 1
    fi
    
    print_info "Waiting for services to be ready..."
    sleep 10
}

wait_for_db() {
    print_header "Waiting for Database"
    
    local max_attempts=30
    local attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if docker-compose exec -T postgres pg_isready -U helpdesk_user > /dev/null 2>&1; then
            print_success "Database is ready"
            return 0
        fi
        attempt=$((attempt + 1))
        echo -n "."
        sleep 2
    done
    
    print_error "Database failed to start"
    exit 1
}

run_migrations() {
    print_header "Running Database Migrations"
    
    if docker-compose exec -T backend alembic upgrade head 2>&1 | tee -a "$LOG_FILE"; then
        print_success "Migrations completed"
    else
        print_warning "Migrations may have issues, check logs"
    fi
}

seed_database() {
    print_header "Seeding Database with Default Data"
    
    if docker-compose exec -T backend python scripts/seed_categories.py 2>&1 | tee -a "$LOG_FILE"; then
        print_success "Database seeded successfully"
    else
        print_warning "Database seeding may have issues"
    fi
}

create_admin_user() {
    print_header "Creating Admin User"
    
    echo ""
    read -p "Create admin user? (y/n): " create_admin
    
    if [ "$create_admin" = "y" ] || [ "$create_admin" = "Y" ]; then
        read -p "Admin Email: " admin_email
        read -s -p "Admin Password: " admin_password
        echo ""
        read -p "First Name: " first_name
        read -p "Last Name: " last_name
        
        docker-compose exec -T backend python -c "
import sys
sys.path.append('/app')
from app.database import SessionLocal
from app.models.user import User, UserRole, UserStatus
from app.utils.security import get_password_hash
import uuid

db = SessionLocal()
try:
    admin = User(
        user_id=uuid.uuid4(),
        email='$admin_email',
        password_hash=get_password_hash('$admin_password'),
        first_name='$first_name',
        last_name='$last_name',
        role=UserRole.ADMIN,
        status=UserStatus.ACTIVE
    )
    db.add(admin)
    db.commit()
    print('Admin user created successfully')
except Exception as e:
    print(f'Failed to create admin user: {e}')
finally:
    db.close()
"
    fi
}

check_service_health() {
    print_header "Checking Service Health"
    
    declare -A services
    services[postgres]=5432
    services[redis]=6379
    services[backend]=8000
    
    for service in "${!services[@]}"; do
        port="${services[$service]}"
        if docker-compose ps "$service" | grep -q "Up"; then
            print_success "$service is running"
        else
            print_warning "$service may not be running properly"
        fi
    done
}

show_access_info() {
    print_header "Access Information"
    
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo "  🎉 HelpDesk360 is now running!"
    echo ""
    echo -e "${BLUE}  Frontend URL:${NC}      http://localhost"
    echo -e "${BLUE}  Backend API:${NC}       http://localhost:8000"
    echo -e "${BLUE}  API Docs:${NC}          http://localhost:8000/docs"
    echo -e "${BLUE}  ReDoc:${NC}             http://localhost:8000/redoc"
    echo ""
    echo -e "${BLUE}  Database:${NC}          postgresql://localhost:5432/helpdesk360"
    echo -e "${BLUE}  Redis:${NC}             redis://localhost:6379"
    echo -e "${BLUE}  Elasticsearch:${NC}     http://localhost:9200"
    echo ""
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "${YELLOW}Useful Commands:${NC}"
    echo ""
    echo "  View logs:           docker-compose logs -f"
    echo "  Stop services:       docker-compose stop"
    echo "  Restart services:    docker-compose restart"
    echo "  Shutdown:            docker-compose down"
    echo "  Full cleanup:        docker-compose down -v"
    echo ""
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

show_menu() {
    print_header "Setup Options"
    
    echo "1. Full Setup (Recommended for first time)"
    echo "2. Quick Start (Docker only)"
    echo "3. Development Setup (Local)"
    echo "4. Stop Services"
    echo "5. Restart Services"
    echo "6. View Logs"
    echo "7. Database Operations"
    echo "8. Backup Data"
    echo "9. Cleanup"
    echo "0. Exit"
    echo ""
    read -p "Choose an option: " choice
    
    case $choice in
        1) full_setup ;;
        2) quick_start ;;
        3) development_setup ;;
        4) stop_services ;;
        5) restart_services ;;
        6) view_logs ;;
        7) database_menu ;;
        8) backup_data ;;
        9) cleanup ;;
        0) exit 0 ;;
        *) print_error "Invalid option"; show_menu ;;
    esac
}

full_setup() {
    show_banner
    check_prerequisites
    create_directory_structure
    setup_environment
    setup_docker
    build_services
    start_services
    wait_for_db
    run_migrations
    seed_database
    create_admin_user
    check_service_health
    show_access_info
}

quick_start() {
    print_header "Quick Start"
    docker-compose up -d
    wait_for_db
    check_service_health
    show_access_info
}

development_setup() {
    print_header "Development Setup"
    
    # Backend setup
    if [ -d "$BACKEND_DIR" ]; then
        cd "$BACKEND_DIR"
        
        if [ ! -d "venv" ]; then
            print_info "Creating Python virtual environment..."
            python3 -m venv venv
        fi
        
        print_info "Activating virtual environment..."
        source venv/bin/activate
        
        print_info "Installing Python dependencies..."
        pip install -r requirements.txt
        
        cd ..
        print_success "Backend setup complete"
    fi
    
    # Frontend setup
    if [ -d "$FRONTEND_DIR" ]; then
        cd "$FRONTEND_DIR"
        
        if [ ! -d "node_modules" ]; then
            print_info "Installing Node dependencies..."
            npm install
        fi
        
        cd ..
        print_success "Frontend setup complete"
    fi
    
    print_info "To start development servers:"
    echo ""
    echo "  Backend:  cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
    echo "  Frontend: cd frontend && npm run dev"
}

stop_services() {
    print_header "Stopping Services"
    docker-compose stop
    print_success "Services stopped"
}

restart_services() {
    print_header "Restarting Services"
    docker-compose restart
    print_success "Services restarted"
}

view_logs() {
    print_header "Service Logs"
    echo "1. All services"
    echo "2. Backend"
    echo "3. Frontend"
    echo "4. Database"
    echo "5. Redis"
    echo "6. Elasticsearch"
    echo ""
    read -p "Choose service: " log_choice
    
    case $log_choice in
        1) docker-compose logs -f ;;
        2) docker-compose logs -f backend ;;
        3) docker-compose logs -f frontend ;;
        4) docker-compose logs -f postgres ;;
        5) docker-compose logs -f redis ;;
        6) docker-compose logs -f elasticsearch ;;
        *) print_error "Invalid option" ;;
    esac
}

database_menu() {
    print_header "Database Operations"
    echo "1. Run migrations"
    echo "2. Seed default data"
    echo "3. Create admin user"
    echo "4. Database shell"
    echo "5. Reset database"
    echo "0. Back"
    echo ""
    read -p "Choose operation: " db_choice
    
    case $db_choice in
        1) run_migrations ;;
        2) seed_database ;;
        3) create_admin_user ;;
        4) docker-compose exec postgres psql -U helpdesk_user -d helpdesk360 ;;
        5) reset_database ;;
        0) show_menu ;;
        *) print_error "Invalid option"; database_menu ;;
    esac
}

reset_database() {
    print_warning "This will delete all data!"
    read -p "Are you sure? (yes/no): " confirm
    
    if [ "$confirm" = "yes" ]; then
        print_info "Resetting database..."
        docker-compose down -v
        docker-compose up -d
        wait_for_db
        run_migrations
        seed_database
        print_success "Database reset complete"
    else
        print_info "Operation cancelled"
    fi
}

backup_data() {
    print_header "Backing Up Data"
    
    local backup_dir="backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$backup_dir"
    
    # Backup database
    print_info "Backing up database..."
    docker-compose exec -T postgres pg_dump -U helpdesk_user helpdesk360 > "$backup_dir/database.sql"
    
    # Backup uploads
    if [ -d "uploads" ]; then
        print_info "Backing up uploads..."
        cp -r uploads "$backup_dir/"
    fi
    
    # Backup environment files
    print_info "Backing up configuration..."
    if [ -f "$BACKEND_DIR/.env" ]; then
        cp "$BACKEND_DIR/.env" "$backup_dir/backend.env"
    fi
    if [ -f "$FRONTEND_DIR/.env" ]; then
        cp "$FRONTEND_DIR/.env" "$backup_dir/frontend.env"
    fi
    
    print_success "Backup created at: $backup_dir"
}

cleanup() {
    print_header "Cleanup Options"
    echo "1. Stop and remove containers"
    echo "2. Remove containers and volumes (DESTRUCTIVE)"
    echo "3. Full cleanup (containers, volumes, images)"
    echo "0. Cancel"
    echo ""
    read -p "Choose option: " cleanup_choice
    
    case $cleanup_choice in
        1)
            docker-compose down
            print_success "Containers removed"
            ;;
        2)
            print_warning "This will delete all data!"
            read -p "Continue? (yes/no): " confirm
            if [ "$confirm" = "yes" ]; then
                docker-compose down -v
                print_success "Containers and volumes removed"
            fi
            ;;
        3)
            print_warning "This will delete everything!"
            read -p "Continue? (yes/no): " confirm
            if [ "$confirm" = "yes" ]; then
                docker-compose down -v --rmi all
                print_success "Full cleanup complete"
            fi
            ;;
        0)
            return
            ;;
        *)
            print_error "Invalid option"
            ;;
    esac
}

################################################################################
# Script Execution
################################################################################

main() {
    # Create log file
    touch "$LOG_FILE"
    
    # Show banner
    show_banner
    
    # Check if running with arguments
    if [ $# -eq 0 ]; then
        show_menu
    else
        case "$1" in
            start)
                full_setup
                ;;
            quick)
                quick_start
                ;;
            dev)
                development_setup
                ;;
            stop)
                stop_services
                ;;
            restart)
                restart_services
                ;;
            logs)
                view_logs
                ;;
            backup)
                backup_data
                ;;
            clean)
                cleanup
                ;;
            *)
                echo "Usage: $0 {start|quick|dev|stop|restart|logs|backup|clean}"
                exit 1
                ;;
        esac
    fi
}

# Trap errors
trap 'print_error "An error occurred. Check $LOG_FILE for details."' ERR

# Run main function
main "$@"