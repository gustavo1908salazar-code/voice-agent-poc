"""Cliente híbrido LLM: Groq (principal) + Gemini (fallback/complejo)"""

from typing import Dict, Any, List
from config.settings import settings
from src.integrations.groq_client import groq_client
from src.integrations.gemini_client import gemini_client
import time


class HybridLLMClient:
    """LLM inteligente: Groq principal, Gemini para casos complejos/fallback"""
    
    def __init__(self):
        self.primary_provider = settings.llm_provider
        self.fallback_provider = settings.llm_fallback
        self.use_gemini_for_complex = settings.use_gemini_for_complex
        
        self.stats = {
            "groq_calls": 0,
            "gemini_calls": 0,
            "groq_errors": 0,
            "complex_cases": 0
        }
    
    def process_message(self, user_message: str, conversation_history: list = None, mode: str = "support") -> Dict[str, Any]:
        """
        Procesa mensaje con el proveedor más adecuado
        
        Args:
            user_message: Mensaje del usuario
            conversation_history: Historial previo
            mode: "support" (soporte) o "sales" (ventas)
        """
        
        is_complex = self._is_complex_case(user_message, conversation_history)
        
        if is_complex and self.use_gemini_for_complex and settings.gemini_api_key:
            print("🔮 Caso complejo → Gemini")
            return self._use_gemini(user_message, conversation_history, mode=mode, reason="complex")
        
        if settings.groq_api_key and self.primary_provider == "groq" and groq_client is not None:
            try:
                print(f"🦙 Usando Groq (Llama 3.3 70B) - Modo: {mode}")
                result = groq_client.process_message(user_message, conversation_history, mode=mode)
                self.stats["groq_calls"] += 1
                result["llm_used"] = "groq"
                return result
                
            except Exception as e:
                print(f"⚠️  Groq falló: {e}")
                self.stats["groq_errors"] += 1
                print("🔄 Fallback a Gemini...")
                return self._use_gemini(user_message, conversation_history, mode=mode, reason="fallback")
        
        else:
            print("🔮 Usando Gemini")
            return self._use_gemini(user_message, conversation_history, mode=mode, reason="primary")
    
    def _use_gemini(self, user_message: str, conversation_history: list, mode: str = "support", reason: str = "primary") -> Dict[str, Any]:
        """Procesa con Gemini"""
        if gemini_client is None:
            print("❌ Gemini client no está inicializado")
            return self._get_fallback_response(mode)
        
        try:
            result = gemini_client.process_message(user_message, conversation_history, mode=mode)
            self.stats["gemini_calls"] += 1
            
            if reason == "complex":
                self.stats["complex_cases"] += 1
            
            result["llm_used"] = "gemini"
            result["reason"] = reason
            return result
            
        except Exception as e:
            print(f"❌ Error crítico: Gemini falló: {e}")
            return self._get_fallback_response(mode, str(e))
    
    def _get_fallback_response(self, mode: str, error: str = "") -> Dict[str, Any]:
        """Respuesta de fallback cuando todos los LLMs fallan"""
        if mode == "sales":
            response = "Disculpá, me trabé un segundo. Contame, ¿te interesa que te explique más sobre el producto?"
        else:
            response = "Disculpa, tengo problemas técnicos en este momento. ¿Podrías intentar más tarde?"
        
        return {
            "intent": "error" if mode != "sales" else "opening",
            "entities": {},
            "response": response,
            "action": "continue" if mode == "sales" else "transfer_human",
            "confidence": 0.0,
            "needs_more_info": True if mode == "sales" else False,
            "llm_used": "none",
            "error": error
        }
    
    def _is_complex_case(self, user_message: str, conversation_history: list = None) -> bool:
        """Detecta casos complejos: mensaje largo, múltiples preguntas, contexto extenso"""
        
        if len(user_message) > 200:
            return True
        
        if conversation_history and len(conversation_history) > 8:
            return True
        
        complex_keywords = [
            "no entiendo", "me confunde", "explicame", "detalladamente",
            "paso a paso", "problema con", "error", "no funciona"
        ]
        
        user_message_lower = user_message.lower()
        if any(keyword in user_message_lower for keyword in complex_keywords):
            return True
        
        if user_message.count("?") >= 2:
            return True
        
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estadísticas de uso"""
        total_calls = self.stats["groq_calls"] + self.stats["gemini_calls"]
        
        return {
            **self.stats,
            "total_calls": total_calls,
            "groq_usage_percent": (self.stats["groq_calls"] / total_calls * 100) if total_calls > 0 else 0,
            "gemini_usage_percent": (self.stats["gemini_calls"] / total_calls * 100) if total_calls > 0 else 0,
            "groq_error_rate": (self.stats["groq_errors"] / self.stats["groq_calls"] * 100) if self.stats["groq_calls"] > 0 else 0
        }
    
    def reset_stats(self):
        """Resetea estadísticas"""
        self.stats = {
            "groq_calls": 0,
            "gemini_calls": 0,
            "groq_errors": 0,
            "complex_cases": 0
        }


llm_client = HybridLLMClient()
