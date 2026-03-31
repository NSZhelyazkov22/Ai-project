import streamlit as st
from query_agent import create_agent, ask_agent

st.set_page_config(page_title="Movie Chatbot", page_icon="🎬")

st.markdown("""
<style>
.chat-container {
    max-width: 700px;
    margin: auto;
}

.user-msg {
    background-color: #DCF8C6;
    padding: 10px;
    border-radius: 10px;
    margin: 5px;
    text-align: right;
}

.bot-msg {
    background-color: #F1F0F0;
    padding: 10px;
    border-radius: 10px;
    margin: 5px;
    text-align: left;
}
</style>
""", unsafe_allow_html=True)

st.title("🎬 Movie Assistant")


# Initialize agent once
if "agent" not in st.session_state:
    st.session_state.agent = create_agent()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []

# Show collection status
st.sidebar.markdown("### Data collections")
try:
    client = st.session_state.agent.client
    movies_count = client.collections.get("Movies").objects_count()
    actors_count = client.collections.get("Actors").objects_count()
    st.sidebar.write(f"Movies: {movies_count}")
    st.sidebar.write(f"Actors: {actors_count}")
except Exception as ex:
    st.sidebar.warning(f"Unable to fetch collection counts: {ex}")

# Input
user_input = st.text_input("Ask something...")

if user_input:
    st.session_state.messages.append(("user", user_input))

    response = ask_agent(
        st.session_state.agent,
        user_input,
        conversation_history=st.session_state.conversation_history,
    )

    st.session_state.messages.append(("bot", response))

    # Keep last 5 exchange as follow-up context
    st.session_state.conversation_history.append({"role": "user", "content": user_input})
    st.session_state.conversation_history.append({"role": "assistant", "content": response})
    if len(st.session_state.conversation_history) > 10:
        st.session_state.conversation_history = st.session_state.conversation_history[-10:]


if st.button("Run sample queries"):
    sample_questions = [
        "Препоръчай два филма от жанра екшън с рейтинг над 8.",
        "Кой актьор от списъка играе в филми с поне 2 комедии?",
        "Кой филм е най-високо оценен по жанр фентъзи?",
        "Има ли актьор над 50 години, който работи в продукция от 2020 г.?",
        "Предложи три драматични филма, подходящи за семейна вечер."
    ]

    for q in sample_questions:
        st.session_state.messages.append(("user", q))
        response = ask_agent(
            st.session_state.agent,
            q,
            conversation_history=st.session_state.conversation_history,
        )
        st.session_state.messages.append(("bot", response))
        st.session_state.conversation_history.append({"role": "user", "content": q})
        st.session_state.conversation_history.append({"role": "assistant", "content": response})

    if len(st.session_state.conversation_history) > 10:
        st.session_state.conversation_history = st.session_state.conversation_history[-10:]


# Display chat
st.markdown('<div class="chat-container">', unsafe_allow_html=True)

for role, msg in st.session_state.messages:
    if role == "user":
        st.markdown(f'<div class="user-msg">{msg}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="bot-msg">{msg}</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)