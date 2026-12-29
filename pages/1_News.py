import streamlit as st

import news_bot

st.title("Portfolio news")

if "holdings" not in st.secrets:
    st.error("Add a [holdings] section to your app's secrets.")
    st.stop()
news_bot.HOLDINGS = dict(st.secrets["holdings"])


@st.cache_data(ttl=900, show_spinner="Reading NSE feeds...")
def load(holdings):
    rows, errors = [], []
    for kind, url in news_bot.FEEDS.items():
        try:
            for item in news_bot.parse(news_bot.fetch(url)):
                symbol = news_bot.match(item["title"])
                if symbol:
                    rows.append({"symbol": symbol, "kind": kind, **item})
        except Exception as error:
            errors.append(f"Could not read {kind} feed: {error}")
    return rows, errors


if st.button("Refresh"):
    load.clear()
hide_routine = st.checkbox("Hide trading window notices", value=True)

rows, errors = load(tuple(sorted(news_bot.HOLDINGS.items())))
for message in errors:
    st.warning(message)

if hide_routine:
    rows = [r for r in rows if "trading window" not in r["description"].lower()]

if not rows:
    st.info("No items for your holdings in the feeds that could be read.")

for row in rows:
    with st.container(border=True):
        st.markdown(f"**{row['symbol']}** · {row['kind']} · {row['pubDate']}")
        st.text(row["description"])
        if row["link"].startswith("http"):
            st.link_button("Open filing", row["link"])
