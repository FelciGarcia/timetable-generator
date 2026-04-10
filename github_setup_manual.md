# GitHub Repository Setup - Manual Instructions

## Step 1: Create GitHub Repository

1. **Go to GitHub**: https://github.com
2. **Click "New repository"** (green button on top right)
3. **Repository settings**:
   - **Repository name**: `timetable-generator`
   - **Description**: `Distributed Timetable Generator - Microservices-based university scheduling system`
   - **Visibility**: **Public** (required for free CI/CD)
   - **DO NOT** check: "Add a README file"
   - **DO NOT** check: "Add .gitignore"
   - **DO NOT** check: "Add a license"
4. **Click "Create repository"**

## Step 2: Connect Local Repository

After creating the repository, GitHub will show you a page with setup instructions. You'll see a section like:

"or push an existing repository from the command line"

Copy the commands that look like this:

```bash
git remote add origin https://github.com/YOUR_USERNAME/timetable-generator.git
git branch -M main
git push -u origin main
```

**Run these commands in your terminal** (replace YOUR_USERNAME with your actual GitHub username).

## Step 3: Set Up GitHub Secrets

1. **Go to your repository on GitHub**
2. **Click "Settings"** tab
3. **In left sidebar, click "Secrets and variables"**
4. **Click "Actions"**
5. **Click "New repository secret"**

### Required Secrets:

#### AWS Credentials (Required for deployment):
- **Name**: `AWS_ACCESS_KEY_ID`
- **Value**: Your AWS access key ID

- **Name**: `AWS_SECRET_ACCESS_KEY`
- **Value**: Your AWS secret access key

- **Name**: `AWS_REGION`
- **Value**: `us-east-1`

#### Optional Secrets:
- **Name**: `SMTP_USER`
- **Value**: Your SMTP username

- **Name**: `SMTP_PASSWORD`
- **Value**: Your SMTP password

- **Name**: `SLACK_WEBHOOK_URL`
- **Value**: Your Slack webhook URL

## Step 4: Verify CI/CD Pipeline

1. **Go to your repository on GitHub**
2. **Click "Actions"** tab
3. **You should see the workflow running** (it may take a minute to start)

The pipeline will:
- Run tests
- Build Docker image
- Deploy to staging/production
- Run validation tests

## Step 5: Monitor Pipeline

Go to the "Actions" tab to see:
- **Running workflows**
- **Test results**
- **Deployment status**
- **Error logs** (if any)

## Troubleshooting

### If push fails:
```bash
# Try force push (be careful)
git push -f origin main
```

### If pipeline fails:
1. Check the "Actions" tab for error details
2. Verify GitHub secrets are set correctly
3. Check AWS credentials and permissions

### If secrets don't work:
1. Make sure names match exactly (case-sensitive)
2. Ensure secrets are added to the correct repository
3. Check GitHub Actions permissions

## Expected Results

After successful setup:
- Your code will be on GitHub
- CI/CD pipeline will run automatically
- Docker images will be built
- Services will be deployed to AWS
- You'll have monitoring and alerts

## What Happens Next

### On push to main branch:
- Full CI/CD pipeline execution
- Production deployment
- Performance testing
- Release creation

### On push to develop branch:
- Staging deployment
- Testing environment
- Validation tests

### On pull requests:
- Build and test only
- Code review process
- Automated checks

Your distributed timetable generator will have a complete professional CI/CD pipeline!
