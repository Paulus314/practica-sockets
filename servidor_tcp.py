import socket

HOST = "127.0.0.1"
PORT = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORT))
    servidor.listen()
    print(f"Servidor escuchando en {HOST}:{PORT}")

    conexion, direccion = servidor.accept()
    with conexion:
        print("Cliente conectado:", direccion)

        datos = conexion.recv(1024)
        print("Bytes recibidos:", datos)
        print("Texto recibido:", datos.decode("utf-8"))

        conexion.sendall(b"ECO: " + datos)

print("Servidor finalizado")
