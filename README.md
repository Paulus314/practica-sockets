# practica-sockets

## ¿Qué diferencia existe entre que tu programa imprima “Servidor escuchando” y comprobar con ss que el sistema operativo realmente tiene el puerto en estado LISTEN?

La diferencia es que que un programa imprima "Servidor escuichando" no quiere decir que en realidad se haya abierto un puerto con el estado LISTEN.

## ¿Por qué accept() devuelve otro socket en lugar de utilizar servidor para hablar con el cliente?

Porque accept() espera una conexión y devuelve otro socket para hablar con ese cliente.

## ¿Por qué recv(1024) no significa “recibir un mensaje de 1024 bytes” ni “recibir exactamente un mensaje”?

Porque en TCP, recv(1024) indica el número máximo de bytes que el programa quiere recibir en esa llamada, no el tamaño de un mensaje completo que tenga que llegar obligatoriamente.

## Errores provocados y diagnóstico

Pruebas realizadas en Windows con Python, usando `netstat` y `tasklist`
en lugar de `ss` y `lsof`.

### 1. Cliente sin servidor

- **Qué hice:** con el servidor apagado, ejecuté `python cliente_tcp.py`.
- **Error observado:** `ConnectionRefusedError:` "No hay ningún servidor escuchando en ese puerto".
- **Diagnóstico:** la máquina responde, pero ningún socket está en escucha
  en ese puerto, así que el sistema operativo rechaza la conexión.

### 2. Cliente conectado que no envía nada

- **Qué hice:** conecté un cliente que no enviaba datos mientras el servidor
  esperaba en `recv()`.
- **Error observado:** el servidor se quedaba bloqueado. Con
  `settimeout(30)`, a los 30 segundos imprime "Servidor finalizado".
- **Diagnóstico:** la conexión está viva pero en silencio. Sin timeout,
  el servidor esperaría indefinidamente.

### 3. El cliente se cierra

- **Qué hice:** con cliente y servidor conectados, cerré el cliente con Ctrl+C.
- **Error observado:** el servidor recibió `b""` en `recv()` e imprimió
  "El cliente ha cerrado la conexión". Si el cliente desaparece de golpe
  (por ejemplo, cerrando la ventana), puede aparecer
  `ConnectionResetError: [WinError 10054]`.
- **Diagnóstico:** `b""` no es un mensaje vacío, es la señal de fin de
  conexión.
