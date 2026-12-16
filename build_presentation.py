import json
from pathlib import Path

OUT = Path("out")
meta = json.load(open(OUT / "results.json", encoding="utf-8"))
rows = "\n".join(
    f"{r['model']} & {r['MAE']:.2f} & {r['RMSE']:.2f} & {r['MAPE']:.2f} \\\\"
    for r in meta["results"]
)
best = meta["results"][0]

tex = r"""
\documentclass[aspectratio=169,12pt]{beamer}
\usepackage[T2A]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[russian]{babel}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{amsmath,amssymb}
\usetheme{Madrid}
\usecolortheme{default}
\setbeamertemplate{navigation symbols}{}

\title[ARIMA vs ML]{Прогнозирование временных рядов:\\сравнение ARIMA и простых ML-моделей}
\author{Милехин В. В.}
\institute{Группа МИБСИ261}
\date{\today}

\begin{document}

\begin{frame}
\titlepage
\end{frame}

\begin{frame}{Задача, объект и результат}
\textbf{Задача:} сравнить классическую статистическую модель ARIMA и простые
ML-модели (линейная регрессия, случайный лес, градиентный бустинг) на одной и
той же задаче прогнозирования временного ряда.

\vspace{3mm}
\textbf{Объект исследования:} временной ряд AirPassengers (месячные данные
1949--1960, 144 наблюдения).

\vspace{3mm}
\textbf{Результат:} таблица метрик (MAE, RMSE, MAPE) на отложенном периоде
и вывод о том, в каких условиях каждый подход предпочтителен.
\end{frame}

\begin{frame}{Постановка задачи}
Дано: временной ряд $y_1,\dots,y_T$. Требуется построить модель
$\hat y_{T+h}=f(y_1,\dots,y_T)$ и минимизировать ошибку на
отложенном периоде $y_{T+1},\dots,y_{T+H}$.

\vspace{3mm}
Разбиение: $T=144$, $H=24$ (последние 24 месяца — тест).

\vspace{3mm}
Метрики:
\[
\mathrm{MAE}=\tfrac{1}{H}\sum|y_t-\hat y_t|,\quad
\mathrm{RMSE}=\sqrt{\tfrac{1}{H}\sum(y_t-\hat y_t)^2},\quad
\mathrm{MAPE}=\tfrac{100\%}{H}\sum\left|\tfrac{y_t-\hat y_t}{y_t}\right|.
\]
\end{frame}

\begin{frame}{Данные и EDA}
\begin{columns}
\begin{column}{0.55\textwidth}
\includegraphics[width=\textwidth]{out/fig/eda.png}
\end{column}
\begin{column}{0.4\textwidth}
\begin{itemize}
\item Ярко выраженный тренд.
\item Сезонность (период 12).
\item ADF: $p=\ADFPP$ — ряд нестационарен, для ARIMA нужна разность $d=1$.
\item ACF/PACF показывают автокорреляцию.
\end{itemize}
\end{column}
\end{columns}
\end{frame}

\begin{frame}{ARIMA(p,d,q): математика}
\[
\phi(B)\,\Delta^d y_t = \theta(B)\,\varepsilon_t,
\]
\[
\phi(B)=1-\phi_1 B-\dots-\phi_p B^p,\quad
\theta(B)=1+\theta_1 B+\dots+\theta_q B^q.
\]
\begin{itemize}
\item ARIMA(2,1,2): $p=2$, $d=1$, $q=2$.
\item Оценка параметров — максимальное правдоподобие.
\item Прогноз + 95\% доверительный интервал через \texttt{conf\_int}.
\end{itemize}
\end{frame}

\begin{frame}{ML-модели: лаги + сезонные признаки}
Признаки для момента $t$:
\[
X_t=(y_{t-1},y_{t-2},y_{t-3},y_{t-12},
\sin\tfrac{2\pi m_t}{12},\cos\tfrac{2\pi m_t}{12},
\bar y_{t-1..t-3},\bar y_{t-1..t-12}).
\]
Модели:
\begin{itemize}
\item Linear Regression
\item Random Forest ($n=300$, depth$=6$)
\item HistGradientBoosting ($n=300$, depth$=4$, $\eta=0.05$)
\end{itemize}
\end{frame}

\begin{frame}{Метрики качества}
\begin{itemize}
\item \textbf{MAE} — средняя абсолютная ошибка (в единицах ряда).
\item \textbf{RMSE} — корень из средней квадратичной ошибки (чувствительна
к большим ошибкам).
\item \textbf{MAPE} — средняя абсолютная ошибка в процентах (удобна для
сравнения на разных масштабах).
\end{itemize}
\[
\mathrm{MAE}=\tfrac{1}{H}\sum|y_t-\hat y_t|,\quad
\mathrm{MAPE}=\tfrac{100\%}{H}\sum\left|\tfrac{y_t-\hat y_t}{y_t}\right|.
\]
\end{frame}

\begin{frame}{Результаты на тестовом периоде}
\begin{table}
\centering
\begin{tabular}{lrrr}
\toprule
Модель & MAE & RMSE & MAPE, \% \\
\midrule
\TABLE
\bottomrule
\end{tabular}
\end{table}

\vspace{2mm}
Лучшая модель: \textbf{\BESTMODEL} (MAE $=\BESTMAE$, MAPE $=\BESTMAPE\%$).
\end{frame}

\begin{frame}{Выводы}
\begin{itemize}
\item Наивные модели проигрывают, так как не учитывают тренд и сезонность.
\item ARIMA(2,1,2) — сильный baseline, даёт доверительный интервал.
\item ML-модели с лагами (RF, GB) показывают качество, сопоставимое с ARIMA,
а при наличии внешних признаков могут её превзойти.
\item Выбор подхода зависит от объёма данных, интерпретируемости и наличия
внешних признаков.
\end{itemize}
\end{frame}

\begin{frame}{Спасибо за внимание}
\begin{center}
\Large Вопросы?
\end{center}
\end{frame}

\end{document}
"""

tex = (tex
       .replace("\\TABLE", rows)
       .replace("\\ADFPP", f"{meta['adf_pvalue']:.4f}")
       .replace("\\BESTMODEL", best["model"])
       .replace("\\BESTMAE", f"{best['MAE']:.2f}")
       .replace("\\BESTMAPE", f"{best['MAPE']:.2f}")
       )
Path("presentation.tex").write_text(tex, encoding="utf-8")
print("Wrote presentation.tex")
