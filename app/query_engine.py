from langchain_openai import ChatOpenAI
from sqlalchemy import create_engine, text
import re
from db_manager import DatabaseManager

class QueryEngine:
    def __init__(self, openai_key, db_url):
        self.llm = ChatOpenAI(api_key=openai_key, model="gpt-4-turbo", temperature=0.1)
        self.engine = create_engine(db_url)
        self.db_manager = DatabaseManager(db_url)
        
        # Fetch and store table and column names
        self.tables = self.db_manager.get_table_names()
        self.table_columns = {table: self.db_manager.get_table_columns(table) for table in self.tables}
    
    def clean_sql_query(self, sql_query):
        """Cleans the SQL query."""
        return re.sub(r"```(sql)?", "", sql_query).strip()
    
    def generate_sql(self, query_str):
        """Generates an SQL query from natural language."""
        # Add table and column info to the system prompt
        table_info = f"Available tables: {', '.join(self.tables)}."
        table_columns_info = " ".join([f"Table {table}: {', '.join(columns)}" for table, columns in self.table_columns.items()])
        
        messages = [
            {"role": "system", "content": f"You are a helpful assistant that translates natural language into SQL queries for a PostgreSQL database. {table_info} {table_columns_info} Only return the SQL query without any explanation."},
            {"role": "user", "content": f"Convert the following natural language query into a PostgreSQL SQL query: {query_str}"}
        ]
        
        response = self.llm.invoke(input=messages)
        sql_query = self.clean_sql_query(response.content.strip())

        return sql_query
    
    def execute_sql(self, sql_query):
        """Executes the generated SQL query."""
        with self.engine.connect() as conn:
            result = conn.execute(text(sql_query))
            return result.fetchall()
    
    def query(self, query_str):
        """Main method to handle the query."""
        if "entities names" in query_str.lower() or "table names" in query_str.lower():
            sql_query = "SELECT tablename FROM pg_catalog.pg_tables WHERE schemaname != 'pg_catalog' AND schemaname != 'information_schema';"
            result = self.execute_sql(sql_query)
            
            # Format the result into a more human-like response
            table_names = [row[0] for row in result]  # Extract table names from the tuples
            if table_names:
                formatted_response = f"The tables in the database are: {', '.join(table_names)}."
            else:
                formatted_response = "I couldn't find any tables in the database."
        else:
            sql_query = self.generate_sql(query_str)
            result = self.execute_sql(sql_query)
            formatted_response = result  # Keep the raw SQL response for non-entity queries
        
        return formatted_response
