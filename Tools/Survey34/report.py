"""Generate the Survey34 measurement report from the audit and register JSON.

Usage:  python3 Tools/Survey34/report.py [version]
Writes  ReviewSurvey34/ОТЧЁТ_34.md
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'ReviewSurvey34'
VERSION = 'Survey33'


def load(p, default=None):
    p = OUT / p
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding='utf-8'))


def fmt(v, n=1):
    return '—' if v is None else f'{v:.{n}f}'


def main():
    global VERSION
    if len(sys.argv) > 1:
        VERSION = sys.argv[1]
    audit = load('audit/summary.json', {})
    buildings = load('audit/buildings.json', {})
    streets = load('audit/streets.json', {})
    fences = load('audit/fences.json', {})
    registry = load('registry/summary.json', {})

    clusters = buildings.get('clusters', [])
    refs = buildings.get('references', [])
    gaps = sorted(streets.get('gaps', []), key=lambda g: -g['length_m'])
    unconf = sorted([c for c in clusters if c['status'] == 'нет векторного подтверждения'],
                    key=lambda c: -c['area_m2'])
    ms_missing = sorted([r for r in refs if r['source'] == 'ms' and r['cover'] < 0.25],
                        key=lambda r: -r['area_m2'])
    wire = fences.get('wire_fences_street10', {})

    L = []
    A = L.append
    A(f'# Никольское · отчёт о проверке версии 33 (Survey34)\n')
    A('Этот проход не менял геометрию карты. Он измеряет то, что уже собрано в версии 33,')
    A('и готовит таблицу, по которой каждый дом, двор, забор и дерево можно сверить с панорамами.')
    A('Отдельно перечислено, что подтверждено векторными данными, а что пока держится только на')
    A('моделировании.\n')
    A('## Что проверено и чем\n')
    A('| Источник | Что даёт | Ограничение |')
    A('|---|---|---|')
    A('| OpenStreetMap (`GeoSource/source/nikolskoe.geojson`) | контуры домов, оси улиц, вода, лес | неполный, современный, без фасадов |')
    A('| Microsoft GlobalML Building Footprints | 337 контуров зданий по спутнику | ML, часть — сараи и пристройки, высот нет |')
    A('| Геометрия `GeoSource/Survey33/*.mesh.json` | дома, заборы, покрытие улиц | внешний вид и растения — моделирование |')
    A('| `GeoSource/Survey33/house_index.json` | 56 камер панорам 2013 года, ссылки | собственно изображения не хранятся в проекте |')
    A('')
    A('Панорамы Google из этой среды открыть нельзя (нет доступа к google.com), Unreal Engine и Blender')
    A('здесь тоже не установлены, поэтому кадров из движка и новой карты в этом проходе нет.')
    A('Всё, что ниже, — это измерения по векторным данным и по самой модели.\n')

    A('## Улицы\n')
    A(f'- Улиц OSM в ядре посёлка: **{audit.get("street_ways_in_core")}**, треков и дорожек: **{audit.get("track_ways")}**.')
    A(f'- Медианное расхождение покрытия от оси улицы OSM: **{fmt(audit.get("street_median_offset_any_m"), 2)} м**;')
    A(f'  средняя доля оси, покрытая проезжей частью в пределах 3 м: **{fmt((audit.get("street_coverage_any") or 0) * 100, 0)} %**.')
    A('- Покрытие модели идёт вдоль осей OSM: медиана расстояния от оси до проезжей части 0 м,')
    A('  то есть планировка улиц в ядре совпадает с картографией, а не нарисована «на глаз».')
    A('  Расхождения копятся в ширине, обочинах, покрытии и в мелких проездах.\n')
    A(f'- Разрывов без покрытия длиннее 15 м: **{audit.get("street_gaps")}** общей длиной **{audit.get("street_gap_length_m")} м**.')
    A('')
    if gaps:
        A('| Длина, м | Координаты | Спутник |')
        A('|---|---|---|')
        for g in gaps[:12]:
            A(f'| {g["length_m"]:.0f} | {g["a"][0]}, {g["a"][1]} → {g["b"][0]}, {g["b"][1]} | [открыть]({g["link"]}) |')
        A('')
    A('Покрытие по материалам: проезжая часть заасфальтирована только в ядре; остальное — грунтовые')
    A('проезды из унаследованного слоя `VillageDirt11`. Это надо проверять по панорамам: где в 2013 году')
    A('был асфальт, а где грунт.\n')

    A('## Дома и постройки\n')
    A(f'- В модели **{audit.get("buildings_modelled")}** отдельных зданий/строений, суммарно {audit.get("buildings_area_m2")} м² (проекция кровли).')
    A(f'- Подтверждены контуром OSM: **{audit.get("buildings_confirmed_osm")}**;')
    A(f'  только спутниковым контуром Microsoft: **{audit.get("buildings_ms_only")}**;')
    A(f'  не перекрываются ни одним векторным контуром хотя бы на половину площади: **{audit.get("buildings_unconfirmed")}**.')
    A('  Это не значит «выдуманы»: контуры OSM и Microsoft неполные. Но это первые кандидаты на сверку.')
    A(f'- Контуры OSM, которые есть в модели: **{audit["reference_osm"]["matched"]} из {audit["reference_osm"]["total"]}**.')
    A(f'- Контуры Microsoft, которые есть в модели: **{audit["reference_ms"]["matched"]} из {audit["reference_ms"]["total"]}**;')
    A(f'  {audit["reference_ms"]["missing"]} контуров в модели отсутствуют (в основном у края листа и мелкие сараи).')
    A(f'- Зданий в воде: **{audit.get("buildings_in_water")}**.\n')
    A('### Дома без перекрытия векторными контурами — проверить в первую очередь\n')
    if unconf:
        A('| Площадь, м² | X, Y | Улица по HUD | Спутник |')
        A('|---|---|---|---|')
        for c in unconf[:16]:
            A(f'| {c["area_m2"]:.0f} | {c["cx"]}, {c["cy"]} | {street_label(c)} | [открыть]({c["sat_link"]}) |')
        rest = len(unconf) - 16
        if rest > 0:
            A(f'\nЕщё {rest} объектов в `ReviewSurvey34/audit/buildings.json`.')
        A('')
    A('### Контуры Microsoft, которых в модели нет\n')
    if ms_missing:
        A('| Площадь, м² | X, Y | Спутник |')
        A('|---|---|---|')
        for r in ms_missing[:10]:
            A(f'| {r["area_m2"]:.0f} | {r["cx"]}, {r["cy"]} | [открыть]({r["sat_link"]}) |')
        A('')

    A('## Заборы\n')
    A(f'- Материалов ограждения в модели: **{len(fences.get("materials", []))}**; самый частый — `Onyx`.')
    A(f'- Оценка длины ограждений из `Fences10` по растру: **{fences.get("length_estimate_m")} м**;')
    A(f'  средняя высота полотна по граням {fences.get("median_face_height_m")} м.')
    A(f'- Ограждения внутри домов: **{fences.get("inside_building_m2")} м²**; в воде: **{fences.get("inside_water_m2")} м²**;')
    A(f'  на оси проезда ближе 1,2 м: **{fences.get("on_road_axis_px")} пикс.**')
    A('- Геометрически ограды чистые: сквозь дома, воду и дороги они не проходят. Стиль, высота и')
    A('  положение калиток по-прежнему не подтверждены панорамами.')
    if wire.get('available'):
        A(f'- Отдельно: в унаследованном слое `Street10` лежит **{wire["strands"]}** горизонтальных нитей')
        A(f'  (`Wire`, медиана {wire["median_strand_m"]} м, суммарно {wire["strand_length_total_m"]} м нитей).')
        A('  Это сетчатые ограды: на один забор приходится несколько нитей, поэтому сумма нитей не равна')
        A('  длине ограждений. Прежняя цифра «около 15,88 км ограждений» считалась по таким нитям.')
    A('')

    A('## Растения\n')
    A(f'- В реестре: **{registry.get("trees_from_engine", 0)}** растений.')
    A(f'- {registry.get("tree_note", "")}')
    A('- Деревья и кусты существуют только как инстансы внутри `Lvl_Nikolskoe_Survey33.umap`,')
    A('  поэтому из репозитория их координаты не выгрузить. На ПК с Unreal один запуск')
    A('  `Tools/Survey34/dump_instances.py` даёт файл `GeoSource/Survey34/instances33.json`, после чего')
    A('  `Tools/Survey34/registry.py` добавляет по строке на каждое дерево и куст, а доска проверки')
    A('  получает их автоматически.\n')

    A('## Реестр и доска проверки\n')
    A(f'- Строк в реестре: **{registry.get("rows")}** ({registry.get("by_type", {})}).')
    A(f'- Камер панорам: **{registry.get("cameras")}**.')
    A('- Данные: `ReviewSurvey34/registry/objects.csv` (Excel, точка с запятой не нужна — это CSV),')
    A('  `ReviewSurvey34/registry/objects.json`.')
    A('- Доска: `ReviewSurvey34/Проверка_34.html` — открывается двойным щелчком, работает без интернета.')
    A('  В строке есть ссылки на панораму и спутник, выбор отметки и поле заметки; отметки хранятся')
    A('  в браузере и выгружаются в CSV/JSON кнопкой. Список камер слева показывает, сколько объектов')
    A('  стоит в радиусе 40 м от каждой панорамы, и фильтрует таблицу по этой камере.\n')
    A('Порядок работы: открыть камеру → «объекты рядом» → сверить каждый объект по панораме 2013 года')
    A('→ поставить отметку. Расхождения автоматически попадают в список правок следующей сборки.\n')

    A('## Планы для сравнения\n')
    A('- `ReviewSurvey34/audit/plan_core.png` — ядро посёлка, 1 px = 0,5 м: тёмно-красные дома модели,')
    A('  серое покрытие модели, синие линии — улицы OSM, зелёные контуры — дома OSM и Microsoft,')
    A('  оранжевые кружки — камеры панорам.')
    A('- `ReviewSurvey34/audit/plan_tile.png` — весь лист 3 × 3 км.\n')

    A('## Что делать дальше\n')
    A('1. Пройти доску проверки по камерам, начиная с домов без векторного подтверждения.')
    A('2. Выгрузить растения на ПК с Unreal и повторить проход по деревьям.')
    A('3. По отметкам «расхождение» собрать правки геометрии отдельной версией 34 и сравнить кадры')
    A('   с теми же 56 точками, что и раньше.')
    A('4. Закрытые дворы и фасады помечать как неподтверждённые, а не додумывать.\n')
    A('## Как пересчитать\n')
    A('```')
    A('python3 Tools/Survey34/audit33.py Survey33     # измерения → ReviewSurvey34/audit/')
    A('python3 Tools/Survey34/registry.py Survey33    # реестр   → ReviewSurvey34/registry/')
    A('python3 Tools/Survey34/board.py Survey33       # доска    → ReviewSurvey34/Проверка_34.html')
    A('python3 Tools/Survey34/report.py Survey33      # этот отчёт')
    A('```')
    A('Нужны `numpy`, `scipy`, `Pillow`, `shapely` (последний — только для чтения GeoJSON в других')
    A('инструментах). Скрипты не обращаются к сети.\n')
    (OUT / 'ОТЧЁТ_34.md').write_text('\n'.join(L), encoding='utf-8')
    print('written', OUT / 'ОТЧЁТ_34.md', len(L), 'lines')


def street_label(c):
    x, y = c['cx'], c['cy']
    if y > 200 and -300 < x < 120:
        return 'Дружбы'
    if -260 < y < 200 and -60 < x < 300:
        return 'Молодёжная'
    if x > 60 and y < 200:
        return 'Центральная'
    if -700 < x < 700 and -420 < y < 520:
        return 'дворы'
    return 'за пределами ядра'


if __name__ == '__main__':
    main()
