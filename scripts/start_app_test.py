import threading
import time
import app

# Start Flask app in a background thread without reloader
thread = threading.Thread(target=lambda: app.app.run(debug=True, use_reloader=False))
thread.daemon = True
thread.start()

# Wait briefly to let the server start and print logs
time.sleep(5)
print('Startup test finished')
