# App Android de prueba

App mínima (Java, sin dependencias) para probar el lector:

- Se conecta por Bluetooth LE a `LectorM` y se reconecta sola si se pierde la conexión.
- Reproduce canciones del teléfono con su propio reproductor (se eligen una vez y quedan guardadas).
- Cada tag controla el reproductor: play, pausa o siguiente. Al terminar una canción pasa a la siguiente.
- Responde al lector: `1` acción ejecutada (vibración corta) o `2` tag desconocido o sin canciones (dos cortas).

| Tag | Acción |
|---|---|
| 2BC68D5D | Play |
| 0BD8715D | Pausa |
| 0BD8725D | Siguiente |
| 802FC85C | Play / pausa (alterna según el estado) |
| BTN1 (botón del lector, D7) | Play / pausa |

Los tags se cambian en `MainActivity.java`, en el bloque `TAGS`.

## Compilación

GitHub Actions compila la APK automáticamente en cada cambio dentro de `app-android/`
y la publica en **Releases** como `LectorMagico.apk`.
El registro de cada compilación queda en la rama `ci-logs`.
