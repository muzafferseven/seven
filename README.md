# seven

Oku uygulamasının il il cami resimleri. Uygulama `iller/liste.json` dosyasını okur, kullanıcının iline ait resimleri bir kez indirip telefonda saklar. Yeni resim eklemek için uygulama güncellemesi gerekmez.

## Düzen

```
iller/
  liste.json
  <il>/            küçük harf, Türkçe harfsiz: konya, eskisehir, sanliurfa
    alarm_<vakit>.webp      ezan uyarısı tam ekran (dikey, 1440x3000)
    bildirim_<vakit>.webp   bildirim resmi (yatay, 1024x558)
    widget_<vakit>.webp     ana ekran widget'ı (yatay, 1600x991)
```

`<vakit>`: `imsak`, `ogle`, `ikindi`, `aksam`, `yatsi`

Bir ilin resmi değişince `liste.json` içindeki o ilin `surum` değeri de değişmelidir; uygulama yeni resimleri ancak böyle fark eder.
