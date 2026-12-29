# Konkurentų reklamos iš Meta Ad Library

Įrankis: Apify `apify/facebook-ads-scraper` (mokama už kiekvieną reklamą). Prieš didesnį paleidimą patikrink kainą ir visada nurodyk `resultsLimit` bei `maxTotalChargeUsd`.

Paieška pagal raktažodį:

```json
{
  "startUrls": [{"url": "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=LT&q=RAKTAZODIS&search_type=keyword_unordered&media_type=all"}],
  "resultsLimit": 15,
  "isDetailsPerAd": true
}
```

Raktažodį užkoduok URL formatu. Konkrečiam konkurentui vietoj paieškos nurodyk jo Facebook puslapio URL.

Skaityk tik šiuos laukus: `pageName`, `startDateFormatted`, `collationCount`, `ad_details.aaa_info.eu_total_reach`, `snapshot.body.text`, `snapshot.linkUrl`, `snapshot.displayFormat`.

## Kaip vertinti

- Stipresnis signalas: reklama rodoma ilgai, turi kelis variantus (`collationCount`) ir didelį ES pasiekiamumą.
- Pasiekiamumą lygink su rodymo trukme: naujos reklamos dar neturėjo laiko jo sukaupti.
- Tai netiesioginiai požymiai. Pardavimų, ROAS ir tikslaus biudžeto biblioteka komercinėms reklamoms nerodo, todėl nerašyk „pelninga“.
- Tą patį tekstą su skirtingais ID skaičiuok kaip vieną idėją.
- Atmesk reklamas, kurios raktažodį mini atsitiktinai.
- Imk kampą, struktūrą ir pasiūlymo tipą. Teksto, vaizdų ir prekių ženklų nekopijuok.

Rezultatas: lentelė (konkurentas, hook, pasiūlymas, formatas, nuo kada, pasiekiamumas), dažniausi kampai ir 3 neužimtos spragos.
