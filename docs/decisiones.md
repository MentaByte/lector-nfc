# Decisiones del proyecto

## Tecnología de lectura: HF 13.56 MHz (no UHF)
SOLO usa ISO 15693 a 13.56 MHz con alcance menor a 20 cm. Es la misma familia que NFC,
barata y suficiente para props, anillos y escenario. UHF solo haría falta para leer a metros.

## Lector: PN5180 (no RC522 ni PN532)
El RC522 solo lee ISO 14443A a 2–5 cm. El PN5180 lee ISO 15693 e ISO 14443, con más alcance,
sobre todo con 5 V en su parte de radio y tags ISO 15693 grandes.

## Placa: Seeed XIAO ESP32-C3
Pequeña, con cargador LiPo integrado y BLE 5. Al ser ESP32 permite usar ESP-NOW para controlar
placas de efectos. La nRF52840 consume menos, pero no tiene ESP-NOW y tiene menos ejemplos con PN5180.

## Elevador fijo a 5 V (sin potenciómetro)
Se evitan módulos ajustables como el MT3608 para que el voltaje no se desajuste.

## Comunicación
- **Música**: lector → BLE → app Android → audio por cable a la consola.
- **Efectos físicos**: lector → ESP-NOW → placa de efecto, sin pasar por el teléfono.
- La tabla de tags se configura en la app y se copia al lector, para que los efectos funcionen
  al instante aunque se caiga el Bluetooth.

## App: APK propia (no PWA, sin Google Play)
Permite pantalla apagada (servicio en primer plano), reconexión automática y menor latencia de audio.
Se instala por sideloading. La verificación de desarrolladores de Google (global desde 2027)
permite seguir instalando apps propias por ADB o el "advanced flow".

## Seguridad planeada
- Firma HMAC del UID guardada en el tag y bloqueada (tags clonados o nuevos no funcionan).
- Opcional: tags ICODE SLIX2 con contraseña y modo privacidad.
- ESP-NOW cifrado y BLE con emparejamiento.

## Retroalimentación
Vibración con patrones distintos. El LED del módulo de vibración enciende junto con el motor.
Un LED de color en escena podría delatar el truco: habrá un "modo show" para apagarlo.

## Encendido y carga
Se probó un módulo tipo power bank (carga + elevador en uno), pero apagaba la salida y había que
pulsar su botón K. Se cambió a un cargador TP4056 con protección + el elevador fijo de 5 V:
la batería queda siempre en el cargador, el interruptor corta la salida hacia el lector, y la XIAO
se alimenta por su pin 5V desde el elevador. Así se carga con el lector apagado y el LED del
cargador indica bien cuándo termina. Reemplaza al plan anterior del interruptor DPDT y reposo profundo.

## Botón
Botón de play/pausa en D7 (GPIO20) a GND, con pull-up interno. Se lee por interrupción porque
la búsqueda de tags bloquea el bucle y se perdían pulsaciones rápidas. El lector envía "BTN1"
por la misma característica que los tags y la app decide la acción.
D6 (GPIO21) queda como segundo botón opcional: es la salida TX del UART0 y el chip la activa
un instante al arrancar.

## Batería baja
Con la batería muy descargada, los picos de consumo del PN5180 y del motor de vibración hacen
caer el voltaje y el sistema se apaga o reinicia (al presionar el botón, por ejemplo).
Pendiente: medir la batería (divisor 470k/470k en D0, ya en la PCB) y avisar con un patrón de
vibración y en la app antes de llegar a ese punto.

## Pendientes conocidos
- Los pines D8 y D9 de la XIAO C3 son de arranque: si el PN5180 impide la carga del programa,
  poner una resistencia de 10 kΩ de NSS a 3V3 (ya incluida en el diseño de la PCB).
