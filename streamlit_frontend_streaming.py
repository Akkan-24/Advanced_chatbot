import streamlit as st 
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage

# message_history=[] # remove this because everytime when we tying enter code rerun from starting and list become empty

# st.session_state -> dict ->  // this is the dicationary which store everthing and get refresh only when u manually refresh page from above
if 'message_history' not in st.session_state:
    st.session_state['message_history']=[]

CONFIG = {'configurable': {'thread_id': 'thread-1'}}

# {'role': 'user', 'content': 'Hi'}
# {'role': 'assistant', 'content': 'Hi=ello'}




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

    # response = chatbot.invoke({'messages': [HumanMessage(content=user_input)]}, config=CONFIG)

    # ai_message = response['messages'][-1].content[0]['text']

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