import socket
import os
import mimetypes

# -----------------------
# Server Configuration
# -----------------------
HOST = '127.0.0.1'
PORT = 9090
TEMPLATES_DIR = "templates"
STATIC_DIR = "static"

# -----------------------
# Create Server Socket
# -----------------------
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen(5)
print(f"Server is running on http://{HOST}:{PORT}/")
print("Waiting for connections...\n")

# -----------------------
# Helper: Serve file
# -----------------------
def serve_file(filepath):
    """Returns (content_bytes, content_type) or (None, None) if not found"""
    if not os.path.exists(filepath):
        return None, None
    content_type, _ = mimetypes.guess_type(filepath)
    if not content_type:
        content_type = "application/octet-stream"
    with open(filepath, "rb") as f:
        content = f.read()
    return content, content_type

# -----------------------
# Accept and Handle Connections
# -----------------------
while True:
    try:
        client_conn, client_addr = server_socket.accept()
        print(f"Connection from {client_addr}")

        request_data = client_conn.recv(4096).decode('utf-8', errors='ignore')
        if not request_data.strip():
            client_conn.close()
            continue

        print("Incoming Request:")
        print(request_data)

        # Parse GET path
        lines = request_data.splitlines()
        request_line = lines[0] if len(lines) > 0 else ""
        parts = request_line.split()
        path = parts[1] if len(parts) >= 2 else "/"
        method = parts[0] if len(parts) >= 2 else "GET"
        print(f"Method: {method}, Path: {path}")

        base_dir = os.path.dirname(os.path.abspath(__file__))

        # -----------------------
        # Serve static files
        # -----------------------
        if path.startswith("/static/"):
            relative_path = path[len("/static/"):]
            filepath = os.path.join(base_dir, STATIC_DIR, relative_path)
            print(f"Looking for static file at: {filepath}")  # Debug
            content, content_type = serve_file(filepath)
            if content is None:
                content = b"<h1>404 Not Found</h1><p>Static file not found.</p>"
                content_type = "text/html"
                status_line = "HTTP/1.1 404 Not Found\n"
            else:
                status_line = "HTTP/1.1 200 OK\n"

        # -----------------------
        # Serve templates
        # -----------------------
        else:
            if path == "/":
                filename = "index.html"
            elif path == "/about":
                filename = "about.html"
            else:
                filename = None

            if filename:
                filepath = os.path.join(base_dir, TEMPLATES_DIR, filename)
                if os.path.exists(filepath):
                    with open(filepath, "r", encoding="utf-8") as f:
                        content = f.read().encode("utf-8")  # encode HTML
                    content_type = "text/html"
                    status_line = "HTTP/1.1 200 OK\n"
                else:
                    content = b"<h1>404 Not Found</h1><p>Template file not found.</p>"
                    content_type = "text/html"
                    status_line = "HTTP/1.1 404 Not Found\n"
            else:
                content = b"<h1>404 Not Found</h1><p>Page does not exist.</p>"
                content_type = "text/html"
                status_line = "HTTP/1.1 404 Not Found\n"

        # -----------------------
        # Send response
        # -----------------------
        response_headers = f"{status_line}Content-Type: {content_type}\n\n".encode("utf-8")
        client_conn.sendall(response_headers + content)
        client_conn.close()
        print("Connection closed.\n")

    except KeyboardInterrupt:
        print("\nServer shutting down...")
        server_socket.close()
        break
    except Exception as e:
        print(f"Error: {e}")
        client_conn.close()
