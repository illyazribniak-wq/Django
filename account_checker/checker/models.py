from django.db import models

class CheckResult(models.Model):
    service = models.CharField(max_length=50)  # X / TikTok
    input_value = models.CharField(max_length=255)
    result = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.service} - {self.input_value}"

