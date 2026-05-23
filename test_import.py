import sys
import os
import django

print(f"Python version: {sys.version}")

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ComplaintManagementSystem.settings')
django.setup()

try:
    from django.utils import timezone
    print("✓ Django timezone imported successfully")
    
    # Test timezone.now
    now = timezone.now()
    print(f"✓ timezone.now() works: {now}")
    
    # Test as callable
    now_func = timezone.now
    print(f"✓ timezone.now as callable works: {now_func}")
    
except ImportError as e:
    print(f"✗ Import error: {e}")
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
