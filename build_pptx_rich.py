import json
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

OUT = Path("out"); FIG = OUT / "fig"
meta = json.load(open(OUT / "results.json", encoding="utf-8"))
results = sorted(meta["results"], key=lambda x: x["MAE"])
best = results[0]

BG_DARK   = RGBColor(0x0D, 0x11, 0x17)
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
NAVY      = RGBColor(0x0F, 0x17, 0x2A)
SLATE     = RGBColor(0x33, 0x41, 0x55)
GRAY      = RGBColor(0x64, 0x74, 0x8B)
LIGHT     = RGBColor(0xF1, 0xF5, 0xF9)
BORDER    = RGBColor(0xE2, 0xE8, 0xF0)
TEAL      = RGBColor(0x14, 0xB8, 0xA6)
TEAL_BR   = RGBColor(0x2D, 0xD4, 0xBF)
TEAL_DK   = RGBColor(0x0F, 0x76, 0x6E)
TEAL_LT   = RGBColor(0xCC, 0xFB, 0xF1)
ORANGE    = RGBColor(0xF5, 0x9E, 0x0B)
ORANGE_LT = RGBColor(0xFE, 0xF3, 0xC7)
DARK_MUT  = RGBColor(0x94, 0xA3, 0xB8)

FONT = "Calibri"
MONO = "Consolas"

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
blank = prs.slide_layouts[6]


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid(); fill.fore_color.rgb = color


def tb(slide, x, y, w, h):
    return slide.shapes.add_textbox(x, y, w, h)


def _style_run(r, size, bold, color, font, italic):
    r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
    r.font.color.rgb = color; r.font.name = font


def add_text(slide, x, y, w, h, lines, size=14, bold=False, color=NAVY,
             align=PP_ALIGN.LEFT, font=FONT, line_spacing=1.15, italic=False):
    box = tb(slide, x, y, w, h)
    tf = box.text_frame; tf.word_wrap = True
    for m in ("margin_left","margin_right","margin_top","margin_bottom"):
        setattr(tf, m, Inches(0.02))
    if isinstance(lines, str):
        lines = lines.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        if not p.runs:
            r = p.add_run(); r.text = line
        for r in p.runs:
            _style_run(r, size, bold, color, font, italic)
        p.line_spacing = line_spacing
    return box


def add_bullets(slide, x, y, w, h, items, size=14, color=SLATE,
                space_after=6, bold=False):
    box = tb(slide, x, y, w, h)
    tf = box.text_frame; tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        for r in p.runs:
            _style_run(r, size, bold, color, FONT, False)
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
    return box


def card(slide, x, y, w, h, fill=LIGHT, border=BORDER, border_w=0.75, radius=0.08):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if border is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = border; sh.line.width = Pt(border_w)
    try:
        sh.adjustments[0] = radius
    except Exception:
        pass
    try:
        sh.shadow.inherit = False
    except Exception:
        pass
    return sh


def num_circle(slide, x, y, d, num, fill=NAVY, text_color=WHITE, font_size=18):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, d, d)
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    tf = sh.text_frame; tf.word_wrap = False
    p = tf.paragraphs[0]; p.text = str(num); p.alignment = PP_ALIGN.CENTER
    for r in p.runs:
        _style_run(r, font_size, True, text_color, FONT, False)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    try:
        sh.shadow.inherit = False
    except Exception:
        pass
    return sh


def section_label(slide, text, color=TEAL_DK):
    add_text(slide, Inches(0.6), Inches(0.35), Inches(10), Inches(0.35),
             text.upper(), size=11, bold=True, color=color)


def slide_title(slide, text, size=28):
    add_text(slide, Inches(0.6), Inches(0.65), SW - Inches(1.2), Inches(0.95),
             text, size=size, bold=True, color=NAVY, line_spacing=1.0)


def footer(slide, page, color=GRAY):
    add_text(slide, Inches(0.6), SH - Inches(0.45), Inches(8), Inches(0.3),
             "Мини-проект · Тема 1 · ARIMA vs ML · AirPassengers",
             size=9, color=color)
    add_text(slide, SW - Inches(1.0), SH - Inches(0.45), Inches(0.4), Inches(0.3),
             str(page), size=9, color=color, align=PP_ALIGN.RIGHT)


# ============================== 1. TITLE (dark) ==============================
s = prs.slides.add_slide(blank); set_bg(s, BG_DARK)
add_text(s, Inches(0.7), Inches(0.55), Inches(8), Inches(0.4),
         "МИНИ-ПРОЕКТ · ВРЕМЕННЫЕ РЯДЫ · 2026",
         size=11, bold=True, color=TEAL_BR)
add_text(s, Inches(0.7), Inches(1.15), Inches(7.1), Inches(1.8),
         "ARIMA против ML\nдля прогноза\nвременных рядов",
         size=34, bold=True, color=WHITE, line_spacing=1.05)
add_text(s, Inches(0.7), Inches(3.55), Inches(7.0), Inches(0.8),
         "AirPassengers · 144 наблюдения · 6 моделей · честный бэктест",
         size=14, color=DARK_MUT)
s.shapes.add_picture(str(FIG / "hero_dark.png"), Inches(7.9), Inches(0.85),
                     width=Inches(5.3))

add_text(s, Inches(0.7), Inches(5.45), Inches(7), Inches(0.35),
         "АВТОРЫ", size=10, bold=True, color=TEAL_BR)
add_text(s, Inches(0.7), Inches(5.8), Inches(7.1), Inches(1.2),
         ["Милехин Виктор · группа МИБСИ261",
          "Дисциплина «Промышленное программирование на Python»",
          "Преподаватель: к.т.н. Неклюдов А. А."],
         size=11, color=RGBColor(0xCB, 0xD5, 0xE1), line_spacing=1.4)
footer(s, 1, color=DARK_MUT)


# ============================== 2. RESULT ==============================
s = prs.slides.add_slide(blank)
section_label(s, "РЕЗУЛЬТАТ ПРОЕКТА")
slide_title(s, "Что получилось: система сравнения, а не один график")

kpis = [
    ("144", "наблюдения AirPassengers"),
    ("6",   "моделей: ARIMA, naive, seasonal, LR, RF, GB"),
    ("24",  "точки в отложенном тесте (2 года)"),
    ("7",   "лаговых и сезонных признаков"),
]
kw = (SW - Inches(1.2) - Inches(0.9)) / 4
for i, (v, l) in enumerate(kpis):
    x = Inches(0.6) + i * (kw + Inches(0.3))
    card(s, x, Inches(1.7), kw, Inches(1.65), fill=LIGHT, border=BORDER)
    add_text(s, x + Inches(0.2), Inches(1.85), kw - Inches(0.4), Inches(0.85),
             v, size=44, bold=True, color=TEAL_DK)
    add_text(s, x + Inches(0.2), Inches(2.7), kw - Inches(0.4), Inches(0.55),
             l, size=11, color=SLATE, line_spacing=1.1)

blocks = [
    ("Полный цикл", "AirPassengers → EDA → ARIMA(2,1,2) и ML → бэктест → отчёт и ноутбук."),
    ("Честная оценка", "MAE, RMSE, MAPE на 24 отложенных точках; naive и seasonal naive как бейзлайны."),
    ("Воспроизводимо", "Один скрипт, один ноутбук, один отчёт; фиксированные seed и разбиение."),
]
bw = (SW - Inches(1.2) - Inches(0.6)) / 3
for i, (h, body) in enumerate(blocks):
    x = Inches(0.6) + i * (bw + Inches(0.3))
    card(s, x, Inches(3.7), bw, Inches(2.6), fill=WHITE, border=BORDER)
    num_circle(s, x + Inches(0.25), Inches(3.9), Inches(0.55), i + 1, fill=NAVY)
    add_text(s, x + Inches(0.95), Inches(3.95), bw - Inches(1.1), Inches(0.5),
             h, size=15, bold=True, color=NAVY)
    add_text(s, x + Inches(0.25), Inches(4.6), bw - Inches(0.5), Inches(1.7),
             body, size=12, color=SLATE, line_spacing=1.25)
footer(s, 2)


# ============================== 3. PROBLEM STATEMENT ==============================
s = prs.slides.add_slide(blank)
section_label(s, "ПОСТАНОВКА ЗАДАЧИ")
slide_title(s, "Что предсказываем и как измеряем качество")

card(s, Inches(0.6), Inches(1.7), Inches(6.0), Inches(4.6), fill=LIGHT, border=BORDER)
add_text(s, Inches(0.85), Inches(1.85), Inches(5.5), Inches(0.4),
         "Задача", size=16, bold=True, color=TEAL_DK)
add_text(s, Inches(0.85), Inches(2.3), Inches(5.5), Inches(1.2),
         "По истории ряда y₁…y_T построить ŷ_{T+h} = f(y₁…y_T) "
         "и минимизировать ошибку на отложенных 24 месяцах.",
         size=13, color=SLATE, line_spacing=1.3)
add_bullets(s, Inches(0.85), Inches(3.7), Inches(5.5), Inches(2.3), [
    "Разбиение: 120 train / 24 test (хронологически)",
    "Горизонт: h = 1…24 месяца",
    "6 моделей: ARIMA(2,1,2), naive, seasonal naive, LR, RF, GB",
], size=12, color=SLATE)

card(s, Inches(6.8), Inches(1.7), Inches(6.0), Inches(4.6), fill=WHITE, border=BORDER)
add_text(s, Inches(7.05), Inches(1.85), Inches(5.5), Inches(0.4),
         "Метрики", size=16, bold=True, color=TEAL_DK)
met_lines = [
    ("MAE",  "= (1/H) · Σ |yₜ − ŷₜ|"),
    ("RMSE", "= √[(1/H) · Σ (yₜ − ŷₜ)²]"),
    ("MAPE", "= (100%/H) · Σ |(yₜ − ŷₜ) / yₜ|"),
]
for i, (name, formula) in enumerate(met_lines):
    y = Inches(2.35) + i * Inches(1.15)
    add_text(s, Inches(7.05), y, Inches(1.3), Inches(0.4),
             name, size=14, bold=True, color=NAVY, font=MONO)
    add_text(s, Inches(8.4), y, Inches(4.2), Inches(0.4),
             formula, size=13, color=SLATE, font=MONO)
add_text(s, Inches(7.05), Inches(5.65), Inches(5.5), Inches(0.6),
         "MAE и RMSE — в единицах ряда, MAPE — в процентах. MAPE удобна для разных масштабов.",
         size=11, italic=True, color=GRAY)
footer(s, 3)


# ============================== 4. DATA / EDA ==============================
s = prs.slides.add_slide(blank)
section_label(s, "ДАННЫЕ")
slide_title(s, "AirPassengers: тренд, сезонность, нестационарность")

card(s, Inches(0.6), Inches(1.7), Inches(7.2), Inches(4.8), fill=WHITE, border=BORDER)
s.shapes.add_picture(str(FIG / "eda.png"), Inches(0.75), Inches(1.85), width=Inches(6.9))

stats = [
    ("144",     "наблюдения (1949–1960)"),
    ("12",      "месяцев — период сезонности"),
    ("p = 0.99","ADF: ряд нестационарен → d = 1"),
]
for i, (v, l) in enumerate(stats):
    y = Inches(1.7) + i * Inches(1.05)
    card(s, Inches(8.1), y, Inches(4.6), Inches(0.9), fill=LIGHT, border=BORDER)
    add_text(s, Inches(8.3), y + Inches(0.2), Inches(1.9), Inches(0.55),
             v, size=20, bold=True, color=TEAL_DK, font=MONO)
    add_text(s, Inches(10.25), y + Inches(0.22), Inches(2.35), Inches(0.55),
             l, size=11, color=SLATE)

add_text(s, Inches(0.6), Inches(6.6), SW - Inches(1.2), Inches(0.4),
         "ACF/PACF (см. отчёт, рис. 2) подтверждают автокорреляцию; для ARIMA нужна разность d = 1.",
         size=11, italic=True, color=GRAY)
footer(s, 4)


# ============================== 5. ARIMA ==============================
s = prs.slides.add_slide(blank)
section_label(s, "ARIMA(p, d, q)")
slide_title(s, "Классическая модель: φ(B)·Δᵈyₜ = θ(B)·εₜ")

card(s, Inches(0.6), Inches(1.65), SW - Inches(1.2), Inches(1.15),
     fill=NAVY, border=None)
add_text(s, Inches(0.9), Inches(1.85), SW - Inches(1.8), Inches(0.6),
         "φ(B) · Δᵈ yₜ  =  θ(B) · εₜ",
         size=30, bold=True, color=WHITE, align=PP_ALIGN.CENTER, font=MONO)
add_text(s, Inches(0.9), Inches(2.45), SW - Inches(1.8), Inches(0.4),
         "φ(B) = 1 − φ₁B − … − φₚBᵖ     θ(B) = 1 + θ₁B + … + θqBq     εₜ ∼ N(0, σ²)",
         size=12, color=TEAL_BR, align=PP_ALIGN.CENTER, font=MONO)

items = [
    ("p = 2",     "два лага авторегрессии —\nкраткосрочная инерция"),
    ("d = 1",     "одна разность убирает\nнестационарность"),
    ("q = 2",     "два лага ошибки —\nкоррекция шоков"),
    ('trend="t"', "дрейф: без него\nпрогноз плоский"),
]
w = (SW - Inches(1.2) - Inches(0.9)) / 4
for i, (h, body) in enumerate(items):
    x = Inches(0.6) + i * (w + Inches(0.3))
    card(s, x, Inches(3.05), w, Inches(2.55), fill=LIGHT, border=BORDER)
    num_circle(s, x + Inches(0.25), Inches(3.25), Inches(0.55), i + 1, fill=TEAL_DK)
    add_text(s, x + Inches(0.25), Inches(3.95), w - Inches(0.5), Inches(0.55),
             h, size=20, bold=True, color=NAVY, font=MONO)
    add_text(s, x + Inches(0.25), Inches(4.5), w - Inches(0.5), Inches(1.0),
             body, size=12, color=SLATE, line_spacing=1.2)

card(s, Inches(0.6), Inches(5.75), SW - Inches(1.2), Inches(0.95),
     fill=ORANGE_LT, border=ORANGE)
add_text(s, Inches(0.85), Inches(5.9), SW - Inches(1.7), Inches(0.7),
         "Важно: ARIMA(2,1,2) без сезонного блока не улавливает сезонность 12 месяцев. "
         "Для AirPassengers классическая модель — SARIMA(p,d,q)(P,D,Q)₁₂. "
         "Это ограничение конфигурации, а не подхода.",
         size=12, color=NAVY, line_spacing=1.25)
footer(s, 5)


# ============================== 6. ML MODELS ==============================
s = prs.slides.add_slide(blank)
section_label(s, "ML-ПОДХОД")
slide_title(s, "Лаги + сезонные признаки → табличная регрессия")

card(s, Inches(0.6), Inches(1.65), SW - Inches(1.2), Inches(1.05),
     fill=LIGHT, border=BORDER)
add_text(s, Inches(0.85), Inches(1.85), SW - Inches(1.7), Inches(0.7),
         "Xₜ = (yₜ₋₁, yₜ₋₂, yₜ₋₃, yₜ₋₁₂, sin(2πmₜ/12), cos(2πmₜ/12), ȳₜ₋₁..ₜ₋₃, ȳₜ₋₁..ₜ₋₁₂)",
         size=15, color=NAVY, align=PP_ALIGN.CENTER, font=MONO)

models = [
    ("Linear Regression",     "Линейная комбинация\n7 признаков",
     "baseline · 1 параметр на признак"),
    ("Random Forest",         "n = 300 · depth = 6\n7 признаков",
     "нелинейность · устойчив к выбросам"),
    ("HistGradientBoosting",  "n = 300 · depth = 4\nη = 0.05 · 7 признаков",
     "градиентный бустинг"),
]
w = (SW - Inches(1.2) - Inches(0.6)) / 3
for i, (h, body, note) in enumerate(models):
    x = Inches(0.6) + i * (w + Inches(0.3))
    card(s, x, Inches(3.0), w, Inches(3.25), fill=WHITE, border=BORDER)
    num_circle(s, x + Inches(0.25), Inches(3.2), Inches(0.55), i + 1, fill=TEAL_DK)
    add_text(s, x + Inches(0.25), Inches(3.85), w - Inches(0.5), Inches(0.6),
             h, size=15, bold=True, color=NAVY)
    add_text(s, x + Inches(0.25), Inches(4.45), w - Inches(0.5), Inches(0.95),
             body, size=12, color=SLATE, line_spacing=1.25)
    add_text(s, x + Inches(0.25), Inches(5.55), w - Inches(0.5), Inches(0.55),
             note, size=10, italic=True, color=GRAY)
footer(s, 6)


# ============================== 7. ALGORITHM (6 steps) ==============================
s = prs.slides.add_slide(blank)
section_label(s, "АЛГОРИТМ")
slide_title(s, "Как обучается и формируется прогноз")

steps = [
    ("Загрузка", "AirPassengers\nзахардкожен (144)"),
    ("EDA",      "тренд, сезонность,\nADF, ACF/PACF"),
    ("Split",    "120 train /\n24 test (хронология)"),
    ("ARIMA",    "ARIMA(2,1,2)\nfit + 95% CI"),
    ("ML",       "лаги + sin/cos\n+ rolling → 3 модели"),
    ("Метрики",  "MAE, RMSE, MAPE\n+ naive baseline"),
]
# 2 ряда × 3 колонки
w = (SW - Inches(1.2) - Inches(0.6)) / 3
h = Inches(2.0)
for i, (h_text, body) in enumerate(steps):
    col = i % 3
    row = i // 3
    x = Inches(0.6) + col * (w + Inches(0.3))
    y = Inches(1.7) + row * (h + Inches(0.25))
    card(s, x, y, w, h, fill=LIGHT, border=BORDER)
    num_circle(s, x + (w - Inches(0.65)) / 2, y + Inches(0.2),
               Inches(0.65), i + 1, fill=NAVY, font_size=22)
    add_text(s, x + Inches(0.2), y + Inches(1.0), w - Inches(0.4), Inches(0.4),
             h_text, size=15, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    add_text(s, x + Inches(0.2), y + Inches(1.45), w - Inches(0.4), Inches(0.5),
             body, size=11, color=SLATE, align=PP_ALIGN.CENTER, line_spacing=1.15)

add_text(s, Inches(0.6), Inches(6.55), SW - Inches(1.2), Inches(0.4),
         "Модель обучается заново на каждом запуске — в бэктесте нет утечки будущего.",
         size=11, italic=True, color=GRAY, align=PP_ALIGN.CENTER)
footer(s, 7)


# ============================== 8. METRICS ==============================
s = prs.slides.add_slide(blank)
section_label(s, "МЕТРИКИ КАЧЕСТВА")
slide_title(s, "MAE, RMSE, MAPE — три метрики, три акцента")

mets = [
    ("MAE",  "(1/H) · Σ |yₜ − ŷₜ|",
     "Средняя абсолютная ошибка. В единицах ряда. Устойчива к выбросам."),
    ("RMSE", "√[(1/H) · Σ (yₜ − ŷₜ)²]",
     "Корень из средней квадратичной. Штрафует большие промахи сильнее."),
    ("MAPE", "(100%/H) · Σ |(yₜ − ŷₜ) / yₜ|",
     "Средняя абсолютная ошибка в %. Удобна для разных масштабов."),
]
w = (SW - Inches(1.2) - Inches(0.6)) / 3
for i, (h, formula, body) in enumerate(mets):
    x = Inches(0.6) + i * (w + Inches(0.3))
    card(s, x, Inches(1.7), w, Inches(3.7), fill=WHITE, border=BORDER)
    add_text(s, x + Inches(0.3), Inches(1.9), w - Inches(0.6), Inches(0.6),
             h, size=26, bold=True, color=TEAL_DK, font=MONO)
    add_text(s, x + Inches(0.3), Inches(2.6), w - Inches(0.6), Inches(0.6),
             formula, size=12, color=NAVY, font=MONO)
    add_text(s, x + Inches(0.3), Inches(3.5), w - Inches(0.6), Inches(1.6),
             body, size=12, color=SLATE, line_spacing=1.3)

add_text(s, Inches(0.6), Inches(5.7), SW - Inches(1.2), Inches(0.5),
         "Все метрики считаются на одних и тех же 24 отложенных точках — сравнение честное.",
         size=12, italic=True, color=GRAY)
footer(s, 8)


# ============================== 9. RESULTS ==============================
s = prs.slides.add_slide(blank)
section_label(s, "РЕЗУЛЬТАТЫ")
slide_title(s, "Таблица метрик и визуализация: лучший — " + best["model"])

# Table
n_rows = len(results) + 1
tbl_w = Inches(6.8); tbl_h = Inches(3.8)
table = s.shapes.add_table(n_rows, 4, Inches(0.6), Inches(1.7), tbl_w, tbl_h).table
table.columns[0].width = Inches(2.6)
table.columns[1].width = Inches(1.3)
table.columns[2].width = Inches(1.4)
table.columns[3].width = Inches(1.5)

headers = ["Модель", "MAE", "RMSE", "MAPE, %"]
for j, h in enumerate(headers):
    cell = table.cell(0, j)
    cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
    cell.text_frame.text = h
    p = cell.text_frame.paragraphs[0]
    if not p.runs:
        r = p.add_run(); r.text = h
    for r in p.runs:
        _style_run(r, 12, True, WHITE, FONT, False)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    try: cell.margin_left = Inches(0.08); cell.margin_right = Inches(0.08)
    except Exception: pass

for i, r in enumerate(results, start=1):
    vals = [r["model"], f"{r['MAE']:.2f}", f"{r['RMSE']:.2f}", f"{r['MAPE']:.2f}"]
    for j, v in enumerate(vals):
        cell = table.cell(i, j)
        cell.fill.solid()
        if i == 1:
            cell.fill.fore_color.rgb = TEAL_LT
        else:
            cell.fill.fore_color.rgb = WHITE if i % 2 == 1 else LIGHT
        cell.text_frame.text = v
        p = cell.text_frame.paragraphs[0]
        if not p.runs:
            rr = p.add_run(); rr.text = v
        for rr in p.runs:
            _style_run(rr, 11, i == 1,
                       TEAL_DK if i == 1 else SLATE, FONT, False)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        try: cell.margin_left = Inches(0.08); cell.margin_right = Inches(0.08)
        except Exception: pass

# Right: bar chart
s.shapes.add_picture(str(FIG / "metrics_bar.png"), Inches(7.7), Inches(1.7),
                     width=Inches(5.0))

# Best model highlight
card(s, Inches(0.6), Inches(5.65), SW - Inches(1.2), Inches(0.95),
     fill=TEAL_LT, border=TEAL)
add_text(s, Inches(0.9), Inches(5.8), SW - Inches(1.8), Inches(0.6),
         f"Лучшая модель: {best['model']} — MAE = {best['MAE']:.2f}, MAPE = {best['MAPE']:.2f}%",
         size=15, bold=True, color=TEAL_DK, align=PP_ALIGN.CENTER)
footer(s, 9)


# ============================== 10. BACKTEST ==============================
s = prs.slides.add_slide(blank)
section_label(s, "БЭКТЕСТ · ЧЕСТНО")
slide_title(s, "Что показал бэктест: ARIMA без сезонности уступает ML")

card(s, Inches(0.6), Inches(1.7), Inches(7.4), Inches(4.8),
     fill=WHITE, border=BORDER)
s.shapes.add_picture(str(FIG / "forecasts.png"), Inches(0.75), Inches(1.85),
                     width=Inches(7.1))

expl = [
    ("Naive (115.25)",   "Последнее значение — самый слабый baseline."),
    ("Seasonal Naive (47.58)", "12 месяцев назад — учитывает сезон."),
    ("ARIMA(2,1,2) (69.11)",   "Без SARIMA не улавливает сезонность."),
    ("Linear Regression (14.93)", "Лучший результат: лаги + sin/cos + rolling."),
]
for i, (h, body) in enumerate(expl):
    y = Inches(1.7) + i * Inches(1.2)
    card(s, Inches(8.3), y, Inches(4.4), Inches(1.05), fill=LIGHT, border=BORDER)
    add_text(s, Inches(8.55), y + Inches(0.12), Inches(4.05), Inches(0.4),
             h, size=12, bold=True, color=NAVY)
    add_text(s, Inches(8.55), y + Inches(0.5), Inches(4.05), Inches(0.5),
             body, size=10, color=SLATE, line_spacing=1.2)

add_text(s, Inches(0.6), Inches(6.65), SW - Inches(1.2), Inches(0.4),
         "Вывод: для AirPassengers классическая модель должна включать сезонный блок — SARIMA.",
         size=12, italic=True, color=GRAY)
footer(s, 10)


# ============================== 11. RELIABILITY / LIMITS ==============================
s = prs.slides.add_slide(blank)
section_label(s, "НАДЁЖНОСТЬ И ОГРАНИЧЕНИЯ")
slide_title(s, "Как обеспечена воспроизводимость и что честно признаём")

blocks = [
    ("01", "Единый источник данных",
     "AirPassengers захардкожен в коде — нет зависимости от сети и внешних датасетов."),
    ("02", "Хронологическое разбиение",
     "120 train / 24 test. Модели обучаются только на прошлом — без утечки будущего."),
    ("03", "Один и тот же test",
     "Все 6 моделей сравниваются на одних и тех же 24 точках — сравнение честное."),
    ("04", "Ограничения названы",
     "Одно разбиение, один ряд, ARIMA(2,1,2) без SARIMA, 24 тестовые точки — метрики шумные."),
]
w = (SW - Inches(1.2) - Inches(0.3)) / 2
h = Inches(2.0)
for i, (num, h_text, body) in enumerate(blocks):
    col = i % 2; row = i // 2
    x = Inches(0.6) + col * (w + Inches(0.3))
    y = Inches(1.7) + row * (h + Inches(0.2))
    card(s, x, y, w, h, fill=WHITE, border=BORDER)
    add_text(s, x + Inches(0.25), y + Inches(0.15), Inches(0.9), Inches(0.55),
             num, size=26, bold=True, color=TEAL_DK, font=MONO)
    add_text(s, x + Inches(1.2), y + Inches(0.2), w - Inches(1.45), Inches(0.5),
             h_text, size=14, bold=True, color=NAVY)
    add_text(s, x + Inches(0.25), y + Inches(0.75), w - Inches(0.5), Inches(1.2),
             body, size=11, color=SLATE, line_spacing=1.25)
footer(s, 11)


# ============================== 12. CONCLUSIONS ==============================
s = prs.slides.add_slide(blank)
section_label(s, "ВЫВОДЫ")
slide_title(s, "Итоги: что важно услышать преподавателю")

items = [
    ("ML с правильными признаками",
     "Лаги + сезонные sin/cos + rolling обходят ARIMA(2,1,2) на AirPassengers."),
    ("ARIMA без SARIMA — потолок",
     "Без сезонной компоненты ARIMA проигрывает даже seasonal naive."),
    ("Честные бейзлайны",
     "Naive, seasonal naive и 95% CI показывают неопределённость прогноза."),
    ("Полный цикл воспроизводим",
     "Один скрипт и ноутбук: EDA → модели → метрики → графики → отчёт."),
]
w = (SW - Inches(1.2) - Inches(0.9)) / 4
for i, (h, body) in enumerate(items):
    x = Inches(0.6) + i * (w + Inches(0.3))
    card(s, x, Inches(1.7), w, Inches(2.6), fill=LIGHT, border=BORDER)
    num_circle(s, x + Inches(0.25), Inches(1.9), Inches(0.55), i + 1, fill=TEAL_DK)
    add_text(s, x + Inches(0.25), Inches(2.55), w - Inches(0.5), Inches(0.85),
             h, size=13, bold=True, color=NAVY)
    add_text(s, x + Inches(0.25), Inches(3.35), w - Inches(0.5), Inches(0.9),
             body, size=11, color=SLATE, line_spacing=1.2)

# Dark footer block
card(s, Inches(0.6), Inches(4.8), SW - Inches(1.2), Inches(1.9),
     fill=BG_DARK, border=None)
add_text(s, Inches(0.9), Inches(5.0), SW - Inches(1.8), Inches(0.4),
         "Не магия LLM, а инженерный конвейер:",
         size=11, color=TEAL_BR)
add_text(s, Inches(0.9), Inches(5.35), SW - Inches(1.8), Inches(0.6),
         "данные → EDA → модели → бэктест → выводы",
         size=18, bold=True, color=WHITE)
add_text(s, Inches(0.9), Inches(6.05), SW - Inches(1.8), Inches(0.4),
         "Милехин Виктор · группа МИБСИ261 · github.com/vmilekhin/mini_project_ts",
         size=11, color=RGBColor(0xCB, 0xD5, 0xE1))
footer(s, 12)


prs.save("presentation_v2.pptx")
print("Wrote presentation_v2.pptx (", len(prs.slides), "slides )")
