import streamlit as st
import os
import sqlite3
from google import genai
import pandas as pd
import re
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

DB_PATH = "data.db"

def get_schema():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT sql
        FROM sqlite_master
        WHERE type='table'
    """)

    tables = cursor.fetchall()

    conn.close()

    return "\n".join(
        table[0] for table in tables if table[0]
    )

def run_sql(sql):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(sql)

    results = cursor.fetchall()

    columns = [
        column[0]
        for column in cursor.description
    ]

    conn.close()

    return columns, results

def clean_column_name(name):
    name = name.strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    name = name.strip("_")
    return name

dictionary_df = pd.read_excel(
    "crt-file-layout-and-glossary.xlsx"
)

dictionary_df["Database Column"] = (
    dictionary_df["Field Name"]
    .apply(clean_column_name)
)

dictionary_text = dictionary_df.to_string(index=False)

st.title("My Chatbot")

question = st.text_input("Enter prompt:")

if st.button("Ask"):

    schema = get_schema()

    prompt = f"""
    You are an expert SQLite data analyst.

    DATABASE SCHEMA:
    {schema}

    DATA DICTIONARY:
    {dictionary_text}

    USER QUESTION:
    {question}

    Generate one valid SQLite SELECT query that answers the question.

    Rules:
    - Only use columns that exist in the schema.
    - Use the data dictionary to understand what each field means.
    - Do not invent columns.
    - Only return SQL.
    - Unless the user explicitly needs many individual rows, use LIMIT 100 for queries returning raw records.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt
    )

    sql = response.text.strip()

    sql = (
        sql
        .replace("```sql", "")
        .replace("```", "")
        .strip()
    )

    select_position = sql.upper().find("SELECT")

    if select_position != -1:
        sql = sql[select_position:]
    else:
        st.error("Gemini did not generate a SELECT query.")
        st.stop()

    st.write("Generated SQL:")
    st.code(sql, language="sql")

    if not sql.upper().startswith("SELECT"):
        st.error("Only SELECT queries are allowed.")
        st.stop()

    try:
        columns, results = run_sql(sql)

        answer_prompt = f"""
        The user asked:

        {question}

        The SQL query used was:

        {sql}

        The database returned these columns:

        {columns}

        The database returned these rows:

        {results}

        Answer the user's question naturally and concisely.
        Only make claims supported by the database results.
        """

        final_response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=answer_prompt
        )

        st.subheader("Answer")
        st.write(final_response.text)

    except Exception as e:
        st.error(f"Database error: {e}")