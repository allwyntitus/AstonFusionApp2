"""
Data Logging Page for AFBR-S20W2VI Control Application
Provides session management, data persistence, and historical data access
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time

# Page configuration
st.set_page_config(page_title="Data Logging", layout="wide")

st.title("📊 Data Logging & Session Management")
st.markdown("### Persistent data storage and session management")

# Get managers from session state with safety checks
if 'device_manager' not in st.session_state:
    from device_manager import DeviceManager
    st.session_state.device_manager = DeviceManager()

if 'data_processor' not in st.session_state:
    from data_processor import DataProcessor
    st.session_state.data_processor = DataProcessor()

if 'config_manager' not in st.session_state:
    from config_manager import ConfigManager
    st.session_state.config_manager = ConfigManager()

device_manager = st.session_state.device_manager
data_processor = st.session_state.data_processor
config_manager = st.session_state.config_manager

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("## 📝 Session Management")
    
    # Current session status
    current_session_status = st.empty()
    
    if data_processor.logging_enabled and data_processor.current_session_id:
        current_session_status.success(f"✅ Active logging session (ID: {data_processor.current_session_id})")
    else:
        current_session_status.info("ℹ️ No active logging session")
    
    # Session controls
    st.markdown("### New Session")
    with st.form("new_session_form"):
        session_name = st.text_input(
            "Session Name",
            value=f"Session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            help="Enter a descriptive name for this measurement session"
        )
        
        device_serial = st.text_input(
            "Device Serial Number",
            value=device_manager.device_info.get('serial', '') if device_manager.is_connected else '',
            help="Serial number of the connected device"
        )
        
        notes = st.text_area(
            "Session Notes",
            help="Optional notes about this measurement session"
        )
        
        col1_form, col2_form = st.columns(2)
        with col1_form:
            start_session = st.form_submit_button("🚀 Start Session", use_container_width=True)
        with col2_form:
            stop_session = st.form_submit_button("⏹️ Stop Session", use_container_width=True)
    
    if start_session and session_name:
        if data_processor.logging_enabled:
            st.warning("Please stop the current session before starting a new one.")
        else:
            # Get current configuration
            config_dict = {
                'measurement_rate': config_manager.measurement_rate,
                'averaging_samples': config_manager.averaging_samples,
                'range_mode': config_manager.range_mode,
                'output_format': config_manager.output_format
            }
            
            success = data_processor.start_logging_session(
                session_name=session_name,
                device_serial=device_serial or None,
                configuration=config_dict,
                notes=notes or None
            )
            
            if success:
                st.success(f"✅ Started logging session: {session_name}")
                st.rerun()
            else:
                st.error("❌ Failed to start logging session")
    
    if stop_session:
        if data_processor.logging_enabled:
            success = data_processor.stop_logging_session()
            if success:
                st.success("✅ Logging session stopped")
                st.rerun()
            else:
                st.error("❌ Failed to stop logging session")
        else:
            st.info("No active session to stop")

with col2:
    st.markdown("## 📈 Database Statistics")
    
    try:
        db_stats = data_processor.get_database_stats()
        
        if db_stats:
            st.metric("Total Sessions", db_stats.get('total_sessions', 0))
            st.metric("Active Sessions", db_stats.get('active_sessions', 0))
            st.metric("Total Measurements", db_stats.get('total_measurements', 0))
            
            latest_session = db_stats.get('latest_session')
            if latest_session and latest_session.get('name'):
                st.markdown("**Latest Session:**")
                st.text(latest_session['name'])
                if latest_session.get('start_time'):
                    st.text(f"Started: {latest_session['start_time'].strftime('%Y-%m-%d %H:%M')}")
        else:
            st.info("Database statistics not available")
            
    except Exception as e:
        st.error(f"Error loading database statistics: {e}")

# Session history
st.markdown("## 📚 Session History")

try:
    sessions = data_processor.get_logging_sessions()
    
    if sessions:
        # Create sessions DataFrame
        sessions_df = pd.DataFrame(sessions)
        
        # Display sessions table
        st.markdown("### Recorded Sessions")
        
        for session in sessions[:10]:  # Show latest 10 sessions
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 2, 2, 2])
                
                with col1:
                    status_icon = "🟢" if session['is_active'] else "🔴"
                    st.markdown(f"**{status_icon} {session['session_name']}**")
                    if session.get('notes'):
                        st.caption(session['notes'])
                
                with col2:
                    st.text(f"Measurements: {session.get('total_measurements', 0)}")
                    if session.get('device_serial'):
                        st.caption(f"Device: {session['device_serial']}")
                
                with col3:
                    start_time = session['start_time']
                    if isinstance(start_time, str):
                        start_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                    st.text(f"Started: {start_time.strftime('%Y-%m-%d %H:%M')}")
                    
                    if session['end_time']:
                        end_time = session['end_time']
                        if isinstance(end_time, str):
                            end_time = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
                        duration = end_time - start_time
                        st.caption(f"Duration: {str(duration).split('.')[0]}")
                
                with col4:
                    col4a, col4b = st.columns(2)
                    with col4a:
                        if st.button("📊 Load", key=f"load_{session['id']}"):
                            try:
                                session_data = data_processor.load_session_data(session['id'])
                                if session_data is not None:
                                    # Store in session state for visualization
                                    st.session_state.loaded_session_data = session_data
                                    st.session_state.loaded_session_name = session['session_name']
                                    st.success(f"✅ Loaded {len(session_data)} measurements")
                                else:
                                    st.error("❌ No data found for this session")
                            except Exception as e:
                                st.error(f"❌ Error loading session: {e}")
                    
                    with col4b:
                        if st.button("🗑️ Delete", key=f"delete_{session['id']}"):
                            try:
                                if data_processor.delete_logging_session(session['id']):
                                    st.success("✅ Session deleted")
                                    st.rerun()
                                else:
                                    st.error("❌ Failed to delete session")
                            except Exception as e:
                                st.error(f"❌ Error deleting session: {e}")
                
                st.divider()
        
        if len(sessions) > 10:
            st.info(f"Showing latest 10 of {len(sessions)} sessions")
    
    else:
        st.info("No recorded sessions found")

except Exception as e:
    st.error(f"Error loading session history: {e}")

# Loaded session data visualization
if 'loaded_session_data' in st.session_state and st.session_state.loaded_session_data is not None:
    st.markdown(f"## 📊 Loaded Session: {st.session_state.get('loaded_session_name', 'Unknown')}")
    
    loaded_data = st.session_state.loaded_session_data
    
    # Basic info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Measurements", len(loaded_data))
    with col2:
        if 'timestamp' in loaded_data.columns:
            duration = loaded_data['timestamp'].max() - loaded_data['timestamp'].min()
            st.metric("Duration", f"{duration:.1f}s")
    with col3:
        if 'distance' in loaded_data.columns:
            avg_distance = loaded_data['distance'].mean()
            st.metric("Avg Distance", f"{avg_distance:.2f} mm")
    
    # Visualization tabs
    tab1, tab2, tab3 = st.tabs(["📈 Time Series", "📊 Statistics", "📋 Data Table"])
    
    with tab1:
        if 'distance' in loaded_data.columns:
            fig = px.line(
                loaded_data, 
                x='timestamp' if 'timestamp' in loaded_data.columns else loaded_data.index,
                y='distance',
                title="Distance Measurements Over Time",
                labels={'distance': 'Distance (mm)', 'timestamp': 'Time'}
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No distance data available for visualization")
    
    with tab2:
        if 'distance' in loaded_data.columns:
            # Statistics
            dist_stats = loaded_data['distance'].describe()
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Distance Statistics**")
                for stat, value in dist_stats.items():
                    st.text(f"{stat.capitalize()}: {value:.2f} mm")
            
            with col2:
                # Histogram
                fig = px.histogram(
                    loaded_data, 
                    x='distance',
                    title="Distance Distribution",
                    nbins=30
                )
                fig.update_layout(height=300)
                st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.markdown("**Raw Data**")
        st.dataframe(loaded_data, use_container_width=True, height=400)
        
        # Export options
        st.markdown("**Export Options**")
        col1, col2 = st.columns(2)
        with col1:
            csv_data = loaded_data.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"{st.session_state.get('loaded_session_name', 'session')}.csv",
                mime="text/csv"
            )
        with col2:
            json_data = loaded_data.to_json(orient='records', date_format='iso')
            st.download_button(
                label="📥 Download JSON",
                data=json_data,
                file_name=f"{st.session_state.get('loaded_session_name', 'session')}.json",
                mime="application/json"
            )

# Auto-refresh for active sessions
if data_processor.logging_enabled:
    time.sleep(1)  # Brief delay to prevent too frequent updates
    st.rerun()