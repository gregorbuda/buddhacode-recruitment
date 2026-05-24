from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
from azure.storage.blob import BlobServiceClient
from app.config import settings
import io
from typing import Dict, Any


class DocumentIntelligenceService:
    """Servicio para analizar CVs con Azure Document Intelligence"""
    
    def __init__(self):
        self.client = DocumentAnalysisClient(
            endpoint=settings.azure_document_intelligence_endpoint,
            credential=AzureKeyCredential(settings.azure_document_intelligence_key)
        )
        self.blob_service = BlobServiceClient.from_connection_string(
            settings.azure_storage_connection_string
        )
    
    def upload_to_blob(self, file_content: bytes, filename: str) -> str:
        """Sube un archivo a Azure Blob Storage y retorna la URL"""
        blob_client = self.blob_service.get_blob_client(
            container=settings.azure_storage_container_name,
            blob=filename
        )
        
        blob_client.upload_blob(file_content, overwrite=True)
        return blob_client.url
    
    def analyze_cv(self, file_content: bytes) -> Dict[str, Any]:
        """Analiza un CV usando Azure Document Intelligence"""
        
        # Usar el modelo prebuilt-document para extracción general
        poller = self.client.begin_analyze_document(
            "prebuilt-document",
            document=io.BytesIO(file_content)
        )
        
        result = poller.result()
        
        # Extraer texto completo
        extracted_text = ""
        for page in result.pages:
            for line in page.lines:
                extracted_text += line.content + "\n"
        
        # Extraer key-value pairs
        key_value_pairs = {}
        if result.key_value_pairs:
            for kv in result.key_value_pairs:
                if kv.key and kv.value:
                    key_text = kv.key.content if kv.key.content else ""
                    value_text = kv.value.content if kv.value.content else ""
                    key_value_pairs[key_text] = value_text
        
        # Preparar datos estructurados
        parsed_data = {
            "extracted_text": extracted_text,
            "key_value_pairs": key_value_pairs,
            "page_count": len(result.pages),
            "tables": []
        }
        
        # Extraer tablas si existen
        if result.tables:
            for table in result.tables:
                table_data = {
                    "row_count": table.row_count,
                    "column_count": table.column_count,
                    "cells": []
                }
                for cell in table.cells:
                    table_data["cells"].append({
                        "content": cell.content,
                        "row_index": cell.row_index,
                        "column_index": cell.column_index
                    })
                parsed_data["tables"].append(table_data)
        
        return parsed_data


# Instancia única del servicio
document_intelligence_service = DocumentIntelligenceService()
