"""
Test de OpenAI Text-to-Speech
Prueba todas las voces disponibles y compara calidad
"""

import os
from pathlib import Path
from openai import OpenAI
from datetime import datetime


class OpenAITTSTest:
    """Prueba de voces de OpenAI TTS"""
    
    def __init__(self, api_key: str = None):
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.output_dir = Path("tests/output/openai_tts")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Voces disponibles en OpenAI TTS
        # Según documentación: alloy, echo, fable, onyx, nova, shimmer
        self.voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
        
        # Modelos disponibles
        self.models = ["tts-1", "tts-1-hd"]  # tts-1-hd es mejor calidad
    
    def test_text_spanish(self):
        """Texto de prueba en español colombiano"""
        return """
        ¡Hola! Soy tu asistente virtual. 
        Estoy aquí para ayudarte con lo que necesites. 
        Puedo agendar citas, consultar pedidos y responder tus preguntas. 
        ¿En qué puedo ayudarte hoy?
        """
    
    def test_text_conversation(self):
        """Conversación natural"""
        return """
        Claro, con mucho gusto te ayudo a agendar tu cita. 
        ¿Para qué fecha te gustaría programarla? 
        Tenemos disponibilidad de lunes a viernes de 8 de la mañana a 6 de la tarde.
        """
    
    def test_text_emotion_happy(self):
        """Prueba con emoción positiva"""
        return """
        ¡Perfecto! Tu cita ha sido agendada exitosamente. 
        Te vamos a enviar un recordatorio un día antes. 
        ¿Hay algo más en lo que pueda ayudarte?
        """
    
    def test_text_emotion_calm(self):
        """Prueba con tono calmado"""
        return """
        Entiendo tu situación. Déjame revisar esa información para ti. 
        Un momento por favor, estoy consultando tu pedido.
        """
    
    def generate_speech(self, text: str, voice: str, model: str = "tts-1-hd", 
                       speed: float = 1.0) -> bytes:
        """
        Genera audio con OpenAI TTS
        
        Args:
            text: Texto a sintetizar
            voice: Voz a usar (alloy, echo, fable, onyx, nova, shimmer)
            model: tts-1 o tts-1-hd
            speed: Velocidad (0.25 - 4.0)
        """
        try:
            response = self.client.audio.speech.create(
                model=model,
                voice=voice,
                input=text,
                speed=speed
            )
            
            return response.content
            
        except Exception as e:
            print(f"❌ Error generando audio con voz {voice}: {e}")
            return None
    
    def test_all_voices(self, text: str = None, model: str = "tts-1-hd"):
        """
        Prueba todas las voces disponibles
        
        Args:
            text: Texto a sintetizar (usa default si no se proporciona)
            model: Modelo a usar
        """
        if text is None:
            text = self.test_text_spanish()
        
        print("=" * 60)
        print(f"🎤 PRUEBA DE VOCES OPENAI TTS - Modelo: {model}")
        print("=" * 60)
        
        results = []
        
        for voice in self.voices:
            print(f"\n📢 Generando con voz: {voice}...")
            
            audio_bytes = self.generate_speech(text, voice, model)
            
            if audio_bytes:
                # Guardar archivo
                filename = f"{model}_{voice}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
                filepath = self.output_dir / filename
                
                with open(filepath, 'wb') as f:
                    f.write(audio_bytes)
                
                file_size_kb = len(audio_bytes) / 1024
                
                results.append({
                    "voice": voice,
                    "model": model,
                    "file": str(filepath),
                    "size_kb": file_size_kb
                })
                
                print(f"   ✅ Generado: {filename} ({file_size_kb:.1f} KB)")
            else:
                print(f"   ❌ Error generando voz {voice}")
        
        return results
    
    def test_voice_characteristics(self):
        """Prueba características específicas de cada voz con diferentes textos"""
        print("\n" + "=" * 60)
        print("🎭 PRUEBA DE CARACTERÍSTICAS DE VOCES")
        print("=" * 60)
        
        test_scenarios = [
            ("bienvenida", self.test_text_spanish()),
            ("conversacion", self.test_text_conversation()),
            ("emocion_feliz", self.test_text_emotion_happy()),
            ("emocion_calmada", self.test_text_emotion_calm())
        ]
        
        # Probar solo las mejores voces (según recomendaciones)
        selected_voices = ["nova", "shimmer", "alloy"]  # Más naturales para español
        
        for scenario_name, text in test_scenarios:
            print(f"\n📝 Escenario: {scenario_name}")
            
            for voice in selected_voices:
                audio_bytes = self.generate_speech(text, voice, "tts-1-hd")
                
                if audio_bytes:
                    filename = f"scenario_{scenario_name}_{voice}.mp3"
                    filepath = self.output_dir / filename
                    
                    with open(filepath, 'wb') as f:
                        f.write(audio_bytes)
                    
                    print(f"   ✅ {voice}: {filename}")
    
    def test_speed_variations(self, voice: str = "nova"):
        """Prueba diferentes velocidades de habla"""
        print("\n" + "=" * 60)
        print(f"⚡ PRUEBA DE VELOCIDADES - Voz: {voice}")
        print("=" * 60)
        
        text = self.test_text_conversation()
        speeds = [0.75, 0.9, 1.0, 1.1, 1.25]
        
        for speed in speeds:
            print(f"\n🎚️  Velocidad: {speed}x")
            
            audio_bytes = self.generate_speech(text, voice, "tts-1-hd", speed)
            
            if audio_bytes:
                filename = f"speed_{voice}_{speed}x.mp3"
                filepath = self.output_dir / filename
                
                with open(filepath, 'wb') as f:
                    f.write(audio_bytes)
                
                print(f"   ✅ Generado: {filename}")
    
    def compare_models(self, voice: str = "nova"):
        """Compara calidad entre tts-1 y tts-1-hd"""
        print("\n" + "=" * 60)
        print(f"🔬 COMPARACIÓN DE MODELOS - Voz: {voice}")
        print("=" * 60)
        
        text = self.test_text_spanish()
        
        for model in self.models:
            print(f"\n📊 Modelo: {model}")
            
            audio_bytes = self.generate_speech(text, voice, model)
            
            if audio_bytes:
                filename = f"compare_{model}_{voice}.mp3"
                filepath = self.output_dir / filename
                
                with open(filepath, 'wb') as f:
                    f.write(audio_bytes)
                
                file_size_kb = len(audio_bytes) / 1024
                print(f"   ✅ Generado: {filename} ({file_size_kb:.1f} KB)")
    
    def generate_report(self):
        """Genera reporte de recomendaciones"""
        report = """
        
        ═══════════════════════════════════════════════════════════════
        📋 REPORTE DE VOCES OPENAI TTS PARA ESPAÑOL COLOMBIANO
        ═══════════════════════════════════════════════════════════════
        
        🎤 VOCES DISPONIBLES:
        
        1. NOVA (🌟 RECOMENDADA)
           - Voz femenina, cálida y natural
           - Excelente para español
           - Muy expresiva y amigable
           - Ideal para asistente virtual
        
        2. SHIMMER
           - Voz femenina, suave y profesional
           - Natural y clara
           - Buena para comunicación formal
        
        3. ALLOY
           - Voz neutral, versátil
           - Clara y directa
           - Buena pronunciación en español
        
        4. ECHO
           - Voz masculina, clara
           - Profesional
        
        5. FABLE
           - Voz masculina británica
           - Menos natural para español
        
        6. ONYX
           - Voz masculina profunda
           - Autoritativa
        
        ⚙️ MODELOS:
        
        - tts-1: Latencia baja, calidad buena
        - tts-1-hd: Mayor calidad, un poco más lento
        
        💡 RECOMENDACIÓN PARA TU PROYECTO:
        
        Voz: NOVA
        Modelo: tts-1-hd
        Velocidad: 1.0 (o 0.95 para más naturalidad)
        
        Razones:
        - Pronunciación excelente en español
        - Tono cálido y amigable (perfecto para atención al cliente)
        - Expresividad natural
        - Baja latencia suficiente para llamadas en tiempo real
        
        ═══════════════════════════════════════════════════════════════
        """
        
        print(report)
        
        # Guardar reporte
        report_file = self.output_dir / f"reporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"\n📄 Reporte guardado en: {report_file}")
    
    def run_full_test(self):
        """Ejecuta todas las pruebas"""
        print("\n" + "🚀" * 30)
        print("INICIANDO PRUEBAS COMPLETAS DE OPENAI TTS")
        print("🚀" * 30 + "\n")
        
        # 1. Probar todas las voces con texto estándar
        self.test_all_voices()
        
        # 2. Probar características por escenario
        self.test_voice_characteristics()
        
        # 3. Probar velocidades
        self.test_speed_variations("nova")
        
        # 4. Comparar modelos
        self.compare_models("nova")
        
        # 5. Generar reporte
        self.generate_report()
        
        print("\n" + "✅" * 30)
        print(f"PRUEBAS COMPLETADAS - Archivos en: {self.output_dir}")
        print("✅" * 30 + "\n")


if __name__ == "__main__":
    # Prueba rápida si se ejecuta directamente
    tester = OpenAITTSTest()
    tester.run_full_test()
