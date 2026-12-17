#!/usr/bin/env bash
# =====================================================================
#  Alpha Vision Panel · instalador desde GitHub
#  https://github.com/TalaveraSama/Mods-Panel
# =====================================================================
#  Uso (un comando):
#    curl -fsSL https://raw.githubusercontent.com/TalaveraSama/Mods-Panel/main/install.sh | sudo bash -s -- branding
#
#  Modos:
#    branding  (por defecto)  Aplica el tema/logos Alpha Vision, av-admin,
#                             device.php y config.json sobre un XUI.one 1.5.13
#                             ya instalado (normalmente en /home/xui).
#    full                     Despliega la fuente PHP rebrandeada (alpha-vision/).
#                             Hace preflight php -l: si hay errores de sintaxis
#                             (hoy quedan 4 heredados del decodificador) ABORTA.
#    check                    Solo muestra el estado de la instalación.
#
#  Variables opcionales:
#    XUI_HOME=/home/xui       ruta de XUI
#    AV_DB_USER=… AV_DB_PASS=…  credenciales MySQL para www/device.php
#                                 (se guardan en $XUI_HOME/config/av-db.cred, 600)
#    AV_REPO / AV_BRANCH      por defecto TalaveraSama/Mods-Panel · main
# =====================================================================
set -euo pipefail

REPO="${AV_REPO:-TalaveraSama/Mods-Panel}"
BRANCH="${AV_BRANCH:-main}"
XUI_HOME="${XUI_HOME:-/home/xui}"
MODE="${1:-branding}"
TS="$(date +%Y%m%d-%H%M%S)"
ROLLBACK="/root/rollback"

c()   { printf '\033[1;33m%s\033[0m\n' "$*"; }
ok()  { printf '  \033[1;32m✓\033[0m %s\n' "$*"; }
die() { printf '  \033[1;31m✗ %s\033[0m\n' "$*" >&2; exit 1; }

need_root() { [ "$(id -u)" = "0" ] || die "Ejecuta como root (sudo)."; }

check_xui() {
  [ -d "$XUI_HOME/admin" ] && [ -f "$XUI_HOME/www/player_api.php" ] && [ -x "$XUI_HOME/bin/php/bin/php" ] \
    || die "No encuentro XUI.one 1.5.13 en $XUI_HOME (usa XUI_HOME=...)."
  ok "XUI detectado en $XUI_HOME"
}

download_repo() {
  c "1) Descargando Alpha Vision Panel desde GitHub ($REPO@$BRANCH)"
  TMP="$(mktemp -d /tmp/av-install.XXXXXX)"
  trap 'rm -rf "$TMP"' EXIT
  curl -fsSL "https://codeload.github.com/$REPO/tar.gz/refs/heads/$BRANCH" \
    | tar -xz -C "$TMP"
  SRC="$(find "$TMP" -maxdepth 1 -mindepth 1 -type d | head -n 1)"
  [ -d "$SRC/alpha-vision" ] || die "El tarball no contiene alpha-vision/."
  ok "Descargado en $SRC"
}

backup() {
  c "2) Respaldo"
  mkdir -p "$ROLLBACK"
  local files=()
  for f in admin/assets bin/nginx/conf/custom.conf www/config.json www/device.php www/av-admin; do
    [ -e "$XUI_HOME/$f" ] && files+=("$f")
  done
  local arch="$ROLLBACK/xui-pre-alpha-vision-$TS.tar.gz"
  tar -czf "$arch" -C "$XUI_HOME" "${files[@]}"
  ok "Respaldo: $arch ($(du -h "$arch" | cut -f1))"
  echo "  (Opcional) respaldo BD: mysqldump -u root -p xui > $ROLLBACK/xui-$TS.sql"
}

apply_branding() {
  c "3) Aplicando branding Alpha Vision (assets + extras)"
  cp -a "$SRC/alpha-vision/admin/assets/." "$XUI_HOME/admin/assets/"
  ok "Logos, favicon, fondos y tema ámbar (#F0A732) copiados a admin/assets"

  mkdir -p "$XUI_HOME/www/av-admin"
  cp -a "$SRC/alpha-vision/www/av-admin/index.php" "$XUI_HOME/www/av-admin/index.php"
  cp -a "$SRC/alpha-vision/www/device.php" "$XUI_HOME/www/device.php"
  cp -a "$SRC/alpha-vision/www/config.json" "$XUI_HOME/www/config.json"
  ok "www/av-admin/index.php, www/device.php, www/config.json"

  if id -u xui >/dev/null 2>&1; then
    chown -R xui:xui "$XUI_HOME/admin/assets" "$XUI_HOME/www/av-admin" \
                     "$XUI_HOME/www/device.php" "$XUI_HOME/www/config.json"
  fi

  if [ -n "${AV_DB_USER:-}" ]; then
    printf '%s:%s' "$AV_DB_USER" "${AV_DB_PASS:-}" > "$XUI_HOME/config/av-db.cred"
    chmod 600 "$XUI_HOME/config/av-db.cred"
    id -u xui >/dev/null 2>&1 && chown xui:xui "$XUI_HOME/config/av-db.cred"
    ok "Credenciales BD guardadas en config/av-db.cred (device.php)"
  else
    echo "  ⚠ device.php necesita $XUI_HOME/config/av-db.cred con 'usuario:clave'."
    echo "    Vuelve a ejecutar con: AV_DB_USER=xxx AV_DB_PASS=yyy sudo -E bash install.sh branding"
  fi

  c "4) nginx (custom.conf)"
  local cnf="$XUI_HOME/bin/nginx/conf/custom.conf"
  if grep -q 'location = /config.json' "$cnf" 2>/dev/null; then
    ok "custom.conf ya tiene los locations de Alpha Vision (no se duplican)"
  else
    [ -f "$cnf" ] || touch "$cnf"
    cp -a "$cnf" "$cnf.bak-av-$TS"
    {
      echo ""
      echo "# ==== Alpha Vision · instalado por install.sh $TS ===="
      sed "s#/home/xui#$XUI_HOME#g" "$SRC/install/alpha-vision-nginx.conf"
    } >> "$cnf"
    "$XUI_HOME/bin/nginx/sbin/nginx" -t
    "$XUI_HOME/bin/nginx/sbin/nginx" -s reload
    ok "Snippet Alpha Vision añadido a custom.conf + nginx recargado"
  fi

  c "5) Verificación"
  "$XUI_HOME/bin/nginx/sbin/nginx" -t >/dev/null 2>&1 && ok "nginx -t OK" || die "nginx -t falló"
  [ -f "$XUI_HOME/www/config.json" ] && ok "config.json presente"
  [ -f "$XUI_HOME/www/av-admin/index.php" ] && ok "av-admin presente"
  [ -f "$XUI_HOME/www/device.php" ] && ok "device.php presente"
  echo "  Panel:   https://<tu-dominio>/<access-code>/"
  echo "  Editor:  https://<tu-dominio>/av-admin/  (pass por defecto: AlphaVision-2026!)"
}

apply_full() {
  c "3) Preflight: php -l de la fuente rebrandeada"
  local php="$XUI_HOME/bin/php/bin/php"
  local bad=0
  while IFS= read -r f; do
    head -c 5 "$f" | grep -q '<?php' || continue
    if ! "$php" -l "$f" >/dev/null 2>&1; then
      echo "  ✗ $f"
      bad=$((bad+1))
    fi
  done < <(find "$SRC/alpha-vision" -type f -name '*.php')
  if [ "$bad" -gt 0 ]; then
    die "$bad archivo(s) con error de sintaxis (heredados del decodificador). No se despliega 'full'. Usa 'branding'."
  fi
  ok "php -l sin errores"
  c "4) Desplegando alpha-vision/ sobre $XUI_HOME"
  systemctl stop xuione 2>/dev/null || true
  cp -a "$SRC/alpha-vision/." "$XUI_HOME/"
  for d in admin includes player reseller crons www; do
    [ -d "$XUI_HOME/$d" ] && chown -R xui:xui "$XUI_HOME/$d" 2>/dev/null || true
  done
  chmod 644 "$XUI_HOME/www/config.json" 2>/dev/null || true
  systemctl start xuione 2>/dev/null || true
  ok "Desplegado. Verifica el login y player_api."
}

do_check() {
  c "Estado de la instalación"
  systemctl is-active xuione 2>/dev/null && ok "xuione activo" || echo "  xuione no activo"
  [ -f "$XUI_HOME/www/config.json" ] && ok "config.json" || echo "  falta config.json"
  [ -f "$XUI_HOME/www/device.php" ] && ok "device.php" || echo "  falta device.php"
  [ -f "$XUI_HOME/www/av-admin/index.php" ] && ok "av-admin" || echo "  falta av-admin"
  "$XUI_HOME/bin/nginx/sbin/nginx" -t >/dev/null 2>&1 && ok "nginx -t" || echo "  nginx -t falla"
  echo "  PHP: $("$XUI_HOME/bin/php/bin/php" -v 2>/dev/null | head -n 1)"
}

case "$MODE" in
  -h|--help|help) sed -n '2,30p' "$0"; exit 0 ;;
  branding) need_root; check_xui; download_repo; backup; apply_branding ;;
  full)     need_root; check_xui; download_repo; backup; apply_full ;;
  check)    check_xui; do_check ;;
  *) die "Modo desconocido: $MODE (usa branding | full | check)" ;;
esac
