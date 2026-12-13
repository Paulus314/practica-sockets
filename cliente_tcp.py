import socket

HOST = "127.0.0.1"
PORT = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
    try:
        cliente.connect((HOST, PORT))
        print(f"Conectado a {HOST}:{PORT}")

        while True:
            mensaje = input("> ")
            cliente.sendall(mensaje.encode("utf-8"))

            respuesta = cliente.recv(1024)
            print(respuesta.decode("utf-8"))

            if mensaje.upper() == "SALIR":
                break
    except ConnectionRefusedError:
        print("No hay ningún servidor escuchando en ese puerto")
