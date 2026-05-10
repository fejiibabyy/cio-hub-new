from django.db import models

# Simple file upload model for S3 testing
class FileUpload(models.Model):
    file = models.FileField(upload_to='uploads/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('user_admin', 'User Administrator'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}"

class CIO(models.Model):  # Represents an organization (club)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    image = models.ImageField(upload_to='cio_images/', blank=True, null=True)

    def __str__(self):
        return self.name


class Membership(models.Model):
    ROLE_CHOICES = [
        ('regular', 'Regular'),
        ('member', 'Member'),
        ('exec', 'Executive'),
    ]

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE) # connects a profile to a CIO
    cio = models.ForeignKey(CIO, on_delete=models.CASCADE) # which organization the user belongs to
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='regular') # role inside that organization

    class Meta:
        unique_together = ('profile', 'cio')

    def __str__(self):
        return f"{self.profile.user.username} - {self.cio.name} - {self.role}"   

class Join_CIO(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    cio = models.ForeignKey(CIO, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('profile', 'cio') 
class Event(models.Model):
    cio = models.ForeignKey(CIO, on_delete=models.CASCADE, related_name='events')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    date = models.DateTimeField()
    created_by = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='created_events')
    is_private = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} ({self.cio.name})"


class Message(models.Model):
    sender = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name="sent_messages"
    )
    receiver = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name="received_messages"
    )
    content = models.TextField() #stores the actual message text
    created_at = models.DateTimeField(auto_now_add=True) #stores when the message was created
    is_read = models.BooleanField(default=False) #tracks whether the message was read or not

    def __str__(self):
        return f"{self.sender.user.username} -> {self.receiver.user.username}"        