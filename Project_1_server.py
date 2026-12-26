# This is a simple TCP server that listens for incoming connections, receives messages from clients,
# supports basic commands (/who, /all, /quit), broadcasts messages, and handles multiple clients concurrently.
import socket
import struct
import threading

# Define the host and port for the server to listen on
HOST = "127.0.0.1"
PORT = 12345


# Function to send a length-prefixed UTF-8 message over a socket
def send_msg(sock, message):
    # Encode the string to bytes and prepend its 4-byte big-endian length (!I)
    msg_bytes = message.encode("utf-8")
    packed_message = struct.pack("!I", len(msg_bytes)) + msg_bytes
    sock.sendall(packed_message)


# Function to receive exactly the specified number of bytes from the socket
def recv_exact(sock, num_bytes):
    """Receive exactly the specified number of bytes from the socket."""
    data = b""
    while len(data) < num_bytes:
        packet = sock.recv(num_bytes - len(data))
        if not packet:
            # Peer closed the connection before all expected bytes arrived
            return None
        data += packet
    return data


# Function to receive a single length-prefixed message from the socket
def recv_msg(sock):
    """Receive a message from the socket."""
    # Read the 4-byte length header first
    raw_msglen = recv_exact(sock, 4)
    if not raw_msglen:
        return None
    msglen = struct.unpack("!I", raw_msglen)[0]

    # Read the exact payload based on the unpacked length
    msg_bytes = recv_exact(sock, msglen)
    if not msg_bytes:
        return None
    return msg_bytes.decode("utf-8")


# Lock protecting shared access to active_clients across threads
clients_lock = threading.Lock()
# Maps each connected client's (ip, port) tuple to its socket object
active_clients = {}


# Function to broadcast a message to all connected clients except exclude_addr
def broadcast(message, exclude_addr=None):
    # Copy targets under the lock so network I/O does not block other threads
    with clients_lock:
        targets = [
            (addr, conn)
            for addr, conn in active_clients.items()
            if addr != exclude_addr
        ]

    for addr, conn in targets:
        try:
            send_msg(conn, message)
        except OSError:
            # Ignore failed sends here; the client's thread will clean up its socket
            pass


# Function to handle communication and commands for a single connected client
def handle_client(conn, addr):
    print(f"Client connected: {addr}", flush=True)

    # Register the client in the shared dictionary safely
    with clients_lock:
        active_clients[addr] = conn
        count = len(active_clients)
    print(f"Active clients: {count}", flush=True)

    try:
        while True:
            msg = recv_msg(conn)
            if msg is None:
                # Clean EOF: client closed its socket
                print(f"The client {addr} disconnected", flush=True)
                break

            # Command: gracefully close this client's session
            if msg == "/quit":
                send_msg(conn, "Goodbye!")
                break

            # Command: return the list of currently connected client addresses
            if msg == "/who":
                with clients_lock:
                    peers = [str(a) for a in active_clients.keys()]
                send_msg(conn, "Connected: " + ", ".join(peers))
                continue

            # Command: broadcast a message to all other connected clients
            if msg.startswith("/all "):
                payload = msg[5:].strip()
                if payload:
                    broadcast(f"[{addr}] {payload}", exclude_addr=addr)
                    send_msg(conn, "Sent to all.")
                else:
                    send_msg(conn, "Usage: /all <message>")
                continue

            # Default behavior: echo unrecognized text back to the sender
            send_msg(conn, f"Echo: {msg}")

    except (ConnectionResetError, OSError) as e:
        # Handle abrupt disconnects or closed sockets during shutdown without crashing the server
        print(f"Client {addr} dropped abruptly: {e}", flush=True)
    finally:
        # Always unregister and close the client's socket on exit
        with clients_lock:
            active_clients.pop(addr, None)
            remaining = len(active_clients)
        try:
            conn.close()
        except OSError:
            pass
        print(f"Active clients left: {remaining}", flush=True)


# Main entry point for the server
if __name__ == "__main__":
    # Create a TCP IPv4 listening socket and allow rapid port reuse after restart
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen()
    print(f"Server listening on {HOST}:{PORT}", flush=True)

    # Accept incoming client connections and spawn a daemon thread for each one
    try:
        while True:
            conn, addr = server_socket.accept()
            client_thread = threading.Thread(
                target=handle_client,
                args=(conn, addr),
                daemon=True,
            )
            client_thread.start()
    except KeyboardInterrupt:
        print("Server shutting down...", flush=True)
    finally:
        # Close any remaining active client sockets before closing the listening socket
        with clients_lock:
            conns = list(active_clients.values())
            active_clients.clear()
        for conn in conns:
            try:
                conn.close()
            except OSError:
                pass
        server_socket.close()
