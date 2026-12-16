import json
from pathlib import Path
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

OUT = Path("out")
meta = json.load(open(OUT / "results.json", encoding="utf-8"))
results = sorted(meta["results"], key=lambda x: x["MAE"])
best = results[0]

PRIMARY = RGBColor(0x1F, 0x4E, 0x79)
ACCENT = RGBColor(0x2E, 0x75, 0xB6)
LIGHT = RGBColor(0xDD, 0xEB, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x33, 0x33, 0x33)
GRAY = RGBColor(0x66, 0x66, 0x66)
GREEN = RGBColor(0x27, 0xAE, 0x60)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW = prs.slide_width
SH = prs.slide_height
blank = prs.slide_layouts[6]


def add_title(slide, text, size=32):
    box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), SW - Inches(1.0), Inches(0.9))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size); p.font.bold = True; p.font.color.rgb = PRIMARY
    return box


def add_text(slide, text, left, top, width, height, size=16, bold=False, color=DARK,
             align=PP_ALIGN.LEFT, italic=False):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame; tf.word_wrap = True
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(size); p.font.bold = bold; p.font.italic = italic
        p.font.color.rgb = color; p.alignment = align
    return box


def add_bullets(slide, items, left, top, width, height, size=16, color=DARK):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame; tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(size); p.font.color.rgb = color
        p.space_after = Pt(8)
    return box


def add_box(slide, x, y, w, h, text, fill=LIGHT, line=PRIMARY, size=14, bold=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    shape.fill.solid(); shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line; shape.line.width = Pt(1.5)
    tf = shape.text_frame; tf.word_wrap = True; tf.text = text
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for p in tf.paragraphs:
        p.font.size = Pt(size); p.font.bold = bold
        p.font.color.rgb = DARK; p.alignment = PP_ALIGN.CENTER
    return shape


def add_table(slide, data, x, y, w, h, col_widths=None, font_size=14, header_size=14):
    rows, cols = len(data), len(data[0])
    table = slide.shapes.add_table(rows, cols, x, y, w, h).table
    if col_widths:
        for j, cw in enumerate(col_widths):
            table.columns[j].width = cw
    for i, row in enumerate(data):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.text = str(val)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if i == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = PRIMARY
                for p in cell.text_frame.paragraphs:
                    p.font.bold = True; p.font.size = Pt(header_size)
                    p.font.color.rgb = WHITE; p.alignment = PP_ALIGN.CENTER
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if i % 2 == 1 else LIGHT
                for p in cell.text_frame.paragraphs:
                    p.font.size = Pt(font_size); p.font.color.rgb = DARK
    return table


# ---------- 1. Титул ----------
s = prs.slides.add_slide(blank)
add_title(s, "Мини-проект: прогнозирование временных рядов", size=28)
add_text(s, "Сравнение ARIMA и простых ML-моделей", Inches(1), Inches(2.6),
         SW - Inches(2), Inches(1), size=24, bold=True, color=ACCENT)
add_text(s, "Тема 1. Дисциплина «Адаптационный курс по машинному обучению и математике»",
         Inches(1), Inches(4), SW - Inches(2), Inches(0.6), size=16, color=GRAY)
add_text(s, "Выполнил: Милехин В. В., группа МИБСИ261", Inches(1), Inches(5),
         SW - Inches(2), Inches(0.6), size=16, color=DARK)
add_text(s, "2026", Inches(1), Inches(6.5), SW - Inches(2), Inches(0.5),
         size=14, color=GRAY, align=PP_ALIGN.CENTER)

# ---------- 2. Задача / объект / результат ----------
s = prs.slides.add_slide(blank)
add_title(s, "Задача, объект и результат")

cards = [
    ("Задача", "Сравнить ARIMA(2,1,2) и простые ML-модели\n(Linear Regression, RF, HistGradientBoosting)\nна одной задаче прогнозирования ВР"),
    ("Объект", "Временной ряд AirPassengers —\nмесячные данные 1949–1960,\n144 наблюдения"),
    ("Результат", "Таблица метрик MAE / RMSE / MAPE\nна отложенном периоде (24 мес.)\nи вывод о применимости подходов"),
]
card_w = Inches(3.8); card_h = Inches(2.4)
gap = Inches(0.3)
total_w = card_w * 3 + gap * 2
x0 = (SW - total_w) / 2
for i, (h, body) in enumerate(cards):
    x = x0 + i * (card_w + gap)
    add_box(s, x, Inches(1.5), card_w, card_h, "", fill=LIGHT, line=PRIMARY)
    add_text(s, h, x, Inches(1.6), card_w, Inches(0.5), size=18, bold=True,
             color=PRIMARY, align=PP_ALIGN.CENTER)
    add_text(s, body, x + Inches(0.2), Inches(2.3), card_w - Inches(0.4),
             card_h - Inches(0.9), size=12, color=DARK, align=PP_ALIGN.CENTER)

# ---------- 3. Постановка задачи ----------
s = prs.slides.add_slide(blank)
add_title(s, "Постановка задачи и метрики")
add_bullets(s, [
    "Дано: временной ряд y₁,…,y_T, шаг Δt (месячные данные)",
    f"Разбиение: T = {meta['n_total']}, H = {meta['n_test']} (тест — последние {meta['n_test']} мес.)",
    "Требуется построить модель ŷ_(T+h) = f(y₁,…,y_T), минимизирующую ошибку на тесте",
], Inches(0.7), Inches(1.3), SW - Inches(1.4), Inches(2.5), size=16)

add_box(s, Inches(0.7), Inches(4.2), SW - Inches(1.4), Inches(2.6), "", fill=WHITE, line=ACCENT)
add_text(s, "Метрики:", Inches(0.9), Inches(4.4), SW - Inches(1.8), Inches(0.4),
         size=16, bold=True, color=PRIMARY)
add_text(s,
         "MAE  = (1/H) × Σ |yₜ − ŷₜ|\n"
         "RMSE = √[(1/H) × Σ (yₜ − ŷₜ)²]\n"
         "MAPE = (100%/H) × Σ |(yₜ − ŷₜ) / yₜ|",
         Inches(1.1), Inches(4.9), SW - Inches(2.2), Inches(1.6),
         size=16, color=DARK)
add_text(s, "MAE и RMSE — в единицах ряда; MAPE — в процентах",
         Inches(0.9), Inches(6.5), SW - Inches(1.8), Inches(0.4),
         size=12, italic=True, color=GRAY)

# ---------- 4. EDA ----------
s = prs.slides.add_slide(blank)
add_title(s, "Данные и разведочный анализ")
s.shapes.add_picture(str(OUT / "fig" / "eda.png"),
                     Inches(0.4), Inches(1.2), width=Inches(8.0))
add_bullets(s, [
    "Ярко выраженный тренд",
    "Сезонность (период 12)",
    f"ADF: p = {meta['adf_pvalue']:.4f} → нестационарен",
    "Для ARIMA нужна разность d = 1",
    "ACF/PACF показывают автокорреляцию",
], Inches(8.7), Inches(1.4), Inches(4.3), Inches(4.0), size=14)

# ---------- 5. ARIMA ----------
s = prs.slides.add_slide(blank)
add_title(s, "ARIMA(p, d, q): математическая модель")
add_box(s, Inches(0.8), Inches(1.3), SW - Inches(1.6), Inches(1.4), "", fill=WHITE, line=ACCENT)
add_text(s, "φ(B) · Δᵈ yₜ  =  θ(B) · εₜ",
         Inches(1.0), Inches(1.5), SW - Inches(2.0), Inches(0.5),
         size=22, bold=True, color=PRIMARY, align=PP_ALIGN.CENTER)
add_text(s, "φ(B) = 1 − φ₁B − … − φₚBᵖ ;   θ(B) = 1 + θ₁B + … + θqBq ;   εₜ ~ N(0, σ²)",
         Inches(1.0), Inches(2.1), SW - Inches(2.0), Inches(0.5),
         size=14, color=DARK, align=PP_ALIGN.CENTER)

add_bullets(s, [
    "ARIMA(2,1,2): p = 2 (2 лага AR), d = 1 (одна разность), q = 2 (2 лага MA)",
    "Оценка параметров — метод максимального правдоподобия",
    "Прогноз на h шагов + 95% доверительный интервал через forecast.conf_int",
    "Явно моделирует тренд (через d) и инерцию (через AR/MA)",
], Inches(0.8), Inches(3.5), SW - Inches(1.6), Inches(3.0), size=16)

# ---------- 6. ML ----------
s = prs.slides.add_slide(blank)
add_title(s, "ML-модели: лаги + сезонные признаки")
add_box(s, Inches(0.8), Inches(1.2), SW - Inches(1.6), Inches(1.0), "", fill=WHITE, line=ACCENT)
add_text(s, "Xₜ = (yₜ₋₁, yₜ₋₂, yₜ₋₃, yₜ₋₁₂, sin(2πmₜ/12), cos(2πmₜ/12), ȳₜ₋₁..ₜ₋₃, ȳₜ₋₁..ₜ₋₁₂)",
         Inches(1.0), Inches(1.35), SW - Inches(2.0), Inches(0.7),
         size=14, color=PRIMARY, align=PP_ALIGN.CENTER)

cards = [
    ("Linear Regression", "Линейная комбинация\nлагов и сезонных\nпризнаков"),
    ("Random Forest", "n = 300\nmax depth = 6\n7 признаков"),
    ("HistGradientBoosting", "n = 300, depth = 4\nη = 0.05\n7 признаков"),
]
card_w = Inches(3.8); card_h = Inches(3.0); gap = Inches(0.3)
total_w = card_w * 3 + gap * 2
x0 = (SW - total_w) / 2
for i, (h, body) in enumerate(cards):
    x = x0 + i * (card_w + gap)
    add_box(s, x, Inches(2.6), card_w, card_h, "", fill=LIGHT, line=PRIMARY)
    add_text(s, h, x, Inches(2.75), card_w, Inches(0.5), size=16, bold=True,
             color=PRIMARY, align=PP_ALIGN.CENTER)
    add_text(s, body, x + Inches(0.2), Inches(3.5), card_w - Inches(0.4),
             card_h - Inches(1.0), size=13, color=DARK, align=PP_ALIGN.CENTER)

# ---------- 7. Метрики ----------
s = prs.slides.add_slide(blank)
add_title(s, "Метрики качества прогноза")
add_bullets(s, [
    "MAE — средняя абсолютная ошибка (в единицах ряда)",
    "RMSE — корень из средней квадратичной ошибки (чувствительна к большим ошибкам)",
    "MAPE — средняя абсолютная ошибка в процентах (удобна для сравнения на разных масштабах)",
], Inches(0.7), Inches(1.3), SW - Inches(1.4), Inches(2.5), size=17)

add_box(s, Inches(0.7), Inches(4.0), SW - Inches(1.4), Inches(2.4), "", fill=WHITE, line=ACCENT)
add_text(s, "MAE  = (1/H) × Σ |yₜ − ŷₜ|\nMAPE = (100%/H) × Σ |(yₜ − ŷₜ) / yₜ|",
         Inches(1.0), Inches(4.4), SW - Inches(2.0), Inches(1.6),
         size=18, color=PRIMARY, align=PP_ALIGN.CENTER)
add_text(s, "Подробное обоснование — в отчёте (раздел 2)",
         Inches(0.8), Inches(6.6), SW - Inches(1.6), Inches(0.5),
         size=12, italic=True, color=GRAY, align=PP_ALIGN.CENTER)

# ---------- 8. Результаты ----------
s = prs.slides.add_slide(blank)
add_title(s, "Результаты на тестовом периоде")

table_data = [["Модель", "MAE", "RMSE", "MAPE, %"]]
for r in results:
    table_data.append([r["model"], f"{r['MAE']:.2f}", f"{r['RMSE']:.2f}", f"{r['MAPE']:.2f}"])

add_table(s, table_data, Inches(0.8), Inches(1.3), SW - Inches(1.6), Inches(3.6),
          col_widths=[Inches(4.5), Inches(2.5), Inches(2.5), Inches(2.5)],
          font_size=15, header_size=15)

add_box(s, Inches(0.8), Inches(5.2), SW - Inches(1.6), Inches(0.9),
        f"Лучшая модель: {best['model']}  (MAE = {best['MAE']:.2f}, MAPE = {best['MAPE']:.2f}%)",
        fill=LIGHT, line=GREEN, size=16, bold=True)

# ---------- 9. Выводы ----------
s = prs.slides.add_slide(blank)
add_title(s, "Выводы")
add_bullets(s, [
    "Наивные модели проигрывают: не учитывают тренд и сезонность",
    "ARIMA(2,1,2) — сильный baseline, даёт 95% доверительный интервал",
    "ML-модели с лагами (RF, GB) показывают качество, сопоставимое с ARIMA",
    "При наличии внешних признаков ML может превзойти ARIMA",
    "Выбор подхода зависит от объёма данных, интерпретируемости и внешних признаков",
], Inches(0.7), Inches(1.4), SW - Inches(1.4), Inches(4.5), size=18)

# ---------- 10. Спасибо ----------
s = prs.slides.add_slide(blank)
add_text(s, "Спасибо за внимание!", Inches(0.5), Inches(2.8), SW - Inches(1.0), Inches(1.5),
         size=48, bold=True, color=PRIMARY, align=PP_ALIGN.CENTER)
add_text(s, "Вопросы?", Inches(0.5), Inches(4.5), SW - Inches(1.0), Inches(1.0),
         size=28, color=GRAY, align=PP_ALIGN.CENTER)

prs.save("presentation.pptx")
print("Wrote presentation.pptx (", len(prs.slides), "slides )")
