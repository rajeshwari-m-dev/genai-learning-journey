import streamlit as st
import uuid
from agent import app
st.title("IT Support Assistant")




if "history" not in st.session_state:
    st.session_state.history =[]


if "thread_id" not in st.session_state:
    st.session_state.thread_id = "user-1"

if st.sidebar.button("Clear conversation"):
    st.session_state.history = []
    st.session_state.thread_id = str(uuid.uuid4())
    st.rerun()

for item in st.session_state.history:
    with st.chat_message(item["role"]):
        st.write(item["content"])

user_input = st.chat_input("Ask me about your tickets")

if user_input:
    with st.chat_message("user"):
        st.write(user_input)
    st.session_state.history.append({"role":"user","content":user_input})
    config = {
        "configurable":{
            "thread_id":st.session_state.thread_id
        }
    }
    try:
        result = app.invoke(
            {
                "messages" : [
                    ("user",user_input)
                ]
            },
            config = config
        )
    
    except Exception as e:
        print(e)
        st.error("Sorry, something went wrong. Please try again.")
        st.stop()
    
    answer = result["messages"][-1].content

    last_human = max(i for i,m in enumerate(result["messages"]) if m.type =="human")
    new_messages = result["messages"][last_human+1:]
    tool_msgs = [m for m in new_messages if m.type=="tool"]
    
    with st.chat_message("assistant"):
        st.write(answer)
        if tool_msgs:
            with st.expander("Tool calls"):
                for m in tool_msgs:
                    st.write(m.name,"->",m.content)
    st.session_state.history.append({"role":"assistant","content":answer})
