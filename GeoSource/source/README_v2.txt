НИКОЛЬСКОЕ, ЩЁКИНСКИЙ РАЙОН — ДАННЫЕ ДЛЯ ИГРОВОЙ КАРТЫ
Предварительная зона 3 × 3 км, масштаб 1:1, не импортирована в Unreal.
heightmap_505.png: 16-битный PNG, 505 × 505, UE XY scale 595.238095 cm, Z scale 100.
Landscape local origin: центр зоны 54.0493 N 37.1716 E, Z=0 соответствует 173 м над уровнем моря.
Пиксели север сверху; при импорте проверить ориентацию с дорогами. Земля 139.39–206.48 м.
Источник DSM GLO-30 (~30 м); интерполяция до 505 не повышает исходную точность.
nikolskoe.geojson: векторная геометрия WGS84; отдельные линии выходят за квадрат и должны быть обрезаны на границе сцены. Контуры зданий неполные; внешность домов не определена.
Вектор: © OpenStreetMap contributors, ODbL 1.0; https://www.openstreetmap.org/copyright
Рельеф: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
Источники и параметры записаны в map_metadata.json.

Обновление: ms_buildings.geojson — 337 контуров зданий, полученных ML из спутниковых снимков Microsoft. Это самостоятельный слой, частично совпадает с OSM, не суммировать числа и не считать все контуры подтверждёнными. Высот и confidence в данном тайле нет; проверка и дедупликация перед импортом обязательны.
Microsoft Global ML Building Footprints, CDLA Permissive 2.0: https://github.com/microsoft/GlobalMLBuildingFootprints
https://cdla.dev/permissive-2-0/
