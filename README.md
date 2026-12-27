# Maps — офлайн-слои / Offline map layers

[Русский](#русский) · [English](#english)

Дополнительные карты для [Organic Maps](https://organicmaps.app/) и [OsmAnd](https://osmand.net/).  
Free downloadable map overlays for Organic Maps and OsmAnd on iOS and Android.

## Русский

### Скачать велодорожки

| Регион | Участки | Данные от | Файл |
|---|---:|---|---|
| Москва, включая Новую Москву | 4 051 | 26.12.2026 | [Скачать KMZ](https://github.com/danilfg/maps/raw/refs/heads/main/cycling/Moscow_Cycling.kmz) |
| Московская область | 1 251 | 26.12.2026 | [Скачать KMZ](https://github.com/danilfg/maps/raw/refs/heads/main/cycling/Moscow_Oblast_Cycling.kmz) |

Зелёный — выделенные велодорожки, синий — велополосы, оранжевый — совмещённые дорожки/полосы. Это участки из OpenStreetMap, а не количество отдельных маршрутов. Данные могут быть неполными; спорные или устаревшие обозначения возможны. Геометрия велополос может совпадать с осью автомобильной дороги. Импортированные слои **не меняют алгоритм построения маршрута**, но позволяют увидеть инфраструктуру на карте.

### Экотропы и общественные туалеты

Данные OpenStreetMap от 27.12.2026.

| Слой | Москва | Московская область |
|---|---|---|
| Экотропы | [68 линий](https://github.com/danilfg/maps/raw/refs/heads/main/eco-trails/Moscow_Eco_Trails.kmz) | [64 линий](https://github.com/danilfg/maps/raw/refs/heads/main/eco-trails/Moscow_Oblast_Eco_Trails.kmz) |
| Общественные туалеты | [1 831 точек](https://github.com/danilfg/maps/raw/refs/heads/main/toilets/Moscow_Public_Toilets.kmz) | [1 090 точек](https://github.com/danilfg/maps/raw/refs/heads/main/toilets/Moscow_Oblast_Public_Toilets.kmz) |


**Экотропы:** 7 размеченных природных/образовательных маршрутов OSM и дополнительные именованные фрагменты. Числа в таблице — линии, не отдельные полные маршруты. Зелёный — дорожка, оранжевый — лестница, синий — участок автомобильной дороги. Разрывы не соединены. Экотропы пешие; разрешение на велосипед, шлагбаумы, уклоны, доступность, плата и сезонные ограничения не проверены.

**Туалеты:** отмечены платность, часы работы и доступность для колясок, если известны OSM. 983 имеют `fee=no` (бесплатно); неизвестная платность не считается бесплатной. Исключены явно частные, закрытые для доступа, клиентские и пропускные объекты. Если доступ не указан, открытость не подтверждена. Координата полигона — центр, а не обязательно вход.

[Источники и методика](eco-trails/README.md) · [Описание туалетов](toilets/README.md).

### Organic Maps (iPhone / iPad)

1. Установите [Organic Maps](https://organicmaps.app/) и загрузите офлайн-карту необходимого региона.
2. Скачайте нужный KMZ по ссылке выше. В Safari откройте «Загрузки» или приложение «Файлы».
3. Нажмите на файл либо удерживайте его → «Поделиться» → «Импортировать в Organic Maps». Если приложения нет в списке, откройте «Ещё».
4. Откройте «Метки и треки» (значок звёздочек). Включайте/выключайте импортированный список отдельно от карты.
5. Для построения маршрута выберите конечную точку, нажмите «Сюда» и значок велосипеда. Навигация зависит от данных загруженной карты, а не импортированного KMZ.

### Organic Maps (Android)

Organic Maps также доступен на Android: [официальная страница загрузок](https://organicmaps.app/).
1. Установите приложение и загрузите офлайн-карту региона.
2. Скачайте KMZ, откройте его в «Загрузках» или файловом менеджере и выберите «Открыть в Organic Maps».
3. Альтернативно: «Метки и треки» → «Импорт меток и треков» → выберите файл или папку загрузок.
4. Управляйте импортированным списком в «Метках и треках».

[Официальная инструкция импорта Organic Maps](https://organicmaps.app/faq/bookmarks/how-to-import/).

### Альтернатива на Android: OsmAnd

1. Установите [OsmAnd](https://osmand.net/) и скачайте офлайн-карту региона.
2. В файловом менеджере выберите скачанный KMZ → «Открыть в OsmAnd».
3. Для линий откройте «Мои места» → «Треки» и включите видимость импортированного трека; если загружены точки, ищите их в «Избранном».
4. OsmAnd преобразует KML/KMZ в GPX при импорте; отображение цветов и групп может отличаться.

[Документация OsmAnd по импорту](https://osmand.net/docs/user/personal/import-export/).

### Гражданские укрытия

[Источники и как проверить ближайшее укрытие](shelters/SOURCES.md). Полная сторонняя база не включена: право публичного распространения не подтверждено. Не считайте метки на неофициальной карте гарантией доступа или безопасности.

### Лицензия

Данные велоинфраструктуры, экотроп и туалетов: © OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Авторство и условия](https://www.openstreetmap.org/copyright). Подробнее: [DATA_LICENSE.md](DATA_LICENSE.md). Код репозитория — [MIT](LICENSE). Репозиторий не связан с Organic Maps, OsmAnd или МЧС.

---

## English

### Download cycling infrastructure

| Region | Segments | OSM snapshot | File |
|---|---:|---|---|
| Moscow (including New Moscow) | 4,051 | 2026-12-26 | [Download KMZ](https://github.com/danilfg/maps/raw/refs/heads/main/cycling/Moscow_Cycling.kmz) |
| Moscow Oblast | 1,251 | 2026-12-26 | [Download KMZ](https://github.com/danilfg/maps/raw/refs/heads/main/cycling/Moscow_Oblast_Cycling.kmz) |

Green: dedicated cycleways; blue: cycle lanes; orange: shared paths/lanes. Counts are OSM segments, not distinct routes. Data may be incomplete or out of date; lanes tagged on a road may follow its centerline. Imported overlays do **not** change the routing engine.

### Nature trails and public toilets

OpenStreetMap snapshot: 2026-12-27.

| Layer | Moscow | Moscow Oblast |
|---|---|---|
| Nature trails | [68 lines](https://github.com/danilfg/maps/raw/refs/heads/main/eco-trails/Moscow_Eco_Trails.kmz) | [64 lines](https://github.com/danilfg/maps/raw/refs/heads/main/eco-trails/Moscow_Oblast_Eco_Trails.kmz) |
| Public toilets | [1,831 pins](https://github.com/danilfg/maps/raw/refs/heads/main/toilets/Moscow_Public_Toilets.kmz) | [1,090 pins](https://github.com/danilfg/maps/raw/refs/heads/main/toilets/Moscow_Oblast_Public_Toilets.kmz) |


**Nature trails:** seven mapped nature/educational route relations and additional named sections. Counts are individual lines, not complete trails. Green: paths; orange: steps; blue: road sections. Gaps are not bridged. These are walking trails, not guaranteed bicycle or wheelchair routes; check access, slopes, and seasonal restrictions.

**Toilets:** fee, hours and wheelchair accessibility where mapped. 983 have `fee=no`. Unknown fee is not free. Explicitly private, prohibited, customer-only and permit-only access is excluded; untagged access is unverified. Polygon coordinates indicate centers, not necessarily entrances.

[Methods and sources](eco-trails/README.md) · [Toilet overlay details](toilets/README.md).

### Organic Maps on iOS

1. Install [Organic Maps](https://organicmaps.app/) and download the regional offline map.
2. Download a KMZ above and locate it in Files.
3. Tap or hold the file → Share → Import with Organic Maps (open More if necessary).
4. Open Bookmarks and Tracks to toggle the imported list.
5. To route, select a destination → Route to → bicycle. Routing still uses the downloaded base map.

### Organic Maps on Android

1. Install [Organic Maps for Android](https://organicmaps.app/) and download the base map.
2. Download the KMZ, open it in your file manager, and select Open with Organic Maps.
3. Or open Bookmarks and Tracks → Import Bookmarks and Tracks and select the file or download folder.
4. Toggle the imported list in Bookmarks and Tracks.

[Official Organic Maps import guide](https://organicmaps.app/faq/bookmarks/how-to-import/).

### OsmAnd — Android alternative

1. Install [OsmAnd](https://osmand.net/) and download the region's offline map.
2. Open the downloaded KMZ using OsmAnd.
3. Use My Places → Tracks to display lines, or Favorites for imported points.
4. OsmAnd converts KML/KMZ to GPX on import; colors and grouping may differ.

[Official OsmAnd import guide](https://osmand.net/docs/user/personal/import-export/).

### Civilian shelter information

[Public source links and safety notes](shelters/SOURCES.md). A third-party shelter database is not redistributed because redistribution rights have not been established. Map pins do not guarantee access or suitability; follow official instructions.

### License

Cycling, nature trail and toilet data: © OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Attribution and license](https://www.openstreetmap.org/copyright); see [DATA_LICENSE.md](DATA_LICENSE.md). Repository code: [MIT](LICENSE). Not affiliated with Organic Maps, OsmAnd or emergency authorities.

### Reproduce the cycling export

```bash
python3 scripts/export_cycleways.py --region moscow --output cycling/Moscow_Cycling.kmz
python3 scripts/export_cycleways.py --region oblast --output cycling/Moscow_Oblast_Cycling.kmz
python3 -m unittest discover -s tests
```

The exporter queries a public Overpass API and can also read a previously downloaded Overpass JSON file using `--input`. Use a modest request rate.

### Convert your own GeoJSON / Конвертация собственных GeoJSON

Use this converter only with data you are entitled to use and share. Enter the actual source and data license.

```bash
python3 scripts/convert_to_kmz.py input.geojson output.kmz \
  --title "My map layer" --source "Data author / source URL" --license "Data license"
```
