from django.conf import settings
from django.db import models
from django.utils import timezone


class Public_Detail(models.Model):
    USER_TYPES = (
        ('User', 'User'),
        ('Admin', 'Admin'),
        ('Engineer', 'Engineer'),
    )
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default='User')
    first_name = models.CharField(max_length=100, null=True)
    last_name = models.CharField(max_length=100, null=True)
    email = models.EmailField(max_length=30)
    phone_number = models.CharField(max_length=30)
    country = models.CharField(max_length=30, null=True, blank=True)
    state = models.CharField(max_length=30, null=True, blank=True)
    city = models.CharField(max_length=30, null=True, blank=True)
    address = models.CharField(max_length=200, null=True, blank=True)
    username = models.CharField(max_length=200,unique=True)
    password = models.CharField(max_length=200)
    image = models.FileField('Upload Image',upload_to='documents/',null=True, blank=True)
    status=models.CharField(max_length=200,null=True)
    agree_terms = models.BooleanField(default=False)
    employee_id = models.CharField(max_length=100, null=True, blank=True)
    date_joined = models.DateTimeField(default=timezone.now)
    specialization = models.CharField(max_length=100, null=True, blank=True)
    def __str__(self):
        return self.username

class Department(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.name

class Category_Detail(models.Model): 
    category_name = models.CharField(max_length=30)
    def __str__(self):
        return self.category_name

class Rise_Complaint(models.Model):
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    reference_id = models.IntegerField(primary_key=True)
    public_id = models.ForeignKey(Public_Detail, on_delete=models.CASCADE, null=True)
    subject = models.CharField(max_length=200, null=True, blank=True, default='No Subject')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    department = models.CharField(max_length=100, null=True, blank=True)
    area = models.CharField(max_length=300, null=True, blank=True, default='Unspecified')
    address = models.TextField(max_length=2000)
    service_id = models.ForeignKey(Category_Detail, on_delete=models.SET_NULL, null=True, blank=True)
    msg = models.TextField(max_length=2000)
    date = models.DateField(default=timezone.now, null=True)
    video = models.FileField('Upload Image/Video', upload_to='video/', null=True, blank=True)
    status = models.CharField(max_length=300, default='pending')
    initial_status = models.CharField(max_length=300, default='pending')
    comment = models.TextField(null=True, blank=True)
    assigned_to = models.ForeignKey(Public_Detail, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_complaints')
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    
    def publish(self):
        self.date = timezone.now()
        self.save()
        
    def __str__(self):
        return self.area

class Feedback(models.Model):
    name = models.CharField(max_length=300, null=True)
    email = models.CharField(max_length=300, null=True)
    mobile = models.CharField(max_length=300, null=True)
    comment = models.TextField(max_length=1000, null=True)
    date = models.DateField('Posted Date', default=timezone.now)
    
    def __str__(self):
        return self.name
        
    def publish(self):
        self.date = timezone.now()
        self.save()


class ChatMessage(models.Model):
    sender = models.ForeignKey(Public_Detail, on_delete=models.CASCADE, related_name='sent_messages', null=True, blank=True)
    recipient = models.ForeignKey(Public_Detail, on_delete=models.CASCADE, related_name='received_messages', null=True, blank=True)
    message = models.TextField(max_length=1000)
    timestamp = models.DateTimeField(default=timezone.now)
    is_from_admin = models.BooleanField(default=False)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['timestamp']
    
    def __str__(self):
        if self.is_from_admin:
            return f"Admin"
        else:
            return f"{self.sender.username if self.sender else 'User'}"
