#!/usr/bin/env python3
"""Dopisuje brakujące gatunki i przypisuje moduł. Uruchom raz przed pobieraniem zdjęć."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / "scripts" / "nature-catalog.json"
items = json.loads(path.read_text())

for item in items:
    if item["id"] == "aksamitka-zwierze":
        item["id"] = "aksolotl"
    if item["id"] == "czarnuszka-nie":
        item["id"] = "czeresnia"

TREE_IDS = {
    "dab", "sosna", "swierk", "brzoza", "kasztanowiec", "buk", "klon", "lipa", "jesion",
    "wierzba", "jodla", "modrzew", "palma", "bambus", "baobab", "sekwoja", "oliwka",
    "magnolia", "milorzab", "jarzebina", "olsza", "grab", "cis", "jalowiec", "wrzos",
    "herbata", "kawa", "bawelna",
}
FLOWER_IDS = {
    "roza", "tulipan", "slonecznik", "stokrotka", "mniszek", "koniczyna", "mak", "fiolek",
    "narcyz", "lawenda", "orchidea", "lotos", "konwalia", "przebisnieg", "krokus", "irys",
    "piwonia", "dalia", "aksamitka",
}
VEG_IDS = {
    "marchew", "ziemniak", "pomidor", "cebula", "kapusta", "ogorek", "salata", "papryka",
    "burak", "dynia", "groch", "fasola", "czosnek", "pietruszka", "brokul", "kalafior",
    "pszenica", "kukurydza", "ryz",
}
FRUIT_IDS = {
    "jablko", "gruszka", "truskawka", "malina", "wisnia", "sliwka", "porzeczka", "agrest",
    "cytryna", "pomarancza", "banan", "ananas", "mango", "kokos", "awokado", "kiwi",
    "granat", "figa", "morela", "brzoskwinia", "czeresnia",
}

def module_of(item):
    if item["kind"] == "animal":
        return "zwierzeta"
    if item["id"] in TREE_IDS:
        return "drzewa"
    if item["id"] in FLOWER_IDS:
        return "kwiaty"
    if item["id"] in VEG_IDS:
        return "warzywa"
    if item["id"] in FRUIT_IDS:
        return "owoce"
    raise SystemExit(f"brak modułu dla {item['id']}")

extra = [
    # drzewa i krzewy
    {"id":"topola","kind":"plant","name":"topola","latin":"Populus nigra","query":"Populus nigra tree","band":2,"group":"drzewo","like":"lisciaste","where":"doliny rzek i aleje","fact":"Topola rośnie szybko, a jej nasiona unoszą się na białym puchu."},
    {"id":"wiaz","kind":"plant","name":"wiąz","latin":"Ulmus laevis","query":"Ulmus laevis elm","band":3,"group":"drzewo","like":"lisciaste","where":"lasy łęgowe i parki","fact":"Wiąz ma liście niesymetryczne u nasady i skrzydlate owoce."},
    {"id":"jawor","kind":"plant","name":"jawor","latin":"Acer pseudoplatanus","query":"Acer pseudoplatanus tree","band":3,"group":"drzewo","like":"lisciaste","where":"lasy górskie i parki","fact":"Jawor to gatunek klonu o dużych liściach i korze łuszczącej się płatami."},
    {"id":"robinia","kind":"plant","name":"robinia","latin":"Robinia pseudoacacia","query":"Robinia pseudoacacia tree","band":3,"group":"drzewo","like":"lisciaste","where":"przydroża, parki i suche zbocza","fact":"Robinię często nazywa się akacją, choć prawdziwe akacje to inne drzewa."},
    {"id":"platan","kind":"plant","name":"platan","latin":"Platanus hispanica","query":"Platanus hispanica tree","band":3,"group":"drzewo","like":"lisciaste","where":"parki i aleje miast","fact":"Platan ma korę, która odpada płatami i zostawia jasne plamy."},
    {"id":"cyprys","kind":"plant","name":"cyprys","latin":"Cupressus sempervirens","query":"Cupressus sempervirens","band":3,"group":"drzewo","like":"iglaste","where":"kraje śródziemnomorskie","fact":"Cyprys ma wąską, kolumnową koronę i drobne łuskowate igły."},
    {"id":"tuja","kind":"plant","name":"tuja","latin":"Thuja occidentalis","query":"Thuja occidentalis hedge","band":2,"group":"drzewo","like":"iglaste","where":"ogrody i żywopłoty","fact":"Tuja ma płaskie gałązki pokryte łuskami i często tworzy żywopłot."},
    {"id":"leszczyna","kind":"plant","name":"leszczyna","latin":"Corylus avellana","query":"Corylus avellana hazel","band":2,"group":"krzew","like":"lisciaste","where":"lasy, zarośla i ogrody","fact":"Leszczyna kwitnie bardzo wcześnie, a jesienią daje orzechy laskowe."},
    {"id":"orzech","kind":"plant","name":"orzech włoski","latin":"Juglans regia","query":"Juglans regia walnut tree","band":2,"group":"drzewo","like":"lisciaste","where":"sady i ogrody","fact":"Orzech włoski ma duże liście złożone i owoce w zielonej łupinie."},
    {"id":"osika","kind":"plant","name":"osika","latin":"Populus tremula","query":"Populus tremula aspen","band":3,"group":"drzewo","like":"lisciaste","where":"lasy i skraje pól","fact":"Liście osiki drżą nawet przy słabym wietrze."},
    {"id":"daglezja","kind":"plant","name":"daglezja","latin":"Pseudotsuga menziesii","query":"Pseudotsuga menziesii","band":4,"group":"drzewo","like":"iglaste","where":"lasy, pochodzi z Ameryki Północnej","fact":"Daglezja ma szyszki z wystającymi, trójzębnymi łuskami."},
    {"id":"limba","kind":"plant","name":"limba","latin":"Pinus cembra","query":"Pinus cembra","band":4,"group":"drzewo","like":"iglaste","where":"wysokie góry, także Tatry","fact":"Limba ma igły zebrane po pięć i rośnie wysoko w górach."},
    {"id":"glog","kind":"plant","name":"głóg","latin":"Crataegus monogyna","query":"Crataegus monogyna hawthorn","band":3,"group":"krzew","like":"lisciaste","where":"zarośla, miedze i parki","fact":"Głóg ma ciernie, białe kwiaty i czerwone owoce."},
    {"id":"bez-czarny","kind":"plant","name":"bez czarny","latin":"Sambucus nigra","query":"Sambucus nigra elder","band":2,"group":"krzew","like":"lisciaste","where":"zarośla, przydroża i ogrody","fact":"Bez czarny ma białe kwiatostany i ciemne owoce."},
    {"id":"eukaliptus","kind":"plant","name":"eukaliptus","latin":"Eucalyptus globulus","query":"Eucalyptus globulus tree","band":4,"group":"drzewo","like":"lisciaste","where":"Australia i ciepłe kraje","fact":"Liście eukaliptusa są pokarmem koali i mocno pachną."},
    {"id":"sekwojadendron","kind":"plant","name":"mamutowiec","latin":"Sequoiadendron giganteum","query":"Sequoiadendron giganteum","band":4,"group":"drzewo","like":"iglaste","where":"góry Sierra Nevada w Kalifornii","fact":"Mamutowiec ma bardzo gruby pień i należy do największych drzew świata."},
    {"id":"cedr","kind":"plant","name":"cedr","latin":"Cedrus libani","query":"Cedrus libani cedar","band":4,"group":"drzewo","like":"iglaste","where":"góry Libanu i parki","fact":"Cedr ma igły zebrane w pęczki i duże, stojące szyszki."},
    {"id":"morwa","kind":"plant","name":"morwa","latin":"Morus alba","query":"Morus alba mulberry tree","band":4,"group":"drzewo","like":"lisciaste","where":"ogrody i ciepłe kraje","fact":"Liśćmi morwy żywią się jedwabniki."},
    # kwiaty
    {"id":"gozdzik","kind":"plant","name":"goździk","latin":"Dianthus caryophyllus","query":"Dianthus caryophyllus carnation","band":2,"group":"kwiat","like":"gozdziki","where":"ogrody","fact":"Goździk ma postrzępione płatki i korzenny zapach."},
    {"id":"lilia","kind":"plant","name":"lilia","latin":"Lilium candidum","query":"Lilium candidum lily","band":2,"group":"kwiat","like":"lilie","where":"ogrody","fact":"Lilia ma duże kwiaty i wystające pręciki z pyłkiem."},
    {"id":"chryzantema","kind":"plant","name":"chryzantema","latin":"Chrysanthemum morifolium","query":"chrysanthemum flower","band":2,"group":"kwiat","like":"zlozone","where":"ogrody, kwitnie jesienią","fact":"Chryzantema kwitnie późno i ma wiele wąskich płatków."},
    {"id":"hiacynt","kind":"plant","name":"hiacynt","latin":"Hyacinthus orientalis","query":"Hyacinthus orientalis","band":2,"group":"kwiat","like":"cebulowe","where":"ogrody, wiosną","fact":"Hiacynt wyrasta z cebuli i ma gęsty, pachnący kwiatostan."},
    {"id":"bratki","kind":"plant","name":"bratek","latin":"Viola tricolor","query":"Viola tricolor pansy","band":1,"group":"kwiat","like":"fiolki","where":"ogrody i łąki","fact":"Bratek ma kwiat, który często zestawia kilka kolorów naraz."},
    {"id":"niezapominajka","kind":"plant","name":"niezapominajka","latin":"Myosotis sylvatica","query":"Myosotis sylvatica forget-me-not","band":2,"group":"kwiat","like":"niezapominajki","where":"ogrody, łąki i wilgotne miejsca","fact":"Niezapominajka ma drobne, zwykle błękitne kwiaty z żółtym oczkiem."},
    {"id":"rumianek","kind":"plant","name":"rumianek","latin":"Matricaria chamomilla","query":"Matricaria chamomilla chamomile","band":2,"group":"kwiat","like":"zlozone","where":"pola, przydroża i ogrody","fact":"Rumianek ma białe płatki, żółty środek i pachnące koszyczki."},
    {"id":"chaber","kind":"plant","name":"chaber","latin":"Centaurea cyanus","query":"Centaurea cyanus cornflower","band":2,"group":"kwiat","like":"zlozone","where":"pola zboża i łąki","fact":"Chaber bławatek ma intensywnie niebieskie kwiaty."},
    {"id":"malwa","kind":"plant","name":"malwa","latin":"Alcea rosea","query":"Alcea rosea hollyhock","band":3,"group":"kwiat","like":"malwy","where":"ogrody wiejskie","fact":"Malwa wyrasta wysoko i ma kwiaty osadzone wzdłuż łodygi."},
    {"id":"nasturcja","kind":"plant","name":"nasturcja","latin":"Tropaeolum majus","query":"Tropaeolum majus nasturtium","band":3,"group":"kwiat","like":"nasturcje","where":"ogrody","fact":"Nasturcja ma okrągłe liście i kwiaty z ostrogą."},
    {"id":"hortensja","kind":"plant","name":"hortensja","latin":"Hydrangea macrophylla","query":"Hydrangea macrophylla","band":2,"group":"kwiat","like":"hortensje","where":"ogrody","fact":"Hortensja ma duże, kuliste kwiatostany, różowe albo niebieskie."},
    {"id":"bez","kind":"plant","name":"bez lilak","latin":"Syringa vulgaris","query":"Syringa vulgaris lilac","band":2,"group":"kwiat","like":"bzy","where":"ogrody i parki","fact":"Bez lilak kwitnie w maju fioletowymi albo białymi wiechami."},
    {"id":"forsycja","kind":"plant","name":"forsycja","latin":"Forsythia suspensa","query":"Forsythia flower","band":2,"group":"kwiat","like":"forsycje","where":"ogrody, wczesną wiosną","fact":"Forsycja obsypuje się żółtymi kwiatami, zanim pojawią się liście."},
    {"id":"nagietek","kind":"plant","name":"nagietek","latin":"Calendula officinalis","query":"Calendula officinalis","band":2,"group":"kwiat","like":"zlozone","where":"ogrody","fact":"Nagietek ma pomarańczowe lub żółte koszyczki i kwitnie długo."},
    {"id":"mieczyk","kind":"plant","name":"mieczyk","latin":"Gladiolus","query":"gladiolus flower","band":3,"group":"kwiat","like":"mieczyki","where":"ogrody","fact":"Mieczyk ma kwiaty ułożone wzdłuż wysokiej łodygi."},
    {"id":"grzybien","kind":"plant","name":"grzybienie","latin":"Nymphaea alba","query":"Nymphaea alba water lily","band":3,"group":"kwiat","like":"wodne","where":"stawy i jeziora","fact":"Grzybienie mają liście pływające po wodzie i duże białe kwiaty."},
    {"id":"sasanka","kind":"plant","name":"sasanka","latin":"Pulsatilla","query":"Pulsatilla flower","band":4,"group":"kwiat","like":"jaskrowate","where":"suche murawy i widne lasy","fact":"Sasanka kwitnie wczesną wiosną i jest rośliną chronioną."},
    {"id":"kaczeniec","kind":"plant","name":"kaczeniec","latin":"Caltha palustris","query":"Caltha palustris marsh marigold","band":3,"group":"kwiat","like":"jaskrowate","where":"podmokłe łąki i brzegi rowów","fact":"Kaczeniec ma błyszczące, żółte kwiaty i lubi mokrą ziemię."},
    {"id":"pelargonia","kind":"plant","name":"pelargonia","latin":"Pelargonium","query":"Pelargonium flower","band":2,"group":"kwiat","like":"pelargonie","where":"balkony i ogrody","fact":"Pelargonia często zdobi skrzynki na balkonach."},
    {"id":"wrzosiec","kind":"plant","name":"wrzosiec","latin":"Erica carnea","query":"Erica carnea","band":4,"group":"kwiat","like":"wrzosy","where":"ogrody i wrzosowiska","fact":"Wrzosiec ma drobne, dzwonkowate kwiaty i zimozielone listki."},
    # warzywa
    {"id":"por","kind":"plant","name":"por","latin":"Allium porrum","query":"leek vegetable","band":2,"group":"warzywo","like":"cebulowe","where":"warzywniki","fact":"Por ma długie, płaskie liście i białą część łodygi."},
    {"id":"seler","kind":"plant","name":"seler","latin":"Apium graveolens","query":"celeriac Apium graveolens","band":3,"group":"warzywo","like":"korzeniowe","where":"warzywniki","fact":"Seler korzeniowy tworzy dużą, kulistą bulwę pod ziemią."},
    {"id":"rzodkiewka","kind":"plant","name":"rzodkiewka","latin":"Raphanus sativus","query":"radish vegetable","band":1,"group":"warzywo","like":"korzeniowe","where":"ogrody, wiosną","fact":"Rzodkiewka szybko rośnie i ma ostry, chrupiący korzeń."},
    {"id":"cukinia","kind":"plant","name":"cukinia","latin":"Cucurbita pepo","query":"zucchini vegetable","band":2,"group":"warzywo","like":"dyniowate","where":"ogrody","fact":"Cukinia jest odmianą dyni o wydłużonych owocach."},
    {"id":"baklazan","kind":"plant","name":"bakłażan","latin":"Solanum melongena","query":"eggplant fruit","band":3,"group":"warzywo","like":"psiankowate","where":"ogrody i szklarnie","fact":"Bakłażan ma fioletową skórkę i należy do tej samej rodziny co pomidor."},
    {"id":"kalarepa","kind":"plant","name":"kalarepa","latin":"Brassica oleracea var. gongylodes","query":"kohlrabi","band":3,"group":"warzywo","like":"kapustne","where":"ogrody","fact":"Kalarepa ma zgrubiałą, jadalną łodygę nad ziemią."},
    {"id":"brukselka","kind":"plant","name":"brukselka","latin":"Brassica oleracea var. gemmifera","query":"Brussels sprout plant","band":3,"group":"warzywo","like":"kapustne","where":"ogrody i pola","fact":"Brukselka tworzy małe główki wzdłuż wysokiej łodygi."},
    {"id":"szparagi","kind":"plant","name":"szparagi","latin":"Asparagus officinalis","query":"asparagus spears plant","band":3,"group":"warzywo","like":"szparagi","where":"ogrody i pola","fact":"Jemy młode pędy szparaga, zanim zdążą się rozwinąć."},
    {"id":"batat","kind":"plant","name":"batat","latin":"Ipomoea batatas","query":"sweet potato","band":3,"group":"warzywo","like":"bulwy","where":"ciepłe uprawy","fact":"Batat ma słodkawy miąższ i nie jest bliskim krewnym ziemniaka."},
    {"id":"chrzan","kind":"plant","name":"chrzan","latin":"Armoracia rusticana","query":"horseradish root","band":3,"group":"warzywo","like":"korzeniowe","where":"ogrody","fact":"Chrzan ma ostry zapach i smak, a jemy jego korzeń."},
    {"id":"szczypiorek","kind":"plant","name":"szczypiorek","latin":"Allium schoenoprasum","query":"chives Allium schoenoprasum","band":2,"group":"warzywo","like":"cebulowe","where":"ogrody","fact":"Szczypiorek ma cienkie, rurkowate liście o smaku cebuli."},
    {"id":"bob","kind":"plant","name":"bób","latin":"Vicia faba","query":"broad bean pods","band":3,"group":"warzywo","like":"motylkowe","where":"ogrody i pola","fact":"Bób ma duże nasiona w grubych strąkach."},
    {"id":"kapusta-czerwona","kind":"plant","name":"kapusta czerwona","latin":"Brassica oleracea var. capitata f. rubra","query":"red cabbage","band":2,"group":"warzywo","like":"kapustne","where":"pola i ogrody","fact":"Kapusta czerwona ma fioletowe liście dzięki barwnikom w soku."},
    {"id":"jarmuz","kind":"plant","name":"jarmuż","latin":"Brassica oleracea var. sabellica","query":"kale plant","band":3,"group":"warzywo","like":"kapustne","where":"ogrody","fact":"Jarmuż nie zwija główki, tylko tworzy kędzierzawe liście."},
    {"id":"rabarbar","kind":"plant","name":"rabarbar","latin":"Rheum rhabarbarum","query":"rhubarb stalks","band":3,"group":"warzywo","like":"rabarbar","where":"ogrody","fact":"Z rabarbaru jemy ogonki liściowe, a same liście są niejadalne."},
    {"id":"pasternak","kind":"plant","name":"pasternak","latin":"Pastinaca sativa","query":"parsnip root","band":4,"group":"warzywo","like":"korzeniowe","where":"warzywniki","fact":"Pasternak ma jasny korzeń podobny do pietruszki, ale słodszy."},
    {"id":"rzepa","kind":"plant","name":"rzepa","latin":"Brassica rapa","query":"turnip vegetable","band":3,"group":"warzywo","like":"korzeniowe","where":"pola i ogrody","fact":"Rzepa ma okrągły korzeń, biały albo fioletowy u góry."},
    {"id":"szpinak","kind":"plant","name":"szpinak","latin":"Spinacia oleracea","query":"spinach leaves","band":2,"group":"warzywo","like":"lisciowe","where":"ogrody","fact":"Szpinak ma miękkie liście, które jemy świeże albo gotowane."},
    {"id":"rukola","kind":"plant","name":"rukola","latin":"Eruca vesicaria","query":"arugula leaves","band":3,"group":"warzywo","like":"lisciowe","where":"ogrody","fact":"Rukola ma pieprzne liście i należy do kapustowatych."},
    {"id":"koper","kind":"plant","name":"koper","latin":"Anethum graveolens","query":"dill plant","band":2,"group":"warzywo","like":"zioła","where":"ogrody","fact":"Koper ma pierzaste liście i pachnie, gdy się go rozetrze."},
    {"id":"dynia-olbrzymia","kind":"plant","name":"kabaczek","latin":"Cucurbita pepo","query":"yellow squash vegetable","band":4,"group":"warzywo","like":"dyniowate","where":"ogrody","fact":"Kabaczek to dynia o żółtej skórce, podobna kształtem do cukinii."},
    # owoce
    {"id":"winogrono","kind":"plant","name":"winogrono","latin":"Vitis vinifera","query":"grape bunch","band":2,"group":"owoc","like":"jagody","where":"winnice","fact":"Winogrona rosną w gronach na pnączu winorośli."},
    {"id":"arbuz","kind":"plant","name":"arbuz","latin":"Citrullus lanatus","query":"watermelon fruit","band":1,"group":"owoc","like":"dyniowate","where":"ciepłe pola","fact":"Arbuz ma zieloną skórkę i czerwony, bardzo soczysty miąższ."},
    {"id":"melon","kind":"plant","name":"melon","latin":"Cucumis melo","query":"melon fruit","band":2,"group":"owoc","like":"dyniowate","where":"ciepłe uprawy","fact":"Melon ma słodki miąższ i nasiona w środku owocu."},
    {"id":"borowka","kind":"plant","name":"borówka","latin":"Vaccinium myrtillus","query":"bilberry Vaccinium myrtillus","band":2,"group":"owoc","like":"jagody","where":"lasy iglaste","fact":"Borówka czarna barwi usta i palce na fioletowo."},
    {"id":"jezyna","kind":"plant","name":"jeżyna","latin":"Rubus fruticosus","query":"blackberry fruit","band":2,"group":"owoc","like":"jagody","where":"zarośla i skraje lasów","fact":"Jeżyna rośnie na kolczastych pędach i ciemnieje, gdy dojrzeje."},
    {"id":"grejpfrut","kind":"plant","name":"grejpfrut","latin":"Citrus paradisi","query":"grapefruit fruit","band":3,"group":"owoc","like":"cytrusy","where":"ciepłe kraje","fact":"Grejpfrut jest większy od pomarańczy i często lekko gorzkawy."},
    {"id":"mandarynka","kind":"plant","name":"mandarynka","latin":"Citrus reticulata","query":"mandarin orange fruit","band":2,"group":"owoc","like":"cytrusy","where":"ciepłe kraje","fact":"Mandarynkę łatwo obrać, bo skórka luźno przylega do miąższu."},
    {"id":"limonka","kind":"plant","name":"limonka","latin":"Citrus aurantiifolia","query":"lime fruit citrus","band":3,"group":"owoc","like":"cytrusy","where":"kraje tropikalne","fact":"Limonka jest zielona, mniejsza od cytryny i bardzo kwaśna."},
    {"id":"papaja","kind":"plant","name":"papaja","latin":"Carica papaya","query":"papaya fruit","band":4,"group":"owoc","like":"owoce-tropik","where":"kraje tropikalne","fact":"Papaja ma pomarańczowy miąższ i wiele czarnych nasion w środku."},
    {"id":"poziomka","kind":"plant","name":"poziomka","latin":"Fragaria vesca","query":"wild strawberry Fragaria vesca","band":2,"group":"owoc","like":"jagody","where":"lasy i polany","fact":"Poziomka jest mniejsza od truskawki i mocno pachnie."},
    {"id":"porzeczka-czarna","kind":"plant","name":"czarna porzeczka","latin":"Ribes nigrum","query":"black currant berries","band":3,"group":"owoc","like":"jagody","where":"ogrody","fact":"Czarna porzeczka ma ciemne owoce i mocny, charakterystyczny zapach."},
    {"id":"pigwa","kind":"plant","name":"pigwa","latin":"Cydonia oblonga","query":"quince fruit","band":4,"group":"owoc","like":"owoce-pestkowe","where":"sady","fact":"Pigwa jest twarda i cierpka na surowo, a po ugotowaniu pachnie."},
    {"id":"aronia","kind":"plant","name":"aronia","latin":"Aronia melanocarpa","query":"Aronia melanocarpa berries","band":3,"group":"owoc","like":"jagody","where":"ogrody i plantacje","fact":"Aronia ma ciemne, prawie czarne owoce o cierpkim smaku."},
    {"id":"zurawina","kind":"plant","name":"żurawina","latin":"Vaccinium oxycoccos","query":"cranberry fruit","band":3,"group":"owoc","like":"jagody","where":"torfowiska","fact":"Żurawina rośnie na bagnach i ma czerwone, kwaśne owoce."},
    {"id":"brzoskwinia-nekt","kind":"plant","name":"nektarynka","latin":"Prunus persica var. nucipersica","query":"nectarine fruit","band":3,"group":"owoc","like":"pestkowe","where":"sady","fact":"Nektarynka jest odmianą brzoskwini o gładkiej skórce."},
    {"id":"daktyl","kind":"plant","name":"daktyl","latin":"Phoenix dactylifera","query":"date palm fruit","band":4,"group":"owoc","like":"palmy","where":"oazy i suche, ciepłe kraje","fact":"Daktyle rosną na palmie daktylowej i są bardzo słodkie."},
]

known = {item["id"] for item in items}
for item in extra:
    if item["id"] not in known:
        items.append(item)
        known.add(item["id"])

for item in items:
    item["module"] = module_of(item) if item["kind"] == "animal" else (
        "drzewa" if item["id"] in TREE_IDS or item["id"] in {x["id"] for x in extra if x["id"] in {
            "topola","wiaz","jawor","robinia","platan","cyprys","tuja","leszczyna","orzech","osika",
            "daglezja","limba","glog","bez-czarny","eukaliptus","sekwojadendron","cedr","morwa"
        }} else
        "kwiaty" if item["id"] in FLOWER_IDS or item["group"] == "kwiat" else
        "warzywa" if item["id"] in VEG_IDS or item["group"] in {"warzywo", "zboże"} else
        "owoce" if item["id"] in FRUIT_IDS or item["group"] == "owoc" else
        None
    )
    if not item["module"]:
        raise SystemExit(f"nie przypisano {item['id']} {item['group']}")

path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n")
from collections import Counter
print(len(items), Counter(item["module"] for item in items))
