import pytest
from datetime import date, datetime, timezone
from decimal import Decimal
from app import api
from app.support.errors import DomainError


def code(expected, operation):
    with pytest.raises(DomainError) as caught:
        operation()
    assert caught.value.code == expected

from app.domain.audit import AuditEvent

def test_progression_audit_snapshot_duplicate_then_success():
    service = api.create()
    stamp = datetime(2030, 5, 1, tzinfo=timezone.utc)
    details = {"reason": "FIRST"}
    first = AuditEvent("E1", "CARD_BLOCKED", "C", stamp, details)
    service.record(first)
    old = service.render()
    code("DUPLICATE_EVENT", lambda: service.record(first))
    details["reason"] = "CHANGED"
    service.record(AuditEvent("E2", "CARD_BLOCKED", "C", stamp, {"reason": "THIRD"}))
    assert len(service.render()) == 2 and service.render()[0] == old[0]
    assert first.details == {"reason": "FIRST"}

from app.domain.formatters import AuditFormatter

def test_progression_false_formatter_error_does_not_delete_event():
    calls = []
    class Once(AuditFormatter):
        def __bool__(self): return False
        def format(self, event):
            calls.append(event)
            if len(calls) == 1: raise DomainError("TEMPORARY")
            return "CONTROL:" + event.event_id
    service = api.create(formatter=Once())
    event = AuditEvent("E", "CARD_BLOCKED", "C", datetime(2030,5,1,tzinfo=timezone.utc), {})
    service.record(event)
    code("TEMPORARY", service.render)
    assert len(calls) == 1 and service.find() == (event,)
    assert service.render() == ("CONTROL:E",) and calls == [event, event]

from app.domain.formatters import PrefixedAuditFormatter, KeyValueAuditFormatter, AuditFormatter

def test_progression_prefixed_formatter_preserves_event_and_calls_inner_once():
    event = AuditEvent("E", "CARD_BLOCKED", "C", datetime(2030,5,1,tzinfo=timezone.utc), {})
    formatter = PrefixedAuditFormatter(KeyValueAuditFormatter(), "TAG:")
    service = api.create(formatter=formatter)
    service.record(event)
    assert service.render() == ("TAG:event=E;type=CARD_BLOCKED;entity=C",)
    assert PrefixedAuditFormatter(KeyValueAuditFormatter(), "").format(event) == "event=E;type=CARD_BLOCKED;entity=C"
    calls = []
    class Invalid(AuditFormatter):
        def format(self, event): calls.append(event); return None
    code("INVALID_FORMAT_RESULT", lambda: PrefixedAuditFormatter(Invalid(), "TAG:").format(event))
    assert calls == [event] and service.find() == (event,)
    code("INVALID_CONFIG", lambda: PrefixedAuditFormatter(formatter, 1))

import json
from app.domain.formatters import RedactedAuditFormatter, JsonAuditFormatter
from app.domain.audit import AuditEvent

def test_progression_extra_lab06():
    event = AuditEvent("E", "PAYMENT_APPROVED", "T", datetime(2030, 1, 1, tzinfo=timezone.utc),
                       {"token": "secret", "result": "ok"})
    formatter = RedactedAuditFormatter(JsonAuditFormatter(), {"token"})
    payload = json.loads(formatter.format(event))
    assert payload["details"] == {"token": "***", "result": "ok"}
    assert event.details["token"] == "secret"
    code("INVALID_CONFIG", lambda: RedactedAuditFormatter(object(), ["token"]))
