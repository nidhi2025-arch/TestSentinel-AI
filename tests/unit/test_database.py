from app.database.db import Base, check_database, initialize_database, make_engine


def test_database_initialization_and_connectivity(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'db.sqlite'}")
    Base.metadata.create_all(engine)
    with engine.connect() as connection:
        assert connection.exec_driver_sql("SELECT 1").scalar_one() == 1
    engine.dispose()


def test_default_connection_health():
    initialize_database()
    assert check_database()
