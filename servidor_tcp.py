import socket
import time
from datetime import datetime

HOST = "127.0.0.1"
PORT = 5000
DURACION = 30


def atender(conexion, direccion):
    limite = time.time() + DURACION
    with conexion:
        print("Atendiendo a", direccion)
        while True:
            restante = limite - time.time()
            if restante <= 0:
                print("Tiempo agotado para", direccion)
                break

            conexion.settimeout(restante)
            try:
                datos = conexion.recv(1024)
            except socket.timeout:
                print("Tiempo agotado para", direccion)
                break
            except ConnectionResetError:
                print("El cliente se ha desconectado de golpe")
                break

            if datos == b"":
                print("El cliente ha cerrado la conexión")
                break

            mensaje = datos.decode("utf-8").strip()
            print("Recibido:", mensaje)

            partes = mensaje.split("|")
            comando = partes[0].upper()

            if comando == "HOLA":
                if len(partes) > 1 and partes[1]:
                    respuesta = f"OK|Hola {partes[1]}"
                else:
                    respuesta = "ERROR|Falta el nombre"
            elif comando == "HORA":
                respuesta = "OK|" + datetime.now().strftime("%H:%M:%S")
            elif comando == "SALIR":
                respuesta = "BYE"
            else:
                respuesta = "ERROR|Comando desconocido"

            conexion.sendall(respuesta.encode("utf-8"))

            if comando == "SALIR":
                break
    print("Fin de la atención a", direccion)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORT))
    servidor.listen()
    print(f"Servidor escuchando en {HOST}:{PORT}")

    while True:
        conexion, direccion = servidor.accept()
        atender(conexion, direccion)
