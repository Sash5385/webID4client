# Озвучує фрази інспектора (Google Cloud Text-to-Speech, українська) у voice/<hash>.mp3 + index.json.
# Запуск у CI (workflow «Голос інспектора»): ключ сервісного акаунта — у змінній GCP_SA (секрет FIREBASE_SERVICE_ACCOUNT).
import json, os, sys, base64, urllib.request
from google.oauth2 import service_account
from google.auth.transport.requests import Request

def fnv(t):  # FNV-1a 32 по UTF-16 — так само, як у тренажері (VoH_)
    h = 0x811c9dc5
    for ch in t.encode('utf-16-le').decode('utf-16-le'):
        for cu in ([ord(ch)] if ord(ch) < 0x10000 else [0xD800 + ((ord(ch) - 0x10000) >> 10), 0xDC00 + ((ord(ch) - 0x10000) & 0x3FF)]):
            h ^= cu; h = (h * 0x01000193) & 0xffffffff
    return '%08x' % h

info = json.loads(os.environ['GCP_SA'])
cr = service_account.Credentials.from_service_account_info(info, scopes=['https://www.googleapis.com/auth/cloud-platform'])
cr.refresh(Request())
proj = info.get('project_id', '')
H = {'Authorization': 'Bearer ' + cr.token, 'x-goog-user-project': proj, 'Content-Type': 'application/json; charset=utf-8'}

def call(url, body=None):
    rq = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers=H, method='POST' if body is not None else 'GET')
    try:
        return json.load(urllib.request.urlopen(rq, timeout=60))
    except urllib.error.HTTPError as e:
        print('HTTP', e.code, e.read().decode()[:800]); sys.exit(1)

vs = call('https://texttospeech.googleapis.com/v1/voices?languageCode=uk-UA').get('voices', [])
for v in vs: print('voice', v['name'], v.get('ssmlGender'))
pick = os.environ.get('TTS_VOICE') if any(v['name'] == os.environ.get('TTS_VOICE') for v in vs) else None
for pref in ([] if pick else ('Chirp3-HD', 'Chirp-HD', 'Neural2', 'Wavenet', 'Standard')):
    c = [v for v in vs if pref in v['name']]
    m = [v for v in c if v.get('ssmlGender') == 'MALE']
    if m or c: pick = (m or c)[0]['name']; break
if not pick: print('немає українських голосів'); sys.exit(1)
print('PICK', pick)
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
ph = json.load(open(sys.argv[1], encoding='utf8')); idx = {}
for t in ph:
    t = t.strip(); h = fnv(t)
    r = call('https://texttospeech.googleapis.com/v1/text:synthesize', {'input': {'text': t}, 'voice': {'languageCode': 'uk-UA', 'name': pick}, 'audioConfig': {'audioEncoding': 'MP3', 'speakingRate': 1.0, 'sampleRateHertz': 24000}})
    open(os.path.join(out, h + '.mp3'), 'wb').write(base64.b64decode(r['audioContent'])); idx[h] = t
json.dump({'voice': pick, 'clips': idx}, open(os.path.join(out, 'index.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('done', len(idx))
