# practica-sockets

## ¿Qué diferencia existe entre que tu programa imprima “Servidor escuchando” y comprobar con ss que el sistema operativo realmente tiene el puerto en estado LISTEN?

La diferencia es que que un programa imprima "Servidor escuichando" no quiere decir que en realidad se haya abierto un puerto con el estado LISTEN.

## ¿Por qué accept() devuelve otro socket en lugar de utilizar servidor para hablar con el cliente?

Porque accept() espera una conexión y devuelve otro socket para hablar con ese cliente.

