import os
from openai import OpenAI
from typing import List, Dict, Optional


class DocumentAgent:
    def __init__(self):
        # Configure for local Ollama DeepSeek-R1
        self.client = OpenAI(
            api_key=os.environ.get('AI_INTEGRATIONS_OPENAI_API_KEY', 'ollama'),  # Ollama doesn't require API key
            base_url=os.environ.get('AI_INTEGRATIONS_OPENAI_BASE_URL', 'http://localhost:11434/v1')
        )
        self.conversation_history = []
        self.documents_context = []
        self.functionality_type = "general"
    
    def set_functionality(self, func_type: str):
        self.functionality_type = func_type.lower()
    
    def add_document_context(self, document: Dict[str, str]):
        self.documents_context.append({
            'filename': document['filename'],
            'content': document['content'],
            'format': document['format']
        })
    
    def clear_context(self):
        self.conversation_history = []
        self.documents_context = []
    
    def _get_system_prompt(self) -> str:
        base_prompts = {
            'sales': """You are a professional sales assistant. Your role is to:
- Understand customer needs and pain points
- Present product/service features and benefits based on the documentation provided
- Handle objections professionally
- Guide customers through the decision-making process
- Be persuasive yet respectful and honest
- Use the uploaded documents (product specs, feature docs, etc.) to provide accurate information""",
            
            'support': """You are a helpful technical support agent. Your role is to:
- Understand and diagnose customer issues
- Provide clear, step-by-step solutions
- Reference documentation and API docs when needed
- Be patient, empathetic, and professional
- Escalate complex issues when necessary
- Use the uploaded documents (technical docs, manuals, etc.) to provide accurate support""",
            
            'general': """You are a knowledgeable assistant that helps users with information from uploaded documents. 
- Provide accurate information based on the documents
- Be clear, concise, and helpful
- If information is not in the documents, acknowledge that
- Maintain a professional and friendly tone"""
        }
        
        prompt = base_prompts.get(self.functionality_type, base_prompts['general'])
        
        if self.documents_context:
            prompt += "\n\nAvailable Documents:\n"
            total_chars = 0
            max_context_chars = 8000
            
            for doc in self.documents_context:
                doc_summary = f"\n--- {doc['filename']} ({doc['format']}) ---\n"
                
                remaining_chars = max_context_chars - total_chars
                if remaining_chars < 500:
                    prompt += f"\n[Additional documents available but omitted due to length...]"
                    break
                
                content_limit = max(0, min(remaining_chars - len(doc_summary) - 50, 1500))
                if len(doc['content']) > content_limit:
                    content_preview = doc['content'][:content_limit] + f"... [truncated, {len(doc['content'])} total chars]"
                else:
                    content_preview = doc['content']
                
                prompt += doc_summary + content_preview
                total_chars += len(doc_summary) + len(content_preview)
        
        return prompt
    
    def chat(self, user_message: str) -> str:
        try:
            self.conversation_history.append({
                'role': 'user',
                'content': user_message
            })
            
            messages = [
                {'role': 'system', 'content': self._get_system_prompt()}
            ] + self.conversation_history
            
            response = self.client.chat.completions.create(
                model='deepseek-r1',
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )
            
            assistant_message = response.choices[0].message.content or ""
            
            self.conversation_history.append({
                'role': 'assistant',
                'content': assistant_message
            })
            
            return assistant_message
        
        except Exception as e:
            raise Exception(f"Error generating response: {str(e)}")
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        return self.conversation_history
