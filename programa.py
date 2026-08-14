from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import yt_dlp
import os
import io
import tempfile
import uuid # <-- Nueva librería para generar nombres irrepetibles

# --- MAGIA PARA QUE ENCUENTRE EL FFMPEG ---
carpeta_actual = os.path.dirname(os.path.abspath(__file__))
os.environ["PATH"] += os.pathsep + carpeta_actual
# ------------------------------------------

app = Flask(__name__)
CORS(app)

@app.route('/descargar', methods=['POST'])
def descargar():
    data = request.json
    url = data.get('url')

    if not url:
        return jsonify({"error": "Falta la URL"}), 400

    # SOLUCIÓN: Generamos un nombre temporal ÚNICO para evitar choques entre descargas
    temp_dir = tempfile.gettempdir()
    nombre_unico = f"descarga_{uuid.uuid4().hex}.m4a"
    nombre_archivo = os.path.join(temp_dir, nombre_unico)

    # Forzamos clientes móviles para evadir el bloqueo de YouTube
    ydl_opts = {
        'format': 'bestaudio[ext=m4a]/bestaudio',
        'outtmpl': nombre_archivo,
        'quiet': True,
        'noplaylist': True,
        'extractor_args': {
            'youtube': ['player_client=android', 'player_client=ios']
        }
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(url, download=True)
            
        with open(nombre_archivo, 'rb') as f:
            archivo_en_memoria = io.BytesIO(f.read())
        
        # Borramos el archivo temporal único
        if os.path.exists(nombre_archivo):
            os.remove(nombre_archivo)
        
        return send_file(
            archivo_en_memoria, 
            as_attachment=True, 
            download_name="audio.mp4",
            mimetype="audio/mp4"
        )

    except Exception as e:
        # Si ocurre un error, nos aseguramos de no dejar basura en la PC
        if os.path.exists(nombre_archivo):
            os.remove(nombre_archivo)
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)