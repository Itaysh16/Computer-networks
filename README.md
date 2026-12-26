# 🚀 Project 1 — Multi-Client TCP Server & Client

A TCP server and interactive client in Python using length-prefixed framing (`!I`), `threading`, and a `Lock` to track active connections.

## 📂 Files
- 🖥️ `Project_1_server.py` — Multi-client TCP server supporting commands, broadcasting, disconnect handling, and clean `Ctrl+C` shutdown.
- 💻 `Project_1_client.py` — Interactive TCP client with an input loop for sending messages and commands.

## 💬 Commands
- 📋 `/who` — Lists currently connected clients.
- 📢 `/all <message>` — Broadcasts a message to other connected clients.
- 👋 `/quit` — Closes the client connection gracefully.
- 🔁 Any other text — Echoed back to the sender.

## ▶️ Run
1. Start the server:
   `python Project_1_server.py`
2. Start one or more clients in separate terminals:
   `python Project_1_client.py`
3. Stop the server cleanly with `Ctrl+C`.
