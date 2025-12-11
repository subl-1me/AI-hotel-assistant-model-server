# test_intent_model.py
import spacy

def test_intent_model(model_path):
    """Intent model testing suite."""
    
    print(f"Loading model from: {model_path}")
    nlp = spacy.load(model_path)
    
    # Spanish test texts
    test_texts = [
        "tengo Reservación con número #39560900",
        "quiero hacer una reserva para el 15 de enero",
        "necesito cancelar mi reservación",
        "quiero pagar 8 noches de mi reservación",
        "quiero pagar toda la estancia",
        "voy a pagar ahora mismo las noche restantes",
        "deseo abonar las noches que faltan",
        "me gustaría liquidar mi reservación",
        "necesito confirmar el pago de mi reservación",
        "quisiera realizar el pago de mi reservación",
        
    ]
    
    print("\nResults:")
    print("="*60)
    
    for text in test_texts:
        doc = nlp(text)
        if doc.cats:
            intent = max(doc.cats, key=doc.cats.get)
            confidence = doc.cats[intent]
            
            sorted_cats = sorted(doc.cats.items(), key=lambda x: x[1], reverse=True)
            
            print(f"\n📝 Text: '{text}'")
            print(f"🎯 Principal intent: {intent} ({confidence:.1%})")
            
            if len(sorted_cats) > 1:
                print("📊 Other intents:")
                for i, (cat, score) in enumerate(sorted_cats[1:3], 1):
                    print(f"   {i}. {cat}: {score:.1%}")
        
        print("-" * 40)

# Run
if __name__ == "__main__":
    test_intent_model("./models/intent_model/model-best")