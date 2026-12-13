"""Oku uygulaması için namaz vakti yedeği.
ezanvakti.emushaf.net (Diyanet İşleri Başkanlığı vakitleri) servisinden Türkiye'deki
tüm il ve ilçelerin önümüzdeki ~30 günlük vakitlerini alır, sade biçimde kaydeder.
Uygulama asıl servise ulaşamazsa vakitleri buradan okur.
Çıktı:
  vakitler/liste/sehirler.json          -> servisin /sehirler/2 cevabı
  vakitler/liste/ilceler_<SehirID>.json -> servisin /ilceler/<id> cevabı
  vakitler/<IlceID>.json                -> {"g":[["14.12.2026","06:52","08:22","13:05","15:27","17:39","19:03"],...]}
"""
import json, os, time, urllib.request
B = "https://ezanvakti.emushaf.net"
OUT = "vakitler"
os.makedirs(OUT + "/liste", exist_ok=True)

def get(path, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(B + path, headers={"User-Agent": "Oku-vakit-yedek/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            print("hata", path, e)
            time.sleep(5 * (i + 1))
    return None

def save(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

S = get("/sehirler/2")
if not S:
    raise SystemExit("şehir listesi alınamadı")
save(OUT + "/liste/sehirler.json", S)
ok = bad = 0
for sh in S:
    sid = sh["SehirID"]
    I = get("/ilceler/%s" % sid)
    time.sleep(0.6)
    if not I:
        bad += 1
        continue
    save(OUT + "/liste/ilceler_%s.json" % sid, I)
    for il in I:
        iid = il["IlceID"]
        V = get("/vakitler/%s" % iid)
        time.sleep(0.6)
        if not V:
            bad += 1
            continue
        g = [[v.get("MiladiTarihKisa"), v.get("Imsak"), v.get("Gunes"), v.get("Ogle"),
              v.get("Ikindi"), v.get("Aksam"), v.get("Yatsi")] for v in V if v.get("MiladiTarihKisa")]
        if g:
            save("%s/%s.json" % (OUT, iid), {"g": g})
            ok += 1
print("tamam", ok, "ilçe; alınamayan", bad)
if ok < 100:
    raise SystemExit("çok az ilçe alındı, servis sorunlu olabilir")
