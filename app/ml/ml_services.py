import whisper
import os

# Variável global para manter o modelo em memória
_model = None

def load_whisper_model():
    """Carrega o modelo Whisper na memória (Singleton Pattern)."""
    global _model
    if _model is None:
        print("Carregando modelo Whisper (base)... isso pode demorar um pouco na primeira vez.")
        # 'base' é um bom equilíbrio entre velocidade e precisão para testes.
        # Em produção hospitalar, usaríamos 'medium' ou 'large-v3' com GPU.
        _model = whisper.load_model("base")
    return _model

def transcrever_audio(file_path: str) -> str:
    """
    Recebe o caminho de um arquivo de áudio e retorna a transcrição.
    """
    model = load_whisper_model()
    
    # Parâmetros otimizados para Português
    result = model.transcribe(file_path, language="pt", fp16=False)
    
    return result["text"].strip()