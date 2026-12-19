import altair as alt
import pandas as pd

from web.config import ALGO_COLORS


DECADES = [10.0**p for p in range(-4, 6)]

# titik untuk ribuan dan koma untuk desimal
LABEL = ("datum.value >= 1 ? replace(format(datum.value, ',~f'), /,/g, '.')"
         " : replace(format(datum.value, '~f'), '.', ',')")


def time_chart(data: pd.DataFrame, log: bool) -> alt.Chart:
    data = data.dropna(subset=["ms"])
    names = [name for name in ALGO_COLORS if name in set(data["Algoritma"])]
    return (
        alt.Chart(data)
        .mark_line(point=alt.OverlayMarkDef(size=70, filled=True), strokeWidth=2.5)
        .encode(
            x=alt.X("n:Q", title="Ukuran input (kata per judul)", axis=alt.Axis(tickMinStep=1, grid=False, labelExpr=LABEL)),
            y=alt.Y(
                "ms:Q",
                title="Waktu (ms)",
                scale=alt.Scale(type="log" if log else "linear"),
                axis=alt.Axis(values=DECADES, labelExpr=LABEL) if log else alt.Axis(labelExpr=LABEL),
            ),
            color=alt.Color(
                "Algoritma:N",
                scale=alt.Scale(domain=names, range=[ALGO_COLORS[n] for n in names]),
                legend=alt.Legend(orient="top", title=None, labelLimit=0),
            ),
            tooltip=[
                "Algoritma:N",
                alt.Tooltip("n:Q", title="Kata"),
                alt.Tooltip("waktu:N", title="Waktu (ms)"),
            ],
        )
        .properties(height=360)
        .configure(background="transparent", font="Instrument Sans")
        .configure_view(strokeWidth=0)
        .configure_axis(gridColor="#EDEDE9", domain=False, ticks=False, labelColor="#63645D",
                        titleColor="#63645D", labelFontSize=12, titlePadding=10)
        .configure_legend(labelFontSize=13, symbolSize=110)
    )
