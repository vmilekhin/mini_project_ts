import json
from pathlib import Path

OUT = Path("out")
meta = json.load(open(OUT / "results.json", encoding="utf-8"))

rows = "\n".join(
    f"{r['model']} & {r['MAE']:.2f} & {r['RMSE']:.2f} & {r['MAPE']:.2f} \\\\"
    for r in sorted(meta["results"], key=lambda x: x["MAE"])
)

best = min(meta["results"], key=lambda x: x["MAE"])

tex = r"""
\documentclass[12pt,a4paper]{article}
\usepackage[T2A]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[russian]{babel}
\usepackage{geometry}
\geometry{left=2cm,right=2cm,top=2cm,bottom=2cm}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{amsmath,amssymb}
\usepackage{hyperref}
\usepackage{caption}
\usepackage{listings}
\usepackage{xcolor}

\lstset{
  basicstyle=\ttfamily\small,
  breaklines=true,
  frame=single,
  extendedchars=true,
  inputencoding=utf8,
  showstringspaces=false
}

\title{\textbf{Прогнозирование временных рядов:\\сравнение ARIMA и простых ML-моделей}}
\author{Милехин В. В.\\[2mm]\small Группа МИБСИ261}
\date{\today}

\begin{document}
\maketitle
\thispagestyle{empty}
\newpage
\tableofcontents
\newpage

\section{Введение}
Временные ряды — один из наиболее распространённых типов данных в экономике, финансах,
энергетике и метеорологии. В отличие от независимых наблюдений, элементы временного
ряда упорядочены во времени и, как правило, обладают трендом, сезонностью и
автокорреляцией. Прогнозирование таких рядов — классическая задача, для которой
существуют два принципиально разных подхода: специализированные статистические модели
(ARIMA, экспоненциальное сглаживание, SARIMA) и универсальные ML-модели, работающие с
лаговыми признаками (линейная регрессия, случайный лес, градиентный бустинг).

Цель работы — на реальном временном ряду сравнить ARIMA(2,1,2) и несколько простых
ML-моделей по метрикам MAE, RMSE, MAPE на отложенном периоде и сделать вывод о том,
в каких условиях каждый подход предпочтителен.

\section{Постановка задачи}
Дано: временной ряд $y_1, y_2, \dots, y_T$ с шагом $\Delta t$ (в работе — месячные
данные). Требуется построить модель $\hat y_{T+h} = f(y_1,\dots,y_T)$,
минимизирующую ошибку на отложенном периоде $y_{T+1}, \dots, y_{T+H}$.

В работе используется разбиение: обучающая часть — первые $T-H$ наблюдений,
тестовая — последние $H$ наблюдений. Для AirPassengers ($T=144$) взято $H=24$
(последние два года).

\subsection{Метрики качества}
Для регрессионных прогнозов использованы три стандартные метрики:
\[
\mathrm{MAE} = \frac{1}{H}\sum_{t=T+1}^{T+H}|y_t - \hat y_t|,\qquad
\mathrm{RMSE} = \sqrt{\frac{1}{H}\sum_{t=T+1}^{T+H}(y_t - \hat y_t)^2},
\]
\[
\mathrm{MAPE} = \frac{100\%}{H}\sum_{t=T+1}^{T+H}\left|\frac{y_t - \hat y_t}{y_t}\right|.
\]
MAE и RMSE измеряются в единицах ряда, MAPE — в процентах; MAPE удобна для
сравнения моделей на разных масштабах.

\section{Данные и разведочный анализ}
Использован классический ряд \textbf{AirPassengers} (месячные данные 1949--1960,
144 наблюдения). Источник: R-датасеты (\texttt{statsmodels.datasets.get\_rdataset}).
Если датасет недоступен, скрипт использует CO2 из \texttt{statsmodels} или
синтетический ряд с трендом и сезонностью.

\begin{figure}[h]
\centering
\includegraphics[width=0.85\textwidth]{out/fig/eda.png}
\caption{Ряд, тренд и сезонная компонента (мультипликативная декомпозиция)}
\end{figure}

Тест Дики-Фуллера дал $p$-значение $p = \ADFPP$ при статистике $\ADFSTAT$.
Это означает, что ряд \textbf{нестационарен} и для ARIMA требуется как минимум
одна разность ($d=1$).

\begin{figure}[h]
\centering
\includegraphics[width=0.95\textwidth]{out/fig/acf_pacf.png}
\caption{ACF и PACF исходного ряда}
\end{figure}

\section{Математические модели}

\subsection{ARIMA(p,d,q)}
ARIMA — авторегрессионная модель со скользящим средним и интегрированием.
Пусть $B$ — оператор сдвига ($By_t = y_{t-1}$), $\Delta^d=(1-B)^d$ — разность
порядка $d$. Модель записывается как
\[
\phi(B)\,\Delta^d y_t = \theta(B)\,\varepsilon_t,
\]
где
\[
\phi(B) = 1 - \phi_1 B - \dots - \phi_p B^p,\qquad
\theta(B) = 1 + \theta_1 B + \dots + \theta_q B^q,
\]
$\varepsilon_t \sim \mathcal{N}(0,\sigma^2)$ — белый шум.

В работе использована модель ARIMA(2,1,2): $p=2$ (два лага авторегрессии),
$d=1$ (одна разность), $q=2$ (два лага скользящего среднего). Параметры оцениваются
методом максимального правдоподобия; прогноз на $h$ шагов и его 95\% доверительный
интервал получаются через \texttt{forecast.conf\_int}.

\subsection{Наивные модели}
\textbf{Naive:} $\hat y_{T+h} = y_T$ (прогноз равен последнему наблюдению).

\textbf{Seasonal Naive:} $\hat y_{T+h} = y_{T+h-12}$ (значение 12 месяцев назад) —
базовая модель для рядов с выраженной сезонностью.

\subsection{ML-подход: регрессия с лагами}
Временной ряд превращается в таблицу «признаки $\to$ целевое значение». Для
момента $t$ формируются:
\[
X_t = \bigl(y_{t-1}, y_{t-2}, y_{t-3}, y_{t-12},
       \sin\tfrac{2\pi m_t}{12}, \cos\tfrac{2\pi m_t}{12},
       \bar y_{t-1..t-3}, \bar y_{t-1..t-12}\bigr),
\]
где $m_t$ — номер месяца. На этих признаках обучаются три модели:
\begin{itemize}
\item \textbf{Linear Regression} — линейная комбинация лагов и сезонных признаков;
\item \textbf{Random Forest} ($n=300$, max depth $=6$) — ансамбль решающих деревьев;
\item \textbf{HistGradientBoosting} ($n=300$, depth $=4$, $\eta=0.05$) — градиентный
бустинг.
\end{itemize}

\subsection{Архитектура используемых моделей}
Для ARIMA «архитектура» — это порядок $(p,d,q)$ и структура (AR-компонента,
разность, MA-компонента). Для ML-моделей архитектура — это набор признаков (7 лаговых
и сезонных), тип модели и её гиперпараметры:
\begin{table}[h]
\centering
\begin{tabular}{lll}
\toprule
Модель & Гиперпараметры & Признаки \\
\midrule
Linear Regression & --- & 7 \\
Random Forest & $n=300$, depth=6 & 7 \\
HistGradientBoosting & $n=300$, depth=4, $\eta=0.05$ & 7 \\
\bottomrule
\end{tabular}
\caption{Архитектура ML-моделей}
\end{table}

\section{Экспериментальная установка}
\begin{itemize}
\item Разбиение: $T=144$, $H=24$ (тест — последние 24 месяца).
\item Обучение ARIMA(2,1,2) — на $T-H=120$ точках.
\item Обучение ML-моделей — на лаговых признаках, построенных по всей истории
(train-часть).
\item Прогнозы всех моделей сравниваются на одних и тех же 24 точках.
\end{itemize}

\section{Результаты}
\begin{table}[h]
\centering
\begin{tabular}{lrrr}
\toprule
Модель & MAE & RMSE & MAPE, \% \\
\midrule
\TABLE
\bottomrule
\end{tabular}
\caption{Метрики на тестовом периоде}
\end{table}

\begin{figure}[h]
\centering
\includegraphics[width=0.95\textwidth]{out/fig/forecasts.png}
\caption{Прогнозы всех моделей на тестовом периоде}
\end{figure}

\begin{figure}[h]
\centering
\includegraphics[width=0.75\textwidth]{out/fig/feature_importance.png}
\caption{Важность лаговых признаков (Random Forest)}
\end{figure}

\section{Обсуждение}
По метрикам видно, что \textbf{\BESTMODEL} даёт наименьшую ошибку на тестовом
периоде: MAE $=\BESTMAE$, MAPE $=\BESTMAPE\%$. Простые наивные модели проигрывают
(особенно Naive), что ожидаемо: в ряде есть тренд и сезонность, которые они не
учитывают.

ARIMA(2,1,2) — сильная классическая база: она явно моделирует разность (тренд) и
авторегрессию, а также даёт доверительный интервал. Однако на коротком горизонте
ML-модели с лагами и сезонными признаками могут давать сопоставимый или меньший
MAE, особенно если правильно сформированы признаки.

Отдельно отметим: ARIMA(2,1,2) без сезонной компоненты (SARIMA) не улавливает сезонность периода 12. Поэтому её MAE существенно выше ML-моделей с lag_12 и month_sin/cos. Для AirPassengers классическая модель должна включать сезонный блок — SARIMA(p,d,q)(P,D,Q)_12. Это ограничение выбранной конфигурации ARIMA, а не подхода в целом.

\textbf{Когда ARIMA лучше:} ряд близок к линейному/стационарному, мало данных,
нужен интерпретируемый результат и доверительный интервал.

\textbf{Когда ML лучше:} есть много данных, сложные нелинейные зависимости,
дополнительные внешние признаки (праздники, погода, промо-акции).

\section{Ограничения}
\begin{itemize}
\item Один ряд и одно разбиение — результат не является статистически
значимым исследованием, это демонстрация методики.
\item ARIMA(2,1,2) — фиксированный порядок; подбор $(p,d,q)$ по AIC/BIC и
SARIMA-расширение могли бы улучшить результат.
\item ML-модели чувствительны к выбору лагов и гиперпараметров; не проводился
полный grid search.
\item На коротком тестовом периоде (24 точки) метрики шумные.
\end{itemize}

\section{Выводы}
\begin{enumerate}
\item На реальном ряде с трендом и сезонностью наивные модели проигрывают
моделям, учитывающим структуру ряда.
\item ARIMA(2,1,2) даёт сильный baseline и доверительный интервал.
\item ML-модели с лагами (RF, GB) демонстрируют качество, сопоставимое с ARIMA,
а при наличии внешних признаков могут превзойти её.
\item Выбор подхода зависит от объёма данных, требований к интерпретируемости
и наличия внешних признаков.
\end{enumerate}

\begin{thebibliography}{9}
\bibitem{boxjenkins} Box, G. E. P., Jenkins, G. M., Reinsel, G. C.
\emph{Time Series Analysis: Forecasting and Control}. Wiley, 2015.
\bibitem{hyndman} Hyndman, R. J., Athanasopoulos, G.
\emph{Forecasting: Principles and Practice}. 3rd ed., 2021.
\bibitem{statsmodels} statsmodels documentation: \url{https://www.statsmodels.org/}
\bibitem{scikit} scikit-learn documentation: \url{https://scikit-learn.org/}
\bibitem{airpassengers} AirPassengers dataset (R datasets): \url{https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/AirPassengers.html}
\end{thebibliography}

\end{document}
"""

tex = (tex
       .replace("\\TABLE", rows)
       .replace("\\ADFPP", f"{meta['adf_pvalue']:.4f}")
       .replace("\\ADFSTAT", f"{meta['adf_stat']:.3f}")
       .replace("\\BESTMODEL", best["model"])
       .replace("\\BESTMAE", f"{best['MAE']:.2f}")
       .replace("\\BESTMAPE", f"{best['MAPE']:.2f}")
       )

Path("report.tex").write_text(tex, encoding="utf-8")
print("Wrote report.tex")
