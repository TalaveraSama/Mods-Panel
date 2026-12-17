# Motor de streaming (FFmpeg) y motor de monitoreo — código original

El rebranding **no cambia ninguna línea de lógica**: solo textos visibles de marca.
El motor FFmpeg y el de monitoreo son los de XUI.one 1.5.13, tal cual.

## Motor de streaming / FFmpeg

| Ruta | Papel |
|---|---|
| `includes/xui.php` | Núcleo. Construye los argumentos de FFmpeg para cada stream (headers `X-XUI-Prebuffer:1`, `X-XUI-Detect:1`, `-re`, `probesize`, `-c copy`, `-f hls`, etc.) y gestiona procesos. |
| `includes/cli/startup.php` | Arranque de streams al iniciar el servicio. |
| `includes/cli/watchdog.php` | Vigila los procesos y los relanza si mueren. |
| `includes/cli/queue.php` | Cola de trabajo (start/stop/restart de streams). |
| `includes/cli/signals.php` | Señales de administración (start/stop/restart). |
| `includes/cli/ondemand.php` | Apagado/encendido de streams bajo demanda. |
| `includes/cli/balancer.php` | Balanceo entre servidores (LB). |
| `includes/cli/proxy.php` | Proxy de streams. |
| `includes/cli/created.php`, `delay.php`, `llod.php`, `loopback.php`, `record.php`, `archive.php` | Canales creados, delay/timeshift, loopback, grabación, archivo. |
| `includes/cli/cache_handler.php`, `thumbnail.php`, `scanner.php`, `certbot.php`, `update.php`, `binaries.php`, `tools.php`, `migrate.php` | Caché, miniaturas, escaneo, certificados, utilidades. |
| `includes/streaming.php` (solo en runtime) | Endpoints de streaming compilados que trae la instalación. |
| `crons/streams.php`, `crons/streams_logs.php`, `crons/stats.php`, `crons/errors.php`, `crons/servers.php` | Crons de streaming, logs, estadísticas, errores, servidores. |
| `www/stream/*.php` (runtime) | `auth.php`, `live.php`, `vod.php`, `segment.php`, `timeshift.php`, `rtmp.php`, `key.php`, `subtitle.php`, `thumb.php`, `index.php`, `init.php`. |
| `www/player_api.php`, `www/playlist.php`, `www/xmltv.php`, `www/epg.php`, `www/enigma2.php`, `www/xplugin.php`, `www/probe.php` | API Xtream / playlist / EPG / plugins. |

## Motor de monitoreo

| Ruta | Papel |
|---|---|
| `includes/cli/monitor.php` | Demonio de monitoreo de procesos/recursos. |
| `admin/process_monitor.php` | Pantalla «Process Monitor» del admin (procesos, CPU, memoria, logs). |
| `includes/cli/watchdog.php` | Vigilancia y reinicio automático. |
| `crons/stats.php`, `crons/streams_logs.php`, `crons/errors.php`, `crons/servers.php` | Estadísticas, logs de conexiones, errores y estado de servidores. |
| `admin/stream.php`, `admin/api.php` (acciones de monitor) | Datos de monitorización del stream en el panel. |
| `admin/dashboard.php` | Resumen (load, tráfico, conexiones). |

## Qué se cambió en estos archivos

Solo literales de marca: p. ej. `exit('Please run as XUI!')` → `exit('Please run as Alpha Vision!')`,
`[XUI]` → `[Alpha Vision]`, `XUI Configuration` → `Alpha Vision Configuration`.
Ningún argumento de FFmpeg, nombre de cola, protocolo, header HTTP o nombre de función fue
tocado (ver pruebas en `LINT.md`: mismos 12 errores heredados y ninguno nuevo).

## Chequeo rápido de que el motor sigue en su sitio

```bash
grep -n "X-XUI-Prebuffer" includes/xui.php        # headers del motor intactos
grep -n "hls_segment_filename" includes/xui.php    # argumentos ffmpeg
ls includes/cli/monitor.php admin/process_monitor.php
```
