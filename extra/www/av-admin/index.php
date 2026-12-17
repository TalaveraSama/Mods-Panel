<?php
session_start();
define('AV_PASS', 'AlphaVision-2026!');
define('CFG', '/home/xui/www/config.json');
define('BAK', '/home/xui/www/.av-backups');
define('UPD', '/home/xui/www/updates');
$ok = !empty($_SESSION['av_ok']);
$msg = '';
if (($_POST['action'] ?? '') === 'login') {
    if (hash_equals(AV_PASS, (string)($_POST['pass'] ?? ''))) { $_SESSION['av_ok'] = 1; header('Location: ./'); exit; }
    $msg = 'Contraseña incorrecta';
}
if (($_POST['action'] ?? '') === 'logout') { session_destroy(); header('Location: ./'); exit; }
if ($ok && ($_POST['action'] ?? '') === 'save') {
    $new = (string)($_POST['json'] ?? '');
    $dec = json_decode($new, true);
    if (!is_array($dec)) { $msg = 'JSON inválido: no se guardó'; }
    else {
        @mkdir(BAK, 0775, true);
        if (is_file(CFG)) copy(CFG, BAK.'/config-'.date('Ymd-His').'.json');
        $tmp = CFG.'.tmp';
        file_put_contents($tmp, json_encode($dec, JSON_PRETTY_PRINT|JSON_UNESCAPED_SLASHES|JSON_UNESCAPED_UNICODE)."\n");
        rename($tmp, CFG);
        @chown(CFG, 'xui'); @chgrp(CFG, 'xui');
        $msg = 'Publicado. La app lo toma en su próximo arranque.';
    }
}
if ($ok && ($_POST['action'] ?? '') === 'restore') {
    $f = basename((string)($_POST['file'] ?? ''));
    if ($f && is_file(BAK.'/'.$f)) { copy(BAK.'/'.$f, CFG); $msg = 'Restaurado: '.$f; }
}
if ($ok && ($_POST['action'] ?? '') === 'apk' && !empty($_FILES['apk']['tmp_name'])) {
    $n = preg_replace('/[^A-Za-z0-9._-]/', '_', $_FILES['apk']['name']);
    if (move_uploaded_file($_FILES['apk']['tmp_name'], UPD.'/'.$n)) { @chown(UPD.'/'.$n, 'xui'); @chgrp(UPD.'/'.$n, 'xui'); $msg = 'APK subido: '.$n; }
    else { $msg = 'No se pudo subir el APK'; }
}
$cfg = is_file(CFG) ? file_get_contents(CFG) : "{\n}\n";
$baks = is_dir(BAK) ? array_reverse(array_values(array_diff(scandir(BAK), ['.','..']))) : [];
$apks = is_dir(UPD) ? array_values(array_diff(scandir(UPD), ['.','..'])) : [];
?><!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Alpha Vision · Config de la app</title>
<style>
body{font-family:system-ui,Segoe UI,Arial;background:#0D0B07;color:#f2e9dc;margin:0;padding:24px}
h1{color:#F0A732;font-size:20px;margin:0 0 4px}p.sub{color:#9c8f7d;margin:0 0 18px;font-size:13px}
.card{background:#161009;border:1px solid #2a2013;border-radius:10px;padding:16px;margin-bottom:16px}
textarea{width:100%;min-height:340px;background:#0D0B07;color:#e8ddcb;border:1px solid #3a2d1a;border-radius:8px;padding:10px;font:12px/1.5 ui-monospace,Consolas,monospace}
input[type=password],input[type=file]{background:#0D0B07;color:#e8ddcb;border:1px solid #3a2d1a;border-radius:8px;padding:10px}
button{background:#F0A732;color:#0D0B07;border:0;border-radius:8px;padding:10px 16px;font-weight:700;cursor:pointer}
button.alt{background:#2a2013;color:#e8ddcb}
.msg{background:#1d2a16;border:1px solid #3c6b2a;color:#c8f0a8;padding:10px;border-radius:8px;margin-bottom:12px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
small{color:#9c8f7d}
</style></head><body>
<h1>Alpha Vision · Config de la app</h1>
<p class="sub">Publica el <code>config.json</code> que descarga la app y los APK de actualización.</p>
<?php if($msg): ?><div class="msg"><?=htmlspecialchars($msg)?></div><?php endif; ?>
<?php if(!$ok): ?>
<div class="card"><form method="post"><input type="hidden" name="action" value="login">
<div class="row"><input type="password" name="pass" placeholder="Contraseña" autofocus>
<button>Entrar</button></div></form></div>
<?php else: ?>
<div class="card"><form method="post"><input type="hidden" name="action" value="save">
<textarea name="json" spellcheck="false"><?=htmlspecialchars($cfg)?></textarea>
<div class="row" style="margin-top:12px"><button>Guardar y publicar</button>
<small>Se valida el JSON y se guarda un respaldo antes de escribir.</small></div></form></div>
<div class="card"><form method="post" enctype="multipart/form-data" class="row">
<input type="hidden" name="action" value="apk"><input type="file" name="apk" accept=".apk">
<button class="alt">Subir APK</button></form>
<?php if($apks): ?><p><small>APK publicados: <?=implode(', ', array_map('htmlspecialchars', $apks))?></small></p><?php endif; ?></div>
<div class="card"><form method="post" class="row"><input type="hidden" name="action" value="restore">
<select name="file"><?php foreach($baks as $b): ?><option><?=htmlspecialchars($b)?></option><?php endforeach; ?></select>
<button class="alt">Restaurar respaldo</button></form>
<form method="post" style="margin-top:12px"><input type="hidden" name="action" value="logout"><button class="alt">Salir</button></form></div>
<?php endif; ?></body></html>
