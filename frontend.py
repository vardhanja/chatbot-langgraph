import streamlit as st
from backend import chatbot
from langchain_core.messages import HumanMessage
import uuid

# ******************* Utility Functions *******************

def generate_thread_id():
    return str(uuid.uuid4())

def reset_chat():
    st.session_state['message_history'] = []
    thread_id = generate_thread_id()
    add_thread_to_list(thread_id)
    st.session_state['thread_id'] = thread_id

def add_thread_to_list(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    return chatbot.get_state(config={"configurable": {"thread_id": thread_id}}).values['messages']

# ******************* Session Setup *******************
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = []

add_thread_to_list(st.session_state['thread_id'])

# ******************* Sidebar UI for Tabs *******************
st.sidebar.title("LangGraph Chatbot")
#st.sidebar.button("Clear Chat", on_click=lambda: st.session_state['message_history'].clear())

if st.sidebar.button("New Chat"): 
    reset_chat()

st.sidebar.header("My Conversations")

for thread_id in st.session_state['chat_threads'][::-1]:  # Show latest first
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)
        
        temp_messages = []
        for message in messages:
            role = "user" if message.type == "human" else "assistant"
            temp_messages.append({"role": role, "content": message.content})
        st.session_state['message_history'] = temp_messages

# ******************* Main Chat Interface ******************* 

CONFIG = { "configurable": {"thread_id": st.session_state['thread_id']} }


for message in st.session_state['message_history']:
    with st.chat_message(message["role"]):
        st.text(message["content"])

user_input = st.chat_input("Type here")

if user_input:
    st.session_state['message_history'].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)

    response = chatbot.invoke({"messages": [HumanMessage(content=user_input)]}, config=CONFIG)
    ai_message = response['messages'][-1].content
    st.session_state['message_history'].append({"role": "assistant", "content": ai_message})
    with st.chat_message("assistant"):
        st.text(ai_message)
