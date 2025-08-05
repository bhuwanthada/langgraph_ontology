import streamlit as st
import requests
import pandas as pd
import streamlit.components.v1 as components

# FastAPI endpoint
API_URL = "http://localhost:8000/process-rfp-content"

st.set_page_config(page_title="RFP Analyzer", layout="wide")
st.title("📄 RFP Risk Analyzer")

# File uploader for RFP document
uploaded_file = st.file_uploader("Upload RFP Text File", type=["txt", "md", "docx"])

# Text area for manual RFP content input
rfp_text_input = st.text_area("Or paste RFP content manually",)

# Read RFP content from file or text area
rfp_content = ""
if uploaded_file is not None:
    rfp_content = uploaded_file.read().decode("utf-8")
elif rfp_text_input.strip():
    rfp_content = rfp_text_input.strip()

if rfp_content and st.button("Analyze RFP"):
    with st.spinner("Processing..."):
        try:
            response = requests.post(API_URL, json={"query": rfp_content})
            if response.status_code == 200:
                result = response.json()
                html_path = result["chart_file_path"]
                csv_path = result["csv_file_path"]
                sub_csv_file = result["sub_csv_file"]
                p1,p2,p3 = sub_csv_file[0], sub_csv_file[1], sub_csv_file[2]
                # if not isinstance(html_path, str):
                #     html_path = html_path[-1]q

                # Display CSV in Streamlit dataframe
                st.subheader("📊 Extracted Project with Category Mapping Data")
                df1 = pd.read_csv(p1)
                st.dataframe(df1)
                st.subheader("📊 Extracted Category with L1, L2 Mapping Data")
                df2 = pd.read_csv(p2)
                st.dataframe(df2)
                st.subheader("📊 Extracted Category with RBSDesc Mapping Data")
                df3 = pd.read_csv(p3)
                st.dataframe(df3)
                st.subheader("📊 Extracted CSV Data")
                df = pd.read_csv(csv_path)
                st.dataframe(df)

                # Display HTML Chart
                st.subheader("🧠 Interactive Chat Visualization")
                with open(html_path, "r", encoding="utf-8") as f:
                    html_content = f.read()
                components.html(html_content, height=500, scrolling=True)
            else:
                st.error(f"API Error: {response.status_code}")
        except Exception as e:
            st.error(f"Request failed: {e}")
elif not rfp_content:
    st.info("Please upload a file or enter RFP content manually.")