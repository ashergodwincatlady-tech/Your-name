import streamlit as st

Name = st.text_input('What is your name: ')
Age = st.number_input('How old are you: ', step=1, min_value=0)

st.write("Your name is " + Name)
st.write("Your age is " + str(Age))
