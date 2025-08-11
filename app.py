
import json
import pandas as pd
import streamlit as st
from pathlib import Path

st.set_page_config(page_title="CapIntel — Demo Signals", page_icon="📈")

st.title("📈 CapIntel — Demo Signals (Multi-horizon)")
st.caption("Живые идеи в институциональном формате: entry/targets/stop + человеческие комментарии без раскрытия методики.")

# Load data
DATA_PATH = Path(__file__).parent / "signals_demo.json"
with open(DATA_PATH, "r", encoding="utf-8") as f:
    ideas = json.load(f)

# Filters
tickers = sorted({i["ticker"] for i in ideas})
col1, col2, col3 = st.columns(3)
with col1:
    sel_tickers = st.multiselect("Тикеры", options=tickers, default=tickers)
with col2:
    horizons = ["short_term", "mid_term", "long_term"]
    sel_horizons = st.multiselect("Горизонты", options=horizons, default=horizons)
with col3:
    stances = ["BUY", "SHORT", "WAIT"]
    sel_stances = st.multiselect("Действия", options=stances, default=stances)

# Prepare table-like view
def flatten_record(rec, horizon_key):
    h = rec[horizon_key]
    return {
        "id": rec["id"],
        "ticker": rec["ticker"],
        "signal_datetime": rec["signal_datetime"],
        "horizon": h.get("timeframe"),
        "stance": h.get("stance"),
        "entry_zone": h.get("entry_zone"),
        "targets": h.get("targets"),
        "stop": h.get("stop"),
        "confidence": h.get("confidence"),
        "comment": h.get("comment"),
        "next_check": rec.get("next_check"),
        "cancel_conditions": "; ".join(rec.get("cancel_conditions", []))
    }

rows = []
for rec in ideas:
    if rec["ticker"] not in sel_tickers:
        continue
    for hz in sel_horizons:
        h = rec[hz]
        if h["stance"] not in sel_stances:
            continue
        rows.append(flatten_record(rec, hz))

df = pd.DataFrame(rows)

# Cards
for rec in ideas:
    if rec["ticker"] not in sel_tickers:
        continue
    st.markdown("---")
    st.subheader(f"📌 Идея №{rec['id']} — {rec['ticker']}")
    st.caption(f"Сигнал от: {rec['signal_datetime']} · Следующая проверка: {rec.get('next_check')} · Отмена: {', '.join(rec.get('cancel_conditions', []))}")
    for hz in sel_horizons:
        h = rec[hz]
        if h["stance"] not in sel_stances:
            continue
        with st.expander(f"{hz.replace('_',' ').title()} · {h['stance']} · Уверенность: {int(h['confidence']*100)}%"):
            colA, colB = st.columns(2)
            with colA:
                st.write(f"**Вход:** {h.get('entry_zone', '—')}")
                st.write(f"**Цели:** {h.get('targets', '—')}")
                st.write(f"**Стоп:** {h.get('stop', '—')}")
            with colB:
                st.write(f"**Комментарий:** {h.get('comment', '')}")
            st.code(json.dumps({hz: h}, ensure_ascii=False, indent=2), language="json")

# Download buttons
st.markdown("### Экспорт")
st.download_button(
    "📥 Скачать JSON (весь пакет)",
    data=json.dumps(ideas, ensure_ascii=False, indent=2),
    file_name="signals_demo.json",
    mime="application/json"
)

st.markdown("> Подключение к продакшену: API может отдавать такой же JSON по тикеру или пакетом. UI адаптируется без изменения логики.")
