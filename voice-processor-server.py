from flask import Flask, request, jsonify
from flask_cors import CORS
import speech_recognition as sr
import io
import spacy
from pydub import AudioSegment

nlp = spacy.load("./output/model-best")  # Load custom spaCy spanish model
app = Flask(__name__)
CORS(app)

@app.route('/api/process-audio', methods=['POST'])
def process_audio():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio']
    print(f"Received audio file: {audio_file.filename}")
    
    if audio_file.filename.endswith('.webm') or audio_file.filename.endswith('.ogg'):
        # Convert to WAV
        audio = AudioSegment.from_file(audio_file)
        audio = audio.set_frame_rate(16000).set_channels(1)
        wav_file = io.BytesIO()
        audio.export(wav_file, format="wav")
        wav_file.seek(0)
        audio_file = wav_file
    
    recognizer = sr.Recognizer()
    
    try:
        with sr.AudioFile(audio_file) as source:
            # Adjust
            recognizer.adjust_for_ambient_noise(source)
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data, language='es-ES')
            
        # Process text with spaCy
        doc = nlp(text)
        entities = [{
            "text": ent.text,
            "label": ent.label_,
            "start": ent.start_char,
            "end": ent.end_char
        } for ent in doc.ents]
        
        return jsonify({
            'text': text,
            'entities': entities,
            'intent': classify_intent(text) 
        })
            
    except sr.UnknownValueError:
        return jsonify({'error': 'Audio not found.'}), 400
    except sr.RequestError as e:
        return jsonify({'error': f'Service error: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500
    
def classify_intent(text):
    text_lower = text.lower()
    if "reservación" in text_lower or "reserva" or "reservation" in text_lower:
        return "search_reservation"
    elif "check-in" in text_lower:
        return "check_in"
    else:
        return "unknown"

if __name__ == '__main__':
    app.run(debug=True)