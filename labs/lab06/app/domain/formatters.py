from app.support.errors import DomainError
from app.support.types import format_result
from abc import ABC, abstractmethod
import json
from app.support.types import event_dict


class AuditFormatter(ABC):
    @abstractmethod
    def format(self,event):
        raise NotImplementedError


class TextAuditFormatter(AuditFormatter):
    def format(self,event):
        return f"{event.event_id}|{event.event_type}|{event.entity_id}"


class JsonAuditFormatter(AuditFormatter):
    def format(self,event):
        return json.dumps(event_dict(event),ensure_ascii=False)


class KeyValueAuditFormatter(AuditFormatter):
    def format(self, event):
        return (
            f"event={event.event_id};type={event.event_type};"
            f"entity={event.entity_id}"
        )


class PrefixedAuditFormatter(AuditFormatter):
    """Метка применяется после форматирования; данные события неизменны."""

    def __init__(self, formatter, prefix):
        if not isinstance(formatter, AuditFormatter) or not isinstance(prefix, str):
            raise DomainError("INVALID_CONFIG")
        self._formatter = formatter
        self._prefix = prefix

    def format(self, event):
        text = format_result(self._formatter.format(event))
        return self._prefix + text


class RedactedAuditFormatter(AuditFormatter):
    def __init__(self, formatter, keys):
        raise NotImplementedError("ЛР6: реализуйте RedactedAuditFormatter.__init__ по TASK.md")

    def format(self, event):
        raise NotImplementedError("ЛР6: реализуйте RedactedAuditFormatter.format по TASK.md")
