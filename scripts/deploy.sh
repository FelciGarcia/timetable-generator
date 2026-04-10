#!/bin/bash

# Deployment script for Distributed Timetable Generator
# Usage: ./scripts/deploy.sh [environment]

set -e

# Configuration
PROJECT_NAME="timetable-generator"
ENVIRONMENT=${1:-staging}
AWS_REGION="us-east-1"
ECS_CLUSTER="timetable-cluster-${ENVIRONMENT}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check AWS CLI
    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI not found. Please install it first."
        exit 1
    fi
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker not found. Please install it first."
        exit 1
    fi
    
    # Check Terraform
    if ! command -v terraform &> /dev/null; then
        log_error "Terraform not found. Please install it first."
        exit 1
    fi
    
    # Check AWS credentials
    if ! aws sts get-caller-identity &> /dev/null; then
        log_error "AWS credentials not configured. Please run 'aws configure'."
        exit 1
    fi
    
    log_success "Prerequisites check passed"
}

# Build and push Docker image
build_and_push_image() {
    log_info "Building Docker image..."
    
    # Get current git hash for image tag
    GIT_HASH=$(git rev-parse --short HEAD)
    IMAGE_TAG="${GIT_HASH}-${ENVIRONMENT}"
    IMAGE_URI="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${PROJECT_NAME}:${IMAGE_TAG}"
    
    # Login to ECR
    log_info "Logging into ECR..."
    aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com
    
    # Build image
    log_info "Building Docker image: ${IMAGE_URI}"
    docker build -t ${PROJECT_NAME}:${IMAGE_TAG} .
    docker tag ${PROJECT_NAME}:${IMAGE_TAG} ${IMAGE_URI}
    
    # Push image
    log_info "Pushing Docker image..."
    docker push ${IMAGE_URI}
    
    # Store image URI for later use
    echo ${IMAGE_URI} > /tmp/${PROJECT_NAME}-image-uri
    
    log_success "Docker image built and pushed: ${IMAGE_URI}"
}

# Deploy infrastructure with Terraform
deploy_infrastructure() {
    log_info "Deploying infrastructure with Terraform..."
    
    cd terraform
    
    # Initialize Terraform
    log_info "Initializing Terraform..."
    terraform init
    
    # Plan deployment
    log_info "Planning Terraform deployment..."
    terraform plan -var-file="${ENVIRONMENT}.tfvars" -out=tfplan
    
    # Apply deployment
    log_info "Applying Terraform deployment..."
    terraform apply -auto-approve tfplan
    
    cd ..
    
    log_success "Infrastructure deployment completed"
}

# Update ECS services
update_ecs_services() {
    log_info "Updating ECS services..."
    
    # Get image URI
    IMAGE_URI=$(cat /tmp/${PROJECT_NAME}-image-uri)
    
    # Update task definitions
    log_info "Updating task definitions..."
    
    # Auth Service
    AUTH_TASK_DEF=$(aws ecs register-task-definition \
        --family ${PROJECT_NAME}-auth \
        --container-definitions "$(cat <<EOF
[
  {
    "name": "auth-service",
    "image": "${IMAGE_URI}",
    "portMappings": [
      {
        "containerPort": 9990,
        "hostPort": 9990
      }
    ],
    "environment": [
      {
        "name": "SERVICE_NAME",
        "value": "auth-service"
      },
      {
        "name": "PORT",
        "value": "9990"
      },
      {
        "name": "ENVIRONMENT",
        "value": "${ENVIRONMENT}"
      }
    ],
    "logConfiguration": {
      "logDriver": "awslogs",
      "options": {
        "awslogs-group": "/ecs/${PROJECT_NAME}-auth",
        "awslogs-region": "${AWS_REGION}",
        "awslogs-stream-prefix": "ecs"
      }
    },
    "memory": 512,
    "cpu": 256
  }
]
EOF
)" \
        --execution-role-arn arn:aws:iam::${AWS_ACCOUNT_ID}:role/ecsTaskExecutionRole \
        --task-role-arn arn:aws:iam::${AWS_ACCOUNT_ID}:role/ecsTaskRole \
        --requires-compatibilities FARGATE \
        --network-mode awsvpc \
        --memory 512 \
        --cpu 256 \
        --query 'taskDefinition.taskDefinitionArn' \
        --output text)
    
    # Update Auth Service
    log_info "Updating Auth Service..."
    aws ecs update-service \
        --cluster ${ECS_CLUSTER} \
        --service ${PROJECT_NAME}-auth-service \
        --task-definition ${AUTH_TASK_DEF} \
        --force-new-deployment
    
    # Timetable Service
    TIMETABLE_TASK_DEF=$(aws ecs register-task-definition \
        --family ${PROJECT_NAME}-timetable \
        --container-definitions "$(cat <<EOF
[
  {
    "name": "timetable-service",
    "image": "${IMAGE_URI}",
    "portMappings": [
      {
        "containerPort": 9991,
        "hostPort": 9991
      }
    ],
    "environment": [
      {
        "name": "SERVICE_NAME",
        "value": "timetable-service"
      },
      {
        "name": "PORT",
        "value": "9991"
      },
      {
        "name": "ENVIRONMENT",
        "value": "${ENVIRONMENT}"
      },
      {
        "name": "AUTH_SERVICE_URL",
        "value": "https://api-${ENVIRONMENT}.timetable-generator.com"
      }
    ],
    "logConfiguration": {
      "logDriver": "awslogs",
      "options": {
        "awslogs-group": "/ecs/${PROJECT_NAME}-timetable",
        "awslogs-region": "${AWS_REGION}",
        "awslogs-stream-prefix": "ecs"
      }
    },
    "memory": 512,
    "cpu": 256
  }
]
EOF
)" \
        --execution-role-arn arn:aws:iam::${AWS_ACCOUNT_ID}:role/ecsTaskExecutionRole \
        --task-role-arn arn:aws:iam::${AWS_ACCOUNT_ID}:role/ecsTaskRole \
        --requires-compatibilities FARGATE \
        --network-mode awsvpc \
        --memory 512 \
        --cpu 256 \
        --query 'taskDefinition.taskDefinitionArn' \
        --output text)
    
    # Update Timetable Service
    log_info "Updating Timetable Service..."
    aws ecs update-service \
        --cluster ${ECS_CLUSTER} \
        --service ${PROJECT_NAME}-timetable-service \
        --task-definition ${TIMETABLE_TASK_DEF} \
        --force-new-deployment
    
    # Analytics Service
    ANALYTICS_TASK_DEF=$(aws ecs register-task-definition \
        --family ${PROJECT_NAME}-analytics \
        --container-definitions "$(cat <<EOF
[
  {
    "name": "analytics-service",
    "image": "${IMAGE_URI}",
    "portMappings": [
      {
        "containerPort": 9992,
        "hostPort": 9992
      }
    ],
    "environment": [
      {
        "name": "SERVICE_NAME",
        "value": "analytics-service"
      },
      {
        "name": "PORT",
        "value": "9992"
      },
      {
        "name": "ENVIRONMENT",
        "value": "${ENVIRONMENT}"
      },
      {
        "name": "TIMETABLE_SERVICE_URL",
        "value": "https://api-${ENVIRONMENT}.timetable-generator.com"
      },
      {
        "name": "AUTH_SERVICE_URL",
        "value": "https://api-${ENVIRONMENT}.timetable-generator.com"
      }
    ],
    "logConfiguration": {
      "logDriver": "awslogs",
      "options": {
        "awslogs-group": "/ecs/${PROJECT_NAME}-analytics",
        "awslogs-region": "${AWS_REGION}",
        "awslogs-stream-prefix": "ecs"
      }
    },
    "memory": 512,
    "cpu": 256
  }
]
EOF
)" \
        --execution-role-arn arn:aws:iam::${AWS_ACCOUNT_ID}:role/ecsTaskExecutionRole \
        --task-role-arn arn:aws:iam::${AWS_ACCOUNT_ID}:role/ecsTaskRole \
        --requires-compatibilities FARGATE \
        --network-mode awsvpc \
        --memory 512 \
        --cpu 256 \
        --query 'taskDefinition.taskDefinitionArn' \
        --output text)
    
    # Update Analytics Service
    log_info "Updating Analytics Service..."
    aws ecs update-service \
        --cluster ${ECS_CLUSTER} \
        --service ${PROJECT_NAME}-analytics-service \
        --task-definition ${ANALYTICS_TASK_DEF} \
        --force-new-deployment
    
    log_success "ECS services updated"
}

# Wait for services to be stable
wait_for_services() {
    log_info "Waiting for services to become stable..."
    
    services=(
        "${PROJECT_NAME}-auth-service"
        "${PROJECT_NAME}-timetable-service"
        "${PROJECT_NAME}-analytics-service"
    )
    
    for service in "${services[@]}"; do
        log_info "Waiting for ${service}..."
        aws ecs wait services-stable \
            --cluster ${ECS_CLUSTER} \
            --services ${service}
        log_success "${service} is stable"
    done
    
    log_success "All services are stable"
}

# Run validation tests
run_validation_tests() {
    log_info "Running validation tests..."
    
    # Get Load Balancer DNS name
    ALB_DNS=$(aws elbv2 describe-load-balancers \
        --names "${PROJECT_NAME}-${ENVIRONMENT}-alb" \
        --query 'LoadBalancers[0].DNSName' \
        --output text)
    
    # Update smoke tests with correct URLs
    python scripts/update_smoke_tests.py --environment=${ENVIRONMENT} --alb-dns=${ALB_DNS}
    
    # Run smoke tests
    python tests/smoke_tests.py --environment=${ENVIRONMENT}
    
    log_success "Validation tests passed"
}

# Cleanup
cleanup() {
    log_info "Cleaning up..."
    rm -f /tmp/${PROJECT_NAME}-image-uri
    log_success "Cleanup completed"
}

# Main deployment function
deploy() {
    log_info "Starting deployment to ${ENVIRONMENT} environment..."
    
    check_prerequisites
    build_and_push_image
    deploy_infrastructure
    update_ecs_services
    wait_for_services
    run_validation_tests
    cleanup
    
    log_success "Deployment to ${ENVIRONMENT} completed successfully!"
}

# Rollback function
rollback() {
    log_warning "Starting rollback for ${ENVIRONMENT} environment..."
    
    # Get previous task definitions
    PREVIOUS_AUTH_TASK=$(aws ecs describe-task-definition \
        --task-definition ${PROJECT_NAME}-auth \
        --query 'taskDefinition.revision' \
        --output text)
    
    PREVIOUS_TIMETABLE_TASK=$(aws ecs describe-task-definition \
        --task-definition ${PROJECT_NAME}-timetable \
        --query 'taskDefinition.revision' \
        --output text)
    
    PREVIOUS_ANALYTICS_TASK=$(aws ecs describe-task-definition \
        --task-definition ${PROJECT_NAME}-analytics \
        --query 'taskDefinition.revision' \
        --output text)
    
    # Update services with previous task definitions
    aws ecs update-service \
        --cluster ${ECS_CLUSTER} \
        --service ${PROJECT_NAME}-auth-service \
        --task-definition ${PROJECT_NAME}-auth:${PREVIOUS_AUTH_TASK} \
        --force-new-deployment
    
    aws ecs update-service \
        --cluster ${ECS_CLUSTER} \
        --service ${PROJECT_NAME}-timetable-service \
        --task-definition ${PROJECT_NAME}-timetable:${PREVIOUS_TIMETABLE_TASK} \
        --force-new-deployment
    
    aws ecs update-service \
        --cluster ${ECS_CLUSTER} \
        --service ${PROJECT_NAME}-analytics-service \
        --task-definition ${PROJECT_NAME}-analytics:${PREVIOUS_ANALYTICS_TASK} \
        --force-new-deployment
    
    wait_for_services
    
    log_success "Rollback completed"
}

# Main script
case "${1:-deploy}" in
    "deploy")
        deploy
        ;;
    "rollback")
        rollback
        ;;
    "test")
        run_validation_tests
        ;;
    *)
        echo "Usage: $0 [deploy|rollback|test] [environment]"
        echo "  deploy    - Deploy to specified environment"
        echo "  rollback  - Rollback deployment"
        echo "  test      - Run validation tests only"
        exit 1
        ;;
esac
