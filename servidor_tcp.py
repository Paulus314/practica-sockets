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
        conexion.settimeout(10)

        while True:
            try:
                datos = conexion.recv(1024)
            except socket.timeout:
                print("El cliente ha tardado demasiado")
                break

            if datos == b"":
                print("El cliente ha cerrado la conexión")
                break

            mensaje = datos.decode("utf-8")
            print("Recibido:", mensaje)
            conexion.sendall(("ECO: " + mensaje).encode("utf-8"))

            if mensaje.upper() == "SALIR":
                break

print("Servidor finalizado")
