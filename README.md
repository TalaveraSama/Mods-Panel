# Alpha Vision Panel · Mods-Panel

Rebranding completo de **XUI.one 1.5.13** sobre su **código fuente decodificado**, conservando
intactos el **motor de streaming (FFmpeg)** y el **motor de monitoreo** originales.

> Base: XUI.one 1.5.13 · PHP 7.4 · panel admin + player + reseller + crons + includes + www.

## Contenido del repositorio

| Ruta | Qué es |
|---|---|
| `alpha-vision/` | **Panel rebrandeado** listo para revisar/desplegar (956 archivos, ~43 MB) |
| `source/xui-1.5.13-decoded/` | Fuente PHP decodificada original de XUI.one 1.5.13 (referencia, 294 archivos) |
| `runtime/` | Assets y endpoints tomados de la instalación XUI.one real (admin/assets, player css/js, www/stream, incluye `includes/langs`, `includes/python`) |
| `tools/build_alpha_vision.py` | Script que **regenera** `alpha-vision/` a partir de `source/` + `runtime/` |
| `install/` | Snippets de nginx y guía de despliegue |
| `docs/` | Detalle del rebranding, del motor y del estado del código |
| `docs/REBRANDING.md` | Reglas de sustitución y alcance |
| `docs/MOTOR.md` | Dónde está el motor de FFmpeg y de monitoreo (sin cambios de lógica) |
| `docs/LINT.md` | Resultado del `php -l` y errores heredados de la decodificación |
| `docs/INSTALACION.md` | Cómo aplicar el tema/rebranding en el servidor |

## Qué se rebrandeó

- **Textos visibles**: `XUI.one` → `Alpha Vision`, `XUI` (marca) → `Alpha Vision`,
  `XUI Admin` → `Alpha Vision Admin`, `XUI Player` → `Alpha Vision Player`, títulos
  (`<title data-id="login">XUI | …` → `Alpha Vision | …`), avisos, tooltips, etc.
- **Enlaces visibles**: los enlaces de facturación/knowledgebase de `xui.one` apuntan a
  `https://alphadigitalnic.xyz`.
- **Branding gráfico** (`alpha-vision/admin/assets/images/`): `logo.png` (612×320),
  `logo-topbar.png`, `logo-sm.png`, `favicon.ico`, `bg.png` / `bg_dark.png` (fondo del login
  Alpha Vision) y tema **ámbar `#F0A732`** en `app.css` / `app.dark.css`.
- **Extras propios de Alpha Vision** en `alpha-vision/www/`:
  - `av-admin/index.php` — editor del `config.json` de la app (contraseña, respaldos, subir APK).
  - `device.php` — vinculación de dispositivos (`register_device`, `heartbeat`, `device_status`, `unlink_device`).
  - `config.json` — configuración que consume la app (Xtream/XUI).

## Qué NO se tocó

- El **motor de FFmpeg** (`includes/xui.php` — parámetros de ffmpeg, headers `X-XUI-Prebuffer`,
  `includes/cli/*`: startup, watchdog, queue, signals, ondemand, balancer, record, archive…).
- El **motor de monitoreo** (`includes/cli/monitor.php`, `admin/process_monitor.php`,
  `includes/cli/watchdog.php`, `crons/stats.php`, `crons/streams_logs.php`, `crons/errors.php`).
- La lógica de licencias/actualización (los endpoints `license.xui.one` / `update.xui.one` se
  dejan como están; la licencia XUI de este servidor es válida).
- Nombres internos del sistema (`XUI::`, `XUI_HOME`, `window.XUI`, `XUI Proxy`, usuario/servicio
  `xui` / `xuione`, nombres de clase) para no romper nada.

## Regenerar

```bash
python tools/build_alpha_vision.py \
    --decoded source/xui-1.5.13-decoded \
    --runtime runtime \
    --out alpha-vision
```

El script es idempotente: recrea `alpha-vision/` desde cero aplicando las reglas.

## Estado importante (leer antes de desplegar)

- El rebranding **no añade errores de sintaxis**: `php -l` da exactamente los mismos 12 archivos
  con error que la fuente decodificada original (see `docs/LINT.md`).
- Esos 12 errores **vienen de la decodificación** (etiquetas `goto` que el decodificador perdió,
  un `implements` partido, una línea de warning incrustada). Por eso el código decodificado
  **no se puede poner en producción tal cual**: el panel productivo sigue usando los `.php`
  originales ionCube (funcionan) con el tema/logos Alpha Vision ya aplicados.
- Los assets de `alpha-vision/` (logos, tema ámbar, fondo del login) y los extras `www/av-admin`,
  `www/device.php`, `www/config.json` **sí se pueden usar directamente**.

Ver `docs/INSTALACION.md` para el procedimiento y los rollbacks.
