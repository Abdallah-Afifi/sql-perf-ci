import pytest
import os
from src.engine.duckdb import DuckDBDriver

def test_duckdb_driver_simple_query(tmp_path):
    # Create a dummy CSV
    csv_file = tmp_path / "test.csv"
    csv_file.write_text("id,name\n1,Alice\n2,Bob")
    
    driver = DuckDBDriver()
    driver.setup({"users": str(csv_file)})
    
    metrics = driver.run_query("SELECT count(*) FROM users")
    
    assert metrics.success is True
    assert metrics.duration_seconds > 0
    assert metrics.error_message is None
    
    driver.teardown()

def test_duckdb_driver_error_handling(tmp_path):
    driver = DuckDBDriver()
    driver.setup({}) # No tables
    
    metrics = driver.run_query("SELECT * FROM non_existent_table")
    
    assert metrics.success is False
    assert metrics.error_message is not None
    
    driver.teardown()
