"""LAN HTTP API for the shutter: GET /<token>/up|down|stop  (called by Matterbridge on the NAS)."""
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

import shutter

TOKEN = os.environ['MYSHUTTER_API_TOKEN']
PINS = {'up': shutter.PIN_UP, 'down': shutter.PIN_DOWN, 'stop': shutter.PIN_STOP}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = self.path.strip('/').split('/')
        if len(parts) != 2 or parts[0] != TOKEN or parts[1] not in PINS:
            self.send_error(404)
            return
        # HTTPServer is single-threaded, so presses never overlap
        shutter.setup()
        try:
            shutter.cmd(PINS[parts[1]])
        finally:
            shutter.cleanup()
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'ok\n')

    do_POST = do_GET

    def log_message(self, fmt, *args):  # keep the token out of the journal
        print(self.command, self.path.rsplit('/', 1)[-1], args[1] if len(args) > 1 else '', flush=True)


if __name__ == '__main__':
    HTTPServer(('0.0.0.0', int(os.environ.get('MYSHUTTER_API_PORT', '8080'))), Handler).serve_forever()
