from django.db import models
from django.contrib.auth.models import User


class AdminAuditLog(models.Model):
    """Immutable audit trail for sensitive staff/admin operations."""

    actor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='admin_audit_logs',
        verbose_name='الموظف المنفذ'
    )
    action = models.CharField(max_length=80, verbose_name='الإجراء')
    target_model = models.CharField(max_length=80, blank=True, verbose_name='النموذج المستهدف')
    target_id = models.CharField(max_length=64, blank=True, verbose_name='معرف السجل')
    summary = models.TextField(verbose_name='ملخص العملية')
    metadata = models.JSONField(default=dict, blank=True, verbose_name='بيانات إضافية')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='عنوان IP')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='وقت التنفيذ')

    class Meta:
        verbose_name = 'سجل تدقيق إداري'
        verbose_name_plural = 'سجلات التدقيق الإداري'
        ordering = ['-created_at']

    def __str__(self):
        actor_name = self.actor.username if self.actor else 'System'
        return f"[{self.created_at:%Y-%m-%d %H:%M}] {actor_name}: {self.action}"
