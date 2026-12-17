# Verificación de sintaxis — reparación de la fuente decodificada

Herramientas: `php -l` con PHP 8.5 (local, XAMPP) y con el PHP 7.4.10 real de XUI.
Los ficheros ionCube (no texto) no se verifican.

## Antes / después

| Estado | Archivos con error |
|---|---|
| `source/xui-1.5.13-decoded` (original decodificado) | **12** |
| `alpha-vision` solo rebranding | **12** (los mismos, 0 nuevos) |
| `alpha-vision` + `tools/repair_decoded.py` | **4** |
| de esos 4, además compatibilidad PHP 8 (ternarios) | corregida en 2 archivos |

`tools/build_alpha_vision.py` aplica el rebranding y después llama a
`tools/repair_decoded.py` (las reparaciones se comprueban: si el ancla no existe, falla).

## Reparaciones aplicadas (etiquetas `goto` que el decodificador perdió)

| Archivo:línea | Problema original | Reparación |
|---|---|---|
| `admin/setup.php:453` | `goto label514` (etiqueta inexistente, dentro de `foreach`+`try`) | `continue;` (siguiente iteración) |
| `includes/admin.php:4101` | `goto label61` (etiqueta de otra función) | `continue;` (siguiente elemento del `foreach`) |
| `crons/epg.php:356` | `goto label57` (etiqueta de otra función) | nueva etiqueta `label_av_epg_exit:` al final de la función |
| `includes/cli/cache_handler.php:169` | `goto label320` inexistente | `goto label42;` → bucle principal del daemon |
| `includes/cli/migrate.php:238` | `goto label452` inexistente | `goto label768;` (continuar tras el `try`) |
| `includes/cli/migrate.php:438` | `goto label652` inexistente | `continue;` (siguiente lote) |
| `includes/cli/migrate.php:649,659` | `goto label832` inexistente | nueva etiqueta `label832:` tras el `catch` |
| `includes/cli/migrate.php:668` | `goto label3078` inexistente | eliminado (caía a `label838`) |
| `includes/cli/migrate.php:1337` | `goto label1746` inexistente | `continue;` (siguiente lote) |
| `includes/pdo.php:63,91` | `goto label19`, `goto label21` | etiquetas insertadas antes de `$this->dbh->setAttribute(...)` tras el `try/catch` |
| `player/functions.php:52,73` | `goto label12`, `goto label21` | mismas etiquetas en los `db_connect`/`db_explicit_connect` |
| `includes/xui.php:1384` | `goto label48` (duplicada en otra función) | `label_av_xui_1384:` antes del `return $B9869413eae86beb;` |
| `includes/libs/m3u_v2.php:696` | `interface StreamInterface implements Iterator` | `interface StreamInterface extends Iterator` |
| `crons/root_signals.php:577` | línea de warning de PHP incrustada (`Warning: str_repeat()… on line 1108`) | convertida en comentario |
| `player/episodes.php:190,282` · `player/movie.php:62,64` | ternario anidado sin paréntesis (error solo en PHP 8+) | paréntesis: `: (XUI::… ?: ''))` |

## Quedan 4 archivos que NO se pueden reparar mecánicamente

Todos con el mismo síntoma: `'goto' into loop or switch statement is disallowed`.

| Archivo | Línea | `goto` → etiqueta |
|---|---|---|
| `crons/root_signals.php` | 6 | `goto label1613` (etiqueta en línea 866, dentro de un bucle) |
| `includes/admin_api.php` | 5721 | `goto label422` (etiqueta dentro de un `switch` de `video_codec_gpu`) |
| `player/functions.php` | 1877 | `goto label314` (etiqueta en línea 2163, dentro de un bucle) |
| `reseller/dashboard.php` | 294 | `goto label258` (etiqueta dentro del `switch` de `action`) |

Son **flujo de control destruido por el decodificador** (saltos de entrada a bloques que en el
original eran diferentes: closures aplanadas, `while`/`switch` reestructurados). Repararlos exige
reconstruir a mano la lógica de esas funciones; no se ha hecho para no inventar comportamiento.

**Conclusión**: `alpha-vision/` está rebrandeado y ha pasado de 12 a 4 archivos con error de
sintaxis, pero **no se puede desplegar en producción tal cual** (`includes/admin_api.php` y el
core `includes/xui.php` son críticos). El panel productivo sigue con los `.php` ionCube
originales (funcionan) + assets/logos/tema Alpha Vision + `sub_filter` de nginx.

## Cómo reproducir

```bash
python tools/build_alpha_vision.py        # rebranding + repair_decoded
# y luego, para cada .php de texto plano:
php -l alpha-vision/<archivo>.php
```
