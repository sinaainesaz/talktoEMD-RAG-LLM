from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import inspect

class DatabaseManager:
    def __init__(self, db_url):
        self.engine = create_engine(db_url)
        self.Session = sessionmaker(bind=self.engine)
    
    def get_table_names(self):
        """Fetches all table names in the connected PostgreSQL database."""
        inspector = inspect(self.engine)
        return inspector.get_table_names()
    
    def get_table_columns(self, table_name):
        """Fetches all column names for a specific table."""
        inspector = inspect(self.engine)
        return [column['name'] for column in inspector.get_columns(table_name)]

    def execute_query(self, query_str):
        """Executes an SQL query."""
        with self.Session() as session:
            result = session.execute(query_str)
            return result.fetchall()
