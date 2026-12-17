# Instalación / despliegue

Referencia: XUI.one 1.5.13 en `/home/xui` · PHP 7.4.10 · servicio `xuione` · nginx XUI en
`/home/xui/bin/nginx/sbin/nginx` · BD MySQL `xui`.

## Instalador desde GitHub (recomendado)

Un comando, en el servidor y como root:

```bash
curl -fsSL https://raw.githubusercontent.com/TalaveraSama/Mods-Panel/main/install.sh | sudo bash -s -- branding
```

Hace todo solo: descarga el repo (`codeload.github.com`), **respalda** en
`/root/rollback/xui-pre-alpha-vision-<fecha>.tar.gz` (admin/assets, custom.conf,
www/config.json, device.php, av-admin), copia logos/tema/av-admin/device.php/config.json,
añade el snippet nginx si no está y recarga nginx. Después verifica.

### Modos

| Modo | Qué hace |
|---|---|
| `branding` (por defecto) | Tema + logos Alpha Vision, `/av-admin/`, `device.php`, `config.json` y nginx. **Seguro sobre producción.** |
| `full` | Despliega la fuente PHP rebrandeada `alpha-vision/`. Antes corre `php -l`: **hoy se niega** (quedan 4 archivos con error heredado del decodificador). |
| `check` | Muestra el estado (servicio, config.json, device.php, av-admin, nginx -t). |

### Variables

```bash
# opcional: otra ruta / otra rama
XUI_HOME=/home/xui AV_REPO=TalaveraSama/Mods-Panel AV_BRANCH=main

# opcional: credenciales MySQL para device.php (crea config/av-db.cred, chmod 600)
AV_DB_USER=usuario AV_DB_PASS=clave \
  curl -fsSL https://raw.githubusercontent.com/TalaveraSama/Mods-Panel/main/install.sh \
  | sudo -E bash -s -- branding
```

Sin `AV_DB_USER`, `device.php` responde `db_not_configured` hasta crear a mano
`/home/xui/config/av-db.cred` con `usuario:clave`.

### Sin pipe (por si prefieres revisarlo antes)

```bash
curl -fsSLo /tmp/av-install.sh https://raw.githubusercontent.com/TalaveraSama/Mods-Panel/main/install.sh
sudo bash /tmp/av-install.sh branding
```

> Nota: el repo es público y su historial contiene una credencial de BD antigua usada en
> `device.php` (usuario `avx`). **Rótala** (o borra ese usuario) si aún existe; la versión
> actual del archivo ya lee las credenciales de `config/av-db.cred`, no las lleva dentro.

## Instalación manual (equivalente paso a paso)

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
