# intent_processor.py
import spacy

class IntentNERProcessor:
    def __init__(self, ner_model_path, intent_model_path):
        """Carga ambos modelos"""
        # Modelo NER
        self.ner_model = spacy.load(ner_model_path)
        
        # Modelo de intenciones
        self.intent_model = spacy.load(intent_model_path)
        
        # O si prefieres un solo modelo que haga ambos
        # self.combined_model = spacy.load(model_path_combined)
    
    def process_text(self, text):
        """Procesa texto: extrae entidades Y detecta intención"""
        
        # 1. Detectar intención
        intent_doc = self.intent_model(text)
        intent = max(intent_doc.cats, key=intent_doc.cats.get)
        intent_score = intent_doc.cats[intent]
        
        # 2. Extraer entidades
        ner_doc = self.ner_model(text)
        entities = [
            {
                "text": ent.text,
                "label": ent.label_,
                "start": ent.start_char,
                "end": ent.end_char
            }
            for ent in ner_doc.ents
        ]
        
        return {
            "text": text,
            "intent": intent,
            "intent_confidence": intent_score,
            "entities": entities
        }
    
    def process_audio(self, audio_text):
        """Procesa texto de reconocimiento de voz"""
        return self.process_text(audio_text)
