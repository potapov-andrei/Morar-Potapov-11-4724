from app.services.audit_service import AuditService
from app.support.types import Repository,choice
from app.domain.formatters import JsonAuditFormatter, KeyValueAuditFormatter, TextAuditFormatter

def build_service(repository=None,formatter=None,mode="text"):
    choices = {
        "text": TextAuditFormatter,
        "json": JsonAuditFormatter,
        "key_value": KeyValueAuditFormatter,
    }
    choice(mode,choices,"INVALID_CONFIG")
    formatter=choices[mode]() if formatter is None else formatter
    return AuditService(repository if repository is not None else Repository("event_id","DUPLICATE_EVENT"),formatter)
