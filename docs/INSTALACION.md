# Instalación / despliegue

Referencia: XUI.one 1.5.13 en `/home/xui` · PHP 7.4.10 · servicio `xuione` · nginx XUI en
`/home/xui/bin/nginx/sbin/nginx` · BD MySQL `xui`.

## Estado actual del servidor (producción)

- `xuione.service` activo · panel en `https://tvadmin.alphadigitalnic.xyz/W9uBMKpr/`
- PHP **ionCube** original (el que funciona) + **assets Alpha Vision** (logo, bg, tema ámbar) ya aplicados.
- `www/config.json`, `www/av-admin/`, `www/device.php` añadidos.
- `custom.conf` de XUI con: `/config.json`, `/av-admin/`, `sub_filter` del puerto 443,
  título del login y textos de marca visibles.
- XC_VM detenido y deshabilitado.

## 1. Antes de tocar nada (backup)

```bash
# base de datos
mysqldump -u root -p xui > /root/rollback/xui-$(date +%Y%m%d-%H%M%S).sql

# panel (PHP, assets, configs)
tar czf /root/rollback/xui-$(date +%Y%m%d-%H%M%S).tar.gz -C /home/xui \
    admin includes player reseller crons www bin/nginx/conf/custom.conf

# nginx custom.conf
cp -a /home/xui/bin/nginx/conf/custom.conf \
      /home/xui/bin/nginx/conf/custom.conf.bak-$(date +%s)
```

## 2. Aplicar solo assets + extras (sin riesgo) — lo que está en producción

```bash
# logos / tema / fondo
cp -a alpha-vision/admin/assets/images/. /home/xui/admin/assets/images/
cp -a alpha-vision/admin/assets/css/.    /home/xui/admin/assets/css/
chown -R xui:xui /home/xui/admin/assets

# extras Alpha Vision
cp alpha-vision/www/config.json      /home/xui/www/config.json
cp alpha-vision/www/device.php       /home/xui/www/device.php
mkdir -p /home/xui/www/av-admin
cp alpha-vision/www/av-admin/index.php /home/xui/www/av-admin/index.php
chown -R xui:xui /home/xui/www
```

Snippet nginx: añadir el contenido de `install/alpha-vision-nginx.conf` a
`/home/xui/bin/nginx/conf/custom.conf` y:

```bash
/home/xui/bin/nginx/sbin/nginx -t && /home/xui/bin/nginx/sbin/nginx -s reload
```

Notas:

- `device.php` necesita conexión a la BD `xui`. En esta instalación usa PDO con
  `unix_socket=/run/mysqld/mysqld.sock` y el usuario `avx` (ver el archivo).
- `av-admin/index.php` tiene contraseña propia (`define('AV_PASS', …)`) y escribe el
  `config.json` + respaldos en `/home/xui/www/.av-backups/`.
- Los APK que anuncia `config.json` viven en `/home/xui/www/updates/`.

## 3. Desplegar el PHP rebrandeado (alpha-vision/) — solo tras corregir el lint

**Importante**: `alpha-vision/` tiene los mismos 12 errores de `php -l` que la fuente
decodificada original (ver `docs/LINT.md`); el núcleo `includes/xui.php` no arranca.
No sustituir el PHP de producción por éste sin corregir antes esos archivos.

Cuando estén corregidos, el despliegue sería:

```bash
systemctl stop xuione
# copiar los PHP rebrandeados conservando config/, content/, bin/, backups/, tmp/
rsync -a --exclude 'config' --exclude 'content' --exclude 'backups' --exclude 'tmp' \
      --exclude 'bin' --exclude 'license' alpha-vision/ /home/xui/
chown -R xui:xui /home/xui/admin /home/xui/includes /home/xui/player /home/xui/reseller /home/xui/crons /home/xui/www
systemctl start xuione
```

Y verificar: login 200 + `player_api.php` 200 con `"port":"443"` + un canal con segmentos.

## 4. Rollback

```bash
systemctl stop xuione
tar xzf /root/rollback/xui-<fecha>.tar.gz -C /home/xui
chown -R xui:xui /home/xui/{admin,includes,player,reseller,crons,www}
cp -a /home/xui/bin/nginx/conf/custom.conf.bak-<ts> /home/xui/bin/nginx/conf/custom.conf
/home/xui/bin/nginx/sbin/nginx -t && /home/xui/bin/nginx/sbin/nginx -s reload
systemctl start xuione
```

## 5. Verificación rápida

```bash
systemctl is-active xuione
curl -sk https://tvadmin.alphadigitalnic.xyz/W9uBMKpr/login | head -c 200   # <title>Alpha Vision · Login
curl -s  https://tvadmin.alphadigitalnic.xyz/player_api.php?username=ruben&password=ruben2026
#   -> "port":"443"
curl -s  -A AlphaVision-Player https://novatvpanel.yaxun.xyz/config.json | head
curl -s  -o /dev/null -w '%{http_code}\n' https://live-stream.alphadigitalnic.xyz/updates/Alpha-Vision-2.0.2-universal.apk
```
