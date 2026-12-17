#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Alpha Vision Panel - constructor del rebranding
===============================================

Toma la fuente PHP decodificada de XUI.one 1.5.13 y los assets/endpoints
del XUI instalado y genera el arbol `alpha-vision/` listo para desplegar.

El motor de streaming (ffmpeg) y el de monitoreo NO se modifican: solo se
cambian textos visibles de marca y recursos graficos.

Uso (desde la raiz del repo):
    python tools/build_alpha_vision.py \
        --decoded source/xui-1.5.13-decoded \
        --runtime runtime \
        --out alpha-vision
"""
import argparse
import os
import re
import shutil
import sys

# Subdirectorios del runtime instalado que complementan lo decodificado
# (assets graficos, librerias JS, endpoints php no decodificados, idiomas...).
RUNTIME_DIRS = [
    "admin/assets",
    "player/css", "player/fonts", "player/img", "player/js", "player/libs",
    "reseller/assets",
    "includes/langs", "includes/python",
    "www/images", "www/stream", "www/admin", "www/index.html",
]

# --- Reglas de texto -------------------------------------------------------
# URLs visibles de XUI.one -> sitio de la marca.
# (license.xui.one y update.xui.one se dejan como estan: son el servidor de
#  licencias/actualizaciones que usa el codigo original.)
URL_RULES = [
    ("https://xui.one/billing/index.php?rp=/knowledgebase/3", "https://alphadigitalnic.xyz"),
    ("https://xui.one/billing/index.php?rp=/knowledgebase", "https://alphadigitalnic.xyz"),
    ("https://xui.one/billing/", "https://alphadigitalnic.xyz"),
    ("https://xui.one/report.php", "https://alphadigitalnic.xyz"),
]

TEXT_RULES = [
    ("XUI.one", "Alpha Vision"),
    ("XUI.ONE", "ALPHA VISION"),
]

# Palabras sueltas XUI que son marca visible (no identificadores).
#  - no precede: letra, numero, _, ., $, -
#  - no sigue: letra, numero, _, :, ., [, (, -
# Asi se respetan XUI::, XUI_HOME, XUI_VERSION, XUI[X], window.XUI,
# XUI.Listings, XUIProxy, XUIDelay, X-XUI-Prebuffer, class_exists('XUI')...
WORD_RULE = re.compile(r"(?<![A-Za-z0-9_.$\-])XUI(?![A-Za-z0-9_:\[(\-]|\.(?=[A-Za-z]))")

# Literales que deben quedar intactos (codigo).
PROTECT = [
    "class_exists('XUI')",
    'class_exists("XUI")',
    "class XUI",      # nombre de la clase principal (includes/xui.php, player/functions.php)
]


def is_plain_php(data: bytes) -> bool:
    """True si el archivo es PHP en texto plano (decodificado)."""
    head = data[:200].lstrip(b"\xef\xbb\xbf \t\r\n")
    if not head.startswith(b"<?php"):
        return False
    # un PHP ionCube empieza con basura binaria: debe decodificar como utf-8
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def rebrand_text(s: str) -> str:
    for a, b in URL_RULES:
        s = s.replace(a, b)
    for a, b in TEXT_RULES:
        s = s.replace(a, b)
    # proteger literales de codigo
    guards = {}
    for i, p in enumerate(PROTECT):
        tok = "\x00AVGUARD%d\x00" % i
        guards[tok] = p
        s = s.replace(p, tok)
    s = WORD_RULE.sub("Alpha Vision", s)
    for tok, p in guards.items():
        s = s.replace(tok, p)
    return s


def copy_runtime(runtime: str, out: str) -> int:
    """Copia assets del runtime sin pisar PHP decodificado."""
    copied = 0
    for rel in RUNTIME_DIRS:
        src = os.path.join(runtime, rel)
        if not os.path.exists(src):
            continue
        dst = os.path.join(out, rel)
        if os.path.isfile(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
            continue
        for dp, dn, fn in os.walk(src):
            r = os.path.relpath(dp, src)
            target_dir = os.path.join(dst) if r == "." else os.path.join(dst, r)
            os.makedirs(target_dir, exist_ok=True)
            for f in fn:
                sf = os.path.join(dp, f)
                tf = os.path.join(target_dir, f)
                # si ya existe un .php decodificado, no se pisa con el encoded
                if os.path.exists(tf) and f.lower().endswith(".php"):
                    continue
                shutil.copy2(sf, tf)
                copied += 1
    return copied


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--decoded", default="source/xui-1.5.13-decoded")
    ap.add_argument("--runtime", default="runtime")
    ap.add_argument("--out", default="alpha-vision")
    args = ap.parse_args()

    if not os.path.isdir(args.decoded):
        print("No existe el directorio decodificado:", args.decoded)
        return 1
    if os.path.isdir(args.out):
        shutil.rmtree(args.out)

    shutil.copytree(args.decoded, args.out)
    print("1) copiado decodificado:", args.decoded, "->", args.out)

    n = copy_runtime(args.runtime, args.out)
    print("2) assets runtime copiados:", n)

    changed_files = 0
    changed_hits = 0
    for dp, dn, fn in os.walk(args.out):
        for f in fn:
            if not f.lower().endswith((".php", ".html")):
                continue
            p = os.path.join(dp, f)
            try:
                data = open(p, "rb").read()
            except OSError:
                continue
            if not is_plain_php(data):
                continue  # archivo ionCube: se deja tal cual
            try:
                s = data.decode("utf-8")
            except UnicodeDecodeError:
                continue
            s2 = rebrand_text(s)
            if s2 != s:
                open(p, "wb").write(s2.encode("utf-8"))
                changed_files += 1
                changed_hits += sum(1 for a, b in TEXT_RULES if b in s2 and a in s) + 1
    print("3) rebrand PHP: %d archivos modificados" % changed_files)

    # 4) reparaciones de las etiquetas goto que el decodificador dejo perdidas
    import repair_decoded
    repair_decoded.repair(args.out)
    print("4) repair_decoded aplicado")

    # 5) extras propios de Alpha Vision (av-admin, device.php, config.json)
    extra = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "extra"))
    if os.path.isdir(extra):
        n = 0
        for dp, dn, fn in os.walk(extra):
            for f in fn:
                sf = os.path.join(dp, f)
                tf = os.path.join(args.out, os.path.relpath(sf, extra))
                os.makedirs(os.path.dirname(tf), exist_ok=True)
                shutil.copy2(sf, tf)
                n += 1
        print("5) extras Alpha Vision copiados:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
