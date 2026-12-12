<?php
declare(strict_types=1);

header('Content-Type: application/json; charset=UTF-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
const SUPPORT = 'support@irfandossani.com';
const STORE_ORIGIN = 'https://digitalproducts.irfandossani.com';

function reply(int $status, string $message, bool $ready = false): never {
    http_response_code($status);
    echo json_encode(['ok' => $status === 200, 'ready' => $ready, 'message' => $message], JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE);
    exit;
}
function input(string $field): string {
    $v = $_POST[$field] ?? '';
    return is_string($v) ? trim($v) : '';
}

$localConfig = dirname(__DIR__, 2) . '/swipewire-mail.php';
$config = is_readable($localConfig) ? require $localConfig : [];
$ready = is_array($config) && ($config['enabled'] ?? false) === true && function_exists('mail')
    && is_string($config['rate_file'] ?? null)
    && str_starts_with($config['rate_file'], '/')
    && is_dir(dirname($config['rate_file'])) && is_writable(dirname($config['rate_file']));
$method = $_SERVER['REQUEST_METHOD'] ?? '';
if ($method === 'GET') reply(200, '', $ready);
if ($method !== 'POST') { header('Allow: GET, POST'); reply(405, 'Use the contact page.'); }
if (($_SERVER['HTTP_ORIGIN'] ?? '') !== STORE_ORIGIN) reply(403, 'Open the contact page and try again.');
if ((int) ($_SERVER['CONTENT_LENGTH'] ?? 0) > 14500) reply(413, 'Your message is too long.');

$name = input('name'); $email = input('email'); $msg = input('message'); $topic = input('topic');
if (input('website') !== '') reply(400, 'Please leave the hidden field blank.');
if ($name === '' || strlen($name) > 480 || $msg === '' || strlen($msg) > 10400 || strlen($topic) > 400
    || !preg_match('//u', $name . $msg . $topic) || strlen($email) > 254
    || preg_match('/[\x00-\x20\x7f]/', $email) || !filter_var($email, FILTER_VALIDATE_EMAIL))
    reply(422, 'Enter your name, a valid email address, and a shorter message.');
if (!$ready) reply(503, 'Please email support@irfandossani.com directly.');

$state = @fopen($config['rate_file'], 'c+');
if (!$state || !flock($state, LOCK_EX)) reply(503, 'Please email support directly.');
$last = json_decode(stream_get_contents($state, 65536) ?: '{}', true);
$time = time(); $active = []; $total = 0;
foreach (is_array($last) ? $last : [] as $key => $attempts) {
    if (!is_array($attempts)) continue;
    $recent = array_values(array_filter($attempts, static fn($s) => is_int($s) && $s > $time - 900 && $s <= $time));
    if ($recent) { $active[$key] = $recent; $total += count($recent); }
}
$key = hash('sha256', $_SERVER['REMOTE_ADDR'] ?? 'unknown');
if (count($active[$key] ?? []) >= 3 || $total >= 30) {
    fclose($state);
    header('Retry-After: 900');
    reply(429, 'Please wait a few minutes or email support directly.');
}
$active[$key][] = $time;
rewind($state);
$bytes = json_encode($active, JSON_THROW_ON_ERROR);
if (!ftruncate($state, 0) || fwrite($state, $bytes) !== strlen($bytes) || !fflush($state)) {
    fclose($state);
    reply(503, 'Please email support directly.');
}
fclose($state);
$body = "Name: " . preg_replace('/[\r\n]+/', ' ', $name) . "\nEmail: $email\nTopic: " . preg_replace('/[\r\n]+/', ' ', $topic) . "\n\n$msg\n";
$headers = ['From' => 'Swipewire Designs <' . SUPPORT . '>', 'Reply-To' => $email, 'Content-Type' => 'text/plain; charset=UTF-8'];
if (!@mail(SUPPORT, 'Swipewire Designs website enquiry', $body, $headers))
    reply(503, 'The web form could not send. Please email support@irfandossani.com directly.');
reply(200, 'Thanks. Your message was submitted.');
