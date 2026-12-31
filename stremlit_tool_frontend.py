import uuid

import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

# must be the file that contains your tools
from langgraph_tool_backend import chatbot, retrieve_all_threads


# ******************** utility functions ********************
def generate_thread_id():
    return str(uuid.uuid4())  # string, same type the database returns


def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)


def reset_chat():
    st.session_state['thread_id'] = generate_thread_id()
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []


def get_text(content):
    """Message content can be a string or a list of blocks."""
    if isinstance(content, str):
        return content
    return "".join(
        block.get('text', '') if isinstance(block, dict) else str(block)
        for block in content
    )


def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    history = []

    for msg in state.values.get('messages', []):
        if isinstance(msg, HumanMessage):
            role = 'user'
        elif isinstance(msg, AIMessage):
            role = 'assistant'
        else:
            continue  # hide raw tool results

        text = get_text(msg.content)
        if text:  # tool-call messages have no text
            history.append({'role': role, 'content': text})

    return history


# ******************** session setup ********************
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

add_thread(st.session_state['thread_id'])


# ******************** sidebar ********************
st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(thread_id, key=f"thread_{thread_id}"):
        st.session_state['thread_id'] = thread_id
        st.session_state['message_history'] = load_conversation(thread_id)


# ******************** main UI ********************
# defined after the sidebar, so it uses the selected thread
CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

user_input = st.chat_input('Type here')

if user_input:
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.markdown(user_input)

    def ai_stream():
        for chunk, metadata in chatbot.stream(
            {'messages': [HumanMessage(content=user_input)]},
            config=CONFIG,
            stream_mode='messages',
        ):
            if isinstance(chunk, ToolMessage):
                st.toast(f"Tool used: {chunk.name}")
            elif isinstance(chunk, AIMessage):
                text = get_text(chunk.content)
                if text:
                    yield text

    with st.chat_message('assistant'):
        ai_message = st.write_stream(ai_stream())

    if ai_message:
        st.session_state['message_history'].append(
            {'role': 'assistant', 'content': ai_message}
        )