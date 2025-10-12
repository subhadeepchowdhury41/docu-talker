import speech_recognition as sr
import pyttsx3
import os
from typing import Optional
import threading
from pydub import AudioSegment


class VoiceProcessor:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.tts_engine = None
        self._init_tts()
    
    def _init_tts(self):
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 150)
            self.tts_engine.setProperty('volume', 0.9)
        except Exception as e:
            print(f"Warning: TTS engine initialization failed: {e}")
    
    def speech_to_text(self, audio_file_path: str) -> str:
        wav_path = None
        
        try:
            if not audio_file_path.endswith('.wav'):
                audio = AudioSegment.from_file(audio_file_path)
                wav_path = audio_file_path.replace(os.path.splitext(audio_file_path)[1], '.wav')
                audio.export(wav_path, format='wav')
                target_path = wav_path
            else:
                target_path = audio_file_path
            
            with sr.AudioFile(target_path) as source:
                audio_data = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio_data)
                
                return str(text)
                
        except sr.UnknownValueError:
            raise Exception("Could not understand audio")
        except sr.RequestError as e:
            raise Exception(f"Speech recognition service error: {e}")
        except Exception as e:
            raise Exception(f"Error processing audio: {e}")
        
        finally:
            if wav_path and os.path.exists(wav_path):
                try:
                    os.remove(wav_path)
                except:
                    pass
    
    def text_to_speech(self, text: str, output_path: str = None) -> str:
        try:
            if not self.tts_engine:
                print("TTS engine not available, skipping audio generation")
                return ""
            
            if not output_path:
                output_path = os.path.join('static', f'speech_{os.urandom(8).hex()}.wav')
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            self.tts_engine.save_to_file(text, output_path)
            self.tts_engine.runAndWait()
            
            if os.path.exists(output_path):
                return output_path
            else:
                print("TTS file generation failed")
                return ""
        except Exception as e:
            print(f"TTS error (non-critical): {e}")
            return ""
    
    def get_microphone_input(self, timeout: int = 5) -> str:
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("Listening...")
                audio = self.recognizer.listen(source, timeout=timeout)
                text = self.recognizer.recognize_google(audio)
                return str(text)
        except sr.WaitTimeoutError:
            raise Exception("No speech detected within timeout period")
        except sr.UnknownValueError:
            raise Exception("Could not understand audio")
        except Exception as e:
            raise Exception(f"Microphone error: {e}")
