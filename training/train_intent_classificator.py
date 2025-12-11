# train_intent_classifier.py
import spacy
import json
import random
from spacy.training import Example

def train_intent_classifier():
    """Entrena un clasificador de intenciones con spaCy"""
    
    texts = []
    labels = []
    
    with open('./data/train.jsonl', 'r', encoding='utf-8') as f:
        for line in f:
            data = json.loads(line)
            texts.append(data['text'])
            labels.append(data['intent'])
    
    all_intents = list(set(labels))
    
    # at least 2 intents
    if len(all_intents) < 2:
        return None
    
    print(f"🎯 Intents ({len(all_intents)}): {all_intents}")
    print(f"📊 Examples: {len(texts)}")
    
    nlp = spacy.blank("es")
    config = {
        "exclusive_classes": True,  
        "architecture": "bow"     
    }
    
    textcat = nlp.add_pipe("textcat", config=config)
    
    for intent in all_intents:
        textcat.add_label(intent)

    train_data = []
    
    for text, label in zip(texts, labels):
        cats = {intent: 0.0 for intent in all_intents}
        cats[label] = 1.0 
        
        train_data.append((text, {"cats": cats}))
    
    random.shuffle(train_data)
    split_idx = int(len(train_data) * 0.8)
    train_examples = train_data[:split_idx]
    dev_examples = train_data[split_idx:]
    
    print(f"Split: {len(train_examples)} train, {len(dev_examples)} dev")
    
    # COnvert to spacy
    def create_examples(data):
        examples = []
        for text, annotations in data:
            doc = nlp.make_doc(text)
            example = Example.from_dict(doc, annotations)
            examples.append(example)
        return examples
    
    train_examples_spacy = create_examples(train_examples)
    dev_examples_spacy = create_examples(dev_examples)
    
    # Train
    print("\nRunning training...")
    
    # Init model
    optimizer = nlp.begin_training()
    
    # Metrics
    best_accuracy = 0
    patience = 3
    patience_counter = 0
    
    for epoch in range(30):  # Max 30 epochs
        losses = {}
        
        random.shuffle(train_examples_spacy)
        batches = [train_examples_spacy[i:i+8] for i in range(0, len(train_examples_spacy), 8)]
        
        for batch in batches:
            nlp.update(batch, sgd=optimizer, losses=losses)
        
        correct = 0
        total = len(dev_examples_spacy)
        
        for example in dev_examples_spacy:
            doc = nlp(example.text)
            
            # Get predicted intent
            if doc.cats:
                predicted = max(doc.cats, key=doc.cats.get)
                actual = max(example.cats, key=example.cats.get)
                
                if predicted == actual:
                    correct += 1
        
        accuracy = correct / total if total > 0 else 0
        
        print(f"Epoch {epoch + 1:2d} | Loss: {losses.get('textcat', 0):.4f} | "
              f"Dev Acc: {accuracy:.3f} ({correct}/{total})")
        
        # Early stopping
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            patience_counter = 0
        else:
            patience_counter += 1
            
        if patience_counter >= patience and epoch >= 10:
            print(f"✅ Early stopping en epoch {epoch + 1}")
            break
    
    # save model
    output_dir = "./models/intent_classifier"
    nlp.to_disk(output_dir)
    
    print(f"\nSaved model on: {output_dir}")
    print(f"Best accuracy: {best_accuracy:.3f}")
    
    print("\n🧪 Testing model...")
    test_texts = [
        "Reservación con número #39560900",
        "Quiero hacer una reserva",
        "Quiero pagar 8 noches"
    ]
    
    for text in test_texts:
        doc = nlp(text)
        if doc.cats:
            intent = max(doc.cats, key=doc.cats.get)
            confidence = doc.cats[intent]
            print(f"  '{text[:40]}...' → {intent} ({confidence:.2%})")
    
    return nlp

if __name__ == "__main__":
    classifier = train_intent_classifier()