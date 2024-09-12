import os
from dotenv import load_dotenv

class Config:
    def __init__(self):
        load_dotenv()  # Load variables from .env file
        self.db_user = os.getenv("DB_USER")
        self.db_password = os.getenv("DB_PASSWORD")
        self.db_host = os.getenv("DB_HOST")
        self.db_port = int(os.getenv("DB_PORT"))
        self.db_name = os.getenv("DB_NAME")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")

    def get_db_url(self):
        return f"postgresql+psycopg2://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    def get_openai_key(self):
        return self.openai_api_key
