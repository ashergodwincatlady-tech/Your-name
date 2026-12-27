import streamlit as st
The_year_of_birth = st.number_input('What year were you born: ', step=1, min_value=1, max_value=2026)
Month_of_birth = st.number_input('What month were you born: ', step=1, min_value=1, max_value=12)
Day_of_birth = st.number_input('What day were you born: ', step=1, min_value=1, max_value=31)
Name = st.text_input('What is your name: ')
Surname = st.text_input('What is your surname: ')
Age = st.number_input('How old are you: ', step=1, min_value=0)
Write_about_yourself = st.text_area('Use this to write about yourself: ')
if Age >= 18:
    st.write("You can watch R rated movies.")
elif Age < 17 and Age >= 13:
    st.write("You can watch PG-13 movies.")
else:
    st.write("You can watch G rated movies.")

st.write("Your year of birth is: " + str(The_year_of_birth))
st.write("Your month of birth is: " + str(Month_of_birth))
st.write("Your day of birth is: " + str(Day_of_birth))
st.write("Your name is: " + Name)
st.write("Your age is: " + str(Age))
st.write("Your bio is: " + Write_about_yourself)
st.write("Your surname is: " + Surname)
