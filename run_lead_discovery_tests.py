#!/usr/bin/env python3
"""
Lead Discovery Test Runner
Comprehensive test suite for the lead discovery functionality
"""
import os
import sys
import subprocess
import pytest
from pathlib import Path

def run_tests():
    """Run all lead discovery tests"""
    print("🧪 Running Lead Discovery Test Suite")
    print("=" * 50)
    
    # Get the project root directory
    project_root = Path(__file__).parent
    test_dir = project_root / "tests"
    
    # Define test files
    test_files = [
        "test_lead_discovery_agent.py",
        "test_icp_prompt_generator.py", 
        "test_multi_source_lead_searcher.py",
        "test_lead_validation_agent.py",
        "test_web_search.py",
        "test_social_media.py",
        "test_lead_discovery_api.py",
        "test_ai_orchestrator_lead_discovery.py"
    ]
    
    # Check if test files exist
    missing_files = []
    for test_file in test_files:
        test_path = test_dir / test_file
        if not test_path.exists():
            missing_files.append(test_file)
    
    if missing_files:
        print(f"❌ Missing test files: {', '.join(missing_files)}")
        return False
    
    # Run tests
    test_paths = [str(test_dir / test_file) for test_file in test_files]
    
    try:
        # Run pytest with verbose output
        result = subprocess.run([
            sys.executable, "-m", "pytest",
            "-v",  # Verbose output
            "--tb=short",  # Short traceback format
            "--color=yes",  # Colored output
            "--durations=10",  # Show 10 slowest tests
            *test_paths
        ], cwd=project_root, capture_output=False)
        
        if result.returncode == 0:
            print("\n✅ All tests passed!")
            return True
        else:
            print(f"\n❌ Tests failed with return code: {result.returncode}")
            return False
            
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return False

def run_specific_test(test_name):
    """Run a specific test file"""
    print(f"🧪 Running {test_name}")
    print("=" * 50)
    
    project_root = Path(__file__).parent
    test_path = project_root / "tests" / test_name
    
    if not test_path.exists():
        print(f"❌ Test file {test_name} not found")
        return False
    
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest",
            "-v",
            "--tb=short",
            "--color=yes",
            str(test_path)
        ], cwd=project_root, capture_output=False)
        
        if result.returncode == 0:
            print(f"\n✅ {test_name} passed!")
            return True
        else:
            print(f"\n❌ {test_name} failed with return code: {result.returncode}")
            return False
            
    except Exception as e:
        print(f"❌ Error running {test_name}: {e}")
        return False

def run_coverage_tests():
    """Run tests with coverage reporting"""
    print("🧪 Running Lead Discovery Tests with Coverage")
    print("=" * 50)
    
    project_root = Path(__file__).parent
    test_dir = project_root / "tests"
    
    # Define test files
    test_files = [
        "test_lead_discovery_agent.py",
        "test_icp_prompt_generator.py", 
        "test_multi_source_lead_searcher.py",
        "test_lead_validation_agent.py",
        "test_web_search.py",
        "test_social_media.py",
        "test_lead_discovery_api.py",
        "test_ai_orchestrator_lead_discovery.py"
    ]
    
    test_paths = [str(test_dir / test_file) for test_file in test_files]
    
    try:
        # Run pytest with coverage
        result = subprocess.run([
            sys.executable, "-m", "pytest",
            "--cov=src",
            "--cov-report=html",
            "--cov-report=term-missing",
            "--cov-report=xml",
            "-v",
            "--tb=short",
            "--color=yes",
            *test_paths
        ], cwd=project_root, capture_output=False)
        
        if result.returncode == 0:
            print("\n✅ Coverage tests completed!")
            print("📊 Coverage report generated in htmlcov/index.html")
            return True
        else:
            print(f"\n❌ Coverage tests failed with return code: {result.returncode}")
            return False
            
    except Exception as e:
        print(f"❌ Error running coverage tests: {e}")
        return False

def main():
    """Main function"""
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "all":
            success = run_tests()
        elif command == "coverage":
            success = run_coverage_tests()
        elif command.startswith("test:"):
            test_name = command.split(":", 1)[1]
            success = run_specific_test(test_name)
        else:
            print(f"❌ Unknown command: {command}")
            print("Available commands:")
            print("  all - Run all tests")
            print("  coverage - Run tests with coverage")
            print("  test:<filename> - Run specific test file")
            return False
    else:
        # Default: run all tests
        success = run_tests()
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
