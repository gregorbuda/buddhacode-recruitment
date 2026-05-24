from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # FastAPI
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # PostgreSQL Database
    database_url: str
    
    # Azure Document Intelligence
    azure_document_intelligence_endpoint: str
    azure_document_intelligence_key: str
    
    # Azure Blob Storage
    azure_storage_connection_string: str
    azure_storage_container_name: str = "cvs"
    
    # Anthropic Claude API
    anthropic_api_key: str
    
    class Config:
        env_file = ".env"


settings = Settings()
