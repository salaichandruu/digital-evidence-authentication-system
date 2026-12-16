from typing import Optional
from apps.custody.models import AuditLog, ChainOfCustody, Notification


def get_client_ip(request) -> Optional[str]:
    if not request:
        return None
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def log_audit(actor, action: str, resource_type: str, resource_id: str = "", details: dict = None, request=None):
    return AuditLog.objects.create(
        actor=actor if (actor and getattr(actor, "is_authenticated", False)) else None,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id),
        details=details or {},
        ip_address=get_client_ip(request),
    )


def record_custody(evidence, actor, action: str, details: str = "", request=None):
    return ChainOfCustody.objects.create(
        evidence=evidence,
        investigation=evidence.investigation,
        actor=actor,
        action=action,
        details=details,
        ip_address=get_client_ip(request),
    )


def create_notification(
    recipient,
    title: str,
    message: str,
    severity: str = Notification.Severity.INFO,
    related_evidence=None,
    related_investigation=None,
):
    return Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        severity=severity,
        related_evidence=related_evidence,
        related_investigation=related_investigation,
    )
