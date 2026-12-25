

import streamlit as st 
from langgraph_database_backend import chatbot, retrieve_all_threads
from langchain_core.messages import HumanMessage
import uuid
import sqlite3

# **************************************** utility functions *************************
def generate_thread_id():
    thread_id=uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id= generate_thread_id()
    st.session_state['thread_id']=thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history']=[]

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    # Check if messages key exists in state values, return empty list if not
    return state.values.get('messages', [])


# **************************************** Session Setup ******************************
# message_history=[] # remove this because everytime when we tying enter code rerun from starting and list become empty

# st.session_state -> dict ->  // this is the dicationary which store everthing and get refresh only when u manually refresh page from above
if 'message_history' not in st.session_state:
    st.session_state['message_history']=[]

if 'thread_id' not in st.session_state:
    st.session_state['thread_id']=generate_thread_id()

# if 'chat_threads' not in st.session_state:   // now since we are database so we can reset chat_thread from zero 
#     st.session_state['chat_threads'] = []     // therefore we have to load our chat_thread 

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

add_thread(st.session_state['thread_id'])

#CONFIG = {'configurable': {'thread_id':  st.session_state['thread_id']}}
# change during observabilty
CONFIG = {
        "configurable": {"thread_id": st.session_state["thread_id"]},
        "metadata": {
            "thread_id": st.session_state["thread_id"]
        },
        "run_name": "chat_turn",
    }

# {'role': 'user', 'content': 'Hi'}
# {'role': 'assistant', 'content': 'Hi=ello'}


# **************************************** Sidebar UI *********************************

st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

   # for making text structure comaptaible
        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'

            if isinstance(msg.content, str):
                content = msg.content
            elif isinstance(msg.content, list):
                content = "".join(
                    block['text'] for block in msg.content if isinstance(block, dict) and 'text' in block
                )
            else:
                content = str(msg.content)

            temp_messages.append({'role': role, 'content': content})

        st.session_state['message_history'] = temp_messages


# **************************************** Main UI ************************************


# loading the conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])


user_input = st.chat_input('Type here')

if user_input:

    # first add the message to message_history
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    #response = chatbot.invoke({'messages': [HumanMessage(content=user_input)]}, config=CONFIG)

    #ai_message = response['messages'][-1].content[0]['text']

    # first add the message to message_history
    #st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
    with st.chat_message('assistant'):
        ai_message = st.write_stream(
        message_chunk.content[0]['text']
        for message_chunk, metadata in chatbot.stream(
            {'messages': [HumanMessage(content=user_input)]},
            config=CONFIG,
            stream_mode='messages',
        )
        if message_chunk.content
    )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})