
from django.db import models
from django.contrib.auth.models import User

class Subject(models.Model):
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    def __str__(self): return self.name

class Volume(models.Model):
    volume_no = models.IntegerField()
    issue_no = models.IntegerField()
    year = models.IntegerField()
    description = models.TextField(blank=True)
    def __str__(self): return f"V{self.volume_no}I{self.issue_no} ({self.year})"

class Article(models.Model):
    STATUS_CHOICES = [('pending','Pending'),('approved','Approved'),('rejected','Rejected')]
    title = models.CharField(max_length=300)
    authors = models.CharField(max_length=300)
    abstract = models.TextField(blank=True)
    keywords = models.CharField(max_length=300, blank=True)
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True)
    volume = models.ForeignKey(Volume, on_delete=models.SET_NULL, null=True, blank=True)
    pdf = models.FileField(upload_to='pdfs/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    views = models.IntegerField(default=0)
    downloads = models.IntegerField(default=0)
    citations = models.IntegerField(default=0)
    def __str__(self): return self.title

class LoginLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    login_time = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ['-login_time']

    def __str__(self):
        return f"{self.user.email} at {self.login_time:%Y-%m-%d %H:%M:%S}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=(('user','User'),('reviewer','Reviewer'),('admin','Admin')), default='user')
    saved = models.ManyToManyField(Article, blank=True, related_name='saved_by')
    def __str__(self): return self.user.email
