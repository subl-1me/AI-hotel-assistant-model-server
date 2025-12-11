# voice-processor-server-simple.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import speech_recognition as sr
import tempfile
import os
import io
from pydub import AudioSegment
import traceback
from intent_processor import IntentNERProcessor

app = Flask(__name__)
CORS(app, origins=["*"])

def process_audio_file(audio_bytes):
    """Processing audio with multiple fallback methods..."""
    
    # save bytes to a temporary file
    with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name
    
    try:
        # try pydub conversion
        try:
            audio = AudioSegment.from_file(tmp_path)
            
        except Exception as e:
            print(f"❌ Pydub failed: {str(e)}")
                # try .ogg
            print("🔧 Trying .ogg...")
            ogg_path = tmp_path.replace('.webm', '.ogg')
            os.rename(tmp_path, ogg_path)
            
            try:
                audio = AudioSegment.from_file(ogg_path, format="ogg")
                tmp_path = ogg_path
            except:
                # try raw data
                print(f"❌ .ogg failed: {str(e)}")
                print("🔧 Forcing raw audio data...")
                audio = AudioSegment.from_file(tmp_path, format="raw", 
                                              frame_rate=16000, 
                                              channels=1, 
                                              sample_width=2)
        
        # Convert to 16kHz mono WAV & export
        audio = audio.set_frame_rate(16000).set_channels(1)
        wav_buffer = io.BytesIO()
        audio.export(wav_buffer, format="wav")
        wav_buffer.seek(0)
        
        return wav_buffer, None
        
    except Exception as e:
        return None, f"Error procesando audio: {str(e)}"
        
    finally:
        # clear
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

@app.route('/api/process-audio', methods=['POST'])
def process_audio():
    try:
        print("\n" + "="*50)
        print("🎤 Processing audio...")
        print("="*50)
        
        # verify file
        if 'audio' not in request.files:
            return jsonify({'success': False, 'error': 'No audio file'}), 400
        
        audio_file = request.files['audio']
        
        if audio_file.filename == '':
            return jsonify({'success': False, 'error': 'Empty filename'}), 400
        
        print(f"Recieved file: {audio_file.filename} ~ {audio_file.content_type}")
        
        # read bytes
        audio_bytes = audio_file.read()
        print(f"Size: {len(audio_bytes)} bytes")
        
        if len(audio_bytes) == 0:
            return jsonify({'success': False, 'error': 'Empty audio'}), 400
        
        # run processing
        wav_buffer, error = process_audio_file(audio_bytes)
        
        if error:
            return jsonify({'success': False, 'error': error}), 400
        
        # save wav to temp file for recognition
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            tmp.write(wav_buffer.read())
            wav_path = tmp.name
        
        try:
            # Speech recognition
            recognizer = sr.Recognizer()
            
            with sr.AudioFile(wav_path) as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio_data = recognizer.record(source)
                print("Recognizing...")
                text = recognizer.recognize_google(audio_data, language='es-ES')
                print(f"TEXT: '{text}'")
                return jsonify({
                    'success': True,
                    'transcript': text
                }), 200
                
        except sr.UnknownValueError:
            return jsonify({
                'success': False,
                'error': 'Audio not recognized'
            }), 400
            
        except sr.RequestError as e:
            return jsonify({
                'success': False,
                'error': f'Service error: {str(e)}'
            }), 500
            
        finally:
            if os.path.exists(wav_path):
                os.unlink(wav_path)
                
    except Exception as e:
        print(f"ERROR: {str(e)}")
        traceback.print_exc()
        
        return jsonify({
            'success': False,
            'error': f'Internal error: {str(e)}'
        }), 500
        
@app.route('/api/process-text', methods=['POST'])
def get_intent():
    """Process text to get intent and entities."""
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({'success': False, 'error': 'No text provided'}), 400
        
        text = data['text']
        processor = IntentNERProcessor(
            ner_model_path="./output/model-best",
            intent_model_path="./models/intent_model/model-best"
        )
        result = processor.process_text(text)
        return jsonify({
            'success': True,
            'result': result
        }), 200
    except Exception as e:
        print(f"ERROR: {str(e)}")
        traceback.print_exc()
        
        return jsonify({
            'success': False,
            'error': f'Internal error: {str(e)}'
        }), 500
    

@app.route('/debug-audio', methods=['POST'])
def debug_audio():
    """Debug endpoint to inspect received audio files."""
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio'}), 400
    
    audio_file = request.files['audio']
    audio_bytes = audio_file.read()
    
    # save
    debug_path = os.path.join(tempfile.gettempdir(), 'debug_audio.bin')
    with open(debug_path, 'wb') as f:
        f.write(audio_bytes)
    
    # get first 100 bytes
    header = audio_bytes[:100] if len(audio_bytes) >= 100 else audio_bytes
    
    return jsonify({
        'filename': audio_file.filename,
        'content_type': audio_file.content_type,
        'size': len(audio_bytes),
        'debug_path': debug_path,
        'header_hex': header.hex(),
        'header_ascii': ''.join(chr(b) if 32 <= b < 127 else '.' for b in header)
    })

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 Running Voice Processor Server")
    print("="*50)
    print("📡 POST /process-audio  - Normal audio processing")
    print("📡 POST /debug-audio - Debug audio")
    print("="*50 + "\n")
    
    app.run(debug=True, port=5000, host='0.0.0.0')