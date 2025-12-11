import spacy
import json
from spacy.tokens import DocBin # type: ignore
import os
import sys # Importar el módulo sys

# --- Configuración ---
# Ruta al archivo JSONL de entrada
input_jsonl_path = "./data/dev.jsonl" # O "./data/dev_data.jsonl"
# Ruta donde se guardará el archivo .spacy de salida
output_spacy_path = "./data/dev.spacy" # O "./data/dev_data.spacy"
# Idioma
lang = "es"

# --- Cargar un pipeline vacío para el idioma ---
nlp = spacy.blank(lang)

# --- Preparar para crear el DocBin ---
doc_bin = DocBin()

# --- Leer el archivo JSONL y convertir cada línea a un Doc ---
print(f"SCRIPT DEBUG: Usando input_jsonl_path: {input_jsonl_path}", file=sys.stderr) # DEBUG
print(f"SCRIPT DEBUG: Usando output_spacy_path: {output_spacy_path}", file=sys.stderr) # DEBUG
print(f"Procesando archivo: {input_jsonl_path}")

count_lines_read = 0 # Contador de líneas leídas
count_docs = 0
count_entities = 0
skipped_lines = 0

try:
    with open(input_jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            count_lines_read += 1 # Incrementar contador de líneas leídas
            line = line.strip()
            if not line: # Saltar líneas vacías
                # print(f"SCRIPT DEBUG: Saltando línea vacía o solo espacios en línea {count_lines_read}", file=sys.stderr) # DEBUG
                skipped_lines += 1
                continue

            try:
                example_data = json.loads(line)
                text = example_data.get("text")
                entities = example_data.get("entities", [])

                if text is None:
                    print(f"SCRIPT DEBUG: Saltando línea {count_lines_read} por falta de clave 'text': {line[:50]}...", file=sys.stderr) # DEBUG
                    skipped_lines += 1
                    continue
                if not isinstance(text, str):
                     print(f"SCRIPT DEBUG: Saltando línea {count_lines_read}: 'text' no es string. Tipo: {type(text)}", file=sys.stderr) # DEBUG
                     skipped_lines += 1
                     continue
                 # Opcional: Añadir validación básica para entidades si sospechas problemas con ellas
                 # if not isinstance(entities, list) or not all(isinstance(ent, list) and len(ent) == 3 and isinstance(ent[0], int) and isinstance(ent[1], int) and isinstance(ent[2], str) for ent in entities):
                 #     print(f"SCRIPT DEBUG: Saltando línea {count_lines_read}: Formato de entidades incorrecto.", file=sys.stderr) # DEBUG
                 #     skipped_lines += 1
                 #     continue


                doc = nlp(text)

                # Verificar si las entidades están dentro de los límites del texto
                entities_valid = True
                for start, end, label in entities:
                    if not (0 <= start <= end <= len(text)):
                        print(f"SCRIPT DEBUG: Advertencia en línea {count_lines_read}: Entidad [{start}, {end}, '{label}'] fuera de los límites del texto (len={len(text)}).", file=sys.stderr) # DEBUG
                        entities_valid = False
                        # Decide si quieres saltar la línea entera o solo esta entidad
                        # Por ahora, solo advertimos. SpaCy W030 manejará la alineación.
                        break # Si una entidad está mal, quizás toda la línea es problemática? Ajusta según necesites.

                if not entities_valid:
                     # Si decides saltar la línea entera por entidades inválidas:
                     # skipped_lines += 1
                     # continue
                     pass # Si decides no saltar la línea entera


                # Crea un objeto Example y añade al DocBin
                example = spacy.training.Example.from_dict(doc, {"entities": entities})
                doc_bin.add(example.reference) # Añade el doc original con las entidades

                count_docs += 1
                count_entities += len(entities)
                # print(f"SCRIPT DEBUG: Procesada línea {count_lines_read}. Docs en DocBin: {len(doc_bin)}", file=sys.stderr) # DEBUG

            except json.JSONDecodeError as e:
                print(f"SCRIPT DEBUG: Error de decodificación JSON en línea {count_lines_read}: {line[:50]}... Error: {e}", file=sys.stderr) # DEBUG
                skipped_lines += 1
            except Exception as e:
                print(f"SCRIPT DEBUG: Error procesando línea {count_lines_read}: {line[:50]}... Error: {e}", file=sys.stderr) # DEBUG
                # sys.exc_info() # Descomentar para ver el traceback completo si ocurre una excepción inesperada aquí
                skipped_lines += 1

except FileNotFoundError:
    print(f"Error: El archivo de entrada '{input_jsonl_path}' no fue encontrado.", file=sys.stderr) # DEBUG
    exit()
except Exception as e:
    print(f"Ocurrió un error general al leer el archivo: {e}", file=sys.stderr) # DEBUG
    exit()

print(f"\nSCRIPT DEBUG: Terminada lectura. Líneas leídas: {count_lines_read}, Saltadas: {skipped_lines}", file=sys.stderr) # DEBUG
print(f"SCRIPT DEBUG: Intentando guardar DocBin con {len(doc_bin)} documentos.", file=sys.stderr) # DEBUG


# --- Guardar el DocBin a un archivo .spacy ---
try:
    # Asegurarse de que el directorio de salida del archivo .spacy existe
    output_dir_spacy = os.path.dirname(output_spacy_path)
    os.makedirs(output_dir_spacy, exist_ok=True)

    doc_bin.to_disk(output_spacy_path)

    print(f"\nConversión completada.")
    print(f"Documentos procesados (contados antes de guardar): {count_docs}")
    print(f"Entidades totales guardadas (contadas antes de guardar): {count_entities}")
    if skipped_lines > 0:
        print(f"Líneas saltadas debido a errores o estar vacías: {skipped_lines}")
    print(f"Archivo .spacy guardado en: {output_spacy_path}")

except Exception as e:
    print(f"Error al guardar el archivo .spacy '{output_spacy_path}': {e}", file=sys.stderr) # DEBUG
    # sys.exc_info() # Descomentar para ver el traceback completo si ocurre un error al guardar
    exit()