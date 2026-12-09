"""Test server for the transform spike: / = this folder, /frames/ = one FITS folder given as argv[2]."""
import http.server, os, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = sys.argv[2]
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = urllib.parse.unquote(urllib.parse.urlparse(path).path)
        if p.startswith('/frames/'):
            return os.path.join(FRAMES, p[len('/frames/'):])
        return os.path.join(HERE, p.lstrip('/'))
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('0.0.0.0', int(sys.argv[1])), H).serve_forever()
