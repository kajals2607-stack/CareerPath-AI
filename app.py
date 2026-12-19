
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from html import escape
import webbrowser
import os

CAREERS = {
    "Data Analyst": {
        "skills": ["Python", "SQL", "Excel", "Power BI", "Statistics"],
        "interests": ["Data", "Business", "Technology"],
        "description": "Analyze data and create meaningful business insights."
    },
    "Data Scientist": {
        "skills": ["Python", "SQL", "Machine Learning", "Statistics", "Pandas"],
        "interests": ["Data", "AI", "Research"],
        "description": "Use data and analytical methods to solve problems."
    },
    "Web Developer": {
        "skills": ["HTML", "CSS", "JavaScript", "Python", "Git"],
        "interests": ["Technology", "Design", "Coding"],
        "description": "Create websites and interactive applications."
    },
    "Software Developer": {
        "skills": ["Python", "Java", "C++", "SQL", "Git"],
        "interests": ["Technology", "Coding", "Problem Solving"],
        "description": "Build software and computer applications."
    },
    "Cybersecurity Analyst": {
        "skills": ["Networking", "Linux", "Python", "Security", "SQL"],
        "interests": ["Security", "Technology", "Networking"],
        "description": "Protect digital systems and information."
    },
    "Business Analyst": {
