import requests
import streamlit as st

from storage import get_conversation

# Testing only - plays the student's phone. Sends to /message (same pipeline as
# whatsapp) and shows whatever the volunteer actually sent back from the dashboard.
API_URL = "http://127.0.0.1:8000/message"

st.title("Test Chat (student side)")

sender_id = st.text_input("Test student id:", value="test_01")
if not sender_id.startswith("test_"):
    st.error("Use an id starting with test_ so it never mixes with real students.")
    st.stop()

if st.button("Refresh"):
    st.rerun()

for msg in get_conversation(sender_id, limit=50):
    role = "user" if msg["direction"] == "incoming" else "assistant"
    with st.chat_message(role):
        st.write(msg["content"])

text = st.chat_input("Type a message as the student")
if text:
    response = requests.post(API_URL, json={"sender_id": sender_id, "message": text})
    if response.ok:
        st.info("Sent. Your message shows up here once the draft is ready (5-20 sec), press Refresh. The reply shows up after the volunteer sends it from the dashboard.")
    else:
        st.error(f"Server error: {response.status_code}")
