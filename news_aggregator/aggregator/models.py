from django.db import models

class CustomUser(models.Model):
    USER_TYPES = [
        ('admin', 'Admin'),
        ('user', 'User'),
    ]
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)
    user_type = models.CharField(max_length=10, choices=USER_TYPES)

    def _str_(self):
        return f"{self.username} ({self.user_type})"

class Article(models.Model):
    CATEGORY_CHOICES = [
        ('Politics', 'Politics'),
        ('Sports', 'Sports'),
        ('Technology', 'Technology'),
        ('Health', 'Health'),
        ('Entertainment', 'Entertainment'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    image = models.ImageField(upload_to='images/', blank=True, null=True)
    pdf = models.FileField(upload_to='articles_pdfs/', blank=True, null=True)
    reference_link = models.URLField(blank=True, null=True)
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return self.title