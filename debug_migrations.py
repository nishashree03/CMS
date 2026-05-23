import sys
import traceback
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ComplaintManagementSystem.settings')

try:
    django.setup()
    from django.core.management import execute_from_command_line
    execute_from_command_line(['manage.py', 'makemigrations'])
except Exception as e:
    print("Full error:")
    print("-" * 50)
    traceback.print_exc()
    print("-" * 50)
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {str(e)}")
