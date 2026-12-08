from django.db import models
from django.contrib.auth.models import User


class ResidentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    valid_id = models.ImageField(upload_to='resident_ids/', blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    verification_remarks = models.CharField(
        max_length=255,
        blank=True,
        default="Pending Barangay ID verification."
    )

    def __str__(self):
        status = "Verified" if self.is_verified else "Unverified"
        return f"{self.user.username} ({status})"


class IncidentReport(models.Model):
    CATEGORY_CHOICES = [
        ('Noise Complaint', 'Noise Complaint'),
        ('Theft / Lost Item', 'Theft / Lost Item'),
        ('Neighbor Dispute', 'Neighbor Dispute'),
        ('Traffic / Obstruction', 'Traffic / Obstruction'),
        ('Emergency / Hazard', 'Emergency / Hazard'),
        ('Others', 'Others'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Under Investigation', 'Under Investigation'),
        ('Resolved', 'Resolved'),
        ('Dismissed', 'Dismissed'),
    ]

    complainant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports')
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Others')
    location = models.CharField(max_length=200, help_text="Purok, Street, o Landmark")
    description = models.TextField()
    evidence_photo = models.ImageField(upload_to='evidence/', blank=True, null=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Pending')
    admin_remarks = models.TextField(blank=True, default="Waiting for barangay desk review.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.status}] {self.title} - {self.complainant.username}"