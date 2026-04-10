# Deployment Guide for Distributed Timetable Generator

## Overview

This guide provides comprehensive instructions for deploying the Distributed Timetable Generator system across different environments.

## Prerequisites

### System Requirements
- **Python**: 3.9 or higher
- **Docker**: 20.10 or higher
- **Docker Compose**: 2.0 or higher
- **Git**: 2.30 or higher
- **AWS CLI**: 2.0 or higher (for cloud deployment)
- **Terraform**: 1.5 or higher (for IaC deployment)

### AWS Account Requirements
- **IAM permissions** for ECS, RDS, ALB, and CloudFormation
- **VPC** configuration permissions
- **ECR** registry permissions
- **Route 53** DNS management (optional)

## Environment Setup

### 1. Clone Repository
```bash
git clone https://github.com/your-org/timetable-generator.git
cd timetable-generator
```

### 2. Environment Configuration
```bash
# Copy environment template
cp config/.env.development config/.env.local

# Edit configuration
nano config/.env.local
```

### 3. Install Dependencies
```bash
# Install Python dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-cov black flake8 mypy
```

## Local Development Deployment

### Option 1: Direct Python Execution
```bash
# Start all services
python start_services.py

# Access services
# Auth: http://127.0.0.1:9990/docs
# Timetable: http://127.0.0.1:9991/docs
# Analytics: http://127.0.0.1:9992/docs
# Frontend: file:///path/to/auth.html
```

### Option 2: Docker Compose
```bash
# Build and start services
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Option 3: Individual Docker Containers
```bash
# Build image
docker build -t timetable-generator:latest .

# Run Auth Service
docker run -d \
  --name timetable-auth \
  -p 9990:9990 \
  -e SERVICE_NAME=auth-service \
  -e PORT=9990 \
  timetable-generator:latest

# Run Timetable Service
docker run -d \
  --name timetable-timetable \
  -p 9991:9991 \
  -e SERVICE_NAME=timetable-service \
  -e PORT=9991 \
  -e AUTH_SERVICE_URL=http://127.0.0.1:9990 \
  timetable-generator:latest

# Run Analytics Service
docker run -d \
  --name timetable-analytics \
  -p 9992:9992 \
  -e SERVICE_NAME=analytics-service \
  -e PORT=9992 \
  -e TIMETABLE_SERVICE_URL=http://127.0.0.1:9991 \
  -e AUTH_SERVICE_URL=http://127.0.0.1:9990 \
  timetable-generator:latest
```

## Staging Environment Deployment

### 1. AWS Configuration
```bash
# Configure AWS CLI
aws configure

# Set default region
aws configure set region us-east-1
```

### 2. Infrastructure Deployment
```bash
# Navigate to Terraform directory
cd terraform

# Initialize Terraform
terraform init

# Plan deployment
terraform plan -var-file=staging.tfvars -out=tfplan

# Apply infrastructure
terraform apply -auto-approve tfplan

# Get outputs
terraform output
```

### 3. Application Deployment
```bash
# Navigate back to project root
cd ..

# Deploy to staging
./scripts/deploy.sh staging

# Monitor deployment
./scripts/deploy.sh test staging
```

### 4. Validation
```bash
# Run smoke tests
python tests/smoke_tests.py --environment=staging

# Run performance tests
python tests/performance_tests.py --environment=staging
```

## Production Environment Deployment

### 1. Pre-deployment Checklist
- [ ] All tests passing in CI/CD pipeline
- [ ] Security scan completed
- [ ] Performance benchmarks met
- [ ] Backup strategy in place
- [ ] Monitoring configured
- [ ] Rollback plan prepared

### 2. Infrastructure Setup
```bash
# Create production infrastructure
cd terraform

terraform init
terraform plan -var-file=production.tfvars -out=tfplan
terraform apply -auto-approve tfplan
```

### 3. Application Deployment
```bash
# Deploy to production
./scripts/deploy.sh production

# Wait for services to stabilize
./scripts/deploy.sh test production
```

### 4. Post-deployment Validation
```bash
# Run comprehensive tests
python tests/smoke_tests.py --environment=production
python tests/performance_tests.py --environment=production

# Check service health
aws ecs describe-services --cluster timetable-cluster --services timetable-auth-service
```

## CI/CD Pipeline Deployment

### Automatic Deployment
The CI/CD pipeline automatically handles deployment based on Git branches:

- **`develop` branch**: Automatic deployment to staging
- **`main` branch**: Automatic deployment to production
- **Pull requests**: Build and test only
- **Releases**: Full deployment with release artifacts

### Manual Deployment
```bash
# Trigger deployment via GitHub Actions
git push origin main

# Monitor deployment progress
# Check GitHub Actions tab in repository
```

## Configuration Management

### Environment Variables
Key environment variables for each environment:

#### Development (.env.development)
```bash
AUTH_PORT=9990
TIMETABLE_PORT=9991
ANALYTICS_PORT=9992
DATABASE_URL=sqlite:///./timetable.db
JWT_SECRET_KEY=dev-secret-key
LOG_LEVEL=DEBUG
```

#### Staging (.env.staging)
```bash
AUTH_PORT=9990
TIMETABLE_PORT=9991
ANALYTICS_PORT=9992
DATABASE_URL=postgresql://user:pass@staging-db:5432/timetable
JWT_SECRET_KEY=${JWT_SECRET_KEY}
LOG_LEVEL=INFO
```

#### Production (.env.production)
```bash
AUTH_PORT=9990
TIMETABLE_PORT=9991
ANALYTICS_PORT=9992
DATABASE_URL=postgresql://user:pass@prod-db:5432/timetable
JWT_SECRET_KEY=${JWT_SECRET_KEY}
LOG_LEVEL=WARNING
```

### Terraform Variables
Create environment-specific variable files:

#### staging.tfvars
```hcl
aws_region = "us-east-1"
environment = "staging"
project_name = "timetable-generator"
instance_count = 1
instance_type = "t3.micro"
```

#### production.tfvars
```hcl
aws_region = "us-east-1"
environment = "production"
project_name = "timetable-generator"
instance_count = 2
instance_type = "t3.small"
```

## Monitoring and Logging

### CloudWatch Metrics
- **CPU Utilization**: Service CPU usage
- **Memory Utilization**: Service memory usage
- **Request Count**: API request metrics
- **Error Rate**: Service error rates
- **Response Time**: API response times

### Log Management
- **Application Logs**: Structured JSON logs
- **Access Logs**: HTTP access logs
- **Error Logs**: Error and exception logs
- **Audit Logs**: User action logs

### Health Checks
```bash
# Check service health
curl http://127.0.0.1:9990/health
curl http://127.0.0.1:9991/health
curl http://127.0.0.1:9992/health
```

## Troubleshooting

### Common Issues

#### Port Conflicts
```bash
# Check port usage
netstat -an | grep :9990
netstat -an | grep :9991
netstat -an | grep :9992

# Kill processes using ports
./port_cleanup.py
```

#### Service Failures
```bash
# Check service logs
docker-compose logs auth-service
docker-compose logs timetable-service
docker-compose logs analytics-service

# Restart services
docker-compose restart
```

#### Database Issues
```bash
# Check database connection
python -c "from config.config import config; print(config.get_database_url())"

# Run database migrations
python scripts/migrate_db.py
```

#### Performance Issues
```bash
# Check system resources
docker stats

# Monitor service performance
python tests/performance_tests.py --environment=local
```

### Debug Mode
Enable debug mode for troubleshooting:
```bash
# Set debug environment
export DEBUG=true
export LOG_LEVEL=DEBUG

# Start services with debug
python start_services.py
```

## Rollback Procedures

### Manual Rollback
```bash
# Rollback to previous version
./scripts/deploy.sh rollback staging

# Verify rollback
python tests/smoke_tests.py --environment=staging
```

### Emergency Rollback
```bash
# Stop current deployment
aws ecs update-service --cluster timetable-cluster --service timetable-auth-service --desired-count 0

# Deploy previous version
aws ecs update-service --cluster timetable-cluster --service timetable-auth-service --task-definition timetable-auth:previous-revision --desired-count 1
```

## Security Considerations

### SSL/TLS Configuration
- Production uses HTTPS with valid SSL certificates
- Staging uses self-signed certificates
- Local development uses HTTP

### Access Control
- IAM roles for AWS resources
- Network security groups
- VPC isolation
- API rate limiting

### Data Protection
- Database encryption at rest
- Application data encryption in transit
- Secure secret management
- Regular security scans

## Performance Optimization

### Scaling Strategies
- **Horizontal Scaling**: Add more container instances
- **Vertical Scaling**: Increase container resources
- **Database Scaling**: Read replicas and sharding
- **Caching**: Redis for frequently accessed data

### Optimization Tips
- Use connection pooling
- Implement caching strategies
- Optimize database queries
- Monitor and tune performance metrics

## Maintenance

### Regular Tasks
- **Daily**: Monitor system health and logs
- **Weekly**: Review performance metrics
- **Monthly**: Apply security updates
- **Quarterly**: Review and optimize architecture

### Backup Procedures
```bash
# Database backup
aws rds create-db-snapshot --db-instance-identifier timetable-db --db-snapshot-identifier backup-$(date +%Y%m%d)

# Application backup
aws s3 cp . s3://timetable-generator-backups/$(date +%Y%m%d)/ --recursive
```

## Support and Contact

### Getting Help
- **Documentation**: Check this guide and architecture docs
- **Issues**: Create GitHub issues for bugs
- **Questions**: Contact the development team
- **Emergencies**: Use the rollback procedures

### Resources
- **Architecture Documentation**: `docs/ARCHITECTURE.md`
- **API Documentation**: Service `/docs` endpoints
- **Monitoring**: CloudWatch dashboards
- **Logs**: CloudWatch Logs
