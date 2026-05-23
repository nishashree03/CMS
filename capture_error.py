#!/usr/bin/env python
"""Script to capture the full error when running Django commands."""
import os
import sys
import traceback

def main():
    """Run administrative tasks with better error handling."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ComplaintManagementSystem.settings')
    
    try:
        from django.core.management import execute_from_command_line
        
        # Try to run migrations
        print("Attempting to run migrations...")
        execute_from_command_line(['manage.py', 'migrate'])
        
    except Exception as exc:
        print("\n" + "="*60)
        print("FULL ERROR DETAILS:")
        print("="*60)
        
        # Print the full traceback
        traceback.print_exc()
        
        print("\n" + "="*60)
        print("ERROR TYPE:", type(exc).__name__)
        print("ERROR MESSAGE:", str(exc))
        print("="*60)
        
        # Try to get more details about the error
        if hasattr(exc, '__cause__'):
            print("\nCAUSE:", exc.__cause__)
        if hasattr(exc, '__context__'):
            print("CONTEXT:", exc.__context__)
        
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
