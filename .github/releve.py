# Relève des annonces chiffrées de l'appli terrain (canal public, contenu illisible sans la clé du bureau)
# et ajout au registre permanent registre.json. Lancé toutes les 15 min par GitHub Actions.
import json, time, urllib.request
TOPIC = 'kalit-reg-3fab705e9d1e3f1fc64d'
FICHIER = 'registre.json'
try:
    reg = json.load(open(FICHIER, encoding='utf-8'))
except Exception:
    reg = {'v': 1, 'garde': 0, 'envois': []}
ids = {e['id'] for e in reg['envois']}
req = urllib.request.Request('https://ntfy.sh/' + TOPIC + '/json?poll=1&since=all', headers={'User-Agent': 'registre-terrain'})
texte = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')
neufs = 0
for ligne in texte.splitlines():
    try:
        m = json.loads(ligne)
    except Exception:
        continue
    msg = m.get('message', '')
    if m.get('event') != 'message' or m.get('id') in ids or not msg.startswith('KR1.') or len(msg) > 4000:
        continue
    reg['envois'].append({'id': m['id'], 'time': m['time'], 'm': msg})
    ids.add(m['id'])
    neufs += 1
reg['envois'] = sorted(reg['envois'], key=lambda e: e['time'])[-3000:]
# écriture si nouveaux envois, ou une fois par mois pour garder la relève automatique active
if neufs or time.time() - reg.get('garde', 0) > 30 * 86400:
    reg['garde'] = int(time.time())
    json.dump(reg, open(FICHIER, 'w', encoding='utf-8'), separators=(',', ':'))
print(neufs, 'nouvel(s) envoi(s) ;', len(reg['envois']), 'au registre')
