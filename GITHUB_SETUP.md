# GitHub Repository Setup Guide

## Step-by-Step Instructions

### 1. Create GitHub Repository

#### Option A: Using GitHub Website (Recommended)
1. Go to https://github.com
2. Click "New repository" (green button)
3. Repository name: `timetable-generator`
4. Description: `Distributed Timetable Generator - Microservices-based university scheduling system`
5. Make it **Public** (for free CI/CD)
6. **DO NOT** initialize with README, .gitignore, or license
7. Click "Create repository"

#### Option B: Using GitHub CLI (if installed)
```bash
gh repo create timetable-generator --public --description "Distributed Timetable Generator - Microservices-based university scheduling system"
```

### 2. Connect Local Repository to GitHub

#### After creating the repository on GitHub, copy the repository URL and run:

```bash
# Add remote repository (replace with your actual URL)
git remote add origin https://github.com/YOUR_USERNAME/timetable-generator.git

# Push to GitHub
git push -u origin master
```

### 3. Set Up GitHub Secrets for CI/CD

Go to your GitHub repository -> Settings -> Secrets and variables -> Actions

#### Required Secrets:

**AWS Credentials:**
- `AWS_ACCESS_KEY_ID`: Your AWS access key
- `AWS_SECRET_ACCESS_KEY`: Your AWS secret key
- `AWS_REGION`: `us-east-1`

**Email Configuration:**
- `SMTP_USER`: Your SMTP username
- `SMTP_PASSWORD`: Your SMTP password

**Slack (Optional):**
- `SLACK_WEBHOOK_URL`: Your Slack webhook URL

### 4. Activate GitHub Actions

The CI/CD pipeline will automatically trigger when you push to GitHub.

### 5. Verify CI/CD Pipeline

After pushing, go to:
- GitHub repository -> Actions tab
- You should see the workflow running

### 6. Branch Strategy

#### Main Branch (master):
- Production deployment
- Full CI/CD pipeline
- Release creation

#### Development Branch (develop):
```bash
git checkout -b develop
git push -u origin develop
```
- Staging deployment
- Testing environment

### 7. Pull Request Workflow

```bash
# Create feature branch
git checkout -b feature/new-feature
# Make changes
git add .
git commit -m "Add new feature"
git push origin feature/new-feature
# Create pull request on GitHub
```

## Repository Structure After Setup

```
timetable-generator/
|
+-- .github/workflows/          # CI/CD pipeline
+-- .gitignore                  # Git ignore
+-- README.md                   # Project documentation
+-- Dockerfile                 # Container config
+-- docker-compose.yml          # Service orchestration
+-- index.html                  # Main timetable generator
+-- auth.html                   # Login page
+-- timetable.html              # Dashboard
+-- analytics.html              # Analytics interface
+-- auth_service.py             # Auth microservice
+-- timetable_service.py         # Timetable microservice
+-- analytics_service.py          # Analytics microservice
+-- terraform/                  # Infrastructure as Code
+-- config/                     # Configuration
+-- scripts/                    # Deployment scripts
+-- tests/                      # Test suite
+-- docs/                       # Documentation
```

## CI/CD Pipeline Triggers

### Automatic Triggers:
- **Push to main**: Full production deployment
- **Push to develop**: Staging deployment
- **Pull Request**: Build and test only
- **Release**: Full deployment with artifacts

### Manual Triggers:
- **Workflow Dispatch**: Manual deployment
- **Environment Promotion**: Manual approval

## Expected Pipeline Flow

1. **Code Quality**: Linting, formatting, type checking
2. **Testing**: Unit tests, integration tests
3. **Security**: Vulnerability scanning, code analysis
4. **Build**: Docker image creation
5. **Deploy**: Infrastructure and application deployment
6. **Validate**: Smoke tests, performance tests
7. **Monitor**: Health checks and metrics

## Troubleshooting

### Common Issues:

#### 1. Push Fails
```bash
# Force push (be careful with this)
git push -f origin master
```

#### 2. Secrets Not Working
- Check secret names match exactly
- Ensure secrets are added to correct repository
- Verify GitHub Actions permissions

#### 3. AWS Permission Issues
- Ensure IAM role has required permissions
- Check AWS credentials are correct
- Verify region configuration

#### 4. Pipeline Fails
- Check Actions tab for error details
- Review logs for specific error messages
- Fix issues and push again

## Best Practices

### Repository Management:
- Use descriptive commit messages
- Create pull requests for changes
- Keep main branch stable
- Use feature branches for development

### CI/CD Optimization:
- Minimize build times
- Use caching effectively
- Monitor pipeline performance
- Keep secrets secure

### Security:
- Regularly update dependencies
- Monitor for vulnerabilities
- Use least privilege principle
- Review access permissions

## Next Steps After Setup

1. **Push to develop branch** to test staging deployment
2. **Create pull request** to test code review process
3. **Merge to main** to test production deployment
4. **Monitor pipeline** for any issues
5. **Iterate and improve** based on feedback

Your distributed timetable generator will then have a fully functional CI/CD pipeline!
