#!/usr/bin/env python3
import os
import subprocess
import sys

# Your credentials
GITHUB_USERNAME = "sagaff-prog"
GITHUB_TOKEN = "ghp_DuZ1UoTrfMwW2glfrPk1Rvuw8IxQGp4RGzLq"
GITHUB_EMAIL = "sagaff285@gmail.com"
PYTHONANYWHERE_USER = "Baljeet1singh"

def run_command(cmd, desc=None):
    """Run shell command with error handling"""
    if desc:
        print(f"📝 {desc}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ Error: {result.stderr}")
            return False
        if result.stdout.strip():
            print(f"✅ Output: {result.stdout.strip()}")
        return True
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def main():
    print("🚀 Starting GitHub & PythonAnywhere Deployment Setup\n")
    
    # Step 1: Configure Git
    print("=" * 50)
    print("STEP 1: Configuring Git")
    print("=" * 50)
    
    run_command(f'git config --global user.email "{GITHUB_EMAIL}"', 
                "Setting git email")
    run_command(f'git config --global user.name "{GITHUB_USERNAME}"', 
                "Setting git username")
    
    # Step 2: Create necessary files
    print("\n" + "=" * 50)
    print("STEP 2: Creating Deployment Files")
    print("=" * 50)
    
    # Create requirements.txt
    run_command('pip freeze > requirements.txt', 
                "Creating requirements.txt")
    
    # Create .gitignore
    gitignore_content = """__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
.venv/
ENV/
env.bak/
venv.bak/
instance/
.webassets-cache
*.db
*.sqlite
notes/
*.txt
.DS_Store
Thumbs.db
"""
    
    with open('.gitignore', 'w') as f:
        f.write(gitignore_content)
    print("✅ Created .gitignore")
    
    # Create Procfile
    with open('Procfile', 'w') as f:
        f.write('web: gunicorn app:app')
    print("✅ Created Procfile")
    
    # Create runtime.txt
    with open('runtime.txt', 'w') as f:
        f.write('python-3.10')
    print("✅ Created runtime.txt")
    
    # Update app.py for production
    with open('app.py', 'r') as f:
        app_content = f.read()
    
    # Add shebang if not present
    if not app_content.startswith('#!/usr/bin/env python3'):
        app_content = '#!/usr/bin/env python3\n' + app_content
    
    # Update secret key
    import re
    app_content = re.sub(
        r"app\.secret_key = .*",
        "app.secret_key = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')",
        app_content
    )
    
    # Update paths for PythonAnywhere
    path_update = '''BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Use /tmp for PythonAnywhere (writable)
if 'pythonanywhere' in os.environ.get('HOME', ''):
    NOTES_DIR = f'/home/{PYTHONANYWHERE_USER}/notes-data'
else:
    NOTES_DIR = os.path.join(BASE_DIR, 'notes')

os.makedirs(NOTES_DIR, exist_ok=True)'''
    
    app_content = re.sub(
        r"BASE_DIR = os\.path\.dirname\(os\.path\.abspath\(__file__\)\)\s*\nNOTES_DIR = os\.path\.join\(BASE_DIR, 'notes'\)\s*\nos\.makedirs\(NOTES_DIR, exist_ok=True\)",
        path_update,
        app_content
    )
    
    with open('app.py', 'w') as f:
        f.write(app_content)
    print("✅ Updated app.py for production")
    
    # Step 3: Initialize Git repo
    print("\n" + "=" * 50)
    print("STEP 3: Setting up Git Repository")
    print("=" * 50)
    
    run_command('git init', "Initializing git repository")
    run_command('git add .', "Adding all files to git")
    run_command('git commit -m "Initial commit: Flask Notes PWA"', 
                "Committing files")
    
    # Step 4: Create GitHub repo
    print("\n" + "=" * 50)
    print("STEP 4: Creating GitHub Repository")
    print("=" * 50)
    
    repo_name = "notes-app-pwa"
    repo_url = f"https://{GITHUB_TOKEN}@github.com/{GITHUB_USERNAME}/{repo_name}.git"
    
    # Create repo using GitHub API
    create_cmd = f'''curl -X POST \
    -H "Authorization: token {GITHUB_TOKEN}" \
    -H "Accept: application/vnd.github.v3+json" \
    https://api.github.com/user/repos \
    -d '{{"name":"{repo_name}","description":"Flask Notes PWA App","private":false}}'
    '''
    
    if run_command(create_cmd, "Creating GitHub repository"):
        print("✅ GitHub repository created")
        
        # Push to GitHub
        run_command(f'git branch -M main', "Setting main branch")
        run_command(f'git remote add origin {repo_url}', "Adding remote")
        run_command('git push -u origin main', "Pushing to GitHub")
        
        print(f"\n✅ Repository URL: https://github.com/{GITHUB_USERNAME}/{repo_name}")
    else:
        print("\n⚠️  Could not create repo via API. Please create manually:")
        print(f"1. Go to: https://github.com/new")
        print(f"2. Repository name: {repo_name}")
        print(f"3. DO NOT initialize with README")
        print(f"4. Then run these commands:")
        print(f"   git remote add origin https://github.com/{GITHUB_USERNAME}/{repo_name}.git")
        print(f"   git push -u origin main")
    
    # Step 5: PythonAnywhere instructions
    print("\n" + "=" * 50)
    print("STEP 5: PythonAnywhere Setup Instructions")
    print("=" * 50)
    
    instructions = f"""
    ✅ LOCAL SETUP COMPLETE!
    
    Next, set up PythonAnywhere:
    
    1. LOGIN TO PYTHONANYWHERE:
       https://www.pythonanywhere.com/user/{PYTHONANYWHERE_USER}/
    
    2. IN BASH CONSOLE:
       ```
       # Clone your repo
       git clone https://github.com/{GITHUB_USERNAME}/notes-app-pwa.git
       cd notes-app-pwa
       
       # Create virtual environment
       python3.10 -m venv venv
       source venv/bin/activate
       
       # Install requirements
       pip install -r requirements.txt
       
       # Create data directory
       mkdir ~/notes-data
       mkdir -p ~/notes-data/{{personal,work,ideas,archive}}
       ```
    
    3. IN WEB TAB:
       a. Click "Add a new web app"
       b. Choose "Manual configuration"
       c. Select Python 3.10
    
    4. CONFIGURE PATHS:
       Source code: /home/{PYTHONANYWHERE_USER}/notes-app-pwa
       Working directory: /home/{PYTHONANYWHERE_USER}/notes-app-pwa
       Virtualenv: /home/{PYTHONANYWHERE_USER}/notes-app-pwa/venv
    
    5. WSGI CONFIGURATION:
       Click WSGI file link and replace with:
       ```
       import os
       import sys
       
       path = '/home/{PYTHONANYWHERE_USER}/notes-app-pwa'
       if path not in sys.path:
           sys.path.append(path)
       
       os.environ['SECRET_KEY'] = 'your-secret-key-{PYTHONANYWHERE_USER}'
       
       from app import app as application
       ```
    
    6. RELOAD:
       Click the green "Reload" button
    
    7. ACCESS YOUR APP:
       https://{PYTHONANYWHERE_USER}.pythonanywhere.com
    """
    
    print(instructions)
    
    # Save instructions to file
    with open('DEPLOY_INSTRUCTIONS.txt', 'w') as f:
        f.write(instructions)
    
    print(f"\n📄 Instructions saved to: DEPLOY_INSTRUCTIONS.txt")
    print(f"\n🎉 All done! Your app will be at: https://{PYTHONANYWHERE_USER}.pythonanywhere.com")

if __name__ == '__main__':
    main()
