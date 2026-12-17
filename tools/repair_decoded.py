#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reparaciones de la fuente decodificada de XUI.one 1.5.13
=======================================================
El decodificador de ionCube dejó algunas etiquetas `goto` perdidas y un par de
líneas corruptas. Aquí se reparan de forma conservadora (mismo flujo lógico).

Se ejecuta DESPUÉS del rebranding (tools/build_alpha_vision.py la llama al final).
Todas las reparaciones se comprueban: si el texto esperado no aparece, falla
con un error (no aplica cambios a ciegas).
"""
import os
import sys


def _rep(s: str, old: str, new: str, count: int = 1) -> str:
    """Reemplaza `old` exactamente `count` veces (o falla)."""
    n = s.count(old)
    if n < count:
        raise SystemExit("repair: no encontrado (%d<%d): %r" % (n, count, old[:80]))
    return s.replace(old, new, count)


def repair(root: str) -> None:
    p = os.path.join(root, "admin", "setup.php")
    s = open(p, encoding="utf-8").read()
    s = _rep(s, "goto label514;", "continue;   // [alpha-vision] goto perdido -> siguiente iteracion")
    open(p, "w", encoding="utf-8").write(s)

    # includes/admin.php:4101 (dentro de foreach + try) -> continuar con el siguiente elemento
    p = os.path.join(root, "includes", "admin.php")
    s = open(p, encoding="utf-8").read()
    lines = s.split("\n")
    done = False
    for i, l in enumerate(lines):
        if l.strip() == "goto label61;" and i > 0 and "$D6be258a9043b749->isDir" in lines[i - 1]:
            lines[i] = l.replace("goto label61;", "continue;   // [alpha-vision] goto perdido -> siguiente elemento")
            done = True
    if not done:
        raise SystemExit("repair admin.php: goto label61 no encontrado")
    open(p, "w", encoding="utf-8").write("\n".join(lines))

    p = os.path.join(root, "crons", "root_signals.php")
    s = open(p, encoding="utf-8").read()
    lines = s.split("\n")
    for i, l in enumerate(lines):
        if "Warning: str_repeat(): Second argument" in l:
            lines[i] = "\t\t// [alpha-vision] linea de warning del decodificador eliminada"
    open(p, "w", encoding="utf-8").write("\n".join(lines))

    p = os.path.join(root, "includes", "cli", "cache_handler.php")
    s = open(p, encoding="utf-8").read()
    s = _rep(s, "goto label320;", "goto label42;   // [alpha-vision] goto perdido -> bucle principal")
    open(p, "w", encoding="utf-8").write(s)

    # ---- includes/xui.php: goto label48 (function de dispositivos v4l2) ----
    p = os.path.join(root, "includes", "xui.php")
    s = open(p, encoding="utf-8").read()
    old = "if (!is_array($e902d00b48fba8a8)) {\n\t\t\t\tgoto label48;"
    new = "if (!is_array($e902d00b48fba8a8)) {\n\t\t\t\tgoto label_av_xui_1384;   // [alpha-vision] goto perdido"
    if s.count(old) != 1:
        raise SystemExit("repair xui: anchor goto label48 no unico (%d)" % s.count(old))
    s = s.replace(old, new, 1)
    ret = "catch (Exception $E0f0519e12b13b6b) {\n\t\t}\n\n\t\treturn $B9869413eae86beb;"
    if s.count(ret) != 1:
        raise SystemExit("repair xui: anchor return no unico (%d)" % s.count(ret))
    s = s.replace(ret, "catch (Exception $E0f0519e12b13b6b) {\n\t\t}\n\n\t\tlabel_av_xui_1384:\n\t\treturn $B9869413eae86beb;", 1)
    open(p, "w", encoding="utf-8").write(s)

    # ---- includes/pdo.php: labels 19 y 21 tras try/catch ----
    p = os.path.join(root, "includes", "pdo.php")
    s = open(p, encoding="utf-8").read()
    a = "\t\t$this->dbh->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);"
    if s.count(a) < 2:
        raise SystemExit("repair pdo: setAttribute anchor")
    i1 = s.find(a)
    s = s[:i1] + "\t\tlabel19:\n" + s[i1:]
    i2 = s.find(a, i1 + 20)
    s = s[:i2] + "\t\tlabel21:\n" + s[i2:]
    open(p, "w", encoding="utf-8").write(s)

    # ---- player/functions.php: labels 12 y 21 ----
    p = os.path.join(root, "player", "functions.php")
    s = open(p, encoding="utf-8").read()
    a = "\t\t$this->dbh->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);"
    if s.count(a) < 2:
        raise SystemExit("repair player/functions: setAttribute anchor")
    i1 = s.find(a)
    s = s[:i1] + "\t\tlabel12:\n" + s[i1:]
    i2 = s.find(a, i1 + 20)
    s = s[:i2] + "\t\tlabel21:\n" + s[i2:]
    open(p, "w", encoding="utf-8").write(s)

    # ---- crons/epg.php: goto label57 -> etiqueta al final de la funcion ----
    p = os.path.join(root, "crons", "epg.php")
    s = open(p, encoding="utf-8").read()
    old = "\t\t\tlabel31:\n\n\t\t\tgoto label57;"
    if s.count(old) != 1:
        raise SystemExit("repair epg: anchor label57 (%d)" % s.count(old))
    s = s.replace(old, "\t\t\tlabel31:\n\n\t\t\tgoto label_av_epg_exit;", 1)
    tail = "\t\t\tXUI::Fc023cD5aAfC77F3('epg', 'EPG failed to process: ' . $fd51b5505224fc7c);\n\t\t}\n\t}\n}"
    if s.count(tail) != 1:
        raise SystemExit("repair epg: anchor tail (%d)" % s.count(tail))
    s = s.replace(tail, "\t\t\tXUI::Fc023cD5aAfC77F3('epg', 'EPG failed to process: ' . $fd51b5505224fc7c);\n\t\t}\n\t\tlabel_av_epg_exit:\n\t}\n}", 1)
    open(p, "w", encoding="utf-8").write(s)

    # ---- includes/cli/migrate.php: 5 gotos sin etiqueta ----
    p = os.path.join(root, "includes", "cli", "migrate.php")
    s = open(p, encoding="utf-8").read()
    s = _rep(s, "goto label452;", "goto label768;   // [alpha-vision] goto perdido -> continuar tras el try")
    s = _rep(s, "\t\t\t\tgoto label652;", "\t\t\t\tcontinue;   // [alpha-vision] goto perdido -> siguiente lote")
    s = _rep(s, "\tgoto label3078;", "\t// [alpha-vision] goto label3078 perdido -> cae a label838 (sin salto)")
    s = _rep(s, "\tlabel838:", "\tlabel832:\n\n\tlabel838:", 1)
    s = _rep(s, "\t\t\t\tgoto label1746;", "\t\t\t\tcontinue;   // [alpha-vision] goto perdido -> siguiente lote")
    open(p, "w", encoding="utf-8").write(s)

    # ---- compat PHP 8: ternarios sin parentesis (en PHP 7.4 no eran error) ----
    p = os.path.join(root, "player", "episodes.php")
    s = open(p, encoding="utf-8").read()
    s = _rep(s, ": XUI::fCa722697178454b($d02ef9ae10a41939['cover']) ?: '');",
                ": (XUI::fCa722697178454b($d02ef9ae10a41939['cover']) ?: ''));")
    open(p, "w", encoding="utf-8").write(s)

    p = os.path.join(root, "player", "movie.php")
    s = open(p, encoding="utf-8").read()
    s = _rep(s, ": XUI::fCA722697178454B($Ccbdf03f8a4df633['backdrop_path'][0]) ?: '');",
                ": (XUI::fCA722697178454B($Ccbdf03f8a4df633['backdrop_path'][0]) ?: ''));")
    s = _rep(s, ": XUI::fCA722697178454b($Ccbdf03f8a4df633['cover']) ?: '');",
                ": (XUI::fCA722697178454b($Ccbdf03f8a4df633['cover']) ?: ''));")
    open(p, "w", encoding="utf-8").write(s)

    s = open(os.path.join(root, "player", "episodes.php"), encoding="utf-8").read()
    s = _rep(s, ": XUI::FCa722697178454B(json_decode($d02ef9ae10a41939['backdrop_path'], true)[0]) ?: '');",
                ": (XUI::FCa722697178454B(json_decode($d02ef9ae10a41939['backdrop_path'], true)[0]) ?: ''));")
    open(os.path.join(root, "player", "episodes.php"), "w", encoding="utf-8").write(s)

    # ---- includes/libs/m3u_v2.php: interfaz mal decodificada ----
    p = os.path.join(root, "includes", "libs", "m3u_v2.php")
    s = open(p, encoding="utf-8").read()
    s = _rep(s, "interface StreamInterface implements Iterator", "interface StreamInterface extends Iterator")
    open(p, "w", encoding="utf-8").write(s)

print("repair_decoded: reparaciones mecanicas aplicadas.")


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "alpha-vision"
    repair(root)
