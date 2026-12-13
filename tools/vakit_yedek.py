"""Oku uygulaması için namaz vakti yedeği.
ezanvakti.emushaf.net (Diyanet İşleri Başkanlığı vakitleri) servisinden Türkiye'deki
tüm il ve ilçelerin önümüzdeki ~30 günlük vakitlerini alır, sade biçimde kaydeder.
Uygulama asıl servise ulaşamazsa vakitleri buradan okur.
Çıktı:
  vakitler/liste/sehirler.json          -> servisin /sehirler/2 cevabı
  vakitler/liste/ilceler_<SehirID>.json -> servisin /ilceler/<id> cevabı
  vakitler/<IlceID>.json                -> {"g":[["14.12.2026","06:52","08:22","13:05","15:27","17:39","19:03"],...]}
  vakitler/tum.json                     -> hepsi tek dosyada (telefon ayda bir bunu indirir):
     {"ay":"2026-12","sehirler":[[SehirID,"ADI"],...],"ilceler":{SehirID:[[IlceID,"ADI"],...]},
      "v":{IlceID:["01.12.2026",[[imsak,gunes,ogle,ikindi,aksam,yatsi dakika],...]]}}
"""
import json, os, time, urllib.request, datetime
B = os.environ.get("VAKIT_B", "https://ezanvakti.emushaf.net")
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
TUM = {"ay": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).strftime("%Y-%m"), "sehirler": [[x["SehirID"], x["SehirAdi"]] for x in S], "ilceler": {}, "v": {}}
for sh in S:
    sid = sh["SehirID"]
    I = get("/ilceler/%s" % sid)
    time.sleep(0.6)
    if not I:
        bad += 1
        continue
    save(OUT + "/liste/ilceler_%s.json" % sid, I)
    TUM["ilceler"][str(sid)] = [[x["IlceID"], x["IlceAdi"]] for x in I]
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
            dk = lambda t: int(t[:2]) * 60 + int(t[3:5])
            try:
                TUM["v"][str(iid)] = [g[0][0], [[dk(t) for t in d[1:]] for d in g]]
            except Exception as e:
                print("biçim", iid, e)
            ok += 1
print("tamam", ok, "ilçe; alınamayan", bad)
if ok < 100:
    raise SystemExit("çok az ilçe alındı, servis sorunlu olabilir")
save(OUT + "/tum.json", TUM)
print("tum.json", os.path.getsize(OUT + "/tum.json") // 1024, "KB")
