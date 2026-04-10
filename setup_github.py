#!/usr/bin/env python3
"""
GitHub Repository Setup Script for Distributed Timetable Generator
"""

import subprocess
import sys
import os
import webbrowser
import time

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n{'='*60}")
    print(f"STEP: {description}")
    print(f"COMMAND: {command}")
    print('='*60)
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"SUCCESS: {result.stdout}")
            return True
        else:
            print(f"ERROR: {result.stderr}")
            return False
    except Exception as e:
        print(f"EXCEPTION: {str(e)}")
        return False

def check_prerequisites():
    """Check if prerequisites are met"""
    print("Checking prerequisites...")
    
    # Check if git is initialized
    if not os.path.exists('.git'):
        print("ERROR: Git repository not initialized")
        return False
    
    # Check if we have uncommitted changes
    result = subprocess.run("git status --porcelain", shell=True, capture_output=True, text=True)
    if result.stdout.strip():
        print("WARNING: You have uncommitted changes")
        print("Please commit your changes first:")
        print("git add .")
        print("git commit -m 'Your commit message'")
        return False
    
    # Check if remote already exists
    result = subprocess.run("git remote", shell=True, capture_output=True, text=True)
    if "origin" in result.stdout:
        print("WARNING: Remote 'origin' already exists")
        response = input("Do you want to continue? (y/n): ")
        if response.lower() != 'y':
            return False
    
    return True

def create_github_repo_instructions():
    """Display instructions for creating GitHub repository"""
    print("\n" + "="*80)
    print("GITHUB REPOSITORY SETUP INSTRUCTIONS")
    print("="*80)
    
    print("\n1. CREATE GITHUB REPOSITORY:")
    print("   - Go to https://github.com")
    print("   - Click 'New repository' (green button)")
    print("   - Repository name: timetable-generator")
    print("   - Description: Distributed Timetable Generator - Microservices-based university scheduling system")
    print("   - Make it PUBLIC (for free CI/CD)")
    print("   - DO NOT initialize with README, .gitignore, or license")
    print("   - Click 'Create repository'")
    
    print("\n2. COPY REPOSITORY URL:")
    print("   - After creating, GitHub will show you the repository URL")
    print("   - Copy the HTTPS URL (it looks like: https://github.com/YOUR_USERNAME/timetable-generator.git)")
    
    print("\n3. ENTER YOUR REPOSITORY URL:")
    return input("\nEnter your GitHub repository URL: ").strip()

def setup_github_remote(repo_url):
    """Setup GitHub remote and push"""
    if not repo_url:
        print("ERROR: No repository URL provided")
        return False
    
    # Validate URL format
    if not repo_url.startswith('https://github.com/'):
        print("ERROR: Invalid GitHub URL format")
        print("Expected: https://github.com/YOUR_USERNAME/timetable-generator.git")
        return False
    
    # Add remote
    if not run_command(f"git remote add origin {repo_url}", "Adding GitHub remote"):
        return False
    
    # Push to GitHub
    if not run_command("git push -u origin master", "Pushing to GitHub"):
        return False
    
    return True

def open_repository_in_browser(repo_url):
    """Open the repository in browser"""
    try:
        # Convert git URL to web URL
        web_url = repo_url.replace('.git', '')
        webbrowser.open(web_url)
        print(f"\nOpened repository in browser: {web_url}")
        return True
    except Exception as e:
        print(f"Could not open browser: {str(e)}")
        return False

def setup_github_secrets_instructions():
    """Display instructions for setting up GitHub secrets"""
    print("\n" + "="*80)
    print("GITHUB SECRETS SETUP INSTRUCTIONS")
    print("="*80)
    
    print("\n1. GO TO REPOSITORY SETTINGS:")
    print("   - Go to your GitHub repository")
    print("   - Click 'Settings' tab")
    print("   - Click 'Secrets and variables' in left sidebar")
    print("   - Click 'Actions'")
    
    print("\n2. ADD REQUIRED SECRETS:")
    print("   Click 'New repository secret' and add:")
    
    secrets = [
        ("AWS_ACCESS_KEY_ID", "Your AWS access key"),
        ("AWS_SECRET_ACCESS_KEY", "Your AWS secret key"),
        ("AWS_REGION", "us-east-1"),
        ("SMTP_USER", "Your SMTP username (optional)"),
        ("SMTP_PASSWORD", "Your SMTP password (optional)"),
        ("SLACK_WEBHOOK_URL", "Your Slack webhook URL (optional)")
    ]
    
    for secret_name, description in secrets:
        print(f"\n   - Name: {secret_name}")
        print(f"   - Value: {description}")
    
    print("\n3. SAVE SECRETS:")
    print("   - Click 'Add secret' for each one")
    print("   - Make sure names match exactly (case-sensitive)")

def verify_setup():
    """Verify the setup was successful"""
    print("\n" + "="*80)
    print("VERIFICATION")
    print("="*80)
    
    # Check if remote exists
    result = subprocess.run("git remote", shell=True, capture_output=True, text=True)
    if "origin" in result.stdout:
        print("SUCCESS: GitHub remote 'origin' is configured")
    else:
        print("ERROR: GitHub remote not found")
        return False
    
    # Check if we can reach GitHub
    result = subprocess.run("git remote get-url origin", shell=True, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"SUCCESS: Remote URL: {result.stdout.strip()}")
    else:
        print("ERROR: Cannot get remote URL")
        return False
    
    print("\nNEXT STEPS:")
    print("1. Go to your GitHub repository")
    print("2. Click 'Actions' tab")
    print("3. You should see the CI/CD pipeline running")
    print("4. Set up GitHub secrets as instructed")
    print("5. Monitor the pipeline execution")
    
    return True

def main():
    """Main setup function"""
    print("GITHUB REPOSITORY SETUP FOR DISTRIBUTED TIMETABLE GENERATOR")
    print("="*80)
    
    # Check prerequisites
    if not check_prerequisites():
        print("\nPlease resolve the issues above and try again.")
        return False
    
    # Get repository URL from user
    repo_url = create_github_repo_instructions()
    
    # Setup remote and push
    if not setup_github_remote(repo_url):
        print("\nFailed to setup GitHub remote. Please check the error above.")
        return False
    
    # Open repository in browser
    open_repository_in_browser(repo_url)
    
    # Display secrets setup instructions
    setup_github_secrets_instructions()
    
    # Verify setup
    if verify_setup():
        print("\n" + "="*80)
        print("GITHUB REPOSITORY SETUP COMPLETED SUCCESSFULLY!")
        print("="*80)
        print("\nYour CI/CD pipeline will now be triggered when you push to GitHub.")
        print("Make sure to set up the GitHub secrets for AWS credentials.")
        return True
    else:
        print("\nSetup verification failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
    else:
        print("\nSetup completed successfully!")
