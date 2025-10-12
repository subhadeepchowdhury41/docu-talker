import os
from typing import Dict, List
import fitz
from docx import Document
import re


class DocumentParser:
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.txt', '.md']
    
    def parse_document(self, file_path: str) -> Dict[str, str]:
        _, ext = os.path.splitext(file_path.lower())
        
        if ext == '.pdf':
            return self._parse_pdf(file_path)
        elif ext == '.docx':
            return self._parse_docx(file_path)
        elif ext in ['.txt', '.md']:
            return self._parse_text(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}")
    
    def _parse_pdf(self, file_path: str) -> Dict[str, str]:
        text_content = ""
        try:
            doc = fitz.open(file_path)
            for page_num in range(len(doc)):
                page = doc[page_num]
                text_content += f"\n--- Page {page_num + 1} ---\n"
                text_content += page.get_text()
            doc.close()
            
            return {
                'content': text_content.strip(),
                'format': 'pdf',
                'filename': os.path.basename(file_path)
            }
        except Exception as e:
            raise Exception(f"Error parsing PDF: {str(e)}")
    
    def _parse_docx(self, file_path: str) -> Dict[str, str]:
        try:
            doc = Document(file_path)
            text_content = []
            
            for para in doc.paragraphs:
                if para.text.strip():
                    text_content.append(para.text)
            
            for table in doc.tables:
                for row in table.rows:
                    row_text = ' | '.join([cell.text.strip() for cell in row.cells])
                    if row_text.strip():
                        text_content.append(row_text)
            
            return {
                'content': '\n\n'.join(text_content),
                'format': 'docx',
                'filename': os.path.basename(file_path)
            }
        except Exception as e:
            raise Exception(f"Error parsing DOCX: {str(e)}")
    
    def _parse_text(self, file_path: str) -> Dict[str, str]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                'content': content.strip(),
                'format': 'txt',
                'filename': os.path.basename(file_path)
            }
        except Exception as e:
            raise Exception(f"Error parsing text file: {str(e)}")
    
    def get_document_summary(self, content: str, max_length: int = 500) -> str:
        if len(content) <= max_length:
            return content
        return content[:max_length] + "..."
