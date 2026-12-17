# Verificación de sintaxis (php -l) — XUI PHP 7.4.10

Validado en el VPS con el binario real de XUI: `/home/xui/bin/php/bin/php -l`.

```
source/xui-1.5.13-decoded   12 archivos con error
alpha-vision                12 archivos con error
diff                        (vacío)  →  el rebranding NO añade errores
```

## Errores heredados de la decodificación (ya están en la fuente original)

| Archivo | Error |
|---|---|
| `admin/setup.php:453` | `'goto' to undefined label 'label514'` |
| `crons/epg.php:356` | `'goto' to undefined label 'label57'` |
| `crons/root_signals.php:577` | `syntax error, unexpected ':'` (línea de warning incrustada por el decodificador) |
| `includes/admin_api.php:5721` | `'goto' into loop or switch statement is disallowed` |
| `includes/admin.php:4101` | `'goto' to undefined label 'label61'` |
| `includes/cli/cache_handler.php:169` | `'goto' to undefined label 'label320'` |
| `includes/cli/migrate.php:238` | `'goto' to undefined label 'label452'` |
| `includes/libs/m3u_v2.php:696` | `syntax error, unexpected 'implements'` |
| `includes/pdo.php:63` | `'goto' to undefined label 'label19'` |
| `includes/xui.php:1384` | `'goto' to undefined label 'label48'` |
| `player/functions.php:52` | `'goto' to undefined label 'label12'` |
| `reseller/dashboard.php:294` | `'goto' into loop or switch statement is disallowed` |

Estos errores provienen del **proceso de decodificación ionCube** (etiquetas `goto` perdidas y
restos de warnings), no del rebranding. Por eso:

- `alpha-vision/` sirve como **fuente de referencia rebrandeada** y para revisar el código.
- **No se puede desplegar tal cual** sobre producción: `includes/xui.php` (el núcleo que arma
  los argumentos de FFmpeg) no pasa `php -l`.
- El panel productivo sigue corriendo los `.php` originales ionCube (funcionan) con los
  **assets** Alpha Vision (logos, `bg.png`, tema ámbar `#F0A732`) ya aplicados.

## Errores que el rebranding SÍ introdujo durante el desarrollo (corregidos)

| Archivo | Error | Corrección |
|---|---|---|
| `includes/xui.php:4`, `player/functions.php:325` | `class XUI` → `class Alpha Vision` (syntax error) | `class XUI` añadido a la lista `PROTECT` del script |
| textos `…to XUI. Please…` | no se convertían (lookahead excluía punto) | lookahead afinado: `XUI.` seguido de letra se protege solo si es `.Listings` etc. |

## Cómo reproducir el lint

```bash
cd /tmp && tar xzf av-lint.tgz
/home/xui/bin/php/bin/php -l <archivo.php>
```
