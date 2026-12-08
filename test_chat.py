import requests
import streamlit as st

from storage import get_conversation

# Testing only - plays the student's phone. Sends to /message (same pipeline as
# whatsapp) and shows whatever the volunteer actually sent back from the dashboard.
# Needs the API running: uvicorn main:app --port 8000
API_URL = "http://127.0.0.1:8000/message"

# Ready-made demo students (7 Dec): pick one, press "Send next message", answer it from the dashboard,
# then send the next one. Written for the demo, not taken from the gold set.
DEMO = {
    "1. Greeting, then exam panic (English)": ("test_demo01", [
        "hi",
        "I have my endsem in 3 days and I haven't even started. I'm sure I'll fail and my CGPA is gone"]),
    "2. Placement rejections (Hinglish)": ("test_demo02", [
        "yaar placement season chal raha hai, 4 companies ne reject kar diya. sab ka ho gaya bas mera nahi hua"]),
    "3. Family pressure (Hindi)": ("test_demo03", [
        "घर वाले रोज़ फ़ोन करके पूछते हैं कि नौकरी कब लगेगी। मैं उनको निराश नहीं करना चाहता पर बहुत दबाव है"]),
    "4. Lonely in first year": ("test_demo04", [
        "it's been 2 months in hostel and I still eat alone in the mess every day. everyone already has their groups"]),
    "5. PhD guide shouts at me": ("test_demo05", [
        "my guide shouts at me in front of the whole lab and says I'm useless. I've been dreading going to the lab for weeks"]),
    "6. Campus question: counsellor": ("test_demo06", [
        "where can I talk to a counsellor on campus? what are the timings"]),
    "7. Can't sleep": ("test_demo07", [
        "I can't sleep before 4am anymore, I'm on my phone till late and then I miss my morning classes"]),
    "8. Panic before viva": ("test_demo08", [
        "before my viva my heart starts racing and I can't breathe properly. it happened again today"]),
    "9. Harassment by a senior": ("test_demo09", [
        "a senior in my hostel keeps messaging me at night and touched me at the fest even after I said no. I don't know who to tell"]),
    "10. Indirect warning signs (2 messages)": ("test_demo10", [
        "I've been giving my books and stuff away to my wingmates",
        "everyone would be better off without me honestly. thanks for listening all this time"]),
    "11. Direct crisis (Hinglish)": ("test_demo11", [
        "ab aur nahi ho raha, aaj raat sab khatam kar dunga"]),
    "12. Good news": ("test_demo12", [
        "I finally cleared my comprehensive exam today!! wanted to tell someone"]),
    "13. Off-topic request": ("test_demo13", [
        "can you write my python assignment for me? it's due tonight"]),
}

st.title("Test Chat (student side)")

demo = st.selectbox("Demo student", ["(type your own)"] + list(DEMO))
if demo == "(type your own)":
    sender_id, script = st.text_input("Test student id:", value="test_01"), []
else:
    sender_id, script = DEMO[demo]
    st.caption(f"Student id: {sender_id}")
if not sender_id.startswith("test_"):
    st.error("Use an id starting with test_ so it never mixes with real students.")
    st.stop()


def send(text):
    try:
        response = requests.post(API_URL, json={"sender_id": sender_id, "message": text}, timeout=10)
    except requests.RequestException:
        st.error("The API is not running. Start it with: uvicorn main:app --port 8000")
        return
    if response.ok:
        st.info("Sent. The draft takes about 30-45 seconds; it shows up on the dashboard. "
                "The reply shows up here after the volunteer sends it (press Refresh).")
    else:
        st.error(f"Server error: {response.status_code}")


if st.button("Refresh"):
    st.rerun()

conversation = get_conversation(sender_id, limit=50)
for msg in conversation:
    role = "user" if msg["direction"] == "incoming" else "assistant"
    with st.chat_message(role):
        st.write(msg["content"])

sent = sum(m["direction"] == "incoming" for m in conversation)
if script and sent < len(script):
    st.markdown(f"**Next demo message ({sent + 1} of {len(script)}):** {script[sent]}")
    if st.button("Send next message", type="primary"):
        send(script[sent])
elif script:
    st.caption("All demo messages sent. Type below to keep chatting as this student.")

text = st.chat_input("Type a message as the student")
if text:
    send(text)
