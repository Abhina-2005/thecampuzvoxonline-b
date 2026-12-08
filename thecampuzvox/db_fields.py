from importlib.util import find_spec
from django.db import models

HAS_PG_DRIVER = find_spec("psycopg2") is not None or find_spec("psycopg") is not None

if HAS_PG_DRIVER:
    from django.contrib.postgres.fields import ArrayField as PgArrayField

    def TextArrayField(**kwargs):
        """PostgreSQL TEXT[] field when psycopg/psycopg2 is installed."""
        kwargs.setdefault("default", list)
        kwargs.setdefault("blank", True)
        return PgArrayField(models.TextField(), **kwargs)
else:
    def TextArrayField(**kwargs):
        """Fallback for local check environments lacking psycopg2."""
        kwargs.setdefault("default", list)
        kwargs.setdefault("blank", True)
        return models.JSONField(**kwargs)
