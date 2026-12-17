# API del panel — documentación de referencia

**Origen:** <https://github.com/worldofiptvcom/xui-one-api-docs> · licencia **MIT** (© 2025 worldofiptvcom).
Copiada aquí tal cual (respetando el `LICENSE` original) como documentación de la API que usa
XUI.one 1.5.13 / Alpha Vision Panel:

| Archivo | Contenido |
|---|---|
| `README.md` | índice general del repo original |
| `docs/getting-started.md` | autenticación (access code + API key) y primeros pasos |
| `docs/categories/*.md` | 15 categorías con las **59 acciones** del Admin API |
| `xtream-codes-player-api-documentation.md` | API Xtream Codes del player (`player_api.php`) |
| `openapi.yaml` | especificación OpenAPI |

## Admin API

Formato (XUI.ONE 1.5.5+):

```
https://<tu-dominio>/<access-code>/?api_key=<API_KEY>&action=<accion>
```

- **Access code** de tipo *Admin API*: Management → Access Control → Access Codes → Add.
- **API key**: usuario arriba a la derecha → Edit Profile → Generate API Key.
- En Alpha Vision el host del panel es `https://tvadmin.alphadigitalnic.xyz`.

Acciones destacadas: `get_lines`, `get_streams`, `create_stream`, `edit_stream`,
`start_stream`, `stop_stream`, `get_server_stats`, `live_connections`, `stream_errors`,
`clear_cache`, `reload_nginx`, `backup_database`, `restart_server`…

La implementación del Admin API es `includes/admin_api.php` (en producción corre el archivo
ionCube original; en la fuente decodificada `alpha-vision/` es uno de los 4 archivos que
quedan pendientes por `goto into switch`).

## Player API (Xtream)

```
https://<tu-dominio>/player_api.php?username=<linea>&password=<clave>
```

En Alpha Vision: `server = https://tvadmin.alphadigitalnic.xyz`,
`streamServer = https://live-stream.alphadigitalnic.xyz`, y el campo `server_info.port`
se corrige a `443` con el `sub_filter` de nginx (ver `install/alpha-vision-nginx.conf`).

## Nota

La documentación refleja el API estándar de XUI.ONE; el rebranding de Alpha Vision no cambia
acciones, parámetros ni respuestas (solo textos visibles y assets).
