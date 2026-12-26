# This is an interactive TCP client that connects to the server, sends messages or commands
# (/who, /all, /quit), and receives responses using length-prefixed framing.
import socket
import struct

# Define the host and port for the client to connect to
HOST = "127.0.0.1"
PORT = 12345


# Function to send a length-prefixed UTF-8 message over the socket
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
            # Server closed the connection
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


# Main entry point for the client
if __name__ == "__main__":
    print("1. Creating socket...", flush=True)
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        print("2. Trying to connect to server...", flush=True)
        client_socket.connect((HOST, PORT))
        print("Connected! Type messages or commands: /who, /all <msg>, /quit", flush=True)

        # Keep the connection open so multiple commands can be tested in one session
        while True:
            text = input("> ").strip()
            if not text:
                continue

            send_msg(client_socket, text)
            reply = recv_msg(client_socket)
            if reply is None:
                print("Server closed the connection.", flush=True)
                break

            print(f"Server: {reply}", flush=True)

            if text == "/quit":
                break
    except (ConnectionResetError, OSError) as e:
        print(f"Connection error: {e}", flush=True)
    finally:
        # Always close the client socket when exiting
        client_socket.close()
