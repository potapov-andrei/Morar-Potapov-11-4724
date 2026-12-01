import pytest
from decimal import Decimal
from datetime import date, datetime, timezone, timedelta
from app import api
from app.support.errors import DomainError
from app.support.types import Repository, CheckResult, Money, money


def error(code, operation):
    with pytest.raises(DomainError) as caught:
        operation()
    assert caught.value.code == code


def invoke(service, method, *args, **kwargs):
    return api.call(service, method, *args, **kwargs)

def test_counts_are_a_new_mapping():
    from app.domain.audit import AuditEvent
    service=api.create()
    service.record(AuditEvent("E","CARD_BLOCKED","C",datetime(2030,5,1,tzinfo=timezone.utc),{}))
    counts=service.count_by_type()
    assert counts=={"CARD_BLOCKED":1}
    counts.clear()
    assert service.count_by_type()=={"CARD_BLOCKED":1}
