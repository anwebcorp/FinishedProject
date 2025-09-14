from django.db import models
from django.contrib.auth.models import User


class GenerateDemand(models.Model):
    STATUS_CHOICES = [
        ("generated", "Generated"),
        ("recommended", "Recommended"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("payment_released", "Payment Released"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    created_by = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="demands_created"
    )

    # Workflow
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="generated")
    reason = models.TextField(blank=True, null=True)  # rejection reason

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    recommended_at = models.DateTimeField(blank=True, null=True)
    approved_at = models.DateTimeField(blank=True, null=True)
    payment_released_at = models.DateTimeField(blank=True, null=True)
    rejected_at = models.DateTimeField(blank=True, null=True)

    # Users who performed actions
    recommended_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="demands_recommended"
    )
    approved_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="demands_approved"
    )
    payment_released_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="demands_payment_released"
    )
    rejected_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="demands_rejected"
    )

    class Meta:
        ordering = ['-created_at']  # newest demands pehle

    # --- String representation ---
    def __str__(self):
        return f"{self.title} - {self.status}"
