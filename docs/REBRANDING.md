# Rebranding Alpha Vision — alcance y reglas

Base: **XUI.one 1.5.13** (fuente decodificada, `source/xui-1.5.13-decoded/`).
Resultado: `alpha-vision/` (956 archivos, ~43 MB).

## Resumen

| Métrica | Valor |
|---|---|
| Archivos PHP modificados por texto | **70** |
| Ocurrencias de marca nueva en PHP | **172** |
| Archivos con assets/branding copiados del XUI real | 659 |
| Errores de sintaxis nuevos introducidos por el rebrand | **0** (mismos 12 heredados; ver `LINT.md`) |

## Reglas de texto (`tools/build_alpha_vision.py`)

1. **URLs visibles** → sitio de la marca (`https://alphadigitalnic.xyz`):

   | Antes | Después |
   |---|---|
   | `https://xui.one/billing/…/knowledgebase/3` | `https://alphadigitalnic.xyz` |
   | `https://xui.one/billing/…/knowledgebase` | `https://alphadigitalnic.xyz` |
   | `https://xui.one/billing/` | `https://alphadigitalnic.xyz` |
   | `https://xui.one/report.php` | `https://alphadigitalnic.xyz` |

   *No se tocan* `license.xui.one:2053/webplayer.php` ni `update.xui.one/…` (licencia/actualizaciones
   del código original; la licencia XUI de este servidor es válida hasta 2038).

2. **Marca en texto**: `XUI.one` → `Alpha Vision`; `XUI.ONE` → `ALPHA VISION`.

3. **Palabra suelta `XUI`** (solo marca visible) → `Alpha Vision`, con estas protecciones:

   ```
   (?<![A-Za-z0-9_.$\-])XUI(?![A-Za-z0-9_:\[(\-]|\.(?=[A-Za-z]))
   ```

   Se respetan identificadores y tokens técnicos:
   `XUI::`, `XUI_HOME`, `XUI_VERSION`, `XUI_REVISION`, `XUI_BETA`, `window.XUI`, `XUI.Listings`,
   `XUIProxy`, `XUIDelay`, `XUIProxy[`, `XUI[`, `X-XUI-Prebuffer`, `X-XUI-Detect`,
   `class_exists('XUI')`, `class XUI`, el namespace `Xui\Functions`, el usuario Linux `xui`,
   el servicio `xuione`, rutas `/home/xui/...` y el nombre de la BD `xui`.

   Se permite el punto de fin de frase: `…callback to XUI. Please…` → `…to Alpha Vision. Please…`
   (el lookahead excluye `XUI.` solo cuando sigue una letra, p. ej. `XUI.Listings`).

4. `class XUI` está en la lista `PROTECT` (nombre de la clase principal en `includes/xui.php` y
   `player/functions.php`) para no romper la declaración.

## Ejemplos de cambios

| Archivo | Antes | Después |
|---|---|---|
| `admin/login.php` | `<title data-id="login">XUI | ` + login | `<title data-id="login">Alpha Vision | ` + login |
| `admin/dashboard.php` | `…continuing using XUI you'll need…` | `…continuing using Alpha Vision you'll need…` |
| `admin/dashboard.php` | `XUI Beta Programme` | `Alpha Vision Beta Programme` |
| `admin/header.php` | `XUI Knowledgebase` | `Alpha Vision Knowledgebase` |
| `admin/topbar.php` | `Send to XUI.one` | `Send to Alpha Vision` |
| `admin/settings.php` | `XUI Admin API`, `XUI Player API`, `XUI Detect` | `Alpha Vision Admin API`, `Alpha Vision Player API`, `Alpha Vision Detect` |
| `player/header.php` | `XUI Web Player` | `Alpha Vision Web Player` |
| `crons/*.php` | `exit('Please run as XUI!')` | `exit('Please run as Alpha Vision!')` |
| `includes/cli/balancer.php` | `[XUI]`, `# XUI Configuration` | `[Alpha Vision]`, `# Alpha Vision Configuration` |
| `www/constants.php` | `<title>XUI.one - Debug Mode</title>` | `<title>Alpha Vision - Debug Mode</title>` |

## Branding gráfico

Copiado de la instalación XUI real (`runtime/admin/assets/…`):

| Archivo | Contenido |
|---|---|
| `admin/assets/images/logo.png` | logo Alpha Vision 612×320 (62.289 B) |
| `admin/assets/images/logo-topbar.png` | logo topbar 69×36 |
| `admin/assets/images/logo-sm.png` | logo compacto 48×25 |
| `admin/assets/images/favicon.ico` | favicon Alpha Vision |
| `admin/assets/images/bg.png`, `bg_dark.png` | fondo de login Alpha Vision (1920×1080) |
| `admin/assets/css/app.css`, `app.dark.css` | tema ámbar `#F0A732` (78 ocurrencias) |
| `admin/assets/css/custom.css`, `custom.dark.css` | puntos de extensión (vacíos) |

Los assets de `runtime/` (incluidos `player/css`, `player/js`, `www/images`, `www/stream`,
`includes/langs`, `includes/python`) provienen del XUI instalado y se copian sin tocar los `.php`
decodificados que ya existían.

## Extras Alpha Vision (no venían en XUI)

- `www/av-admin/index.php` — panel web de `config.json`: login por contraseña, editor con
  validación JSON, respaldos automáticos (`.av-backups/`), restaurar y subir APK.
- `www/device.php` — endpoint de vinculación de dispositivos:
  `register_device` (por defecto), `heartbeat`/`device_heartbeat`, `device_status`,
  `unlink_device`. Tabla `avcompat_devices` en la BD `xui`.
- `www/config.json` — configuración de la app (branding, xtream, update, tema, player…),
  apunta al panel XUI (`tvadmin.alphadigitalnic.xyz` / `live-stream.alphadigitalnic.xyz`).
- `install/alpha-vision-nginx.conf` — añadidos a `custom.conf` de XUI:
  `/config.json`, `/av-admin/`, y el `sub_filter` que corrige `server_info.port` a 443.

## Fuera de alcance (deliberadamente)

- Los `.php` originales **ionCube** del XUI instalado no se modifican.
- No se renombra el usuario/servicio del sistema (`xui` / `xuione`) ni la BD (`xui`) para no
  romper crons, systemd, permisos y scripts de XUI.
- No se cambia la lógica de licencia/update.
