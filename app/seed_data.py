CATEGORIES = [
    ("laptops", "Ноутбуки", "Ноутбук"),
    ("monitors", "Мониторы", "Монитор"),
    ("desktops", "Компьютеры", "Компьютер"),
]

SPECS = {
    "laptops": [
        ("screen", "Диагональ экрана", "″", None),
        ("resolution", "Разрешение экрана", "", None),
        ("refresh", "Частота обновления", "Гц", "max"),
        ("cpu", "Процессор", "", None),
        ("cores", "Ядер процессора", "", "max"),
        ("ram", "Оперативная память", "ГБ", "max"),
        ("ssd", "Накопитель SSD", "ГБ", "max"),
        ("gpu", "Видеокарта", "", None),
        ("battery", "Аккумулятор", "Вт·ч", "max"),
        ("weight", "Вес", "кг", "min"),
        ("os", "Операционная система", "", None),
        ("warranty", "Гарантия", "мес.", "max"),
    ],
    "monitors": [
        ("diagonal", "Диагональ", "″", None),
        ("resolution", "Разрешение", "", None),
        ("panel", "Тип матрицы", "", None),
        ("refresh", "Частота обновления", "Гц", "max"),
        ("response", "Время отклика", "мс", "min"),
        ("brightness", "Яркость", "кд/м²", "max"),
        ("ports", "Разъёмы", "", None),
        ("stand", "Регулировка подставки", "", None),
        ("warranty", "Гарантия", "мес.", "max"),
    ],
    "desktops": [
        ("cpu", "Процессор", "", None),
        ("cores", "Ядер процессора", "", "max"),
        ("ram", "Оперативная память", "ГБ", "max"),
        ("ssd", "Накопитель SSD", "ГБ", "max"),
        ("gpu", "Видеокарта", "", None),
        ("vram", "Видеопамять", "ГБ", "max"),
        ("psu", "Блок питания", "Вт", None),
        ("case", "Корпус", "", None),
        ("os", "Операционная система", "", None),
        ("warranty", "Гарантия", "мес.", "max"),
    ],
}

VIEWS = ["вид спереди", "вид сбоку", "вид сзади"]


def laptop(slug, name, brand, price, stock, color, short, description, screen, resolution, refresh, cpu, cores, ram,
           ssd, gpu, battery, weight, os, warranty=12, featured=False):
    return dict(category="laptops", slug=slug, name=name, brand=brand, price=price, stock=stock, color=color,
                short=short, description=description, featured=featured,
                specs=dict(screen=screen, resolution=resolution, refresh=refresh, cpu=cpu, cores=cores, ram=ram,
                           ssd=ssd, gpu=gpu, battery=battery, weight=weight, os=os, warranty=warranty))


def monitor(slug, name, brand, price, stock, color, short, description, diagonal, resolution, panel, refresh, response,
            brightness, ports, stand, warranty=12, featured=False):
    return dict(category="monitors", slug=slug, name=name, brand=brand, price=price, stock=stock, color=color,
                short=short, description=description, featured=featured,
                specs=dict(diagonal=diagonal, resolution=resolution, panel=panel, refresh=refresh, response=response,
                           brightness=brightness, ports=ports, stand=stand, warranty=warranty))


def desktop(slug, name, brand, price, stock, color, short, description, cpu, cores, ram, ssd, gpu, vram, psu, case, os,
            warranty=12, featured=False):
    return dict(category="desktops", slug=slug, name=name, brand=brand, price=price, stock=stock, color=color,
                short=short, description=description, featured=featured,
                specs=dict(cpu=cpu, cores=cores, ram=ram, ssd=ssd, gpu=gpu, vram=vram, psu=psu, case=case, os=os,
                           warranty=warranty))


PRODUCTS = [
    laptop("asus-vivobook-16", "ASUS VivoBook 16 X1605VA", "ASUS", 57990, 12, "#8a94a6",
           "Большой экран 16″ для учёбы и работы с документами",
           "Ноутбук с экраном 16 дюймов и соотношением сторон 16:10: на экран помещается больше строк текста и таблиц. "
           "Восьмиядерный Core i5 справляется с офисными программами, браузером и простым монтажом. Полноразмерная "
           "клавиатура с цифровым блоком удобна для расчётов.",
           16, "1920×1200", 60, "Intel Core i5-13420H", 8, 16, 512, "Intel UHD Graphics", 42, 1.88, "без ОС"),
    laptop("lenovo-ideapad-slim-3", "Lenovo IdeaPad Slim 3 15IRH8", "Lenovo", 54990, 9, "#6b7280",
           "Лёгкий 15,6″ ноутбук на каждый день",
           "Тонкий металлический корпус весом 1,6 кг легко носить с собой на пары. Процессор Core i5 13-го поколения и "
           "16 ГБ памяти позволяют держать открытыми десятки вкладок. Есть быстрая зарядка: за 15 минут – до 2 часов "
           "работы.",
           15.6, "1920×1080", 60, "Intel Core i5-13420H", 8, 16, 512, "Intel UHD Graphics", 47, 1.62, "без ОС"),
    laptop("huawei-matebook-d16", "HUAWEI MateBook D 16 2024", "HUAWEI", 64990, 7, "#4b5563",
           "Ёмкий аккумулятор 70 Вт·ч и предустановленная Windows",
           "Ноутбук с самым ёмким аккумулятором среди офисных моделей каталога: до 12 часов работы с документами. "
           "Экран 16″ с тонкими рамками, сканер отпечатка в кнопке питания и Windows 11 Home сразу из коробки.",
           16, "1920×1200", 60, "Intel Core i5-12450H", 8, 16, 512, "Intel UHD Graphics", 70, 1.68, "Windows 11 Home"),
    laptop("apple-macbook-air-13-m3", "Apple MacBook Air 13 M3", "Apple", 119990, 5, "#c9ced6",
           "Тихий ноутбук без вентилятора с автономностью до 18 часов",
           "Корпус из алюминия весом 1,24 кг и пассивное охлаждение: ноутбук работает бесшумно при любой нагрузке. "
           "Чип M3 уверенно справляется с монтажом видео в Full HD и обработкой фотографий. Экран Liquid Retina с "
           "высокой плотностью пикселей.",
           13.6, "2560×1664", 60, "Apple M3", 8, 16, 256, "Apple M3, 10 ядер", 52.6, 1.24, "macOS",
           featured=True),
    laptop("asus-tuf-a15", "ASUS TUF Gaming A15 FA507NVR", "ASUS", 104990, 6, "#3f4650",
           "Игровой ноутбук с RTX 4060 и экраном 144 Гц",
           "Видеокарта GeForce RTX 4060 и восьмиядерный Ryzen 7 тянут современные игры на высоких настройках в Full HD. "
           "Экран 144 Гц делает картинку плавной, а аккумулятор 90 Вт·ч – самый ёмкий в категории. Корпус прошёл "
           "армейские тесты на прочность.",
           15.6, "1920×1080", 144, "AMD Ryzen 7 7435HS", 8, 16, 512, "NVIDIA GeForce RTX 4060, 8 ГБ", 90, 2.2,
           "без ОС", warranty=24, featured=True),
    laptop("msi-thin-15", "MSI Thin 15 B13VE", "MSI", 84990, 8, "#2f3742",
           "Доступный игровой ноутбук с RTX 4050",
           "Самый доступный ноутбук каталога с дискретной видеокартой RTX 4050. Подходит для киберспортивных игр, "
           "монтажа и 3D-моделирования на учёбе. Весит меньше двух килограммов – редкость для игровой модели.",
           15.6, "1920×1080", 144, "Intel Core i5-13420H", 8, 16, 512, "NVIDIA GeForce RTX 4050, 6 ГБ", 52.4, 1.86,
           "без ОС"),
    laptop("lenovo-legion-pro-5", "Lenovo Legion Pro 5 16IRX9", "Lenovo", 219990, 3, "#2b2e3a",
           "24 ядра, 32 ГБ памяти и экран 240 Гц",
           "Флагманская рабочая и игровая станция: Core i9-14900HX с 24 ядрами, RTX 4070 и 32 ГБ памяти. Экран "
           "2560×1600 с частотой 240 Гц и охват цветового пространства sRGB 100 %. Подходит для 3D-рендера и игр на "
           "максимальных настройках.",
           16, "2560×1600", 240, "Intel Core i9-14900HX", 24, 32, 1024, "NVIDIA GeForce RTX 4070, 8 ГБ", 80, 2.5,
           "без ОС", warranty=24),
    laptop("acer-swift-go-14", "Acer Swift Go 14 SFG14-73", "Acer", 99990, 0, "#9aa3ad",
           "Компактный ноутбук с OLED-экраном 2,8K",
           "OLED-экран 2880×1800 с глубоким чёрным цветом и частотой 90 Гц. Процессор Core Ultra 7 с 16 ядрами и "
           "встроенной графикой Intel Arc. Корпус 14″ весит 1,32 кг и помещается в любой рюкзак.",
           14, "2880×1800", 90, "Intel Core Ultra 7 155H", 16, 16, 1024, "Intel Arc Graphics", 65, 1.32,
           "Windows 11 Home"),

    monitor("xiaomi-a27i", "Xiaomi Monitor A27i", "Xiaomi", 11990, 25, "#2b2d31",
            "27″ IPS-монитор с частотой 100 Гц для дома и учёбы",
            "Недорогой монитор с большой диагональю и IPS-матрицей: цвета не искажаются при взгляде сбоку. Частота "
            "100 Гц делает прокрутку страниц и движение курсора плавнее обычных 60 Гц. Тонкие рамки с трёх сторон.",
            27, "1920×1080", "IPS", 100, 6, 250, "HDMI, VGA", "наклон", featured=True),
    monitor("aoc-24g2sp", "AOC 24G2SP", "AOC", 14990, 14, "#1f2125",
            "Игровой 23,8″ монитор: 165 Гц и 1 мс",
            "Популярный игровой монитор Full HD: частота 165 Гц и отклик 1 мс в киберспортивных играх. Подставка "
            "регулируется по высоте и наклону, есть разъёмы HDMI, DisplayPort и VGA.",
            23.8, "1920×1080", "IPS", 165, 1, 250, "2 × HDMI, DisplayPort, VGA", "высота, наклон"),
    monitor("samsung-odyssey-g5", "Samsung Odyssey G5 S27CG552", "Samsung", 24990, 10, "#16181c",
            "Изогнутый 27″ монитор 2560×1440 с частотой 165 Гц",
            "VA-матрица с изгибом 1000R охватывает поле зрения и даёт высокую контрастность 2500:1. Разрешение QHD "
            "даёт больше рабочего пространства, чем Full HD, при той же диагонали. Поддержка HDR10.",
            27, "2560×1440", "VA", 165, 1, 300, "HDMI, DisplayPort", "наклон", featured=True),
    monitor("lg-ultragear-27gr75q", "LG UltraGear 27GR75Q-B", "LG", 27990, 6, "#1c1d21",
            "QHD IPS-монитор с полностью регулируемой подставкой",
            "IPS-матрица с разрешением 2560×1440, частотой 165 Гц и откликом 1 мс. Подставка регулируется по высоте, "
            "наклону и повороту экрана, а сам экран можно повернуть вертикально для чтения кода и документов.",
            27, "2560×1440", "IPS", 165, 1, 300, "2 × HDMI, DisplayPort", "высота, наклон, поворот"),
    monitor("msi-mag-274qrf", "MSI MAG 274QRF QD E2", "MSI", 29990, 4, "#202228",
            "Самый быстрый QHD-монитор каталога – 180 Гц",
            "Матрица Rapid IPS с квантовыми точками: широкий цветовой охват и частота 180 Гц. Подходит и для игр, и "
            "для обработки фотографий. Есть порт USB-C с передачей изображения.",
            27, "2560×1440", "Rapid IPS", 180, 1, 300, "2 × HDMI, DisplayPort, USB-C", "высота, наклон, поворот"),
    monitor("dell-u2724d", "Dell UltraSharp U2724D", "Dell", 49990, 5, "#2a2c30",
            "Профессиональный монитор с матрицей IPS Black",
            "Матрица IPS Black даёт вдвое более глубокий чёрный цвет, чем обычный IPS, и точную цветопередачу с "
            "заводской калибровкой. Встроенный USB-концентратор: клавиатуру и мышь можно подключить прямо к монитору.",
            27, "2560×1440", "IPS Black", 120, 5, 350, "HDMI, DisplayPort, USB-концентратор", "высота, наклон, поворот",
            warranty=36),
    monitor("huawei-mateview-gt-34", "HUAWEI MateView GT 34", "HUAWEI", 39990, 3, "#3a3d44",
            "Ультраширокий 34″ монитор 21:9",
            "Экран 3440×1440 заменяет два монитора: удобно держать рядом редактор кода и браузер или монтажную "
            "линейку целиком. Изгиб 1500R, частота 165 Гц и встроенная звуковая панель в подставке.",
            34, "3440×1440", "VA", 165, 4, 350, "2 × HDMI, DisplayPort, USB-C", "высота, наклон"),
    monitor("asus-proart-pa279crv", "ASUS ProArt PA279CRV", "ASUS", 54990, 2, "#26282c",
            "4K-монитор для дизайна и монтажа видео",
            "Разрешение 3840×2160 и охват 99 % DCI-P3 для цветокоррекции и вёрстки. Порт USB-C заряжает ноутбук "
            "мощностью до 96 Вт по одному кабелю. Каждый монитор откалиброван на заводе.",
            27, "3840×2160", "IPS", 60, 5, 350, "2 × HDMI, DisplayPort, USB-C 96 Вт", "высота, наклон, поворот",
            warranty=36),

    desktop("hp-pro-tower-290", "HP Pro Tower 290 G9", "HP", 39990, 11, "#1d1f23",
            "Офисный компьютер с Windows 11 Pro",
            "Надёжный компьютер для офиса и учёбы: документы, браузер, видеосвязь. Windows 11 Pro уже установлена, "
            "есть свободные слоты для расширения памяти и второй накопитель.",
            "Intel Core i3-12100", 4, 8, 256, "Intel UHD Graphics 730", None, 180, "Tower", "Windows 11 Pro"),
    desktop("lenovo-ideacentre-3", "Lenovo IdeaCentre 3 07IRB8", "Lenovo", 52990, 6, "#25272c",
            "Домашний компьютер на Core i5 13-го поколения",
            "Компьютер для дома: учёба, фильмы, фоторедактор и нетребовательные игры. Десятиядерный Core i5 и 16 ГБ "
            "памяти – запас на несколько лет. Корпус компактнее обычного системного блока.",
            "Intel Core i5-13400", 10, 16, 512, "Intel UHD Graphics 730", None, 260, "Small Tower", "без ОС"),
    desktop("acer-aspire-xc-1785", "Acer Aspire XC-1785", "Acer", 54990, 4, "#2c2f35",
            "Компактный системный блок с Wi-Fi 6",
            "Корпус объёмом всего 8 литров ставится на стол рядом с монитором. Внутри Core i5-14400 с 10 ядрами, "
            "Wi-Fi 6 и Bluetooth – для подключения к сети не нужен кабель.",
            "Intel Core i5-14400", 10, 16, 512, "Intel UHD Graphics 730", None, 300, "Compact Tower", "без ОС"),
    desktop("apple-mac-mini-m4", "Apple Mac mini M4", "Apple", 79990, 8, "#cfd3d9",
            "Компьютер размером 13 × 13 см",
            "Самый компактный компьютер каталога: умещается на ладони и почти не слышен. Чип M4 с 10 ядрами справляется "
            "с монтажом видео в 4K и программированием. На передней панели – разъёмы USB-C и выход для наушников.",
            "Apple M4", 10, 16, 256, "Apple M4, 10 ядер", None, 155, "Mini", "macOS", featured=True),
    desktop("msi-mag-infinite-s3", "MSI MAG Infinite S3 14NUC5", "MSI", 99990, 5, "#18191d",
            "Готовый игровой компьютер с RTX 4060",
            "Игровой системный блок от производителя: Core i5-14400F, RTX 4060 и накопитель 1 ТБ. Продуманное "
            "охлаждение и подсветка передней панели. Подходит для игр в Full HD на высоких настройках.",
            "Intel Core i5-14400F", 10, 16, 1024, "NVIDIA GeForce RTX 4060", 8, 500, "Midi Tower", "без ОС"),
    desktop("kremniy-forsazh", "Кремний Форсаж R5", "Кремний", 109990, 7, "#111317",
            "Собственная сборка магазина для игр в QHD",
            "Сборка мастеров магазина: Ryzen 5 7500F, RTX 4060 Ti и 32 ГБ памяти DDR5. Каждый компьютер проходит "
            "трёхчасовой стресс-тест перед отправкой. Гарантия – 3 года, включая бесплатную чистку от пыли раз в год.",
            "AMD Ryzen 5 7500F", 6, 32, 1024, "NVIDIA GeForce RTX 4060 Ti", 8, 650, "Midi Tower", "без ОС",
            warranty=36, featured=True),
    desktop("asus-rog-strix-g16ch", "ASUS ROG Strix G16CH", "ASUS", 179990, 2, "#1a1b20",
            "Мощный игровой компьютер с RTX 4070 SUPER",
            "Core i7-14700F с 20 ядрами и RTX 4070 SUPER с 12 ГБ памяти – игры в QHD на максимальных настройках и "
            "стриминг одновременно. Корпус с ручкой для переноски и подсветкой Aura Sync.",
            "Intel Core i7-14700F", 20, 32, 1024, "NVIDIA GeForce RTX 4070 SUPER", 12, 750, "Midi Tower", "без ОС",
            warranty=24),
    desktop("kremniy-studio", "Кремний Студио R9", "Кремний", 249990, 3, "#0f1114",
            "Рабочая станция для 3D, монтажа и нейросетей",
            "Двенадцатиядерный Ryzen 9 7900, 64 ГБ памяти и RTX 4070 Ti SUPER с 16 ГБ видеопамяти: монтаж в 4K, "
            "рендер в Blender и запуск нейросетей локально. Тихое воздушное охлаждение и Windows 11 Pro.",
            "AMD Ryzen 9 7900", 12, 64, 2048, "NVIDIA GeForce RTX 4070 Ti SUPER", 16, 850, "Midi Tower",
            "Windows 11 Pro", warranty=36),
]

for product in PRODUCTS:
    product["images"] = [f"img/products/{product['slug']}-{n}.svg" for n in (1, 2, 3)]
    product["image"] = product["images"][0]


def format_value(value, unit):
    if value is None:
        return "—"
    if isinstance(value, float):
        text = f"{value:g}".replace(".", ",")
    elif isinstance(value, int):
        text = f"{value:,}".replace(",", " ")
    else:
        text = value
    if not unit:
        return text
    return f"{text}{unit}" if unit == "″" else f"{text} {unit}"
