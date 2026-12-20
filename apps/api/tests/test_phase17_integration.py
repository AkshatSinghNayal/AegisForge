"""PostgreSQL/Redis Phase 17 reliability and tenant-bound query regressions."""

from uuid import UUID

import pytest
from factories import tenant
from sqlalchemy import event
from test_ai_routes import request, setup

from aegis_api.ai_routes import generate, versions
from aegis_api.db.models import AIFeedback
from aegis_api.operational_metrics import AGGREGATES

pytestmark = pytest.mark.integration


async def test_operational_aggregate_statement_runs_and_never_returns_identifiers(db):
    context = await tenant(db)
    rows = (await db.execute(AGGREGATES)).all()
    assert rows and all(len(row) == 3 for row in rows)
    assert str(context[0].id) not in str(rows)
    assert {r[0] for r in rows} >= {"scan_duration"}


async def test_feedback_page_uses_one_ranked_query_with_tenant_bound(db):
    context, finding = await setup(db)
    result = await generate(finding.id, request(), context[1], db)
    for index in range(101):
        db.add(
            AIFeedback(
                organization_id=context[1].organization_id,
                analysis_id=UUID(result["id"]),
                actor_id=context[1].id,
                useful=True,
                note=f"Synthetic {index}",
            )
        )
    await db.flush()
    statements = []
    engine = db.bind.sync_engine

    def capture(connection, cursor, statement, parameters, context, many):
        if "ai_feedback" in statement:
            statements.append(statement)

    event.listen(engine, "before_cursor_execute", capture)
    try:
        rows = await versions(finding.id, context[1], db, offset=0)
    finally:
        event.remove(engine, "before_cursor_execute", capture)
    assert len(rows[0]["feedback"]) == 100
    assert len(statements) == 1 and "row_number()" in statements[0].lower()
    foreign = await tenant(db)
    from aegis_api.conventions import APIError

    with pytest.raises(APIError) as error:
        await versions(finding.id, foreign[1], db, offset=0)
    assert error.value.status == 404


async def test_report_snapshot_budget_refuses_truncation(db, monkeypatch):
    from sqlalchemy import select

    from aegis_api import reporting
    from aegis_api.conventions import APIError
    from aegis_api.db.models import Scan

    context, finding = await setup(db)
    scan = await db.scalar(
        select(Scan).where(Scan.organization_id == context[1].organization_id)
    )
    monkeypatch.setattr(reporting, "MAX_REPORT_OCCURRENCES", 0)
    with pytest.raises(APIError) as error:
        await reporting.capture(db, scan)
    assert error.value.status == 413
