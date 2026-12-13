import socket

HOST = "127.0.0.1"
PORT = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.bind((HOST, PORT))
    servidor.listen()
    print(f"Servidor escuchando en {HOST}:{PORT}")

    conexion, direccion = servidor.accept()

    with conexion:
        print("Cliente conectado:", direccion)

print("Servidor finalizado")
