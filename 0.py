import streamlit as st

Name = st.text_input('What is your name: ')
Age = st.number_input('How old are you: ', step=1, min_value=0)
Write_about_yourself = st.text_area('Write about yourself: ')

st.write("Your name is: " + Name)
st.write("Your age is: " + str(Age))
st.write("Your bio is: " + Write_about_yourself)
