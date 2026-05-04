"""
Verification script to check if all files are in place
"""
import os
import sys

def check_file(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ MISSING {description}: {filepath}")
        return False

def main():
    print("=" * 60)
    print("Qatar Foundation Admin Portal Backend - Setup Verification")
    print("=" * 60)
    print()
    
    all_good = True
    
    # Core files
    print("📄 Core Files:")
    all_good &= check_file("app.py", "Main application")
    all_good &= check_file("config.py", "Configuration")
    all_good &= check_file("run.py", "Run script")
    all_good &= check_file("init_db.py", "Database initialization")
    all_good &= check_file("requirements.txt", "Dependencies")
    print()
    
    # Models
    print("📁 Models:")
    all_good &= check_file("models/__init__.py", "Models package")
    all_good &= check_file("models/admin.py", "Admin model")
    all_good &= check_file("models/opportunity.py", "Opportunity model")
    print()
    
    # Routes
    print("📁 Routes:")
    all_good &= check_file("routes/__init__.py", "Routes package")
    all_good &= check_file("routes/auth.py", "Auth routes")
    all_good &= check_file("routes/opportunities.py", "Opportunity routes")
    print()
    
    # Services
    print("📁 Services:")
    all_good &= check_file("services/__init__.py", "Services package")
    all_good &= check_file("services/auth_service.py", "Auth service")
    all_good &= check_file("services/opportunity_service.py", "Opportunity service")
    print()
    
    # Utils
    print("📁 Utils:")
    all_good &= check_file("utils/__init__.py", "Utils package")
    all_good &= check_file("utils/validators.py", "Validators")
    all_good &= check_file("utils/decorators.py", "Decorators")
    print()
    
    # Tests
    print("📁 Tests:")
    all_good &= check_file("tests/__init__.py", "Tests package")
    all_good &= check_file("tests/conftest.py", "Test configuration")
    all_good &= check_file("tests/test_auth.py", "Auth tests")
    all_good &= check_file("tests/test_opportunities.py", "Opportunity tests")
    print()
    
    # Documentation
    print("📚 Documentation:")
    all_good &= check_file("README.md", "Main documentation")
    all_good &= check_file("QUICKSTART.md", "Quick start guide")
    all_good &= check_file("API_TESTING_GUIDE.md", "API testing guide")
    all_good &= check_file(".env.example", "Environment template")
    print()
    
    print("=" * 60)
    if all_good:
        print("✅ ALL FILES PRESENT - Setup is complete!")
        print()
        print("Next steps:")
        print("1. Create virtual environment: python -m venv venv")
        print("2. Activate it: venv\\Scripts\\activate (Windows) or source venv/bin/activate (Mac/Linux)")
        print("3. Install dependencies: pip install -r requirements.txt")
        print("4. Initialize database: python init_db.py")
        print("5. Run the server: python run.py")
        print()
        print("Server will start at: http://localhost:5000")
        return 0
    else:
        print("❌ SOME FILES ARE MISSING - Please check the errors above")
        return 1

if __name__ == "__main__":
    sys.exit(main())
