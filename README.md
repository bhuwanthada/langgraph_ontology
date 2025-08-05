## Project Description
This is all about to detect the risk associated with a RFP against historical completed project.

## Technical Details
1. Streamlit as frontend used here
2. Fastapi as backend used here
3. Neo4j used for graph db
4. sqlite db for processing raw data.
5. Langchain + LangGraph for agentic solution.


## Steps to execute the project
1. Goto Neo4j AURA db, set up the account and get the database connection details.
2. Make sure you have python 3.10 version available on your machine.
3. Run command to setup virtual env. : ```pyhton3 -m venv <name_of_venv>```
4. Run the command to install all packages : ```pip install -r req.txt```
5. Run command to create sample database: ```python input/create_and_load_table_structure.py```
6. Spin up the backend server using command run command: ```uvicorn main:app --reload```
7. Spin up the frontend streamlit server using command: ```streamlit run st_app.py```
8. Streamlit open up a page on browser. You can either add rfp content manually in text box or upload a file for rfp content.
9. Upon successful completion of process, system will generate several tables and chart indicating various risks involved over there.