import streamlit as st
import time

st.set_page_config(page_title="Device Connection", page_icon="🔌")

st.title("🔌 Device Connection")
st.markdown("### Connect to your AFBR-S20W2VI device")

# Get device manager from session state
device_manager = st.session_state.device_manager
config_manager = st.session_state.config_manager

# Connection status
col1, col2 = st.columns([2, 1])

with col1:
    if device_manager.is_connected():
        st.success(f"✅ Connected to {device_manager.current_port}")
        
        # Device information
        st.subheader("Device Information")
        info_col1, info_col2 = st.columns(2)
        
        with info_col1:
            st.info(f"**Device ID:** {device_manager.device_info.get('id', 'Unknown')}")
            st.info(f"**Firmware:** {device_manager.device_info.get('firmware', 'Unknown')}")
        
        with info_col2:
            st.info(f"**Serial Number:** {device_manager.device_info.get('serial', 'Unknown')}")
            st.info(f"**Calibration:** {device_manager.device_info.get('calibration', 'Unknown')}")
        
        # Test connection
        st.subheader("Connection Test")
        col_test1, col_test2 = st.columns(2)
        
        with col_test1:
            if st.button("📡 Test Communication"):
                with st.spinner("Testing communication..."):
                    measurement = device_manager.get_single_measurement()
                    if measurement:
                        st.success("✅ Communication test successful")
                        st.json(measurement)
                    else:
                        st.error("❌ Communication test failed")
        
        with col_test2:
            if st.button("🔄 Refresh Device Info"):
                with st.spinner("Refreshing device information..."):
                    device_manager._initialize_device()
                    st.rerun()
        
        # Disconnect option
        st.subheader("Disconnect Device")
        if st.button("🔌 Disconnect", type="secondary"):
            device_manager.disconnect()
            st.success("Device disconnected successfully")
            time.sleep(1)
            st.rerun()
    
    else:
        st.warning("❌ No device connected")
        
        # Connection form
        st.subheader("Connect to Device")
        
        # Get available ports
        available_ports = device_manager.get_available_ports()
        
        if not available_ports:
            st.error("No COM ports available. Please check your device connection.")
            if st.button("🔄 Refresh Ports"):
                st.rerun()
        else:
            # Port selection
            port_options = [f"{port['port']} - {port['description']}" for port in available_ports]
            selected_port_display = st.selectbox("Select COM Port", port_options)
            
            if selected_port_display:
                selected_port = selected_port_display.split(' - ')[0]
                
                # Connection settings
                st.subheader("Connection Settings")
                conn_config = config_manager.get_connection_config()
                
                col_baud, col_timeout = st.columns(2)
                
                with col_baud:
                    baudrate = st.selectbox(
                        "Baud Rate",
                        options=[9600, 19200, 38400, 57600, 115200, 230400],
                        index=4,  # Default to 115200
                        help="Communication speed (bps)"
                    )
                
                with col_timeout:
                    timeout = st.number_input(
                        "Timeout (seconds)",
                        min_value=0.1,
                        max_value=10.0,
                        value=float(conn_config.get('timeout', 1.0)),
                        step=0.1,
                        help="Communication timeout"
                    )
                
                # Update config
                config_manager.set_config('connection', 'baudrate', baudrate)
                config_manager.set_config('connection', 'timeout', timeout)
                
                # Connect button
                if st.button("🔌 Connect to Device", type="primary"):
                    with st.spinner(f"Connecting to {selected_port}..."):
                        success = device_manager.connect(selected_port, baudrate, timeout)
                        
                        if success:
                            st.success(f"✅ Successfully connected to {selected_port}")
                            config_manager.save_config()
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error(f"❌ Failed to connect to {selected_port}")
                            st.error("Please check:")
                            st.error("- Device is properly connected")
                            st.error("- Correct COM port is selected")
                            st.error("- Device is not in use by another application")

with col2:
    st.subheader("Connection Guide")
    
    with st.expander("📖 How to Connect", expanded=True):
        st.markdown("""
        **Step 1:** Connect your AFBR-S20W2VI device to your computer via USB
        
        **Step 2:** Wait for the device to be recognized by the system
        
        **Step 3:** Click 'Refresh Ports' if your device doesn't appear
        
        **Step 4:** Select the correct COM port from the dropdown
        
        **Step 5:** Adjust connection settings if needed
        
        **Step 6:** Click 'Connect to Device'
        """)
    
    with st.expander("⚠️ Troubleshooting"):
        st.markdown("""
        **Device not detected:**
        - Check USB cable connection
        - Try a different USB port
        - Restart the application
        - Check Windows Device Manager
        
        **Connection fails:**
        - Ensure device is not used by other software
        - Try different baud rate
        - Check device power status
        - Verify driver installation
        
        **Communication errors:**
        - Increase timeout value
        - Check for interference
        - Try reconnecting the device
        """)
    
    st.subheader("Port Information")
    
    if available_ports:
        for port in available_ports:
            with st.container():
                st.markdown(f"**{port['port']}**")
                st.caption(f"Description: {port['description']}")
                st.caption(f"Hardware ID: {port['hwid']}")
                st.divider()
    else:
        st.info("No ports detected")

# Auto-refresh for port detection
if not device_manager.is_connected():
    # Add a refresh button in the sidebar
    with st.sidebar:
        st.header("Auto Refresh")
        auto_refresh = st.checkbox("Auto-refresh ports every 5 seconds")
        
        if auto_refresh:
            time.sleep(5)
            st.rerun()

# Connection history (if we want to implement this feature)
if 'connection_history' not in st.session_state:
    st.session_state.connection_history = []

# Display connection history
if st.session_state.connection_history:
    st.subheader("Connection History")
    
    history_df = st.session_state.connection_history[-10:]  # Last 10 connections
    for i, conn in enumerate(reversed(history_df)):
        with st.expander(f"Connection {len(history_df) - i}: {conn.get('port', 'Unknown')}"):
            st.write(f"**Port:** {conn.get('port', 'Unknown')}")
            st.write(f"**Timestamp:** {conn.get('timestamp', 'Unknown')}")
            st.write(f"**Status:** {conn.get('status', 'Unknown')}")
            st.write(f"**Duration:** {conn.get('duration', 'Unknown')}")

# Save connection event to history when connecting/disconnecting
if device_manager.is_connected() and device_manager.current_port:
    # Check if this connection is already in history
    current_connection = {
        'port': device_manager.current_port,
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'Connected',
        'duration': 'Active'
    }
    
    # Add to history if not already present
    if not st.session_state.connection_history or st.session_state.connection_history[-1]['port'] != device_manager.current_port:
        st.session_state.connection_history.append(current_connection)
