import streamlit as st

The_year_of_birth = st.number_input('What year were you born: ', step=1, min_value=1, max_value=2026)
Name = st.text_input('What is your name: ')
Age = st.number_input('How old are you: ', step=1, min_value=0)
Write_about_yourself = st.text_area('Write about yourself: ')
if Age >= 18:
    st.write("You can watch R rated movies.")
elif Age < 17 and Age >= 13:
    st.write("You can watch PG-13 movies.")
else:
    st.write("You can watch G rated movies.")

st.write("Your year of birth is: " + str(The_year_of_birth))
st.write("Your name is: " + Name)
st.write("Your age is: " + str(Age))
st.write("Your bio is: " + Write_about_yourself)
