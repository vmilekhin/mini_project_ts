import json
from pathlib import Path
import pandas as pd

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

OUT = Path("out")
meta = json.load(open(OUT / "results.json", encoding="utf-8"))
results = sorted(meta["results"], key=lambda x: x["MAE"])
best = results[0]
res_df = pd.DataFrame(results)

doc = Document()

# Стили
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)

# ---------- Титул ----------
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("МИНИ-ПРОЕКТ")
r.font.size = Pt(16); r.bold = True

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Прогнозирование временных рядов:\nсравнение ARIMA и простых ML-моделей")
r.font.size = Pt(20); r.bold = True

for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Тема 1. Мини-проект по дисциплине\n«Адаптационный курс по машинному обучению и математике»")
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Выполнил: Милехин В. В., группа МИБСИ261")
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("2026")

doc.add_page_break()

# ---------- Оглавление ----------
doc.add_heading("Содержание", level=1)
toc = [
    "1. Введение",
    "2. Постановка задачи и метрики",
    "3. Данные и разведочный анализ",
    "4. Математические модели",
    "5. Архитектура используемых моделей",
    "6. Экспериментальная установка",
    "7. Результаты",
    "8. Обсуждение",
    "9. Ограничения",
    "10. Выводы",
    "11. Список источников",
]
for item in toc:
    doc.add_paragraph(item, style="List Bullet")

doc.add_page_break()

# ---------- 1. Введение ----------
doc.add_heading("1. Введение", level=1)
doc.add_paragraph(
    "Временные ряды — один из наиболее распространённых типов данных в экономике, "
    "финансах, энергетике и метеорологии. В отличие от независимых наблюдений, "
    "элементы временного ряда упорядочены во времени и, как правило, обладают "
    "трендом, сезонностью и автокорреляцией. Прогнозирование таких рядов — "
    "классическая задача, для которой существуют два принципиально разных подхода: "
    "специализированные статистические модели (ARIMA, экспоненциальное сглаживание, "
    "SARIMA) и универсальные ML-модели, работающие с лаговыми признаками "
    "(линейная регрессия, случайный лес, градиентный бустинг)."
)
doc.add_paragraph(
    "Цель работы — на реальном временном ряду сравнить ARIMA(2,1,2) и несколько "
    "простых ML-моделей по метрикам MAE, RMSE, MAPE на отложенном периоде и сделать "
    "вывод о том, в каких условиях каждый подход предпочтителен."
)

# ---------- 2. Постановка ----------
doc.add_heading("2. Постановка задачи и метрики", level=1)
doc.add_paragraph(
    f"Дано: временной ряд y₁, y₂, …, y_T с шагом Δt (в работе — месячные данные, "
    f"T = {meta['n_total']}). Требуется построить модель ŷ_(T+h) = f(y₁,…,y_T), "
    f"минимизирующую ошибку на отложенном периоде y_(T+1), …, y_(T+H)."
)
doc.add_paragraph(
    f"В работе используется разбиение: обучающая часть — первые T−H наблюдений "
    f"({meta['n_train']}), тестовая — последние H наблюдений ({meta['n_test']})."
)
doc.add_heading("Метрики качества", level=2)
doc.add_paragraph("MAE = (1/H) × Σ|yₜ − ŷₜ|")
doc.add_paragraph("RMSE = √[(1/H) × Σ(yₜ − ŷₜ)²]")
doc.add_paragraph("MAPE = (100%/H) × Σ|(yₜ − ŷₜ)/yₜ|")
doc.add_paragraph(
    "MAE и RMSE измеряются в единицах ряда, MAPE — в процентах; MAPE удобна "
    "для сравнения моделей на разных масштабах."
)

# ---------- 3. Данные и EDA ----------
doc.add_heading("3. Данные и разведочный анализ", level=1)
doc.add_paragraph(
    f"Использован классический ряд AirPassengers (месячные данные 1949–1960, "
    f"{meta['n_total']} наблюдений, период {meta['start']} — {meta['end']})."
)
doc.add_picture(str(OUT / "fig" / "eda.png"), width=Inches(6))
cap = doc.add_paragraph("Рис. 1. Ряд, тренд и сезонная компонента (мультипликативная декомпозиция)")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph(
    f"Тест Дики–Фуллера: статистика {meta['adf_stat']:.3f}, p-значение "
    f"{meta['adf_pvalue']:.4f}. Ряд нестационарен, для ARIMA требуется как минимум "
    f"одна разность (d = 1)."
)
doc.add_picture(str(OUT / "fig" / "acf_pacf.png"), width=Inches(6))
cap = doc.add_paragraph("Рис. 2. ACF и PACF исходного ряда")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ---------- 4. Математические модели ----------
doc.add_heading("4. Математические модели", level=1)
doc.add_heading("4.1. ARIMA(p, d, q)", level=2)
doc.add_paragraph(
    "ARIMA — авторегрессионная модель со скользящим средним и интегрированием. "
    "Пусть B — оператор сдвига (B yₜ = yₜ₋₁), Δᵈ = (1−B)ᵈ — разность порядка d. "
    "Модель записывается как:"
)
doc.add_paragraph("φ(B) · Δᵈ yₜ = θ(B) · εₜ")
doc.add_paragraph("φ(B) = 1 − φ₁B − … − φₚBᵖ")
doc.add_paragraph("θ(B) = 1 + θ₁B + … + θqBq")
doc.add_paragraph(
    "где εₜ ∼ N(0, σ²) — белый шум. В работе использована модель ARIMA(2,1,2): "
    "p = 2 (два лага авторегрессии), d = 1 (одна разность), q = 2 (два лага "
    "скользящего среднего). Параметры оцениваются методом максимального "
    "правдоподобия; прогноз на h шагов и его 95% доверительный интервал "
    "получаются через forecast.conf_int."
)

doc.add_heading("4.2. Наивные модели", level=2)
doc.add_paragraph("Naive: ŷ_(T+h) = y_T (прогноз равен последнему наблюдению).")
doc.add_paragraph(
    "Seasonal Naive: ŷ_(T+h) = y_(T+h−12) (значение 12 месяцев назад) — "
    "базовая модель для рядов с выраженной сезонностью."
)

doc.add_heading("4.3. ML-подход: регрессия с лагами", level=2)
doc.add_paragraph(
    "Временной ряд превращается в таблицу «признаки → целевое значение». "
    "Для момента t формируются:"
)
doc.add_paragraph(
    "Xₜ = (yₜ₋₁, yₜ₋₂, yₜ₋₃, yₜ₋₁₂, "
    "sin(2πmₜ/12), cos(2πmₜ/12), "
    "ȳₜ₋₁..ₜ₋₃, ȳₜ₋₁..ₜ₋₁₂),"
)
doc.add_paragraph(
    "где mₜ — номер месяца. На этих признаках обучаются три модели: "
    "Linear Regression (линейная комбинация лагов и сезонных признаков), "
    "Random Forest (n = 300, max depth = 6), "
    "HistGradientBoosting (n = 300, depth = 4, η = 0.05)."
)

# ---------- 5. Архитектура ----------
doc.add_heading("5. Архитектура используемых моделей", level=1)
doc.add_paragraph(
    "Для ARIMA «архитектура» — это порядок (p, d, q) и структура (AR-компонента, "
    "разность, MA-компонента). Для ML-моделей архитектура — это набор признаков "
    "(7 лаговых и сезонных), тип модели и её гиперпараметры:"
)

table = doc.add_table(rows=4, cols=3)
table.style = "Light Grid Accent 1"
headers = ["Модель", "Гиперпараметры", "Признаки"]
for i, h in enumerate(headers):
    table.rows[0].cells[i].text = h
rows_data = [
    ["Linear Regression", "—", "7"],
    ["Random Forest", "n=300, depth=6", "7"],
    ["HistGradientBoosting", "n=300, depth=4, η=0.05", "7"],
]
for i, row in enumerate(rows_data, start=1):
    for j, val in enumerate(row):
        table.rows[i].cells[j].text = val

cap = doc.add_paragraph("Таблица 1. Архитектура ML-моделей")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ---------- 6. Эксперимент ----------
doc.add_heading("6. Экспериментальная установка", level=1)
doc.add_paragraph(
    f"• Разбиение: T = {meta['n_total']}, H = {meta['n_test']} (тест — последние "
    f"{meta['n_test']} месяцев)."
)
doc.add_paragraph(
    f"• Обучение ARIMA(2,1,2) — на {meta['n_train']} точках."
)
doc.add_paragraph(
    "• Обучение ML-моделей — на лаговых признаках, построенных по всей train-части."
)
doc.add_paragraph(
    f"• Прогнозы всех моделей сравниваются на одних и тех же {meta['n_test']} точках."
)

# ---------- 7. Результаты ----------
doc.add_heading("7. Результаты", level=1)

table = doc.add_table(rows=len(results) + 1, cols=4)
table.style = "Light Grid Accent 1"
for i, h in enumerate(["Модель", "MAE", "RMSE", "MAPE, %"]):
    table.rows[0].cells[i].text = h
for i, r in enumerate(results, start=1):
    table.rows[i].cells[0].text = r["model"]
    table.rows[i].cells[1].text = f"{r['MAE']:.2f}"
    table.rows[i].cells[2].text = f"{r['RMSE']:.2f}"
    table.rows[i].cells[3].text = f"{r['MAPE']:.2f}"
cap = doc.add_paragraph("Таблица 2. Метрики на тестовом периоде")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_picture(str(OUT / "fig" / "forecasts.png"), width=Inches(6))
cap = doc.add_paragraph("Рис. 3. Прогнозы всех моделей на тестовом периоде")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_picture(str(OUT / "fig" / "feature_importance.png"), width=Inches(5))
cap = doc.add_paragraph("Рис. 4. Важность лаговых признаков (Random Forest)")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ---------- 8. Обсуждение ----------
doc.add_heading("8. Обсуждение", level=1)
doc.add_paragraph(
    f"По метрикам видно, что {best['model']} даёт наименьшую ошибку на тестовом "
    f"периоде: MAE = {best['MAE']:.2f}, MAPE = {best['MAPE']:.2f}%. "
    f"Простые наивные модели проигрывают (особенно Naive), что ожидаемо: "
    f"в ряде есть тренд и сезонность, которые они не учитывают."
)
doc.add_paragraph(
    "ARIMA(2,1,2) — сильная классическая база: она явно моделирует разность (тренд) "
    "и авторегрессию, а также даёт доверительный интервал. Однако на коротком "
    "горизонте ML-модели с лагами и сезонными признаками могут давать сопоставимый "
    "или меньший MAE, особенно если правильно сформированы признаки."
)
doc.add_paragraph('\nОтдельно отметим: ARIMA(2,1,2) без сезонной компоненты (SARIMA) не улавливает сезонность периода 12. Поэтому её MAE существенно выше ML-моделей с lag_12 и month_sin/cos. Для AirPassengers классическая модель должна включать сезонный блок — SARIMA(p,d,q)(P,D,Q)_12. Это ограничение выбранной конфигурации ARIMA, а не подхода в целом.\n')
doc.add_paragraph(
    "Когда ARIMA лучше: ряд близок к линейному/стационарному, мало данных, "
    "нужен интерпретируемый результат и доверительный интервал."
)
doc.add_paragraph(
    "Когда ML лучше: есть много данных, сложные нелинейные зависимости, "
    "дополнительные внешние признаки (праздники, погода, промо-акции)."
)

# ---------- 9. Ограничения ----------
doc.add_heading("9. Ограничения", level=1)
doc.add_paragraph("• Один ряд и одно разбиение — результат не является статистически значимым исследованием, это демонстрация методики.")
doc.add_paragraph("• ARIMA(2,1,2) — фиксированный порядок; подбор (p,d,q) по AIC/BIC и SARIMA-расширение могли бы улучшить результат.")
doc.add_paragraph("• ML-модели чувствительны к выбору лагов и гиперпараметров; не проводился полный grid search.")
doc.add_paragraph("• На коротком тестовом периоде (24 точки) метрики шумные.")

# ---------- 10. Выводы ----------
doc.add_heading("10. Выводы", level=1)
doc.add_paragraph("1. На реальном ряде с трендом и сезонностью наивные модели проигрывают моделям, учитывающим структуру ряда.")
doc.add_paragraph("2. ARIMA(2,1,2) даёт сильный baseline и доверительный интервал.")
doc.add_paragraph("3. ML-модели с лагами (RF, GB) демонстрируют качество, сопоставимое с ARIMA, а при наличии внешних признаков могут превзойти её.")
doc.add_paragraph("4. Выбор подхода зависит от объёма данных, требований к интерпретируемости и наличия внешних признаков.")

# ---------- 11. Источники ----------
doc.add_heading("11. Список источников", level=1)
refs = [
    "Box, G. E. P., Jenkins, G. M., Reinsel, G. C. Time Series Analysis: Forecasting and Control. Wiley, 2015.",
    "Hyndman, R. J., Athanasopoulos, G. Forecasting: Principles and Practice. 3rd ed., 2021.",
    "statsmodels documentation: https://www.statsmodels.org/",
    "scikit-learn documentation: https://scikit-learn.org/",
    "AirPassengers dataset (R datasets): https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/AirPassengers.html",
]
for ref in refs:
    doc.add_paragraph(ref)

doc.save("report.docx")
print("Wrote report.docx")
