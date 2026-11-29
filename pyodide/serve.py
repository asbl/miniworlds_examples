from http.server import HTTPServer, SimpleHTTPRequestHandler
import glob
import shutil

class CORSRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()


def copy_newest_wheel(pattern, destination):
    wheels = sorted(glob.glob(pattern))
    if not wheels:
        print(f"No wheel found for {pattern}")
        return
    shutil.copy(wheels[-1], destination)
    print(f"Copied {wheels[-1]} to {destination}")


source_path = "../../source/dist/miniworlds-3.0.2.11-py3-none-any.whl"  
destination_path = "./miniworlds-3-py3-none-any.whl"  # Ziel ist das aktuelle Verzeichnis

try:
    # Datei kopieren
    shutil.copy(source_path, destination_path)
    print(f"File copied successfully from {source_path} to {destination_path}")
except FileNotFoundError:
    print(f"Source file not found: {source_path}")
except PermissionError:
    print(f"Access denied: {source_path}")

# Neueste 4.x-Wheels für physics_example.html bereitstellen
# (zuvor z.B. mit `python setup.py bdist_wheel` in source/ bzw.
# libraries/physics/source bauen).
copy_newest_wheel("../../../source/dist/miniworlds-4*.whl", "./miniworlds-4-py3-none-any.whl")
copy_newest_wheel(
    "../../../libraries/physics/source/dist/miniworlds_physics-4*.whl",
    "./miniworlds_physics-4-py3-none-any.whl",
)
# pymunk kommt ab 7.3.0 als Wasm-Wheel direkt von PyPI (PEP 783) und wird von
# physics_example.html per micropip installiert — kein lokales Wheel nötig.

httpd = HTTPServer(('localhost', 8000), CORSRequestHandler)
print("Serving on port 8000 with CORS enabled...")
httpd.serve_forever()