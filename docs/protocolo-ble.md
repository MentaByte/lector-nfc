# Protocolo Bluetooth LE

| Elemento | Valor |
|---|---|
| Nombre del dispositivo | `LectorM` |
| Servicio | `8f3e0001-6b2a-4c1d-9e5f-2a7b3c4d5e01` |
| Característica TAG (READ + NOTIFY) | `8f3e0002-6b2a-4c1d-9e5f-2a7b3c4d5e01` |
| Característica CMD (WRITE) | `8f3e0003-6b2a-4c1d-9e5f-2a7b3c4d5e01` |

## TAG (lector → teléfono)

Texto con el UID del tag en hexadecimal:

- ISO 15693: 16 caracteres (8 bytes), ej. `E004010012345678`
- ISO 14443A: 8 o 14 caracteres (4 o 7 bytes), ej. `04A1B2C3D4E5F6`

Además de UIDs, el lector envía eventos con el mismo formato de texto:

- `BTN1`: botón en D7 presionado.

Se envía una sola vez cuando el tag aparece. Se puede repetir cuando el tag se aleja más de 800 ms.

## CMD (teléfono → lector)

Un byte (acepta `0x01` o el carácter `'1'`):

| Valor | Significado | Vibración |
|---|---|---|
| 1 | Cue disparado | 1 corta |
| 2 | Tag desconocido | 2 cortas |
| 3 | Prueba | 2 medianas |

Con el teléfono conectado, el lector **no vibra al leer**: espera la respuesta del teléfono,
para que la vibración confirme que el audio realmente sonó.

## Vibraciones automáticas

| Evento | Patrón |
|---|---|
| Encendido | 2 medianas |
| Teléfono conectado | 3 cortas |
| Teléfono desconectado | 1 larga |
| Tag leído sin teléfono conectado | larga + corta |

## Prueba con nRF Connect (Nordic)

1. Scanner → conectar a `LectorM`.
2. Abrir el servicio `8f3e0001…`, activar notificaciones en `8f3e0002…` y acercar un tag.
3. Escribir en `8f3e0003…` el valor 1 (UINT8): el lector vibra.
