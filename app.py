
import streamlit as st
import pandas as pd
import plotly.express as px

from tools import load_emails, classify_email, find_deadlines
from agent import ask_agent

# Page configuration
st.set_page_config(
    page_title="MailMind",
    page_icon="📧",
    layout="wide"
)

st.title("📧 MailMind")
st.caption("AI-powered email management assistant")

# Load email data
emails = load_emails()

# Analyze emails
analysis = []

for email in emails:
    result = classify_email(email["id"])
    deadlines = find_deadlines(email["id"])

    analysis.append({
        "ID": email["id"],
        "Sender": email["sender"],
        "Subject": email["subject"],
        "Date": email["date"],
        "Category": result["category"],
        "Urgency": result["urgency"],
        "Reply Needed": result["reply_needed"],
        "Deadline": (
            deadlines["deadlines"][0]["date"]
            if deadlines["deadlines"] else "None"
        )
    })

df = pd.DataFrame(analysis)

# Dashboard metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Emails", len(df))
col2.metric("Urgent Emails", len(df[df["Urgency"] == "High"]))
col3.metric("Replies Needed", int(df["Reply Needed"].sum()))
col4.metric("Work Emails", len(df[df["Category"] == "Work"]))

st.divider()

# Charts
left, right = st.columns(2)

with left:
    st.subheader("Email Categories")
    category_counts = df["Category"].value_counts().reset_index()
    category_counts.columns = ["Category", "Count"]

    fig1 = px.pie(
        category_counts,
        names="Category",
        values="Count",
        hole=0.4
    )
    st.plotly_chart(fig1, use_container_width=True)

with right:
    st.subheader("Urgency Distribution")
    urgency_counts = df["Urgency"].value_counts().reset_index()
    urgency_counts.columns = ["Urgency", "Count"]

    fig2 = px.bar(
        urgency_counts,
        x="Urgency",
        y="Count",
        color="Urgency"
    )
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# Email table
st.subheader("📨 Email Overview")

category_filter = st.selectbox(
    "Filter by category",
    ["All", "Work", "Personal", "Promotions", "Spam"]
)

if category_filter != "All":
    filtered_df = df[df["Category"] == category_filter]
else:
    filtered_df = df

st.dataframe(filtered_df, use_container_width=True, hide_index=True)

st.divider()

# AI assistant
st.subheader("🤖 Ask MailMind")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask about your emails..."):
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("MailMind is thinking..."):
            response = ask_agent(prompt)
            st.markdown(response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })
