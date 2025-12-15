import duckdb
import time
import os
from typing import Dict
from src.engine.base import BenchmarkDriver
from src.core.models import ExecutionMetrics

class DuckDBDriver(BenchmarkDriver):
    def __init__(self):
        self.conn = None

    def setup(self, tables: Dict[str, str]):
        self.conn = duckdb.connect(database=':memory:')
        for table_name, file_path in tables.items():
            # Basic support for CSV and Parquet
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Data file not found: {file_path}")
                
            if file_path.endswith('.parquet'):
                self.conn.execute(f"CREATE TABLE {table_name} AS SELECT * FROM read_parquet('{file_path}')")
            elif file_path.endswith('.csv'):
                self.conn.execute(f"CREATE TABLE {table_name} AS SELECT * FROM read_csv_auto('{file_path}')")
            else:
                raise ValueError(f"Unsupported file format: {file_path}")

    def run_query(self, sql: str) -> ExecutionMetrics:
        if not self.conn:
            raise RuntimeError("Driver not initialized. Call setup() first.")
            
        start_time = time.time()
        success = True
        error_message = None
        
        try:
            # Run the query
            # We use fetchall() to ensure execution completes, but we don't return the data
            self.conn.execute(sql).fetchall()
        except Exception as e:
            success = False
            error_message = str(e)
            
        end_time = time.time()
        duration = end_time - start_time
        
        # TODO: Implement memory tracking (hard with in-process DuckDB, might need psutil on the process)
        peak_memory = 0.0 
        
        return ExecutionMetrics(
            duration_seconds=duration,
            peak_memory_mb=peak_memory,
            success=success,
            error_message=error_message
        )

    def teardown(self):
        if self.conn:
            self.conn.close()
            self.conn = None
