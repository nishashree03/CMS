from django.shortcuts import render
from django.http import HttpResponse

def test_view(request):
    # Simple test view to verify template rendering
    test_data = {
        'test_message': 'This is a test message',
        'test_number': 42,
    }
    return render(request, 'test_template.html', test_data)
