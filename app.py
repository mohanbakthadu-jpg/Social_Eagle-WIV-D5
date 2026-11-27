import os
from datetime import datetime

import streamlit as st
from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool
from dotenv import load_dotenv

# =====================================================
# LOAD ENVIRONMENT VARIABLES
# =====================================================

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    st.error("OPENAI_API_KEY missing in environment variables.")
    st.stop()

if not os.getenv("SERPER_API_KEY"):
    st.error("SERPER_API_KEY missing in environment variables.")
    st.stop()

# =====================================================
# WEB SEARCH TOOL
# =====================================================

search_tool = SerperDevTool()

# =====================================================
# AGENT 1 - ASSISTANT
# =====================================================

assistant_agent = Agent(
    role="Assistant",
    goal="Answer the user's query directly from your own knowledge.",
    backstory=(
        "You are a knowledgeable assistant that answers questions "
        "without using external tools."
    ),
    verbose=True,
    allow_delegation=False,
)

# =====================================================
# AGENT 2 - WEB SEARCH ASSISTANT
# =====================================================

web_search_agent = Agent(
    role="Web Search Assistant",
    goal="Search the web and create an answer using online information.",
    backstory=(
        "You are a web-research specialist who searches the internet "
        "and provides accurate answers based on search results."
    ),
    tools=[search_tool],
    verbose=True,
    allow_delegation=False,
)

# =====================================================
# AGENT 3 - ENTRY AGENT
# =====================================================

entry_agent = Agent(
    role="Entry Agent",
    goal=(
        "Save the user's query, answer 1 and answer 2 "
        "into a text file and provide a summary."
    ),
    backstory=(
        "You are responsible for recording all responses "
        "and maintaining logs."
    ),
    verbose=True,
    allow_delegation=False,
)

# =====================================================
# STREAMLIT UI
# =====================================================

st.set_page_config(
    page_title="CrewAI Customer Support System",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 CrewAI Customer Support System")

st.write(
    "Ask a question and let a three-agent CrewAI team process it sequentially."
)

# =====================================================
# SHOW CREW FLOW
# =====================================================

st.subheader("Agent Execution Sequence")

st.markdown("""
✅ **Agent 1: Assistant**
- Answers directly from its own knowledge

✅ **Agent 2: Web Search Assistant**
- Searches the web and provides additional insights

✅ **Agent 3: Entry Agent**
- Saves the query and both answers into a txt file
""")

user_query = st.text_area(
    "Enter your Query or Task",
    height=150
)

# =====================================================
# RUN CREW
# =====================================================

if st.button("Submit Query"):

    if not user_query.strip():
        st.warning("Please enter a query.")
        st.stop()

    # ---------------------------------------------
    # STATUS AREA
    # ---------------------------------------------

    status = st.empty()
    progress_bar = st.progress(0)

    status.info("🔹 Initializing Crew...")

    # ---------------------------------------------
    # TASK 1
    # ---------------------------------------------

    task1 = Task(
        description=f"""
        User Query:

        {user_query}

        Answer the query directly using your own knowledge.

        Do NOT use external tools.
        """,
        expected_output="A complete answer from internal knowledge.",
        agent=assistant_agent,
    )

    # ---------------------------------------------
    # TASK 2
    # ---------------------------------------------

    task2 = Task(
        description=f"""
        User Query:

        {user_query}

        Search the internet for information.

        Review the previous answer and provide an enhanced
        web-researched answer.

        Previous Agent Output:
        {{task1_output}}
        """,
        expected_output="A web-researched answer.",
        agent=web_search_agent,
        context=[task1],
    )

    # ---------------------------------------------
    # TASK 3
    # ---------------------------------------------

    task3 = Task(
        description="""
        Collect:

        1. User Query
        2. Assistant Answer
        3. Web Search Answer

        Record all information and confirm completion.
        """,
        expected_output="Confirmation of successful recording.",
        agent=entry_agent,
        context=[task1, task2],
    )

    # ---------------------------------------------
    # CREW
    # ---------------------------------------------

    crew = Crew(
        agents=[
            assistant_agent,
            web_search_agent,
            entry_agent
        ],
        tasks=[
            task1,
            task2,
            task3
        ],
        process=Process.sequential,
        verbose=True,
    )

    # ---------------------------------------------
    # VISUAL EXECUTION FLOW
    # ---------------------------------------------

    status.info("🔹 Running Agent 1: Assistant")
    progress_bar.progress(25)

    status.info("🔹 Running Agent 2: Web Search Assistant")
    progress_bar.progress(50)

    status.info("🔹 Running Agent 3: Entry Agent")
    progress_bar.progress(75)

    with st.spinner("🚀 Agents are processing your request..."):

        result = crew.kickoff()

    progress_bar.progress(100)
    status.success("✅ All Agents Completed Successfully!")

    # ---------------------------------------------
    # EXTRACT ANSWERS
    # ---------------------------------------------

    answer1 = str(task1.output)
    answer2 = str(task2.output)

    # ---------------------------------------------
    # SAVE TXT FILE
    # ---------------------------------------------

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = f"support_log_{timestamp}.txt"

    with open(filename, "w", encoding="utf-8") as file:

        file.write("CUSTOMER SUPPORT LOG\n")
        file.write("=" * 60 + "\n\n")

        file.write("USER QUERY\n")
        file.write("-" * 30 + "\n")
        file.write(user_query + "\n\n")

        file.write("ASSISTANT ANSWER\n")
        file.write("-" * 30 + "\n")
        file.write(answer1 + "\n\n")

        file.write("WEB SEARCH ANSWER\n")
        file.write("-" * 30 + "\n")
        file.write(answer2 + "\n\n")

    # ---------------------------------------------
    # RESULTS
    # ---------------------------------------------

    st.success("🎉 Processing Completed Successfully!")

    st.subheader("📌 Assistant Answer")
    st.write(answer1)

    st.subheader("🌐 Web Search Answer")
    st.write(answer2)

    st.subheader("📄 Saved File")
    st.write(filename)

    with open(filename, "r", encoding="utf-8") as file:

        st.download_button(
            label="📥 Download Log File",
            data=file.read(),
            file_name=filename,
            mime="text/plain"
        )