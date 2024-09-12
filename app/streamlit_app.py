import streamlit as st
from config import Config
from query_engine import QueryEngine

# Initialize configurations
config = Config()

# Initialize Query Engine with table names
query_engine = QueryEngine(
    openai_key=config.get_openai_key(),
    db_url=config.get_db_url()
)

def main():
    st.title("Query the database - TEXT to SQL")
    
    if "messages" not in st.session_state.keys(): 
        st.session_state.messages = [
            {"role": "assistant", "content": "Ask me a question !"}
        ]
    
    if prompt := st.chat_input("Your question"): 
        st.session_state.messages.append({"role": "user", "content": prompt})
    
    for message in st.session_state.messages: 
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    if st.session_state.messages[-1]["role"] != "assistant":
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = query_engine.query(prompt)
                
                # Check if the response is a list of rows from the database
                if isinstance(response, list):
                    # Display a human-like response if the query was for tables or columns
                    st.write(response)
                else:
                    st.write(response)  # In case the response is something else
                
                # Add the assistant's response to the message history
                st.session_state.messages.append({"role": "system", "content": "You are a helpful assistant that translates natural language into SQL queries for a PostgreSQL database and provides human-readable responses. Always speak like a human."}
)

if __name__ == "__main__":
    main()
