<?php
/**
 * Festival op Wielen - opslag en inloggen voor het beheer.
 * Draait volledig op de eigen webspace: geen database en geen andere diensten.
 *
 *   ?do=status       is er al een wachtwoord, en ben ik ingelogd?
 *   ?do=instellen    eerste keer: installatiecode + nieuw wachtwoord
 *   ?do=inloggen / uitloggen / wachtwoord
 *   ?do=lezen        content.json
 *   ?do=foto         een foto opslaan in img/u/
 *   ?do=publiceren   content.json vervangen (de vorige versie wordt bewaard)
 *   ?do=versies / versie
 */
ini_set('display_errors', '0');
date_default_timezone_set('Europe/Amsterdam');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

const SLOT = "<?php exit; ?>\n";        // eerste regel: het bestand is via het web niet te lezen
const DAGEN = 30;                        // zo lang blijf je ingelogd
const VERSIES = 40;                      // zoveel vorige versies bewaren
const MAX_FOUT = 8;                      // foute pogingen per kwartier
define('SITE', dirname(__DIR__));
define('PRIVE', __DIR__ . '/prive');
define('INHOUD', SITE . '/content.json');

function klaar(array $a, int $code = 200): void {
    http_response_code($code);
    echo json_encode($a, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}
function fout(string $m, int $code = 400): void { klaar(['ok' => false, 'error' => $m], $code); }

/* ---------- bestanden ---------- */
function schrijf(string $pad, string $data): bool {     // eerst helemaal klaar, dan pas wisselen
    $tmp = $pad . '.' . bin2hex(random_bytes(4)) . '.tmp';
    if (@file_put_contents($tmp, $data) !== strlen($data)) { @unlink($tmp); return false; }
    @chmod($tmp, 0644);
    if (!@rename($tmp, $pad)) { @unlink($tmp); return false; }
    return true;
}
function leesPrive(string $naam): array {
    $t = @file_get_contents(PRIVE . '/' . $naam . '.php');
    if ($t === false || strpos($t, SLOT) !== 0) return [];
    $a = json_decode(substr($t, strlen(SLOT)), true);
    return is_array($a) ? $a : [];
}
function schrijfPrive(string $naam, array $a): bool {
    return schrijf(PRIVE . '/' . $naam . '.php', SLOT . json_encode($a, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
}

/* ---------- inloggen ---------- */
function handtekening(string $tot, array $cfg): string {
    // het wachtwoord telt mee: na een wijziging zijn oude sessies meteen ongeldig
    return hash_hmac('sha256', $tot . '|' . $cfg['wachtwoord'], $cfg['geheim']);
}
function zetCookie(string $waarde, int $tot): void {
    setcookie('fow_beheer', $waarde, [
        'expires' => $tot, 'path' => '/',   // de map op de webspace kan anders heten dan het webadres
        'secure' => strpos($_SERVER['HTTP_ORIGIN'] ?? '', 'https://') === 0,
        'httponly' => true, 'samesite' => 'Strict',
    ]);
}
function logIn(array $cfg): void {
    $tot = time() + DAGEN * 86400;
    zetCookie($tot . '.' . handtekening((string)$tot, $cfg), $tot);
}
function ingelogd(array $cfg): bool {
    if (empty($cfg['wachtwoord']) || empty($cfg['geheim'])) return false;
    $d = explode('.', (string)($_COOKIE['fow_beheer'] ?? ''), 2);
    return count($d) === 2 && ctype_digit($d[0]) && (int)$d[0] > time()
        && hash_equals(handtekening($d[0], $cfg), $d[1]);
}
/* Telt pogingen voordat het wachtwoord wordt gecontroleerd; $gelukt wist de teller. */
function poging(bool $gelukt = false): void {
    $ik = substr(hash('sha256', 'fow' . ($_SERVER['REMOTE_ADDR'] ?? '')), 0, 16);
    $slot = @fopen(PRIVE . '/pogingen.lock.php', 'c');
    if ($slot) flock($slot, LOCK_EX);
    $alle = array_filter(leesPrive('pogingen'), function ($p) { return is_array($p) && $p['t'] > time() - 900; });
    $n = $alle[$ik]['n'] ?? 0;
    if ($gelukt) unset($alle[$ik]);
    elseif ($n < MAX_FOUT) $alle[$ik] = ['n' => $n + 1, 't' => time()];
    schrijfPrive('pogingen', $alle);
    if ($slot) { flock($slot, LOCK_UN); fclose($slot); }
    if (!$gelukt && $n >= MAX_FOUT) fout('te vaak', 429);
}
function nieuwWachtwoord($w): string {
    if (!is_string($w) || strlen($w) < 10) fout('wachtwoord te kort');
    if (strlen($w) > 72) fout('wachtwoord te lang');
    return password_hash($w, PASSWORD_DEFAULT);
}

/* ---------- verzoek ---------- */
$do = (string)($_GET['do'] ?? '');
$cfg = leesPrive('instellingen');
$in = [];
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    // een andere website kan deze kop niet meesturen
    if (($_SERVER['HTTP_X_FOW'] ?? '') !== '1') fout('ongeldig verzoek', 403);
    $in = json_decode((string)file_get_contents('php://input'), true);
    if (!is_array($in)) fout('te groot of onleesbaar', 413);
} elseif (!in_array($do, ['status', 'lezen', 'versies', 'versie'], true)) {
    fout('alleen POST', 405);
}

if ($do === 'status') {
    $mist = [];
    foreach ([PRIVE, PRIVE . '/versies', SITE, SITE . '/img/u'] as $m) {
        if (!is_dir($m)) @mkdir($m, 0755, true);
        if (!is_writable($m)) $mist[] = ltrim(substr($m, strlen(SITE)), '/') ?: 'hoofdmap';
    }
    klaar(['ok' => true, 'ingesteld' => !empty($cfg['wachtwoord']), 'installeerbaar' => !empty($cfg['code']),
           'ingelogd' => ingelogd($cfg), 'mist' => $mist]);
}
if ($do === 'instellen') {
    if (!empty($cfg['wachtwoord']) || empty($cfg['code'])) fout('al ingesteld', 403);
    poging();
    $code = strtoupper((string)preg_replace('/[^a-z0-9]/i', '', (string)($in['code'] ?? '')));
    if (!password_verify($code, $cfg['code'])) fout('code onjuist', 401);
    $cfg = ['wachtwoord' => nieuwWachtwoord($in['wachtwoord'] ?? null), 'geheim' => bin2hex(random_bytes(32))];
    if (!schrijfPrive('instellingen', $cfg)) fout('opslaan mislukt', 500);
    poging(true); logIn($cfg); klaar(['ok' => true]);
}
if ($do === 'inloggen') {
    if (empty($cfg['wachtwoord'])) fout('nog niet ingesteld', 403);
    poging();
    if (!password_verify((string)($in['wachtwoord'] ?? ''), $cfg['wachtwoord'])) fout('wachtwoord onjuist', 401);
    poging(true); logIn($cfg); klaar(['ok' => true]);
}
if ($do === 'uitloggen') { zetCookie('', 1); klaar(['ok' => true]); }

/* ---------- vanaf hier alleen ingelogd ---------- */
if (!ingelogd($cfg)) fout('niet ingelogd', 401);

if ($do === 'wachtwoord') {
    poging();
    if (!password_verify((string)($in['oud'] ?? ''), $cfg['wachtwoord'])) fout('wachtwoord onjuist', 403);
    $cfg['wachtwoord'] = nieuwWachtwoord($in['nieuw'] ?? null);
    if (!schrijfPrive('instellingen', $cfg)) fout('opslaan mislukt', 500);
    poging(true); logIn($cfg); klaar(['ok' => true]);
}
if ($do === 'lezen') {
    $t = @file_get_contents(INHOUD);
    if ($t === false) fout('lezen mislukt', 500);
    klaar(['ok' => true, 'content' => $t]);
}
if ($do === 'foto') {
    $naam = (string)($in['naam'] ?? '');
    if (!preg_match('/^[a-z0-9][a-z0-9-]{0,80}\.(jpg|png)$/D', $naam, $m)) fout('ongeldige naam');
    $data = base64_decode((string)($in['base64'] ?? ''), true);
    if ($data === false || $data === '') fout('ongeldige foto');
    if (strlen($data) > 6000000) fout('te groot', 413);
    $info = @getimagesizefromstring($data);
    if (!$info || $info[2] !== ($m[1] === 'png' ? IMAGETYPE_PNG : IMAGETYPE_JPEG)) fout('geen geldige foto');
    $pad = SITE . '/img/u/' . $naam;
    if (file_exists($pad)) fout('bestaat al', 409);
    if (!schrijf($pad, $data)) fout('opslaan mislukt', 500);
    klaar(['ok' => true]);
}
if ($do === 'publiceren') {
    $t = (string)($in['content'] ?? '');
    if (strlen($t) > 400000) fout('te groot', 413);
    $nieuw = json_decode($t, true);
    $oudT = @file_get_contents(INHOUD);
    $oud = $oudT === false ? null : json_decode($oudT, true);
    if (!is_array($nieuw) || !is_array($nieuw['hero'] ?? null)) fout('ongeldige inhoud');
    foreach ((array)$oud as $k => $v) {             // elk onderdeel moet er nog zijn
        if (is_array($v) && !is_array($nieuw[$k] ?? null)) fout('onderdeel ontbreekt: ' . $k);
    }
    if ($oudT !== false) {                          // eerst de huidige versie veiligstellen
        $naam = date('Ymd-His') . '-' . bin2hex(random_bytes(2));
        if (!schrijf(PRIVE . '/versies/' . $naam . '.php', SLOT . $oudT)) fout('reservekopie mislukt', 500);
    }
    if (!schrijf(INHOUD, $t)) fout('opslaan mislukt', 500);
    $alle = glob(PRIVE . '/versies/*.php') ?: [];
    sort($alle);
    foreach (array_slice($alle, 0, max(0, count($alle) - VERSIES)) as $f) @unlink($f);
    klaar(['ok' => true]);
}
if ($do === 'versies') {
    $alle = glob(PRIVE . '/versies/*.php') ?: [];
    rsort($alle);
    $uit = [];
    foreach ($alle as $f) {
        $c = json_decode(substr((string)file_get_contents($f), strlen(SLOT)), true);
        $uit[] = ['id' => basename($f, '.php'), 'van' => $c['_bijgewerkt'] ?? null];
    }
    klaar(['ok' => true, 'versies' => $uit]);
}
if ($do === 'versie') {
    $id = (string)($_GET['id'] ?? '');
    if (!preg_match('/^\d{8}-\d{6}-[0-9a-f]{4}$/D', $id)) fout('onbekende versie', 404);
    $t = @file_get_contents(PRIVE . '/versies/' . $id . '.php');
    if ($t === false) fout('onbekende versie', 404);
    klaar(['ok' => true, 'content' => substr($t, strlen(SLOT))]);
}
fout('onbekend', 404);
