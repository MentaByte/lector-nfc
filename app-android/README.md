# App Android de prueba

App mínima (Java, sin dependencias) para probar el lector:

- Se conecta por Bluetooth LE a `LectorM` y se reconecta sola si se pierde la conexión.
- Cada tag dispara una acción multimedia sobre la app de música activa (Spotify, YouTube Music…).
- Responde al lector: `1` acción ejecutada (vibración corta) o `2` tag desconocido (dos cortas).

| Tag | Acción |
|---|---|
| 2BC68D5D | Play |
| 0BD8715D | Pausa |
| 0BD8275D | Siguiente |

Los tags se cambian en `MainActivity.java`, en el bloque `TAGS`.

## Compilación

GitHub Actions compila la APK automáticamente en cada cambio dentro de `app-android/`
y la publica en **Releases** como `LectorMagico.apk`.
El registro de cada compilación queda en la rama `ci-logs`.
