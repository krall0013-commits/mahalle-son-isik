from app.db.models import Echo


def test_echo_metadata_declares_all_migration_indexes():
    assert {index.name for index in Echo.__table__.indexes} == {
        "ix_echoes_tile_id",
        "ix_echoes_tile_expires",
    }


def test_echo_metadata_declares_bounded_values_and_expiry_constraints():
    assert {constraint.name for constraint in Echo.__table__.constraints} >= {
        "ck_echoes_drain_reduction_range",
        "ck_echoes_base_priority_range",
        "ck_echoes_expiry_after_creation",
    }
