import json
import random
import os

def split_data(input_file, output_dir, train_ratio=0.8, seed=42):
    """
    Divide datos en train y dev
    
    Args:
        input_file: Archivo JSON de entrada
        output_dir: Directorio de salida
        train_ratio: Proporción para entrenamiento (ej: 0.8 = 80%)
        seed: Semilla para reproducibilidad
    """
    
    # Cargar
    with open(input_file, 'r', encoding='utf-8') as f:
        all_examples = json.load(f)
    
    print(f"📊 Total de ejemplos: {len(all_examples)}")
    
    # Mezclar
    random.seed(seed)
    random.shuffle(all_examples)
    
    # Dividir
    split_idx = int(len(all_examples) * train_ratio)
    train_examples = all_examples[:split_idx]
    dev_examples = all_examples[split_idx:]
    
    print(f"✅ Train: {len(train_examples)} ejemplos ({len(train_examples)/len(all_examples)*100:.1f}%)")
    print(f"✅ Dev: {len(dev_examples)} ejemplos ({len(dev_examples)/len(all_examples)*100:.1f}%)")
    
    # Asegurar directorio
    os.makedirs(output_dir, exist_ok=True)
    
    # Guardar como JSONL
    train_path = os.path.join(output_dir, "train.jsonl")
    dev_path = os.path.join(output_dir, "dev.jsonl")
    
    with open(train_path, 'w', encoding='utf-8') as f:
        for example in train_examples:
            f.write(json.dumps(example, ensure_ascii=False) + '\n')
    
    with open(dev_path, 'w', encoding='utf-8') as f:
        for example in dev_examples:
            f.write(json.dumps(example, ensure_ascii=False) + '\n')
    
    print(f"\n💾 Archivos guardados:")
    print(f"   Train: {train_path}")
    print(f"   Dev: {dev_path}")
    
    return train_path, dev_path

# Uso
if __name__ == "__main__":
    split_data(
        input_file="./data/train.json",
        output_dir="./data",
        train_ratio=0.8,  # ¡CLARO! 80% para train
        seed=42
    )