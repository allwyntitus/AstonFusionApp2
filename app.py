import streamlit as st
import json
import os
from device_manager import DeviceManager
from config_manager import ConfigManager
from data_processor import DataProcessor

# Initialize session state
if 'device_manager' not in st.session_state:
    st.session_state.device_manager = DeviceManager()
    
if 'config_manager' not in st.session_state:
    st.session_state.config_manager = ConfigManager()
    
if 'data_processor' not in st.session_state:
    st.session_state.data_processor = DataProcessor()

if 'scan_data' not in st.session_state:
    st.session_state.scan_data = []

if 'scan_running' not in st.session_state:
    st.session_state.scan_running = False

if 'scan_paused' not in st.session_state:
    st.session_state.scan_paused = False

# Main page
st.set_page_config(
    page_title="AFBR-S20W2VI Control Application",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📡 AFBR-S20W2VI Control Application")
st.markdown("### Advanced Time-of-Flight Sensor Control Interface")

# Display connection status in sidebar
with st.sidebar:
    st.header("Connection Status")
    if st.session_state.device_manager.is_connected():
        st.success(f"✅ Connected to {st.session_state.device_manager.current_port}")
        st.info(f"Device ID: {st.session_state.device_manager.device_info.get('id', 'Unknown')}")
        st.info(f"Firmware: {st.session_state.device_manager.device_info.get('firmware', 'Unknown')}")
    else:
        st.error("❌ No device connected")
    
    st.divider()
    
    # Quick actions
    st.header("Quick Actions")
    if st.button("🔄 Refresh Device List"):
        st.session_state.device_manager.refresh_ports()
        st.rerun()
    
    if st.session_state.device_manager.is_connected():
        if st.button("🔌 Disconnect"):
            st.session_state.device_manager.disconnect()
            st.rerun()

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("Application Overview")
    st.markdown("""
    This application provides comprehensive control and monitoring capabilities for the AFBR-S20W2VI 
    time-of-flight sensor device. Use the navigation menu to access different functionalities:
    
    - **Device Connection**: Establish connection with your AFBR-S20W2VI device
    - **Configuration**: Set measurement parameters and device settings
    - **Scan Control**: Start, stop, and monitor scanning operations
    - **Data Visualization**: View real-time and historical measurement data
    - **Advanced Analytics**: Perform statistical analysis, anomaly detection, and trend analysis
    - **Data Export**: Export collected data in various formats
    - **Data Logging**: Persistent data storage and session management
    """)
    
    if st.session_state.device_manager.is_connected():
        st.success("✅ Device is ready for operation")
        
        # Display recent scan statistics
        if st.session_state.scan_data:
            st.subheader("Recent Scan Statistics")
            recent_data = st.session_state.scan_data[-100:]  # Last 100 measurements
            
            col_stat1, col_stat2, col_stat3 = st.columns(3)
            
            with col_stat1:
                avg_distance = sum(d.get('distance', 0) for d in recent_data) / len(recent_data)
                st.metric("Average Distance", f"{avg_distance:.2f} mm")
            
            with col_stat2:
                total_measurements = len(st.session_state.scan_data)
                st.metric("Total Measurements", total_measurements)
            
            with col_stat3:
                if st.session_state.scan_running:
                    st.metric("Scan Status", "Running", delta="Active")
                elif st.session_state.scan_paused:
                    st.metric("Scan Status", "Paused", delta="Idle")
                else:
                    st.metric("Scan Status", "Stopped", delta="Ready")
    else:
        st.warning("⚠️ Please connect to a device to begin operations")

with col2:
    st.header("System Status")
    
    # Device health indicators
    st.subheader("Device Health")
    
    if st.session_state.device_manager.is_connected():
        # Simulate health metrics (in real implementation, these would come from device)
        health_data = st.session_state.device_manager.get_device_health()
        
        st.metric("Temperature", f"{health_data.get('temperature', 25):.1f}°C")
        st.metric("Signal Quality", f"{health_data.get('signal_quality', 95)}%")
        st.metric("Power Status", health_data.get('power_status', 'Good'))
        
        # Connection quality indicator
        if health_data.get('signal_quality', 95) > 90:
            st.success("🟢 Excellent signal quality")
        elif health_data.get('signal_quality', 95) > 70:
            st.warning("🟡 Good signal quality")
        else:
            st.error("🔴 Poor signal quality")
    else:
        st.info("Connect to device to view health status")
    
    st.subheader("Application Info")
    st.info("Version: 1.0.0")
    st.info("Protocol: Serial/USB")
    st.info("Supported Devices: AFBR-S20W2VI")

# Footer
st.markdown("---")
st.markdown("**AFBR-S20W2VI Control Application** | Advanced Time-of-Flight Sensor Interface")
