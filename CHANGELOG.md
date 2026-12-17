# Changelog

## v1.0.2 — Documentación API + instalador

- `docs/api-xui-one/`: documentación MIT del **Admin API** de XUI.ONE (59 acciones:
  streams, lines, server stats, cache, backup…) y de la **API Xtream** del player.
  Origen: `worldofiptvcom/xui-one-api-docs` (LICENSE incluido).
- `docs/api-xui-one/LEEME.md`: cómo autenticar (`access-code` + `api_key`) y endpoints.
- `install.sh`: instalador desde GitHub (modos `branding`, `full`, `check`).
- `device.php`: sin credenciales embebidas (lee `config/av-db.cred`).

## v1.0.1 — Reparación de la fuente decodificada

### Añadido
- `tools/repair_decoded.py`: repara las etiquetas `goto` perdidas por el decodificador de ionCube
  y los errores de sintaxis heredados (se ejecuta automáticamente desde el build).

### Cambiado
- `php -l`: de 12 archivos con error a **4** (los 4 restantes son `goto into loop/switch`,
  flujo de control destruido que requiere reconstrucción manual — ver `docs/LINT.md`).
  - Reparadas 15 etiquetas `goto` sin destino en 7 archivos.
  - `includes/libs/m3u_v2.php`: `interface StreamInterface implements Iterator` → `extends Iterator`.
  - `crons/root_signals.php`: eliminada una línea de warning de PHP incrustada por el decodificador.
  - `player/episodes.php` y `player/movie.php`: paréntesis en ternarios anidados (compatibilidad PHP 8).
- Documentación (`README.md`, `docs/LINT.md`) actualizada con el estado real.

## v1.0.0 — Alpha Vision Panel (rebranding de XUI.one 1.5.13)

### Añadido
- `alpha-vision/`: panel completo rebrandeado (fuente PHP decodificada + assets del XUI real).
- `tools/build_alpha_vision.py`: generador reproducible del rebranding.
- `source/xui-1.5.13-decoded/`: fuente original decodificada de referencia.
- `runtime/`: assets y endpoints traídos de la instalación XUI.one 1.5.13.
- `docs/`: REBRANDING, MOTOR (FFmpeg + monitoreo), LINT, INSTALACION.
- `install/alpha-vision-nginx.conf`: `config.json`, `/av-admin/`, `sub_filter` del puerto 443
  y de los textos de marca visibles.
- Extras Alpha Vision: `www/av-admin/index.php` (editor del config.json),
  `www/device.php` (vinculación de dispositivos), `www/config.json`.

### Cambiado (solo marca visible; lógica intacta)
- 70 archivos PHP: `XUI.one` → `Alpha Vision`, `XUI` visible → `Alpha Vision`,
  títulos del login, enlaces visibles de facturación → `alphadigitalnic.xyz`.
- Tema ámbar `#F0A732`, logos Alpha Vision, favicon y fondo de login.

### Verificado
- `php -l` (PHP 7.4.10): mismos 12 errores heredados de la decodificación; 0 nuevos.
- En producción (XUI ionCube): título del login ya muestra `Alpha Vision · Login`.

### Pendiente
- Corregir los 12 archivos con errores heredados de la decodificación antes de desplegar
  el PHP `alpha-vision/` en producción (ver `docs/LINT.md`).
