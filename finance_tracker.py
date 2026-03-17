import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import random
from sklearn.linear_model import LinearRegression

# ─── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FinTrack Pro — Personal Finance",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── SESSION STATE DEFAULTS ────────────────────────────────────────────────────
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

if "transactions" not in st.session_state:
    categories_exp = ["Food", "Transport", "Shopping", "Utilities", "Entertainment", "Health"]
    categories_inc = ["Salary", "Freelance", "Investment", "Bonus"]
    sample = []
    for i in range(50):
        is_income = random.random() < 0.3
        sample.append({
            "Date": pd.Timestamp("2025-01-01") + pd.Timedelta(days=random.randint(0, 89)),
            "Type": "Income" if is_income else "Expense",
            "Category": random.choice(categories_inc if is_income else categories_exp),
            "Amount": round(random.uniform(300, 6000 if is_income else 1800), 2),
            "Note": "Sample entry"
        })
    st.session_state.transactions = pd.DataFrame(sample)

# ─── THEME ─────────────────────────────────────────────────────────────────────
is_dark = st.session_state.theme == "dark"

DARK = {
    "bg": "linear-gradient(135deg, #0f0c29, #302b63, #24243e)",
    "card": "rgba(255,255,255,0.06)",
    "border": "rgba(255,255,255,0.12)",
    "text": "#f0f0f0",
    "sub": "rgba(255,255,255,0.45)",
    "sidebar": "rgba(255,255,255,0.04)",
    "plot_bg": "rgba(0,0,0,0)",
    "font_color": "#f0f0f0",
}
LIGHT = {
    "bg": "linear-gradient(135deg, #f0f4ff, #e8ecf8, #f5f0ff)",
    "card": "rgba(255,255,255,0.85)",
    "border": "rgba(0,0,0,0.1)",
    "text": "#1a1a2e",
    "sub": "rgba(0,0,0,0.45)",
    "sidebar": "rgba(255,255,255,0.7)",
    "plot_bg": "rgba(255,255,255,0)",
    "font_color": "#1a1a2e",
}
T = DARK if is_dark else LIGHT

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Syne', sans-serif;
    color: {T['text']};
}}
.stApp {{
    background: {T['bg']};
}}
section[data-testid="stSidebar"] {{
    background: {T['sidebar']};
    border-right: 1px solid {T['border']};
}}
[data-testid="metric-container"] {{
    background: {T['card']};
    border: 1px solid {T['border']};
    border-radius: 16px;
    padding: 16px;
    backdrop-filter: blur(10px);
}}
.stButton > button {{
    background: linear-gradient(135deg, #f7971e, #ffd200);
    color: #1a1a2e;
    font-weight: 800;
    font-family: 'Space Mono', monospace;
    border: none;
    border-radius: 10px;
    padding: 10px 24px;
    transition: all 0.3s ease;
}}
.stButton > button:hover {{
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(247,151,30,0.4);
}}
.hero-title {{
    font-family: 'Syne', sans-serif;
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(90deg, #f7971e, #ffd200, #f7971e);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -1px;
}}
.hero-sub {{
    font-family: 'Space Mono', monospace;
    color: {T['sub']};
    font-size: 0.85rem;
    margin-top: -8px;
    margin-bottom: 16px;
}}
.report-card {{
    background: {T['card']};
    border: 1px solid {T['border']};
    border-radius: 20px;
    padding: 24px 28px;
    backdrop-filter: blur(12px);
}}
.report-row {{
    display: flex;
    justify-content: space-between;
    padding: 8px 0;
    border-bottom: 1px solid {T['border']};
    font-size: 0.95rem;
}}
.report-label {{ color: {T['sub']}; font-family: 'Space Mono', monospace; font-size:0.8rem; }}
.report-value {{ font-weight: 700; font-size: 1rem; }}
.income-val {{ color: #00e676; }}
.expense-val {{ color: #ff5252; }}
.neutral-val {{ color: {T['text']}; }}
.section-title {{
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    margin-bottom: 12px;
    color: {T['text']};
}}
.pred-card {{
    background: linear-gradient(135deg, rgba(247,151,30,0.12), rgba(255,210,0,0.08));
    border: 1px solid rgba(247,151,30,0.3);
    border-radius: 16px;
    padding: 20px 24px;
}}
hr {{ border-color: {T['border']}; }}
</style>
""", unsafe_allow_html=True)

# ─── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 💸 FinTrack Pro")

    theme_label = "☀️ Switch to Light" if is_dark else "🌙 Switch to Dark"
    if st.button(theme_label):
        st.session_state.theme = "light" if is_dark else "dark"
        st.rerun()

    st.markdown("---")
    st.markdown("#### ➕ Add Transaction")
    t_date   = st.date_input("Date", value=date.today())
    t_type   = st.selectbox("Type", ["Expense", "Income"])
    t_cat    = st.selectbox("Category",
                  ["Food","Transport","Shopping","Utilities","Entertainment","Health","Other"]
                  if t_type == "Expense" else
                  ["Salary","Freelance","Investment","Bonus","Other"])
    t_amount = st.number_input("Amount (₹)", min_value=1.0, step=100.0)
    t_note   = st.text_input("Note (optional)")

    if st.button("Add Transaction"):
        new_row = pd.DataFrame([{
            "Date": pd.Timestamp(t_date),
            "Type": t_type,
            "Category": t_cat,
            "Amount": t_amount,
            "Note": t_note
        }])
        st.session_state.transactions = pd.concat(
            [st.session_state.transactions, new_row], ignore_index=True)
        st.success("✅ Added!")
        st.rerun()

    st.markdown("---")
    st.markdown("#### 📂 Import CSV")
    uploaded = st.file_uploader("Upload transactions CSV", type=["csv"])
    if uploaded:
        try:
            imp = pd.read_csv(uploaded)
            imp["Date"] = pd.to_datetime(imp["Date"])
            st.session_state.transactions = pd.concat(
                [st.session_state.transactions, imp], ignore_index=True)
            st.success(f"✅ Imported {len(imp)} rows!")
            st.rerun()
        except Exception as e:
            st.error(f"Error: {e}")

    st.markdown("---")
    st.markdown("#### 🔍 Filter")
    filter_type = st.multiselect("Type", ["Income","Expense"], default=["Income","Expense"])
    df_raw = st.session_state.transactions.copy()
    df_raw["Date"] = pd.to_datetime(df_raw["Date"])
    all_cats = df_raw["Category"].unique().tolist()
    filter_cat = st.multiselect("Category", all_cats, default=all_cats)

# ─── DATA PREP ─────────────────────────────────────────────────────────────────
df = df_raw.copy()
df = df.sort_values("Date", ascending=False)
filtered = df[df["Type"].isin(filter_type) & df["Category"].isin(filter_cat)]

# ─── HEADER ────────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">💸 FinTrack Pro</div>', unsafe_allow_html=True)
st.markdown(f'<div class="hero-sub">// Personal Finance Dashboard — Track · Analyze · Predict · Grow</div>', unsafe_allow_html=True)
st.markdown("---")

# ─── KPI METRICS ───────────────────────────────────────────────────────────────
total_income  = filtered[filtered["Type"]=="Income"]["Amount"].sum()
total_expense = filtered[filtered["Type"]=="Expense"]["Amount"].sum()
net_balance   = total_income - total_expense
savings_rate  = (net_balance / total_income * 100) if total_income > 0 else 0
num_tx        = len(filtered)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("💼 Total Income",   f"₹{total_income:,.0f}")
c2.metric("🛒 Total Expenses", f"₹{total_expense:,.0f}")
c3.metric("🏦 Net Balance",    f"₹{net_balance:,.0f}",
          delta="Profit ✅" if net_balance >= 0 else "Loss ⚠️")
c4.metric("📈 Savings Rate",   f"{savings_rate:.1f}%",
          delta="Good ✅" if savings_rate >= 20 else "Improve ⚠️")
c5.metric("🧾 Transactions",   str(num_tx))

st.markdown("---")

# ─── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "📋 Monthly Report", "🤖 Expense Prediction", "📁 Data & Export"])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    col_a, col_b = st.columns([3, 2])

    with col_a:
        st.markdown('<div class="section-title">📅 Monthly Income vs Expense</div>', unsafe_allow_html=True)
        time_df = filtered.copy()
        time_df["Month"] = time_df["Date"].dt.to_period("M").astype(str)
        monthly = time_df.groupby(["Month","Type"])["Amount"].sum().reset_index()
        fig1 = px.bar(monthly, x="Month", y="Amount", color="Type", barmode="group",
                      color_discrete_map={"Income":"#00e676","Expense":"#ff5252"},
                      template="plotly_dark" if is_dark else "plotly_white")
        fig1.update_layout(paper_bgcolor=T["plot_bg"], plot_bgcolor=T["plot_bg"],
                           font_color=T["font_color"], legend=dict(bgcolor="rgba(0,0,0,0)"),
                           margin=dict(l=0,r=0,t=10,b=0))
        st.plotly_chart(fig1, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title">🗂️ Spending by Category</div>', unsafe_allow_html=True)
        exp_df = filtered[filtered["Type"]=="Expense"]
        if not exp_df.empty:
            cat_sum = exp_df.groupby("Category")["Amount"].sum().reset_index()
            fig2 = px.pie(cat_sum, names="Category", values="Amount", hole=0.55,
                          color_discrete_sequence=px.colors.sequential.Plasma_r,
                          template="plotly_dark" if is_dark else "plotly_white")
            fig2.update_layout(paper_bgcolor=T["plot_bg"], font_color=T["font_color"],
                               legend=dict(bgcolor="rgba(0,0,0,0)"),
                               margin=dict(l=0,r=0,t=10,b=0))
            fig2.update_traces(textfont_color="white" if is_dark else "#1a1a2e")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No expense data.")

    col_c, col_d = st.columns([2, 3])

    with col_c:
        st.markdown('<div class="section-title">🎯 Budget Goal Tracker</div>', unsafe_allow_html=True)
        budgets = {"Food":3000,"Transport":1500,"Shopping":2000,
                   "Utilities":1000,"Entertainment":1500,"Health":1000}
        exp_by_cat = filtered[filtered["Type"]=="Expense"].groupby("Category")["Amount"].sum()
        bd = [{"Category":c,"Spent":exp_by_cat.get(c,0),"Budget":b,
               "Pct":min(exp_by_cat.get(c,0)/b*100,100)} for c,b in budgets.items()]
        bd_df = pd.DataFrame(bd)
        fig3 = px.bar(bd_df, x="Pct", y="Category", orientation="h", color="Pct",
                      color_continuous_scale=["#00e676","#ffd200","#ff5252"],
                      range_color=[0,100], template="plotly_dark" if is_dark else "plotly_white",
                      labels={"Pct":"Budget Used (%)"})
        fig3.update_layout(paper_bgcolor=T["plot_bg"], plot_bgcolor=T["plot_bg"],
                           font_color=T["font_color"], coloraxis_showscale=False,
                           margin=dict(l=0,r=0,t=10,b=0))
        st.plotly_chart(fig3, use_container_width=True)

    with col_d:
        st.markdown('<div class="section-title">📊 Daily Spending Trend</div>', unsafe_allow_html=True)
        daily = filtered[filtered["Type"]=="Expense"].copy()
        daily = daily.groupby(daily["Date"].dt.date)["Amount"].sum().reset_index()
        daily.columns = ["Date","Amount"]
        fig4 = px.area(daily, x="Date", y="Amount",
                       color_discrete_sequence=["#f7971e"],
                       template="plotly_dark" if is_dark else "plotly_white")
        fig4.update_traces(fillcolor="rgba(247,151,30,0.15)", line_color="#f7971e")
        fig4.update_layout(paper_bgcolor=T["plot_bg"], plot_bgcolor=T["plot_bg"],
                           font_color=T["font_color"], margin=dict(l=0,r=0,t=10,b=0))
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("---")
    st.markdown('<div class="section-title">🧾 Recent Transactions</div>', unsafe_allow_html=True)
    disp = filtered.head(20).copy()
    disp["Date"] = disp["Date"].dt.strftime("%d %b %Y")
    disp["Amount"] = disp["Amount"].apply(lambda x: f"₹{x:,.2f}")

    def color_type(val):
        return "color: #00e676; font-weight:bold;" if val=="Income" else "color: #ff5252; font-weight:bold;"

    styled = disp[["Date","Type","Category","Amount","Note"]].style.applymap(color_type, subset=["Type"])
    st.dataframe(styled, use_container_width=True, height=320)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — MONTHLY REPORT
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-title">📋 Monthly Report Summary</div>', unsafe_allow_html=True)

    months = filtered.copy()
    months["Month"] = months["Date"].dt.to_period("M")
    available_months = sorted(months["Month"].unique().tolist(), reverse=True)

    if available_months:
        selected_month = st.selectbox("Select Month", [str(m) for m in available_months])
        m_df = months[months["Month"].astype(str) == selected_month]

        m_income  = m_df[m_df["Type"]=="Income"]["Amount"].sum()
        m_expense = m_df[m_df["Type"]=="Expense"]["Amount"].sum()
        m_net     = m_income - m_expense
        m_savings = (m_net / m_income * 100) if m_income > 0 else 0
        m_top_cat = (m_df[m_df["Type"]=="Expense"].groupby("Category")["Amount"].sum().idxmax()
                     if not m_df[m_df["Type"]=="Expense"].empty else "N/A")
        m_avg_daily = m_df[m_df["Type"]=="Expense"]["Amount"].mean()

        col_rep1, col_rep2 = st.columns([1.2, 1.8])

        with col_rep1:
            st.markdown(f"""
            <div class="report-card">
                <div style="font-family:'Space Mono',monospace;font-size:0.75rem;color:{T['sub']};margin-bottom:16px;">
                    REPORT — {selected_month.upper()}
                </div>
                <div class="report-row">
                    <span class="report-label">TOTAL INCOME</span>
                    <span class="report-value income-val">₹{m_income:,.2f}</span>
                </div>
                <div class="report-row">
                    <span class="report-label">TOTAL EXPENSES</span>
                    <span class="report-value expense-val">₹{m_expense:,.2f}</span>
                </div>
                <div class="report-row">
                    <span class="report-label">NET BALANCE</span>
                    <span class="report-value {'income-val' if m_net>=0 else 'expense-val'}">₹{m_net:,.2f}</span>
                </div>
                <div class="report-row">
                    <span class="report-label">SAVINGS RATE</span>
                    <span class="report-value neutral-val">{m_savings:.1f}%</span>
                </div>
                <div class="report-row">
                    <span class="report-label">TOP EXPENSE CATEGORY</span>
                    <span class="report-value neutral-val">{m_top_cat}</span>
                </div>
                <div class="report-row" style="border:none;">
                    <span class="report-label">AVG DAILY EXPENSE</span>
                    <span class="report-value neutral-val">₹{m_avg_daily:,.2f}</span>
                </div>
                <div style="margin-top:20px;padding:12px;background:{'rgba(0,230,118,0.1)' if m_net>=0 else 'rgba(255,82,82,0.1)'};border-radius:10px;text-align:center;">
                    <span style="font-weight:800;font-size:1rem;color:{'#00e676' if m_savings>=20 else '#ff5252'};">
                        {'✅ Healthy Month! Keep it up.' if m_savings>=20 else '⚠️ High spending. Review budget.' if m_net<0 else '👍 Decent. Try to save more.'}
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_rep2:
            cat_month = m_df[m_df["Type"]=="Expense"].groupby("Category")["Amount"].sum().reset_index()
            if not cat_month.empty:
                fig_rep = px.bar(cat_month, x="Category", y="Amount",
                                 color="Amount",
                                 color_continuous_scale=["#00e676","#ffd200","#ff5252"],
                                 template="plotly_dark" if is_dark else "plotly_white",
                                 title=f"Expense Breakdown — {selected_month}")
                fig_rep.update_layout(paper_bgcolor=T["plot_bg"], plot_bgcolor=T["plot_bg"],
                                      font_color=T["font_color"], coloraxis_showscale=False,
                                      margin=dict(l=0,r=0,t=40,b=0))
                st.plotly_chart(fig_rep, use_container_width=True)

            all_monthly = filtered.copy()
            all_monthly["Month"] = all_monthly["Date"].dt.to_period("M").astype(str)
            m_compare = all_monthly.groupby(["Month","Type"])["Amount"].sum().reset_index()
            fig_comp = px.line(m_compare, x="Month", y="Amount", color="Type",
                               color_discrete_map={"Income":"#00e676","Expense":"#ff5252"},
                               markers=True, title="All Months Trend",
                               template="plotly_dark" if is_dark else "plotly_white")
            fig_comp.update_layout(paper_bgcolor=T["plot_bg"], plot_bgcolor=T["plot_bg"],
                                   font_color=T["font_color"], margin=dict(l=0,r=0,t=40,b=0),
                                   legend=dict(bgcolor="rgba(0,0,0,0)"))
            st.plotly_chart(fig_comp, use_container_width=True)
    else:
        st.info("No data available.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — ML EXPENSE PREDICTION
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">🤖 Expense Prediction — Linear Regression (sklearn)</div>', unsafe_allow_html=True)
    st.markdown("Predicts your **next month's expenses** based on historical spending patterns.")

    exp_ml = filtered[filtered["Type"]=="Expense"].copy()
    exp_ml["Month_Num"] = exp_ml["Date"].dt.year * 12 + exp_ml["Date"].dt.month
    monthly_exp = exp_ml.groupby("Month_Num")["Amount"].sum().reset_index()

    if len(monthly_exp) >= 2:
        X = monthly_exp["Month_Num"].values.reshape(-1, 1)
        y = monthly_exp["Amount"].values
        model = LinearRegression()
        model.fit(X, y)
        r2 = model.score(X, y)

        next_month_num = monthly_exp["Month_Num"].max() + 1
        prediction = max(0, model.predict([[next_month_num]])[0])

        all_months = np.arange(monthly_exp["Month_Num"].min(),
                               monthly_exp["Month_Num"].max() + 2).reshape(-1, 1)
        pred_all = model.predict(all_months)

        def month_label(m):
            y_val, mo = divmod(m - 1, 12)
            months_list = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
            return f"{months_list[mo]} {y_val}"

        labels = [month_label(m) for m in all_months.flatten()]
        last_actual = monthly_exp["Amount"].iloc[-1]
        diff = prediction - last_actual
        diff_pct = (diff / last_actual * 100) if last_actual > 0 else 0

        col_p1, col_p2 = st.columns([1, 2])

        with col_p1:
            st.markdown(f"""
            <div class="pred-card">
                <div style="font-family:'Space Mono',monospace;font-size:0.75rem;color:{T['sub']};margin-bottom:12px;">
                    ML PREDICTION — NEXT MONTH
                </div>
                <div style="font-size:2rem;font-weight:800;color:#ffd200;">
                    ₹{prediction:,.0f}
                </div>
                <div style="font-size:0.85rem;color:{T['sub']};margin-top:4px;">Predicted Expenses</div>
                <hr style="margin:14px 0;">
                <div style="margin-bottom:10px;">
                    <span style="color:{T['sub']};font-family:'Space Mono',monospace;font-size:0.75rem;">VS LAST MONTH</span><br>
                    <span style="font-weight:700;color:{'#ff5252' if diff>0 else '#00e676'};">
                        {'▲' if diff>0 else '▼'} ₹{abs(diff):,.0f} ({abs(diff_pct):.1f}%)
                    </span>
                </div>
                <div style="margin-bottom:10px;">
                    <span style="color:{T['sub']};font-family:'Space Mono',monospace;font-size:0.75rem;">MODEL R² SCORE</span><br>
                    <span style="font-weight:700;">{r2:.2f} / 1.00</span>
                </div>
                <div style="margin-bottom:10px;">
                    <span style="color:{T['sub']};font-family:'Space Mono',monospace;font-size:0.75rem;">ALGORITHM</span><br>
                    <span style="font-weight:700;">Linear Regression (sklearn)</span>
                </div>
                <div style="margin-top:16px;padding:10px;background:{'rgba(0,230,118,0.1)' if diff<0 else 'rgba(255,82,82,0.1)'};border-radius:8px;font-size:0.82rem;">
                    {'📉 Spending trend going down. Good job!' if diff<0 else '📈 Spending likely to rise. Plan ahead!'}
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_p2:
            act_labels = [month_label(m) for m in monthly_exp["Month_Num"].values]
            fig_pred = go.Figure()
            fig_pred.add_trace(go.Scatter(
                x=act_labels, y=monthly_exp["Amount"].values,
                mode="lines+markers", name="Actual",
                line=dict(color="#00e676", width=2), marker=dict(size=8)
            ))
            fig_pred.add_trace(go.Scatter(
                x=labels, y=pred_all,
                mode="lines", name="Trend (Predicted)",
                line=dict(color="#ffd200", width=2, dash="dash")
            ))
            fig_pred.add_trace(go.Scatter(
                x=[labels[-1]], y=[prediction],
                mode="markers", name="Next Month Prediction",
                marker=dict(color="#f7971e", size=14, symbol="star")
            ))
            fig_pred.update_layout(
                paper_bgcolor=T["plot_bg"], plot_bgcolor=T["plot_bg"],
                font_color=T["font_color"], legend=dict(bgcolor="rgba(0,0,0,0)"),
                margin=dict(l=0,r=0,t=10,b=0),
                template="plotly_dark" if is_dark else "plotly_white",
                title="Actual vs Predicted Monthly Expenses"
            )
            st.plotly_chart(fig_pred, use_container_width=True)

        st.markdown("---")
        st.markdown('<div class="section-title">📂 Category-wise Prediction</div>', unsafe_allow_html=True)
        cat_pred_rows = []
        for cat in exp_ml["Category"].unique():
            cat_df = exp_ml[exp_ml["Category"]==cat].groupby("Month_Num")["Amount"].sum().reset_index()
            if len(cat_df) >= 2:
                Xc = cat_df["Month_Num"].values.reshape(-1,1)
                yc = cat_df["Amount"].values
                mc = LinearRegression().fit(Xc, yc)
                pred_c = max(0, mc.predict([[next_month_num]])[0])
                cat_pred_rows.append({"Category": cat, "Predicted Next Month (₹)": round(pred_c, 2)})

        if cat_pred_rows:
            cat_pred_df = pd.DataFrame(cat_pred_rows).sort_values("Predicted Next Month (₹)", ascending=False)
            fig_cat_pred = px.bar(cat_pred_df, x="Category", y="Predicted Next Month (₹)",
                                  color="Predicted Next Month (₹)",
                                  color_continuous_scale=["#00e676","#ffd200","#ff5252"],
                                  template="plotly_dark" if is_dark else "plotly_white")
            fig_cat_pred.update_layout(paper_bgcolor=T["plot_bg"], plot_bgcolor=T["plot_bg"],
                                       font_color=T["font_color"], coloraxis_showscale=False,
                                       margin=dict(l=0,r=0,t=10,b=0))
            st.plotly_chart(fig_cat_pred, use_container_width=True)
    else:
        st.warning("⚠️ Need at least 2 months of data for prediction. Add more transactions!")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — DATA & EXPORT
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-title">📁 Full Transaction Data</div>', unsafe_allow_html=True)
    show_df = filtered.copy()
    show_df["Date"] = show_df["Date"].dt.strftime("%Y-%m-%d")
    st.dataframe(show_df, use_container_width=True, height=400)

    st.markdown("---")
    col_ex1, col_ex2 = st.columns(2)

    with col_ex1:
        st.markdown("#### ⬇️ Export Transactions CSV")
        csv_data = filtered.copy()
        csv_data["Date"] = csv_data["Date"].dt.strftime("%Y-%m-%d")
        csv_bytes = csv_data.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download CSV",
            data=csv_bytes,
            file_name=f"fintrack_export_{datetime.today().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
        st.caption("Downloads all filtered transactions as CSV.")

    with col_ex2:
        st.markdown("#### ⬇️ Export Summary Report (.txt)")
        summary = f"""FinTrack Pro — Summary Report
Generated: {datetime.today().strftime('%d %b %Y %H:%M')}
{'='*40}
Total Income   : ₹{total_income:,.2f}
Total Expenses : ₹{total_expense:,.2f}
Net Balance    : ₹{net_balance:,.2f}
Savings Rate   : {savings_rate:.1f}%
Transactions   : {num_tx}
{'='*40}
Category Breakdown (Expenses):
"""
        for cat, amt in filtered[filtered["Type"]=="Expense"].groupby("Category")["Amount"].sum().items():
            summary += f"  {cat:<18}: ₹{amt:,.2f}\n"

        st.download_button(
            label="📄 Download Report .txt",
            data=summary.encode("utf-8"),
            file_name=f"fintrack_report_{datetime.today().strftime('%Y%m%d')}.txt",
            mime="text/plain"
        )
        st.caption("Downloads a plain text summary report.")

    st.markdown("---")
    st.markdown("#### 🗑️ Reset All Data")
    if st.button("⚠️ Clear All Transactions"):
        st.session_state.transactions = pd.DataFrame(
            columns=["Date","Type","Category","Amount","Note"])
        st.warning("All transactions cleared.")
        st.rerun()

# ─── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    f'<center><span style="font-family:Space Mono,monospace;font-size:0.72rem;color:{T["sub"]};">'
    'FinTrack Pro v2.0 · Streamlit + Plotly + Sklearn · Hemanth Selva</span></center>',
    unsafe_allow_html=True
)
