import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

# Page config
st.set_page_config(page_title="AutoVerifyMD Dashboard", layout="wide", initial_sidebar_state="expanded")

# Setup
DATA_DIR = Path(__file__).parent / "AutoVerifyMD" / "data"
DB_PATH = DATA_DIR / "providers.db"
REPORTS_DIR = Path(__file__).parent / "AutoVerifyMD" / "reports"

def get_db_connection():
    """Connect to SQLite database"""
    if not DB_PATH.exists():
        st.error(f"Database not found at {DB_PATH}")
        return None
    return sqlite3.connect(str(DB_PATH))

def fetch_providers():
    """Fetch all provider records"""
    conn = get_db_connection()
    if conn is None:
        return pd.DataFrame()
    try:
        df = pd.read_sql_query("SELECT * FROM providers ORDER BY confidence_score DESC", conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error fetching providers: {e}")
        return pd.DataFrame()

def compute_metrics(df):
    """Compute quality metrics"""
    if df.empty:
        return {}
    
    return {
        "total_records": len(df),
        "auto_validated": len(df[df['status'] == 'Auto-Validated']),
        "under_review": len(df[df['status'] == 'Review']),
        "avg_confidence": df['confidence_score'].mean(),
        "address_verified_pct": (df['address_verified'].sum() / len(df) * 100) if len(df) > 0 else 0,
        "phone_verified_pct": (df['phone_verified'].sum() / len(df) * 100) if len(df) > 0 else 0,
    }

# ============================================================================
# HEADER
# ============================================================================
st.title("🏥 AutoVerifyMD Provider Validation Dashboard")
st.markdown("Real-time monitoring of healthcare provider data validation and quality assurance.")

# ============================================================================
# MAIN CONTENT
# ============================================================================

# Fetch data
providers_df = fetch_providers()
metrics = compute_metrics(providers_df)

if providers_df.empty:
    st.warning("No provider data available. Please run the validation agents first.")
    st.info("To generate data, run: `python AutoVerifyMD/data/generate_providers.py`")
else:
    # ========== KPI CARDS ==========
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Records", metrics.get("total_records", 0))
    
    with col2:
        st.metric("Auto-Validated", metrics.get("auto_validated", 0), 
                 delta=f"{(metrics.get('auto_validated', 0) / max(metrics.get('total_records', 1), 1) * 100):.1f}%")
    
    with col3:
        st.metric("Under Review", metrics.get("under_review", 0))
    
    with col4:
        st.metric("Avg Confidence", f"{metrics.get('avg_confidence', 0):.2f}", 
                 delta="1.0 is perfect")
    
    with col5:
        st.metric("Address Verified", f"{metrics.get('address_verified_pct', 0):.1f}%")
    
    st.divider()
    
    # ========== TABS ==========
    tab1, tab2, tab3, tab4 = st.tabs(["Provider Records", "Quality Metrics", "Charts", "Details"])
    
    with tab1:
        st.subheader("Provider Validation Records")
        
        # Filter options
        col1, col2, col3 = st.columns(3)
        with col1:
            status_filter = st.multiselect(
                "Filter by Status",
                options=providers_df['status'].unique(),
                default=providers_df['status'].unique()
            )
        
        with col2:
            min_conf = st.slider("Minimum Confidence Score", 0.0, 1.0, 0.0, 0.1)
        
        with col3:
            min_specialty = st.text_input("Search Specialty", "")
        
        # Apply filters
        filtered_df = providers_df[
            (providers_df['status'].isin(status_filter)) &
            (providers_df['confidence_score'] >= min_conf)
        ]
        
        if min_specialty:
            filtered_df = filtered_df[filtered_df['specialty'].str.contains(min_specialty, case=False, na=False)]
        
        # Display table
        display_cols = ['name', 'license_id', 'specialty', 'hospital', 'address_verified', 
                       'phone_verified', 'confidence_score', 'status']
        st.dataframe(
            filtered_df[display_cols].sort_values('confidence_score', ascending=False),
            use_container_width=True,
            height=400
        )
        
        # Download option
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"providers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    with tab2:
        st.subheader("Quality Metrics Summary")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"""
            **Validation Summary**
            - Total Records: {metrics.get('total_records', 0)}
            - Auto-Validated: {metrics.get('auto_validated', 0)} ({metrics.get('auto_validated', 0) / max(metrics.get('total_records', 1), 1) * 100:.1f}%)
            - Under Review: {metrics.get('under_review', 0)} ({metrics.get('under_review', 0) / max(metrics.get('total_records', 1), 1) * 100:.1f}%)
            - Average Confidence: {metrics.get('avg_confidence', 0):.3f}
            """)
        
        with col2:
            st.info(f"""
            **Verification Rates**
            - Address Verified: {metrics.get('address_verified_pct', 0):.1f}%
            - Phone Verified: {metrics.get('phone_verified_pct', 0):.1f}%
            
            **Data Quality**
            - Processing Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            - Database: {DB_PATH.name}
            """)
    
    with tab3:
        st.subheader("Quality Visualization")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Confidence distribution
            fig, ax = plt.subplots(figsize=(8, 5))
            ax.hist(providers_df['confidence_score'], bins=15, edgecolor='black', alpha=0.7, color='skyblue')
            ax.axvline(providers_df['confidence_score'].mean(), color='red', linestyle='--', linewidth=2, label='Mean')
            ax.set_xlabel('Confidence Score')
            ax.set_ylabel('Number of Providers')
            ax.set_title('Confidence Score Distribution')
            ax.legend()
            ax.grid(axis='y', alpha=0.3)
            st.pyplot(fig)
        
        with col2:
            # Status breakdown
            fig, ax = plt.subplots(figsize=(8, 5))
            status_counts = providers_df['status'].value_counts()
            colors = ['#2ecc71' if status == 'Auto-Validated' else '#e74c3c' for status in status_counts.index]
            ax.bar(status_counts.index, status_counts.values, color=colors, edgecolor='black', alpha=0.7)
            ax.set_ylabel('Count')
            ax.set_title('Validation Status Breakdown')
            ax.grid(axis='y', alpha=0.3)
            for i, v in enumerate(status_counts.values):
                ax.text(i, v + 0.5, str(v), ha='center', va='bottom', fontweight='bold')
            st.pyplot(fig)
        
        # Specialty distribution
        st.subheader("Providers by Specialty")
        fig, ax = plt.subplots(figsize=(12, 6))
        specialty_counts = providers_df['specialty'].value_counts().head(10)
        ax.barh(specialty_counts.index, specialty_counts.values, color='teal', edgecolor='black', alpha=0.7)
        ax.set_xlabel('Number of Providers')
        ax.set_title('Top 10 Specialties')
        ax.grid(axis='x', alpha=0.3)
        st.pyplot(fig)
    
    with tab4:
        st.subheader("Record Details")
        
        # Search by provider name
        search_name = st.text_input("Search Provider by Name")
        
        if search_name:
            matching = providers_df[providers_df['name'].str.contains(search_name, case=False, na=False)]
            
            if not matching.empty:
                for idx, row in matching.iterrows():
                    with st.expander(f"{row['name']} - Confidence: {row['confidence_score']}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**License ID:** {row['license_id']}")
                            st.write(f"**Specialty:** {row['specialty']}")
                            st.write(f"**Hospital:** {row['hospital']}")
                            st.write(f"**Address:** {row['address']}")
                        
                        with col2:
                            st.write(f"**Phone:** {row['phone']}")
                            st.write(f"**Email:** {row['email']}")
                            st.write(f"**Status:** {row['status']}")
                            st.write(f"**Confidence Score:** {row['confidence_score']}")
                            st.write(f"**Address Verified:** {'✓' if row['address_verified'] else '✗'}")
                            st.write(f"**Phone Verified:** {'✓' if row['phone_verified'] else '✗'}")
            else:
                st.warning("No providers found matching that name.")
        
        st.divider()
        
        st.subheader("Latest Reports")
        if REPORTS_DIR.exists():
            report_files = sorted(REPORTS_DIR.glob("quality_report_*.txt"), reverse=True)[:3]
            
            if report_files:
                for report_file in report_files:
                    with st.expander(f"📄 {report_file.name}"):
                        with open(report_file, 'r') as f:
                            st.text(f.read())
            else:
                st.info("No reports generated yet.")
        else:
            st.warning("Reports directory not found.")

# ============================================================================
# FOOTER & API STATUS
# ============================================================================
st.divider()
st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### Quick Actions")
    if st.button("🔄 Refresh Data"):
        st.rerun()

with col2:
    st.markdown("### API Endpoints")
    st.code("""
GET  /health
POST /trigger/orchestrate
POST /trigger/validate
""", language="bash")

with col3:
    st.markdown("### System Info")
    st.write(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    st.write(f"**Database:** {DB_PATH}")

st.markdown("""
---
**AutoVerifyMD** - Healthcare Provider Data Validation System  
Built for demonstrating automated data quality and compliance workflows.
""")
