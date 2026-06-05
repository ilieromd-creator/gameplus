from app import create_app, db, socketio
import os

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    port = int(os.environ.get("PORT", 5005))

    # DEBUG vine acum din config (FLASK_CONFIG=production → DEBUG=False).
    # Nu mai forțăm debug=True hardcodat.
    debug_mode = app.config.get('DEBUG', False)

    if debug_mode:
        # Mediu de development: serverul Werkzeug e ok pentru testare locală.
        # host='0.0.0.0' permite accesul de pe telefon în aceeași rețea.
        socketio.run(app, host='0.0.0.0', port=port, debug=True,
                     allow_unsafe_werkzeug=True)
    else:
        # Producție: NU folosi acest fișier direct!
        # Werkzeug nu e un server de producție. Pornește în schimb cu gunicorn:
        #
        #   gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5005 run:app
        #
        # (un singur worker eventlet — necesar pentru SocketIO/WebSockets)
        socketio.run(app, host='0.0.0.0', port=port, debug=False,
                     allow_unsafe_werkzeug=False)
