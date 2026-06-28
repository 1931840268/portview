"""Tests for display module."""

from portview.display import KNOWN_SERVICES, get_service_hint


class TestServiceHint:
    def test_known_port(self):
        assert get_service_hint(5432, "postgres") == "PostgreSQL"
        assert get_service_hint(6379, "redis-server") == "Redis"

    def test_infer_from_name(self):
        assert get_service_hint(9999, "node") == "Node.js"
        assert get_service_hint(9999, "python3.12") == "Python"

    def test_unknown(self):
        assert get_service_hint(55555, "mystery") == ""

    def test_known_services_not_empty(self):
        assert len(KNOWN_SERVICES) > 10
