"""Draws cat.svg and cat-phone.svg: a pixel cat collects the days with contributions.

The data comes from the GitHub CLI (`gh`), so there is nothing to install.
"""
import json
import subprocess
import sys

U = 4  # size of one pixel of the drawing
PITCH = 5  # one day: a 4x4 square and a gap of 1
TOP = 20  # first row of days, in drawing pixels
SKY = ["#172a59", "#1f3d6c", "#244873", "#29517a"]
LIT = {"FIRST_QUARTILE": "#c98645", "SECOND_QUARTILE": "#f0a94e", "THIRD_QUARTILE": "#ffcf6e", "FOURTH_QUARTILE": "#fff0bd"}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
weeks{contributionDays{weekday contributionCount contributionLevel}}}}}}"""
# Tahoma Bold letters as (advance, outline).
GLYPHS = {
    ' ': (7.0, ''),
    '+': (19.6, 'M17.4 -6.2H11.4V-0.2H8.3V-6.2H2.3V-9.2H8.3V-15.2H11.4V-9.2H17.4Z'),
    ',': (7.5, 'M6.5 -4.6 2.4 4.3H-0.1L2.2 -4.6Z'),
    '0': (15.3, 'M14.4 -8.7Q14.4 -6.5 14 -4.8Q13.6 -3.1 12.8 -1.9Q12 -0.8 10.8 -0.2Q9.5 0.4 7.6 0.4Q5.8 0.4 4.5 -0.2Q3.2 -0.8 2.4 -2Q1.6 -3.1 1.3 -4.8Q0.9 -6.5 0.9 -8.7Q0.9 -11 1.3 -12.7Q1.6 -14.3 2.5 -15.5Q3.3 -16.7 4.6 -17.2Q5.9 -17.8 7.6 -17.8Q9.5 -17.8 10.8 -17.2Q12 -16.6 12.9 -15.4Q13.7 -14.3 14 -12.6Q14.4 -10.9 14.4 -8.7ZM10 -8.7Q10 -12 9.4 -13.3Q8.9 -14.6 7.6 -14.6Q6.4 -14.6 5.8 -13.3Q5.3 -12 5.3 -8.7Q5.3 -5.5 5.8 -4.2Q6.4 -2.9 7.6 -2.9Q8.9 -2.9 9.4 -4.2Q10 -5.5 10 -8.7Z'),
    '1': (15.3, 'M13.8 0H2.3V-3H6V-12.3H2.3V-15.1Q3.1 -15.1 3.9 -15.2Q4.7 -15.3 5.2 -15.6Q5.7 -15.8 6 -16.3Q6.4 -16.8 6.4 -17.5H10.2V-3H13.8Z'),
    '2': (15.3, 'M14.6 0H1.8V-2.8Q3.4 -4.1 4.7 -5.3Q6 -6.4 7 -7.5Q8.2 -8.8 8.8 -9.8Q9.4 -10.9 9.4 -11.9Q9.4 -13.1 8.7 -13.8Q7.9 -14.4 6.6 -14.4Q6 -14.4 5.4 -14.3Q4.8 -14.1 4.2 -13.9Q3.6 -13.6 3.2 -13.3Q2.7 -13 2.5 -12.9H2.2V-16.7Q2.9 -17.1 4.5 -17.4Q6.1 -17.8 7.5 -17.8Q10.6 -17.8 12.2 -16.4Q13.8 -15 13.8 -12.5Q13.8 -11 13.1 -9.5Q12.4 -8 10.7 -6.3Q9.6 -5.3 8.6 -4.4Q7.6 -3.6 7.2 -3.3H14.6Z'),
    '3': (15.3, 'M14.2 -5.3Q14.2 -4 13.7 -3Q13.2 -1.9 12.3 -1.2Q11.4 -0.4 10.1 -0Q8.9 0.4 7.1 0.4Q5 0.4 3.6 0Q2.1 -0.3 1.2 -0.7V-4.5H1.6Q2.6 -3.9 3.9 -3.5Q5.2 -3 6.2 -3Q6.9 -3 7.6 -3.1Q8.4 -3.2 8.9 -3.6Q9.3 -3.9 9.5 -4.3Q9.8 -4.8 9.8 -5.6Q9.8 -6.3 9.4 -6.7Q9.1 -7.2 8.5 -7.3Q7.9 -7.5 7.2 -7.6Q6.4 -7.6 5.8 -7.6H5V-10.7H5.7Q6.5 -10.7 7.2 -10.7Q7.9 -10.8 8.3 -11Q8.8 -11.2 9.1 -11.6Q9.3 -12 9.3 -12.7Q9.3 -13.2 9.1 -13.6Q8.8 -13.9 8.5 -14.1Q8 -14.3 7.5 -14.4Q6.9 -14.4 6.5 -14.4Q5.9 -14.4 5.2 -14.3Q4.5 -14.1 3.9 -13.9Q3.4 -13.7 2.9 -13.4Q2.3 -13.1 2.1 -13H1.7V-16.7Q2.6 -17.1 4.1 -17.5Q5.7 -17.8 7.3 -17.8Q8.8 -17.8 10 -17.5Q11.1 -17.3 11.9 -16.8Q12.8 -16.2 13.3 -15.4Q13.7 -14.5 13.7 -13.4Q13.7 -12 12.8 -10.8Q12 -9.7 10.6 -9.4V-9.2Q11.2 -9.1 11.8 -8.9Q12.4 -8.7 12.9 -8.2Q13.5 -7.7 13.8 -7Q14.2 -6.3 14.2 -5.3Z'),
    '4': (15.3, 'M14.8 -4.1H12.4V0H8.2V-4.1H0.5V-7.3L8.1 -17.4H12.4V-7.2H14.8ZM8.2 -7.2V-13.1L3.8 -7.2Z'),
    '5': (15.3, 'M14.2 -5.9Q14.2 -4.5 13.7 -3.4Q13.3 -2.2 12.3 -1.4Q11.4 -0.6 10.2 -0.1Q8.9 0.4 7.1 0.4Q5.1 0.4 3.7 0Q2.3 -0.3 1.4 -0.7V-4.5H1.8Q2.1 -4.3 2.5 -4.1Q3 -3.8 3.6 -3.6Q4.2 -3.3 4.9 -3.2Q5.5 -3 6.3 -3Q7 -3 7.8 -3.2Q8.6 -3.4 9 -3.8Q9.4 -4.2 9.6 -4.6Q9.8 -5 9.8 -5.8Q9.8 -6.4 9.5 -6.8Q9.3 -7.2 8.9 -7.5Q8.3 -7.9 7.4 -8Q6.6 -8.1 6 -8.1Q5 -8.1 4.1 -8Q3.2 -7.8 2.5 -7.7H2.2V-17.4H13.7V-14.2H6.3V-11.2Q6.6 -11.3 7.1 -11.3Q7.6 -11.3 7.9 -11.3Q9.1 -11.3 10.2 -11.1Q11.3 -10.8 12.1 -10.3Q13.1 -9.6 13.6 -8.5Q14.2 -7.5 14.2 -5.9Z'),
    '6': (15.3, 'M14.5 -5.9Q14.5 -3.2 12.7 -1.4Q11 0.4 7.9 0.4Q6.4 0.4 5.2 -0.1Q4 -0.5 3.2 -1.4Q2.2 -2.4 1.7 -4Q1.1 -5.6 1.1 -7.8Q1.1 -10.1 1.6 -11.9Q2.1 -13.6 3.2 -15Q4.3 -16.3 6 -17Q7.8 -17.8 10.1 -17.8Q11 -17.8 11.8 -17.7Q12.7 -17.6 13 -17.5V-14.1H12.7Q12.4 -14.2 11.7 -14.4Q11 -14.6 10.1 -14.6Q8 -14.6 6.9 -13.5Q5.8 -12.4 5.5 -10.4Q6.4 -11 7.3 -11.3Q8.2 -11.6 9.3 -11.6Q10.2 -11.6 11 -11.4Q11.9 -11.1 12.5 -10.6Q13.4 -9.9 14 -8.8Q14.5 -7.7 14.5 -5.9ZM9.4 -3.3Q9.7 -3.7 9.9 -4.2Q10.1 -4.7 10.1 -5.7Q10.1 -6.6 9.9 -7.1Q9.7 -7.7 9.3 -8Q8.9 -8.3 8.4 -8.5Q7.9 -8.6 7.4 -8.6Q6.9 -8.6 6.4 -8.5Q5.9 -8.3 5.5 -8.2Q5.5 -8.1 5.5 -7.8Q5.5 -7.5 5.5 -7.1Q5.5 -5.6 5.8 -4.7Q6 -3.8 6.4 -3.3Q6.7 -2.9 7.1 -2.8Q7.5 -2.6 7.9 -2.6Q8.3 -2.6 8.7 -2.8Q9.1 -3 9.4 -3.3Z'),
    '7': (15.3, 'M14.2 -14 6.8 0H1.9L9.7 -14.2H1.4V-17.4H14.2Z'),
    '8': (15.3, 'M14.5 -4.9Q14.5 -3.7 14.1 -2.8Q13.6 -1.8 12.7 -1.1Q11.8 -0.4 10.6 0Q9.3 0.4 7.6 0.4Q5.9 0.4 4.5 -0Q3.2 -0.4 2.4 -1.1Q1.5 -1.8 1.1 -2.7Q0.7 -3.7 0.7 -4.7Q0.7 -6.2 1.6 -7.2Q2.4 -8.2 4 -8.9V-8.9Q2.4 -9.7 1.8 -10.8Q1.2 -11.8 1.2 -13.1Q1.2 -14.1 1.6 -14.9Q2.1 -15.8 2.9 -16.5Q3.7 -17.1 4.9 -17.5Q6.1 -17.8 7.7 -17.8Q9.3 -17.8 10.5 -17.5Q11.7 -17.2 12.5 -16.6Q13.3 -16 13.7 -15.2Q14.1 -14.4 14.1 -13.4Q14.1 -12.2 13.4 -11.2Q12.7 -10.2 11.2 -9.5V-9.4Q12.9 -8.7 13.7 -7.6Q14.5 -6.5 14.5 -4.9ZM9.9 -12.9Q9.9 -13.8 9.3 -14.3Q8.7 -14.9 7.7 -14.9Q6.7 -14.9 6.1 -14.4Q5.5 -13.9 5.5 -13.2Q5.5 -12.5 5.9 -12.1Q6.2 -11.7 7 -11.3Q7.3 -11.1 7.8 -11Q8.2 -10.8 9 -10.5Q9.4 -11.1 9.6 -11.7Q9.9 -12.2 9.9 -12.9ZM10.2 -4.7Q10.2 -5.5 9.9 -6Q9.5 -6.4 8.3 -7Q8 -7.2 7.3 -7.4Q6.7 -7.7 6.2 -7.9Q5.7 -7.4 5.4 -6.8Q5 -6.1 5 -5.3Q5 -4.1 5.8 -3.3Q6.6 -2.6 7.8 -2.6Q8.2 -2.6 8.6 -2.7Q9 -2.8 9.4 -3.1Q9.8 -3.3 10 -3.7Q10.2 -4.1 10.2 -4.7Z'),
    '9': (15.3, 'M14.1 -9.7Q14.1 -7.5 13.6 -5.6Q13.1 -3.8 12 -2.4Q10.9 -1.1 9.2 -0.4Q7.5 0.3 5.1 0.3Q4.3 0.3 3.4 0.2Q2.5 0.1 2.2 0V-3.4H2.6Q2.9 -3.2 3.5 -3Q4.1 -2.8 5.2 -2.8Q6 -2.8 6.8 -3.1Q7.6 -3.3 8.2 -3.8Q8.8 -4.3 9.2 -5.1Q9.6 -5.9 9.7 -7Q8.8 -6.4 8 -6.1Q7.2 -5.8 6 -5.8Q5.1 -5.8 4.3 -6.1Q3.4 -6.3 2.8 -6.8Q1.9 -7.5 1.3 -8.6Q0.8 -9.7 0.8 -11.5Q0.8 -12.8 1.3 -14Q1.7 -15.1 2.6 -16Q3.4 -16.8 4.7 -17.3Q5.9 -17.8 7.4 -17.8Q8.9 -17.8 10.1 -17.4Q11.3 -16.9 12.1 -16.1Q13.1 -15.1 13.6 -13.5Q14.1 -11.9 14.1 -9.7ZM9.8 -10.4Q9.8 -11.8 9.6 -12.7Q9.3 -13.6 8.9 -14.1Q8.6 -14.5 8.2 -14.7Q7.8 -14.8 7.4 -14.8Q7 -14.8 6.6 -14.7Q6.2 -14.5 5.9 -14.1Q5.6 -13.8 5.4 -13.1Q5.2 -12.5 5.2 -11.7Q5.2 -10.9 5.4 -10.3Q5.6 -9.8 6 -9.4Q6.4 -9.1 6.8 -9Q7.3 -8.9 7.9 -8.9Q8.4 -8.9 8.9 -9Q9.4 -9.1 9.8 -9.3Q9.8 -9.4 9.8 -9.6Q9.8 -9.9 9.8 -10.4Z'),
    'a': (14.4, 'M8.8 -3.4V-6.2Q7.8 -6.1 7.1 -6Q6.5 -5.9 5.9 -5.7Q5.3 -5.5 5 -5.1Q4.7 -4.7 4.7 -4.1Q4.7 -3.2 5.2 -2.8Q5.7 -2.5 6.7 -2.5Q7.2 -2.5 7.8 -2.7Q8.4 -3 8.8 -3.4ZM8.8 -1.4Q8.4 -1 8.1 -0.8Q7.7 -0.5 7.2 -0.2Q6.6 0.1 6.1 0.2Q5.6 0.4 4.6 0.4Q2.9 0.4 1.7 -0.8Q0.6 -2 0.6 -3.8Q0.6 -5.2 1.2 -6.1Q1.8 -7 2.9 -7.6Q4 -8.1 5.5 -8.3Q7.1 -8.5 8.8 -8.6V-8.7Q8.8 -9.8 8 -10.2Q7.2 -10.6 5.6 -10.6Q4.9 -10.6 3.9 -10.4Q3 -10.1 2 -9.7H1.7V-12.9Q2.3 -13.1 3.7 -13.3Q5 -13.5 6.4 -13.5Q9.8 -13.5 11.3 -12.4Q12.9 -11.3 12.9 -9V0H8.8Z'),
    'b': (15.2, 'M10.3 -6.7Q10.3 -8.6 9.7 -9.5Q9.1 -10.3 7.8 -10.3Q7.3 -10.3 6.7 -10.2Q6.2 -10 5.7 -9.6V-3Q6.1 -2.9 6.5 -2.8Q6.9 -2.7 7.3 -2.7Q8.8 -2.7 9.5 -3.7Q10.3 -4.7 10.3 -6.7ZM14.5 -6.8Q14.5 -3.6 12.9 -1.7Q11.3 0.3 8.9 0.3Q7.9 0.3 7.2 0Q6.5 -0.2 5.7 -0.7L5.5 0H1.6V-18.2H5.7V-11.8Q6.6 -12.6 7.5 -13Q8.4 -13.5 9.7 -13.5Q12 -13.5 13.2 -11.7Q14.5 -9.9 14.5 -6.8Z'),
    'c': (12.7, 'M8 0.4Q6.4 0.4 5 -0.1Q3.7 -0.5 2.7 -1.3Q1.7 -2.2 1.2 -3.5Q0.6 -4.8 0.6 -6.5Q0.6 -8.4 1.2 -9.7Q1.8 -11.1 2.8 -11.9Q3.8 -12.7 5.1 -13.1Q6.5 -13.5 7.9 -13.5Q9 -13.5 10.1 -13.3Q11.2 -13 12.3 -12.5V-9H11.8Q11.5 -9.2 11.2 -9.5Q10.8 -9.8 10.4 -10Q9.9 -10.2 9.4 -10.4Q8.8 -10.6 8.1 -10.6Q6.5 -10.6 5.7 -9.5Q4.8 -8.4 4.8 -6.5Q4.8 -4.5 5.7 -3.6Q6.7 -2.6 8.2 -2.6Q9 -2.6 9.5 -2.8Q10.1 -3 10.5 -3.2Q11 -3.4 11.2 -3.7Q11.5 -4 11.8 -4.2H12.3V-0.7Q11.9 -0.5 11.5 -0.3Q11 -0.1 10.5 0Q9.9 0.2 9.4 0.3Q8.9 0.4 8 0.4Z'),
    'e': (14.2, 'M8.3 0.4Q4.6 0.4 2.6 -1.4Q0.6 -3.2 0.6 -6.5Q0.6 -9.7 2.5 -11.6Q4.3 -13.6 7.6 -13.6Q10.7 -13.6 12.2 -11.9Q13.7 -10.3 13.7 -7.3V-5.8H4.7Q4.8 -4.9 5.1 -4.3Q5.4 -3.7 6 -3.3Q6.5 -2.9 7.2 -2.8Q7.9 -2.6 8.7 -2.6Q9.5 -2.6 10.1 -2.8Q10.8 -2.9 11.4 -3.2Q11.9 -3.4 12.3 -3.7Q12.8 -3.9 13 -4.1H13.5V-0.7Q13 -0.5 12.6 -0.4Q12.1 -0.2 11.4 -0Q10.7 0.2 10 0.3Q9.3 0.4 8.3 0.4ZM9.7 -8.3Q9.6 -9.6 9.1 -10.3Q8.5 -10.9 7.3 -10.9Q6.1 -10.9 5.5 -10.2Q4.8 -9.5 4.7 -8.3Z'),
    'h': (15.4, 'M13.9 0H9.8V-6.5Q9.8 -7.3 9.7 -8.1Q9.6 -8.9 9.5 -9.3Q9.3 -9.7 8.9 -9.9Q8.5 -10.1 7.8 -10.1Q7.3 -10.1 6.8 -9.9Q6.3 -9.7 5.7 -9.3V0H1.6V-18.2H5.7V-11.7Q6.7 -12.6 7.6 -13Q8.6 -13.5 9.8 -13.5Q11.8 -13.5 12.8 -12.3Q13.9 -11 13.9 -8.6Z'),
    'i': (7.2, 'M5.7 0H1.6V-13.2H5.7ZM5.8 -15H1.5V-18.2H5.8Z'),
    'l': (7.2, 'M5.7 0H1.6V-18.2H5.7Z'),
    'm': (22.9, 'M17.3 0V-6.6Q17.3 -7.5 17.3 -8.2Q17.2 -8.9 17.1 -9.3Q16.9 -9.7 16.5 -9.9Q16.1 -10.1 15.5 -10.1Q15 -10.1 14.5 -9.9Q14.1 -9.7 13.5 -9.3V0H9.4V-6.6Q9.4 -7.5 9.4 -8.2Q9.3 -8.9 9.2 -9.3Q9 -9.7 8.6 -9.9Q8.2 -10.1 7.6 -10.1Q7.1 -10.1 6.6 -9.9Q6.1 -9.6 5.7 -9.3V0H1.6V-13.2H5.7V-11.7Q6.7 -12.6 7.6 -13Q8.5 -13.5 9.6 -13.5Q10.8 -13.5 11.7 -12.9Q12.6 -12.4 13.1 -11.2Q14.3 -12.3 15.3 -12.9Q16.4 -13.5 17.4 -13.5Q18.4 -13.5 19.1 -13.2Q19.8 -12.9 20.3 -12.4Q20.9 -11.7 21.1 -10.8Q21.4 -10 21.4 -8.6V0Z'),
    'n': (15.4, 'M13.9 0H9.8V-6.5Q9.8 -7.3 9.7 -8.1Q9.6 -8.9 9.5 -9.3Q9.3 -9.7 8.9 -9.9Q8.5 -10.1 7.8 -10.1Q7.3 -10.1 6.8 -9.9Q6.3 -9.7 5.7 -9.3V0H1.6V-13.2H5.7V-11.7Q6.7 -12.6 7.6 -13Q8.6 -13.5 9.8 -13.5Q11.8 -13.5 12.8 -12.3Q13.9 -11 13.9 -8.6Z'),
    'o': (14.8, 'M14.2 -6.6Q14.2 -3.3 12.4 -1.5Q10.7 0.4 7.4 0.4Q4.2 0.4 2.4 -1.5Q0.6 -3.3 0.6 -6.6Q0.6 -9.9 2.4 -11.7Q4.2 -13.6 7.4 -13.6Q10.6 -13.6 12.4 -11.7Q14.2 -9.8 14.2 -6.6ZM10 -6.6Q10 -7.7 9.8 -8.5Q9.6 -9.3 9.3 -9.8Q8.9 -10.2 8.4 -10.4Q8 -10.6 7.4 -10.6Q6.9 -10.6 6.4 -10.5Q6 -10.3 5.6 -9.8Q5.2 -9.4 5 -8.6Q4.8 -7.8 4.8 -6.6Q4.8 -5.3 5 -4.6Q5.2 -3.9 5.5 -3.4Q5.9 -3 6.4 -2.7Q6.8 -2.5 7.4 -2.5Q7.9 -2.5 8.4 -2.7Q9 -3 9.3 -3.4Q9.6 -3.9 9.8 -4.6Q10 -5.3 10 -6.6Z'),
    'r': (10.4, 'M10.4 -9.3H10.1Q9.8 -9.4 9.4 -9.4Q8.9 -9.4 8.4 -9.4Q7.8 -9.4 7 -9.3Q6.3 -9.1 5.7 -8.8V0H1.6V-13.2H5.7V-11.3Q6 -11.5 6.5 -11.9Q6.9 -12.3 7.4 -12.6Q7.8 -12.8 8.4 -13Q9 -13.2 9.5 -13.2Q9.7 -13.2 10 -13.2Q10.2 -13.2 10.4 -13.2Z'),
    's': (12.4, 'M5.6 0.4Q4.1 0.4 2.8 0Q1.5 -0.3 0.7 -0.7V-4.2H1Q1.3 -3.9 1.7 -3.7Q2.1 -3.4 2.7 -3.1Q3.3 -2.8 4 -2.6Q4.8 -2.4 5.6 -2.4Q6.5 -2.4 7.1 -2.7Q7.8 -3 7.8 -3.6Q7.8 -4 7.5 -4.3Q7.2 -4.5 6.3 -4.7Q5.8 -4.8 5.1 -5Q4.4 -5.1 3.9 -5.3Q2.3 -5.8 1.5 -6.7Q0.8 -7.6 0.8 -9.2Q0.8 -10.1 1.2 -10.8Q1.6 -11.6 2.3 -12.2Q3.1 -12.8 4.3 -13.2Q5.4 -13.5 6.9 -13.5Q8.3 -13.5 9.4 -13.2Q10.6 -13 11.4 -12.6V-9.3H11.1Q10.9 -9.4 10.4 -9.7Q9.9 -10 9.5 -10.2Q9 -10.4 8.3 -10.6Q7.7 -10.7 7 -10.7Q6.2 -10.7 5.5 -10.4Q4.9 -10.1 4.9 -9.6Q4.9 -9.2 5.2 -8.9Q5.5 -8.6 6.6 -8.4Q7.1 -8.3 7.8 -8.1Q8.4 -8 9.1 -7.8Q10.5 -7.3 11.2 -6.5Q12 -5.6 12 -4.1Q12 -3.2 11.5 -2.3Q11.1 -1.5 10.3 -0.9Q9.5 -0.3 8.3 0Q7.2 0.4 5.6 0.4Z'),
    't': (10.0, 'M6.6 0.3Q4.1 0.3 3 -0.8Q1.8 -1.8 1.8 -4.1V-10.3H0.2V-13.2H1.8V-16.9H5.9V-13.2H9.9V-10.3H5.9V-5.6Q5.9 -4.9 5.9 -4.4Q5.9 -3.9 6.1 -3.5Q6.3 -3.1 6.7 -2.9Q7.1 -2.6 7.9 -2.6Q8.2 -2.6 8.8 -2.8Q9.3 -2.9 9.5 -3H9.9V-0.1Q9.2 0.1 8.4 0.2Q7.7 0.3 6.6 0.3Z'),
    'u': (15.4, 'M13.8 0H9.7V-1.5Q8.6 -0.6 7.7 -0.1Q6.8 0.4 5.6 0.4Q3.7 0.4 2.6 -0.9Q1.5 -2.1 1.5 -4.6V-13.2H5.6V-6.6Q5.6 -5.6 5.6 -5Q5.7 -4.3 5.9 -3.9Q6.1 -3.5 6.5 -3.3Q6.9 -3 7.6 -3Q8 -3 8.6 -3.3Q9.2 -3.5 9.7 -3.8V-13.2H13.8Z'),
    'x': (14.5, 'M14.6 0H9.8L7.2 -3.8L4.7 0H-0L4.8 -6.6L0 -13.2H4.8L7.3 -9.4L9.8 -13.2H14.5L9.7 -6.7Z'),
    'y': (13.8, 'M13.9 -13.2 7.2 4.8H2.8L4.8 -0.3L-0 -13.2H4.3L7 -4.9L9.6 -13.2Z'),
}
WALK = [
    "##.......##..##",
    "###......######",
    ".##......######",
    ".##......#o##o#",
    ".##......######",
    ".#############.",
    ".###########...",
    "..##########...",
]
STEP_A = WALK + ["..###..###.....", ".##..##..##...."]
STEP_B = WALK + ["..##....##.....", "..##....##....."]


def runs(cells, colour, u=U, ox=0, oy=0, cls=""):
    """One path for all cells of a colour; neighbours in a row are joined."""
    rows, d = {}, ""
    for x, y in cells:
        rows.setdefault(y, set()).add(x)
    for y, xs in sorted(rows.items()):
        for x in sorted(xs):
            if x - 1 in xs:
                continue
            w = 1
            while x + w in xs:
                w += 1
            d += f"M{ox + x * u} {oy + y * u}h{w * u}v{u}h-{w * u}z"
    return f'<path d="{d}" fill="{colour}"' + (f' class="{cls}"' if cls else "") + "/>" if d else ""


def rect(x, y, w, h):
    return [(i, j) for i in range(x, x + w) for j in range(y, y + h)]


def text(s, x, y, colour):
    """Real outlines: pixel letters lose strokes when the page is shown smaller."""
    out, at = "", 0
    for ch in s:
        advance, d = GLYPHS[ch]
        if d:
            out += f'<path transform="translate({x + at:.1f} {y + 20})" d="{d}"/>'
        at += advance
    return f'<g fill="{colour}" shape-rendering="geometricPrecision">{out}</g>', round(at)


def frame(w, h):
    s = [(0, 3), (1, 3), (1, 1), (3, 1), (3, 0)]
    p = [(x * U, y * U) for x, y in s]
    p = p + [(w - x, y) for x, y in reversed(p)] + [(w - x, h - y) for x, y in p] + [(x, h - y) for x, y in reversed(p)]
    return "M" + "L".join(f"{x} {y}" for x, y in p) + "Z"


def backdrop(width, height, ground):
    defs = body = ""
    band = ground // len(SKY) + 1
    for i, colour in enumerate(SKY):
        body += f'<rect y="{i * band * U}" width="{width * U}" height="{band * U}" fill="{colour}"/>'
        if i:
            steps = ([(0, 0), (2, 2)], [(0, 0), (2, 2), (2, 0), (0, 2)], [(x, y) for x in range(4) for y in range(4) if (x + y) % 2 == 0])
            for k, cells in enumerate(steps):
                defs += f'<pattern id="t{i}{k}" width="{4 * U}" height="{4 * U}" patternUnits="userSpaceOnUse"><rect width="{4 * U}" height="{4 * U}" fill="{SKY[i - 1]}"/>{runs(cells, colour)}</pattern>'
                body += f'<rect y="{(i * band - (3 - k) * 2) * U}" width="{width * U}" height="{2 * U}" fill="url(#t{i}{k})"/>'
    stars = [(i * i * 37 % 991 * width // 991, i * i * 53 % 997 * 17 // 997) for i in range(1, width // 6)]
    body += runs(stars[::2], "#8fb0c9") + runs(stars[1::2], "#fff3cf", cls="tw")
    body += f'<rect y="{ground * U}" width="{width * U}" height="{(height - ground) * U}" fill="#080f26"/>' + runs(rect(0, ground, width, 1), "#2a4b74")
    return f"<defs>{defs}</defs>{body}"


def route(days):
    """Week by week, starting each week from the end nearest to the cat."""
    out, row = [], 3
    for week in sorted({d[0] for d in days}):
        col = sorted((d for d in days if d[0] == week), key=lambda d: d[1])
        if abs(col[-1][1] - row) < abs(col[0][1] - row):
            col.reverse()
        out += col
        row = col[-1][1]
    return out


def draw(name, weeks, width, period):
    """weeks: list of weeks, each a list of (weekday, count, level)."""
    height, ground = 71, 58
    left = (width - len(weeks) * PITCH + 1) // 2
    days = [(w, d, n, level) for w, week in enumerate(weeks) for d, n, level in week]
    total = sum(d[2] for d in days)
    todo = route([d for d in days if d[2]])
    # Timeline of the cat: (seconds, x, y, easing until the next entry).
    pause, hop = (0.7, 0.16) if len(todo) <= 60 else (0.25, 0.1)
    feet = lambda row: TOP + row * PITCH - 10
    row = todo[0][1] if todo else 3
    t, x, y = 0.0, -16, feet(row)
    path, rests, got = [(t, x, y)], [], []
    for week, day, _, _ in todo:
        tx, ty = left + week * PITCH - 5, feet(day)
        start = tx if ty == y else tx - 4
        if start > x:
            t += (start - x) / 45
            x = start
            path.append((t, x, y))
        if ty != y:
            path.append((t + hop, (x + tx) // 2, min(y, ty) - 3))
            t += 2 * hop
            x, y = tx, ty
            path.append((t, x, y))
        got.append(t)
        rests.append((t, t + pause))
        t += pause
        path.append((t, x, y))
    t += (width + 4 - x) / 45
    path.append((t, width + 4, y))
    loop = t + 1.6
    pc = lambda s: f"{s / loop * 100:.2f}%"
    css, body = "", backdrop(width, height, ground)
    body += runs([c for w, d, _, _ in days for c in rect(left + w * PITCH, TOP + d * PITCH, 4, 4)], "#3d6c8e")
    pops = ""
    for i, ((week, day, n, level), at) in enumerate(zip(todo, got)):
        px, py = left + week * PITCH, TOP + day * PITCH
        css += f"@keyframes d{i}{{0%,{pc(at)}{{opacity:1}}{pc(at + 0.05)},{pc(loop - 0.8)}{{opacity:0}}{pc(loop - 0.7)}{{opacity:1}}}}.d{i}{{animation:d{i} {loop:.2f}s infinite}}"
        body += runs(rect(px, py, 4, 4), LIT[level], cls=f"d{i}")
        label = f"+{n}"
        wide = text(label, 0, 0, "")[1]
        lx = max(8, min(width * U - wide - 8, (px + 2) * U - wide // 2))
        glyphs = text(label, lx + 2, (py - 11) * U - 22, "#0b1230")[0] + text(label, lx, (py - 11) * U - 24, "#fff0bd")[0]
        css += f"@keyframes p{i}{{0%,{pc(at)}{{opacity:0;transform:translateY(12px)}}{pc(at + 0.08)}{{opacity:1}}{pc(at + 0.6)}{{opacity:1;transform:none}}{pc(at + 0.9)},100%{{opacity:0;transform:none}}}}.p{i}{{opacity:0;animation:p{i} {loop:.2f}s infinite}}"
        pops += f'<g class="p{i}">{glyphs}</g>'
    frames = ""
    for (s, x0, y0), nxt in zip(path, path[1:] + [None]):
        ease = f"animation-timing-function:steps({max(1, abs(nxt[1] - x0), abs(nxt[2] - y0))})" if nxt else ""
        frames += f"{pc(s)}{{transform:translate({x0 * U}px,{y0 * U}px);{ease}}}"
    css += f"@keyframes go{{{frames}100%{{transform:translate({(width + 4) * U}px,{y * U}px)}}}}"
    # Without motion the cat sits on the last day it would reach.
    still = path[-2] if todo else (0, width // 2, y)
    css += f".go{{transform:translate({still[1] * U}px,{still[2] * U}px);animation:go {loop:.2f}s infinite}}"
    show = lambda a, b: f"0%{{opacity:{a}}}" + "".join(f"{pc(s)}{{opacity:{b}}}{pc(e)}{{opacity:{a}}}" for s, e in rests)
    css += f"@keyframes wk{{{show(1, 0)}}}@keyframes st{{{show(0, 1)}}}.wk{{opacity:0;animation:wk {loop:.2f}s step-end infinite}}.st{{animation:st {loop:.2f}s step-end infinite}}"
    css += "@keyframes tw{50%{opacity:.2}}.tw{animation:tw 3.6s steps(3) infinite}@keyframes la{0%,49.9%{opacity:1}50%,100%{opacity:0}}.la{animation:la .3s infinite}.lb{animation:la .3s infinite -.15s}"

    def cat(rows):
        cells = [(i, j) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch == "#"]
        return runs(cells, "#050917") + runs([(10, 3), (13, 3)], "#ffd479")

    body += f'<g class="go"><g class="wk"><g class="la">{cat(STEP_A)}</g><g class="lb">{cat(STEP_B)}</g></g><g class="st">{cat(STEP_B)}</g></g>{pops}'
    line = f"{total:,} contribution{'' if total == 1 else 's'} in the last {period}"
    body += text(line, left * U, (ground + 2) * U + 5, "#d9e6ea")[0]
    w, h = width * U, height * U
    with open(name, "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{line}" shape-rendering="crispEdges"><style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><clipPath id="f"><path d="{frame(w, h)}"/></clipPath><g clip-path="url(#f)">{body}</g></svg>\n')


def fetch(login):
    done = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={login}"], capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        sys.exit(done.stderr)
    return json.loads(done.stdout)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def main(login):
    weeks = [[(d["weekday"], d["contributionCount"], d["contributionLevel"]) for d in w["contributionDays"]] for w in fetch(login)["weeks"]]
    draw("cat.svg", weeks, 320, "year")
    draw("cat-phone.svg", weeks[-26:], 160, "six months")


if __name__ == "__main__":
    main(sys.argv[1])
