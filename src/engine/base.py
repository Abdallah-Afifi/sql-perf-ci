from abc import ABC, abstractmethod
from typing import Dict
from src.core.models import ExecutionMetrics

class BenchmarkDriver(ABC):
    @abstractmethod
    def setup(self, tables: Dict[str, str]):
        """
        Load data files into tables.
        tables: Dict mapping table_name -> file_path
        """
        pass

    @abstractmethod
    def run_query(self, sql: str) -> ExecutionMetrics:
        """
        Execute SQL and return time/memory metrics.
        """
        pass

    @abstractmethod
    def teardown(self):
        """
        Cleanup resources.
        """
        pass
