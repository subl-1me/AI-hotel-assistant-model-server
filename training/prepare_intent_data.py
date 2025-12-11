# prepare_intent_data.py
import spacy
import json
from spacy.tokens import DocBin
import random

def prepare_intent_data(jsonl_file, output_prefix):
    """Convert intents to spacy format and split into train/dev"""
    
    nlp = spacy.blank("es")
    
    with open(jsonl_file, 'r', encoding='utf-8') as f:
        all_data = [json.loads(line) for line in f]
    
    print(f"Total examples: {len(all_data)}")
    
    random.shuffle(all_data)
    
    # split 80/20
    split_idx = int(len(all_data) * 0.8)
    train_data = all_data[:split_idx]
    dev_data = all_data[split_idx:]
    
    print(f"Split: {len(train_data)} train, {len(dev_data)} dev")
    
    # get all intents
    all_intents = set()
    for item in all_data:
        all_intents.add(item['intent'])
    
    print(f"🏷️  Intents found ({len(all_intents)}):")
    for intent in sorted(all_intents):
        print(f"  - {intent}")
    
    # prepare train.spacy
    train_db = DocBin()
    for item in train_data:
        doc = nlp.make_doc(item['text'])
        # dicc of cateories
        cats = {intent: 0.0 for intent in all_intents}
        cats[item['intent']] = 1.0
        doc.cats = cats
        train_db.add(doc)
    
    train_path = f"{output_prefix}_train.spacy"
    train_db.to_disk(train_path)
    print(f"Saved train data: {train_path}")
    
    # Prepare dev.spacy
    dev_db = DocBin()
    for item in dev_data:
        doc = nlp.make_doc(item['text'])
        cats = {intent: 0.0 for intent in all_intents}
        cats[item['intent']] = 1.0
        doc.cats = cats
        dev_db.add(doc)
    
    dev_path = f"{output_prefix}_dev.spacy"
    dev_db.to_disk(dev_path)
    print(f"Saved dev data: {dev_path}")
    
    return train_path, dev_path, list(all_intents)

# Run
if __name__ == "__main__":
    train_path, dev_path, intents = prepare_intent_data(
        jsonl_file="./data/train.jsonl",
        output_prefix="./data/intent"
    )
    
    print(f"   Created train files:")
    print(f"   - {train_path}")
    print(f"   - {dev_path}")
    
    config_content = f"""
# Intents #: {len(intents)}
# Intents names: {', '.join(sorted(intents))}
"""
    print("\nConfig:")
    print(config_content)