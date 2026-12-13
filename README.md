# practica-sockets

Práctica guiada UT03 de Programación de Servicios y Procesos: primeros pasos con sockets TCP y UDP en Python.

## Cómo ejecutar

Requisitos: Python 3. Se probó en Windows (PowerShell).

1. Terminal 1: `python servidor_tcp.py`
2. Terminal 2: `python cliente_tcp.py`
3. Comandos del cliente: `HOLA|nombre`, `HORA`, `SALIR`.
4. UDP: `python servidor_udp.py` y, en otra terminal, `python cliente_udp.py`.

## Diagrama cliente-servidor

    CLIENTE                         SERVIDOR
    socket()                        socket()
                                    bind()
                                    listen()
    connect()  ------------------>  accept()  -> devuelve socket "conexion"
    sendall()  ------------------>  recv()
    recv()     <------------------  sendall()
    close()                         close()

## Funciones de socket

- `socket()`: crea el socket (`AF_INET` = IPv4, `SOCK_STREAM` = TCP).
- `bind()`: asocia el socket a una IP y un puerto locales.
- `listen()`: pone el socket en modo escucha; el sistema operativo ya acepta y encola conexiones.
- `accept()`: bloquea hasta que llega un cliente y devuelve un socket nuevo para hablar con él y su dirección.
- `connect()`: el cliente solicita la conexión al servidor.
- `sendall()`: envía todos los bytes indicados.
- `recv(n)`: recibe como máximo `n` bytes; bloquea hasta que hay datos o el otro extremo cierra.
- `close()`: cierra el socket y libera el recurso en el sistema operativo.

## Qué identifica 127.0.0.1:5000

Identifica el servicio dentro de la red: `127.0.0.1` es la dirección de loopback (el propio equipo, inaccesible desde fuera) y `5000` es el puerto, que indica qué programa dentro de esa máquina debe recibir la conexión. El cliente, por su parte, usa un puerto efímero elegido por el sistema operativo, distinto en cada conexión.

## Qué ocurre al cerrar un socket

Al cerrar un socket el sistema operativo libera el recurso. Si es el socket de una conexión, el otro extremo recibe `b""` en su `recv()` (cierre ordenado). Si es el socket de escucha, el puerto deja de estar en `LISTENING`. Las conexiones recién cerradas pueden permanecer unos segundos en `TIME_WAIT`, un estado normal con el que TCP evita confundir paquetes rezagados con conexiones nuevas.

## Por qué bind() va antes de listen()

`bind()` asigna al socket una dirección y un puerto concretos y conocidos, como `127.0.0.1:5000`. Sin él, el servidor no tendría un puerto fijo y los clientes no sabrían a dónde conectarse: según el sistema operativo, `listen()` falla o el servidor acaba en un puerto aleatorio. Por eso primero se fija la dirección con `bind()` y después se activa la escucha con `listen()`.

## ¿Qué diferencia existe entre que tu programa imprima "Servidor escuchando" y comprobar con netstat que el sistema operativo realmente tiene el puerto en estado LISTENING?

Un `print` solo demuestra que Python llegó a esa línea del código; no dice nada sobre el estado real de la red. Quien gestiona los puertos es el sistema operativo, y `netstat -ano | findstr :5000` es la forma de preguntarle directamente si el puerto 5000 está en estado `LISTENING` y qué proceso (PID) lo tiene. Si `bind()` fallara, el programa ni siquiera llegaría al `print`, pero el `print` por sí solo nunca prueba que el puerto esté abierto.

## ¿Por qué accept() devuelve otro socket en lugar de utilizar servidor para hablar con el cliente?

El socket `servidor` representa el servicio (`127.0.0.1:5000`) y su única función es estar en escucha. Si se usara ese mismo socket para hablar con un cliente, quedaría ocupado con él y no podría recibir a los siguientes. Por eso, cada vez que llega un cliente, `accept()` crea un socket nuevo (`conexion`) dedicado a esa conversación, y `servidor` sigue disponible como puerta de entrada.

## ¿Por qué recv(1024) no significa "recibir un mensaje de 1024 bytes" ni "recibir exactamente un mensaje"?

`recv(1024)` significa "dame hasta 1024 bytes de lo que haya disponible ahora", no "dame un mensaje". TCP es un flujo de bytes y no conserva los límites de los mensajes de la aplicación. Si el cliente hace dos `sendall()` seguidos, el servidor puede recibirlos juntos en un solo `recv()` (por ejemplo `HolaMundo`), o un mensaje partido en varias lecturas. En localhost con mensajes cortos parece que coinciden siempre, pero el diseño no debe depender de eso: hace falta un delimitador propio (como un salto de línea) y acumular bytes hasta encontrarlo.

## Cómo comprobar un puerto (Linux y Windows)

| Objetivo | Linux | Windows |
| --- | --- | --- |
| Ver si el puerto está en escucha | `ss -ltn \| grep 5000` | `netstat -ano \| findstr :5000` |
| Saber qué proceso lo usa | `lsof -i :5000` | `tasklist \| findstr <PID>` |
| Cerrar el proceso | `kill PID` | `taskkill /PID <PID>` |

En Windows el estado se llama `LISTENING` y el PID aparece en la última columna de `netstat -ano`.

## Address already in use y SO_REUSEADDR

Si se lanza un segundo servidor en un puerto ya ocupado, `bind()` falla con `OSError: [WinError 10048]` (en Linux, `[Errno 98] Address already in use`). Se diagnostica con `netstat -ano | findstr :5000` para obtener el PID y `tasklist` para ver el proceso, y se cierra con `taskkill /PID <PID>`.

`SO_REUSEADDR` pide al sistema operativo reutilizar la dirección local, útil al reiniciar el servidor repetidamente durante el desarrollo. En Linux no permite apropiarse de un puerto usado por otro servidor activo. En Windows es más permisivo y puede dejar que dos procesos compartan el puerto; para evitarlo existe `SO_EXCLUSIVEADDRUSE`.

## Operaciones bloqueantes

Una operación es bloqueante cuando el programa se detiene en ella hasta que ocurre algo: `accept()` espera un cliente, `recv()` espera datos o un cierre, y `connect()` espera a que la conexión se establezca o falle. Esperar no es un fallo, pero un programa real debe limitar la espera con `settimeout()`.

## Qué ocurre cuando recv() devuelve b""

Significa que el otro extremo ha cerrado la conexión de forma ordenada. No es un mensaje vacío. Si no se comprueba, el servidor entraría en un bucle infinito leyendo bytes vacíos.

## TCP es un flujo de bytes

TCP no conserva los límites de los mensajes: un `sendall()` no equivale a un `recv()`. Dos envíos seguidos pueden llegar juntos en una sola lectura, o uno solo partido en varias. Por eso una aplicación necesita su propio delimitador (por ejemplo, un salto de línea al final de cada mensaje) y acumular bytes hasta encontrarlo. En esta práctica los mensajes son cortos y parecen coincidir, pero el diseño no debe depender de eso.

## Bytes y UTF-8

Un socket solo envía bytes, no objetos `str`. `encode("utf-8")` convierte texto en bytes antes de enviar y `decode("utf-8")` los convierte de vuelta al recibir. Cliente y servidor deben usar la misma codificación. UTF-8 usa más de un byte para caracteres como `ó` o `ñ` (`"año"` tiene 3 caracteres pero 4 bytes), por eso el número de bytes no coincide con el de caracteres.

## Protocolo básico implementado

| Cliente envía | Servidor responde |
| --- | --- |
| `HOLA\|nombre` | `OK\|Hola nombre` (o `ERROR\|Falta el nombre`) |
| `HORA` | `OK\|HH:MM:SS` |
| `SALIR` | `BYE` |
| otro comando | `ERROR\|Comando desconocido` |

Un socket solo transporta bytes; el significado lo define este protocolo de aplicación.

## Por qué no se usa el navegador como cliente

Un navegador habla HTTP. Nuestro servidor solo entiende su propio protocolo de texto (`HOLA|nombre`, `HORA`, `SALIR`), así que no sirve como cliente TCP genérico.

## Comparación TCP / UDP

| | TCP | UDP |
| --- | --- | --- |
| Tipo de socket | `SOCK_STREAM` | `SOCK_DGRAM` |
| Conexión | `listen()`, `accept()`, `connect()` | sin conexión: `sendto()` / `recvfrom()` |
| Datos | flujo de bytes | datagramas con límites propios |
| Fiabilidad | entrega ordenada y fiable | no garantiza entrega ni orden |

Observación en Windows: con el servidor UDP apagado, el cliente puede fallar con `ConnectionResetError: [WinError 10054]`, mientras que TCP rechaza la conexión al intentarla.

## Cuándo TCP y cuándo UDP

TCP cuando importa que los datos lleguen completos y en orden (chat, transferencia de archivos, la mayoría de servicios). UDP cuando importa más la velocidad que la fiabilidad y se puede tolerar perder algún paquete (streaming, videojuegos en tiempo real, consultas DNS).

## Errores provocados y diagnóstico

Pruebas realizadas en Windows con Python, usando `netstat` y `tasklist`
en lugar de `ss` y `lsof`.

### 1. Cliente sin servidor

- **Qué hice:** con el servidor apagado, ejecuté `python cliente_tcp.py`.
- **Error observado:** `ConnectionRefusedError: [WinError 10061]` (el equipo de destino denegó expresamente la conexión). Mi cliente lo captura y muestra "No hay ningún servidor escuchando en ese puerto".
- **Diagnóstico:** `netstat -ano | findstr :5000` no muestra ninguna línea `LISTENING`. La máquina responde, pero ningún socket escucha en ese puerto, así que el sistema operativo rechaza la conexión.

### 2. Cliente conectado que no envía nada

- **Qué hice:** conecté un cliente que no enviaba datos mientras el servidor
  esperaba en `recv()`.
- **Error observado:** el servidor se quedaba bloqueado en `recv()`. Con `settimeout(30)`, a los 30 segundos salta `socket.timeout`, el servidor imprime "El cliente ha tardado demasiado" y cierra la conexión.
- **Diagnóstico:** `netstat -ano | findstr :5000` muestra la conexión en `ESTABLISHED` aunque no circule ningún dato: está viva pero en silencio. Sin timeout, el servidor esperaría indefinidamente.

### 3. El cliente se cierra

- **Qué hice:** con cliente y servidor conectados, cerré el cliente con Ctrl+C.
- **Error observado:** el servidor recibió `b""` en `recv()` e imprimió
  "El cliente ha cerrado la conexión". Si el cliente desaparece de golpe
  (por ejemplo, cerrando la ventana), puede aparecer
  `ConnectionResetError: [WinError 10054]`.
- **Diagnóstico:** `b""` no es un mensaje vacío, es la señal de fin de
  conexión.

## Mini-reto: dos clientes

Con el servidor atendiendo al Cliente A, el Cliente B consigue conectar pero no recibe respuesta hasta que A termina. El hilo principal hace `accept()` y después `atender()`, que contiene un `recv()` bloqueante, y no vuelve a `accept()` hasta que la conversación termina. Un solo hilo no puede hacer dos operaciones bloqueantes a la vez. B conecta porque `listen()` hace que el sistema operativo mantenga una cola de conexiones pendientes, pero el programa no las ha aceptado todavía.

Arquitectura propuesta: el hilo principal solo ejecuta `accept()` en bucle y, por cada cliente, lanza un hilo que atiende esa conexión y vuelve enseguida a `accept()`.
