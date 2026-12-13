# practica-sockets

## ¿Qué diferencia existe entre que tu programa imprima “Servidor escuchando” y comprobar con ss que el sistema operativo realmente tiene el puerto en estado LISTEN?

La diferencia es que que un programa imprima "Servidor escuichando" no quiere decir que en realidad se haya abierto un puerto con el estado LISTEN.

## ¿Por qué accept() devuelve otro socket en lugar de utilizar servidor para hablar con el cliente?

Porque accept() espera una conexión y devuelve otro socket para hablar con ese cliente.

## ¿Por qué recv(1024) no significa “recibir un mensaje de 1024 bytes” ni “recibir exactamente un mensaje”?

Porque en TCP, recv(1024) indica el número máximo de bytes que el programa quiere recibir en esa llamada, no el tamaño de un mensaje completo que tenga que llegar obligatoriamente.
