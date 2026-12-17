<?php
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
function jout(array $d, int $c = 200): void { http_response_code($c); echo json_encode($d, JSON_UNESCAPED_SLASHES|JSON_UNESCAPED_UNICODE); exit; }
function req(string $k, string $d = ''): string { return trim((string)($_POST[$k] ?? $_GET[$k] ?? $d)); }

$db = null;
$credFile = '/home/xui/config/av-db.cred';
$cred = is_readable($credFile) ? trim((string) file_get_contents($credFile)) : '';
[$dbUser, $dbPass] = array_pad(explode(':', $cred, 2), 2, '');
if ($dbUser === '') { jout(['registered' => false, 'error' => 'db_not_configured'], 500); }
$cands = [
    ['mysql:unix_socket=/run/mysqld/mysqld.sock;dbname=xui;charset=utf8mb4', $dbUser, $dbPass],
    ['mysql:host=127.0.0.1;dbname=xui;charset=utf8mb4', $dbUser, $dbPass],
];
foreach ($cands as $c) {
    try { $db = new PDO($c[0], $c[1], $c[2], [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_TIMEOUT => 5]); break; }
    catch (Throwable $e) { $db = null; }
}
if (!$db) jout(['registered' => false, 'error' => 'db_unavailable'], 500);

try {
  $db->exec("CREATE TABLE IF NOT EXISTS `avcompat_devices` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `line_id` INT NOT NULL,
    `device_id` VARCHAR(190) NOT NULL,
    `device_name` VARCHAR(190) NULL,
    `platform` VARCHAR(64) NULL,
    `token` VARCHAR(80) NOT NULL,
    `status` TINYINT NOT NULL DEFAULT 1,
    `created_at` DATETIME NULL,
    `last_seen` DATETIME NULL,
    UNIQUE KEY `uniq_line_device` (`line_id`,`device_id`)
  ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;");
} catch (Throwable $e) {}

$action = strtolower(req('action','register_device'));
$user = req('username'); $pass = req('password');
$deviceId = req('device_id'); $deviceName = req('device_name', req('name','Android')); $platform = req('platform','android');

$st = $db->prepare('SELECT * FROM `lines` WHERE username = ? AND password = ? LIMIT 1');
$st->execute([$user,$pass]);
$line = $st->fetch(PDO::FETCH_ASSOC);
if (!$line) jout(['registered'=>false,'error'=>'invalid_credentials','code'=>'invalid_credentials'],403);
if ((int)($line['enabled'] ?? 1) !== 1) jout(['registered'=>false,'error'=>'account_inactive','code'=>'account_inactive'],403);
$exp = (int)($line['exp_date'] ?? 0);
if ($exp > 0 && $exp < time()) jout(['registered'=>false,'error'=>'expired','code'=>'expired'],403);
$lineId = (int)$line['id'];
$maxConn = (string)($line['max_connections'] ?? '1');

if ($action === 'unlink_device') {
    if ($deviceId === '') jout(['unlinked'=>false],400);
    $db->prepare('DELETE FROM `avcompat_devices` WHERE line_id=? AND device_id=?')->execute([$lineId,$deviceId]);
    jout(['unlinked'=>true]);
}
if ($action === 'heartbeat' || $action === 'device_heartbeat') {
    $token = req('device_token', req('token'));
    if ($token === '') $token = (string)($_SERVER['HTTP_X_DEVICE_TOKEN'] ?? '');
    $st = $db->prepare('SELECT id FROM `avcompat_devices` WHERE line_id=? AND (token=? OR device_id=?) LIMIT 1');
    $st->execute([$lineId,$token,$deviceId]);
    if ($row = $st->fetchColumn()) $db->prepare('UPDATE `avcompat_devices` SET last_seen=NOW() WHERE id=?')->execute([$row]);
    jout(['status'=>'active','exp_date'=>(string)($line['exp_date'] ?? ''),'server_time'=>time(),'max_connections'=>$maxConn,'device_token'=>$token]);
}
if ($action === 'device_status') {
    $token = req('device_token', req('token'));
    $st = $db->prepare('SELECT status FROM `avcompat_devices` WHERE line_id=? AND (token=? OR device_id=?) LIMIT 1');
    $st->execute([$lineId,$token,$deviceId]);
    $row = $st->fetch(PDO::FETCH_ASSOC);
    jout(['status'=>($row && (int)$row['status']===1)?'active':'inactive']);
}
if ($deviceId === '' || !preg_match('/^[A-Za-z0-9._:-]{8,190}$/', $deviceId)) jout(['registered'=>false,'error'=>'device_invalid','code'=>'device_invalid'],400);

$token = bin2hex(random_bytes(24));
$db->prepare('INSERT INTO `avcompat_devices` (line_id,device_id,device_name,platform,token,status,created_at,last_seen)
  VALUES (?,?,?,?,?,1,NOW(),NOW()) ON DUPLICATE KEY UPDATE device_name=VALUES(device_name),platform=VALUES(platform),token=VALUES(token),status=1,last_seen=NOW()')
  ->execute([$lineId,$deviceId,$deviceName,$platform,$token]);
$st = $db->prepare('SELECT token FROM `avcompat_devices` WHERE line_id=? AND device_id=? LIMIT 1');
$st->execute([$lineId,$deviceId]);
$saved = $st->fetchColumn() ?: $token;
jout(['registered'=>true,'device_token'=>$saved,'token_ttl_seconds'=>2592000,'server_time'=>time(),'device_id'=>$deviceId,'max_connections'=>$maxConn]);
