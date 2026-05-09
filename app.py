import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent / 'src'))

from src.sql_generator import SQLGenerator
from src.sql_generator_dynamic import SQLGeneratorDynamic
from src.query_validator import QueryValidator
from src.chart_generator import ChartGenerator
from src.data_upload_handler import DataUploadHandler
from src.result_summarizer import ResultSummarizer

st.set_page_config(
    page_title="Natural Language BI Agent",
    page_icon="📊",
    layout="wide"
)

if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'query_history' not in st.session_state:
    st.session_state.query_history = []

if 'mode' not in st.session_state:
    st.session_state.mode = 'demo'

if 'uploaded_tables' not in st.session_state:
    st.session_state.uploaded_tables = {}

@st.cache_resource
def get_demo_generator():
    return SQLGenerator()

@st.cache_resource
def get_dynamic_generator():
    return SQLGeneratorDynamic()

@st.cache_resource
def get_validator():
    return QueryValidator()

@st.cache_resource
def get_chart_generator():
    return ChartGenerator()

@st.cache_resource
def get_result_summarizer():
    return ResultSummarizer()

@st.cache_resource
def get_upload_handler():
    upload_db_path = Path(__file__).parent / 'data' / 'uploaded_data.db'
    return DataUploadHandler(str(upload_db_path))

def get_db_connection():
    if st.session_state.mode == 'demo':
        db_path = Path(__file__).parent / 'data' / 'cloudcart.db'
    else:
        db_path = Path(__file__).parent / 'data' / 'uploaded_data.db'
    return sqlite3.connect(db_path, check_same_thread=False)

def execute_query(sql_query):
    conn = get_db_connection()
    try:
        df = pd.read_sql_query(sql_query, conn)
        return df, None
    except Exception as e:
        return None, str(e)

st.title("📊 Natural Language BI Agent")

tab1, tab2 = st.tabs(["💬 Chat", "📤 Upload Data"])

with tab2:
    st.header("Upload Your Own Data")
    st.markdown("Upload a CSV file and ask questions about your data!")
    
    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=['csv'],
        help="Max 100,000 rows"
    )
    
    if uploaded_file is not None:
        if st.button("Process File", type="primary"):
            with st.spinner("Processing your data..."):
                upload_handler = get_upload_handler()
                result, error = upload_handler.upload_csv(uploaded_file)
                
                if error:
                    st.error(f"❌ Upload failed: {error}")
                else:
                    st.session_state.uploaded_tables[result['table_name']] = result
                    st.session_state.mode = 'uploaded'
                    
                    st.success(f"✅ File processed successfully!")
                    st.info(f"""
                    **Table created:** `{result['table_name']}`  
                    **Rows:** {result['row_count']:,}  
                    **Columns:** {result['column_count']}
                    """)
                    
                    st.markdown("**Columns in your data:**")
                    cols_display = ", ".join([f"`{col}`" for col in result['columns']])
                    st.markdown(cols_display)
                    
                    sample_df = upload_handler.get_sample_data(result['table_name'])
                    if sample_df is not None:
                        st.markdown("**Sample data (first 5 rows):**")
                        st.dataframe(sample_df, use_container_width=True)
                    
                    st.markdown("**Now go to the Chat tab and ask questions about your data!**")
    
    if len(st.session_state.uploaded_tables) > 0:
        st.divider()
        st.markdown("### Your Uploaded Tables")
        
        for table_name, info in st.session_state.uploaded_tables.items():
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.markdown(f"**{table_name}**")
                st.caption(f"{info['row_count']:,} rows × {info['column_count']} columns")
            with col2:
                if st.button("Use This", key=f"use_{table_name}"):
                    st.session_state.mode = 'uploaded'
                    st.rerun()
            with col3:
                if st.button("Delete", key=f"del_{table_name}"):
                    upload_handler = get_upload_handler()
                    upload_handler.delete_table(table_name)
                    del st.session_state.uploaded_tables[table_name]
                    if len(st.session_state.uploaded_tables) == 0:
                        st.session_state.mode = 'demo'
                    st.rerun()
    
    st.divider()
    
    if st.button("🔄 Switch to Demo Data"):
        st.session_state.mode = 'demo'
        st.session_state.messages = []
        st.rerun()

with tab1:
    if st.session_state.mode == 'uploaded' and len(st.session_state.uploaded_tables) > 0:
        st.info(f"📤 Using your uploaded data: {len(st.session_state.uploaded_tables)} table(s)")
    else:
        st.markdown("Ask questions about your e-commerce data in plain English")
    
    with st.sidebar:
        st.header("💡 Sample Questions")
        
        if st.session_state.mode == 'demo':
            sample_questions = [
                "What were our top 5 products last month?",
                "Show me revenue by country",
                "Which customers haven't ordered in 90 days?",
                "What is the total revenue for completed orders?",
                "How many customers do we have by segment?",
                "What are the top 3 product categories by revenue?",
                "Show me monthly revenue trend for 2024",
                "What is the average order value?",
                "List customers with lifetime value over $50000",
                "What is the most popular payment method?"
            ]
        else:
            sample_questions = [
                "Show me the first 10 rows",
                "How many rows are in the data?",
                "What are the column names?",
                "Show me summary statistics",
                "What are the unique values in each column?",
                "Are there any missing values?",
            ]
        
        for question in sample_questions:
            if st.button(question, key=f"sample_{question}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": question})
                st.rerun()
        
        st.divider()
        
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.query_history = []
            st.rerun()
        
        if st.session_state.mode == 'demo':
            st.divider()
            st.markdown("### 📈 Database Stats")
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM customers")
            customer_count = cursor.fetchone()[0]
            st.metric("Customers", f"{customer_count:,}")
            
            cursor.execute("SELECT COUNT(*) FROM products")
            product_count = cursor.fetchone()[0]
            st.metric("Products", f"{product_count:,}")
            
            cursor.execute("SELECT COUNT(*) FROM orders")
            order_count = cursor.fetchone()[0]
            st.metric("Orders", f"{order_count:,}")
            
            cursor.execute("SELECT SUM(total_amount) FROM orders WHERE status = 'Completed'")
            total_revenue = cursor.fetchone()[0]
            st.metric("Total Revenue", f"${total_revenue/1000000:.1f}M")
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            if message["role"] == "assistant" and "sql" in message:
                with st.expander("🔍 View Generated SQL", expanded=False):
                    st.code(message["sql"], language="sql")
                
                if "dataframe" in message and message["dataframe"] is not None:
                    if "summary" in message and message["summary"]:
                        st.info(f"📊 **Summary:** {message['summary']}")
                    
                    st.dataframe(message["dataframe"], use_container_width=True, hide_index=True)
                    
                    if "chart" in message and message["chart"] is not None:
                        st.plotly_chart(message["chart"], use_container_width=True)
                    
                    csv = message["dataframe"].to_csv(index=False)
                    st.download_button(
                        label="📥 Download Results (CSV)",
                        data=csv,
                        file_name="query_results.csv",
                        mime="text/csv"
                    )
    
    if user_question := st.chat_input("Ask a question about your data..."):
        st.session_state.messages.append({"role": "user", "content": user_question})
        
        with st.chat_message("user"):
            st.markdown(user_question)
        
        with st.chat_message("assistant"):
            with st.spinner("Generating SQL query..."):
                validator = get_validator()
                
                if st.session_state.mode == 'demo':
                    generator = get_demo_generator()
                    sql_query = generator.generate_sql(user_question)
                else:
                    generator = get_dynamic_generator()
                    sql_query = generator.generate_sql(user_question, st.session_state.uploaded_tables)
                
                if sql_query.startswith("ERROR"):
                    error_message = f"❌ Failed to generate SQL: {sql_query}"
                    st.error(error_message)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_message
                    })
                else:
                    is_valid, validation_message = validator.validate(sql_query)
                    
                    if not is_valid:
                        error_message = f"❌ Query validation failed: {validation_message}"
                        st.error(error_message)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": error_message,
                            "sql": sql_query
                        })
                    else:
                        sql_query = validator.sanitize(sql_query)
                        
                        with st.expander("🔍 View Generated SQL", expanded=True):
                            st.code(sql_query, language="sql")
                        
                        df, error = execute_query(sql_query)
                        
                        if error:
                            error_message = f"❌ Query execution failed: {error}"
                            st.error(error_message)
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": error_message,
                                "sql": sql_query
                            })
                        else:
                            if len(df) == 0:
                                result_message = "✓ Query executed successfully, but no results found."
                                st.info(result_message)
                                chart = None
                                summary = None
                            else:
                                result_message = f"✓ Query executed successfully. Found {len(df)} result(s)."
                                st.success(result_message)
                                
                                summarizer = get_result_summarizer()
                                with st.spinner("Generating insights..."):
                                    summary = summarizer.generate_summary(user_question, sql_query, df)
                                
                                if summary:
                                    st.info(f"📊 **Summary:** {summary}")
                                
                                st.dataframe(df, use_container_width=True, hide_index=True)
                                
                                chart_gen = get_chart_generator()
                                chart = chart_gen.generate_chart(df, user_question)
                                
                                if chart:
                                    st.plotly_chart(chart, use_container_width=True)
                                
                                csv = df.to_csv(index=False)
                                st.download_button(
                                    label="📥 Download Results (CSV)",
                                    data=csv,
                                    file_name="query_results.csv",
                                    mime="text/csv"
                                )
                            
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": result_message,
                                "sql": sql_query,
                                "dataframe": df if len(df) > 0 else None,
                                "chart": chart if len(df) > 0 and chart else None,
                                "summary": summary if len(df) > 0 and summary else None
                            })
                            
                            st.session_state.query_history.append({
                                "question": user_question,
                                "sql": sql_query,
                                "rows": len(df)
                            })

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p>💡 Powered by Google Gemini 2.5 Flash | Built by Lokesh Thodkar</p>
    </div>
    """,
    unsafe_allow_html=True
)