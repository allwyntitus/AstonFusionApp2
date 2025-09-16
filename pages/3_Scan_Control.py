import streamlit as st
import time
import threading
from datetime import datetime

st.set_page_config(page_title="Scan Control", page_icon="🔍")

st.title("🔍 Scan Control")
st.markdown("### Start, stop, and monitor scanning operations")

# Get managers from session state
device_manager = st.session_state.device_manager
config_manager = st.session_state.config_manager
data_processor = st.session_state.data_processor

# Check if device is connected
if not device_manager.is_connected():
    st.error("❌ Device not connected. Please connect to your device first.")
    st.page_link("pages/1_Device_Connection.py", label="Go to Device Connection", icon="🔌")
    st.stop()

# Initialize scan state if not exists
if 'scan_start_time' not in st.session_state:
    st.session_state.scan_start_time = None

if 'scan_measurements_count' not in st.session_state:
    st.session_state.scan_measurements_count = 0

# Scan control section
st.subheader("🎛️ Scan Control Panel")

col_control1, col_control2, col_control3 = st.columns(3)

# Measurement callback function
def measurement_callback(measurement):
    """Callback function for receiving measurements during scan"""
    st.session_state.scan_data.append(measurement)
    data_processor.add_measurement(measurement)
    st.session_state.scan_measurements_count += 1

with col_control1:
    # Start scan button
    if not st.session_state.scan_running:
        if st.button("▶️ Start Scan", type="primary", use_container_width=True):
            success = device_manager.start_scan(callback=measurement_callback)
            if success:
                st.session_state.scan_running = True
                st.session_state.scan_paused = False
                st.session_state.scan_start_time = time.time()
                st.session_state.scan_measurements_count = 0
                st.success("✅ Scan started successfully")
                st.rerun()
            else:
                st.error("❌ Failed to start scan")
    else:
        st.button("▶️ Start Scan", disabled=True, use_container_width=True)

with col_control2:
    # Pause/Resume scan button
    if st.session_state.scan_running:
        if not st.session_state.scan_paused:
            if st.button("⏸️ Pause Scan", use_container_width=True):
                device_manager.stop_scan()
                st.session_state.scan_paused = True
                st.session_state.scan_running = False
                st.warning("⏸️ Scan paused")
                st.rerun()
        else:
            if st.button("▶️ Resume Scan", use_container_width=True):
                success = device_manager.start_scan(callback=measurement_callback)
                if success:
                    st.session_state.scan_running = True
                    st.session_state.scan_paused = False
                    st.success("✅ Scan resumed")
                    st.rerun()
                else:
                    st.error("❌ Failed to resume scan")
    else:
        st.button("⏸️ Pause Scan", disabled=True, use_container_width=True)

with col_control3:
    # Stop scan button
    if st.session_state.scan_running or st.session_state.scan_paused:
        if st.button("⏹️ Stop Scan", use_container_width=True):
            device_manager.stop_scan()
            st.session_state.scan_running = False
            st.session_state.scan_paused = False
            st.session_state.scan_start_time = None
            st.info("⏹️ Scan stopped")
            st.rerun()
    else:
        st.button("⏹️ Stop Scan", disabled=True, use_container_width=True)

# Scan status display
st.subheader("📊 Scan Status")

col_status1, col_status2, col_status3, col_status4 = st.columns(4)

with col_status1:
    if st.session_state.scan_running:
        st.metric("Status", "🟢 Running", delta="Active")
    elif st.session_state.scan_paused:
        st.metric("Status", "🟡 Paused", delta="Idle")
    else:
        st.metric("Status", "🔴 Stopped", delta="Ready")

with col_status2:
    st.metric("Measurements", st.session_state.scan_measurements_count)

with col_status3:
    if st.session_state.scan_start_time:
        elapsed_time = time.time() - st.session_state.scan_start_time
        st.metric("Elapsed Time", f"{elapsed_time:.1f}s")
    else:
        st.metric("Elapsed Time", "0.0s")

with col_status4:
    if st.session_state.scan_measurements_count > 0 and st.session_state.scan_start_time:
        elapsed_time = time.time() - st.session_state.scan_start_time
        rate = st.session_state.scan_measurements_count / max(elapsed_time, 1)
        st.metric("Measurement Rate", f"{rate:.1f} Hz")
    else:
        st.metric("Measurement Rate", "0.0 Hz")

# Real-time data display
if st.session_state.scan_data:
    st.subheader("📈 Real-time Data")
    
    # Create placeholder for updating charts
    chart_placeholder = st.empty()
    
    # Get recent data for display
    recent_data = st.session_state.scan_data[-100:]  # Last 100 measurements
    
    if recent_data:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
        
        # Extract data for plotting
        timestamps = [datetime.fromtimestamp(d['timestamp']) for d in recent_data]
        distances = [d.get('distance', 0) for d in recent_data]
        amplitudes = [d.get('amplitude', 0) for d in recent_data]
        qualities = [d.get('quality', 0) for d in recent_data]
        
        # Create subplots
        fig = make_subplots(
            rows=3, cols=1,
            subplot_titles=('Distance (mm)', 'Amplitude', 'Quality (%)'),
            vertical_spacing=0.08
        )
        
        # Distance plot
        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=distances,
                mode='lines',
                name='Distance',
                line=dict(color='#1f77b4', width=2)
            ),
            row=1, col=1
        )
        
        # Amplitude plot
        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=amplitudes,
                mode='lines',
                name='Amplitude',
                line=dict(color='#ff7f0e', width=2)
            ),
            row=2, col=1
        )
        
        # Quality plot
        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=qualities,
                mode='lines',
                name='Quality',
                line=dict(color='#2ca02c', width=2)
            ),
            row=3, col=1
        )
        
        # Update layout
        fig.update_layout(
            height=600,
            showlegend=False,
            title_text="Real-time Measurements",
            title_x=0.5
        )
        
        # Update x-axes
        fig.update_xaxes(title_text="Time", row=3, col=1)
        
        # Update y-axes
        fig.update_yaxes(title_text="Distance (mm)", row=1, col=1)
        fig.update_yaxes(title_text="Amplitude", row=2, col=1)
        fig.update_yaxes(title_text="Quality (%)", row=3, col=1)
        
        with chart_placeholder.container():
            st.plotly_chart(fig, use_container_width=True)

# Current measurement display
if st.session_state.scan_data:
    latest_measurement = st.session_state.scan_data[-1]
    
    st.subheader("📏 Latest Measurement")
    
    col_meas1, col_meas2, col_meas3, col_meas4 = st.columns(4)
    
    with col_meas1:
        st.metric(
            "Distance",
            f"{latest_measurement.get('distance', 0):.2f} mm",
            delta=f"{latest_measurement.get('distance', 0) - (st.session_state.scan_data[-2].get('distance', 0) if len(st.session_state.scan_data) > 1 else 0):.2f}"
        )
    
    with col_meas2:
        st.metric(
            "Amplitude",
            f"{latest_measurement.get('amplitude', 0):.1f}",
            delta=f"{latest_measurement.get('amplitude', 0) - (st.session_state.scan_data[-2].get('amplitude', 0) if len(st.session_state.scan_data) > 1 else 0):.1f}"
        )
    
    with col_meas3:
        st.metric(
            "Quality",
            f"{latest_measurement.get('quality', 0)}%",
            delta=f"{latest_measurement.get('quality', 0) - (st.session_state.scan_data[-2].get('quality', 0) if len(st.session_state.scan_data) > 1 else 0)}"
        )
    
    with col_meas4:
        st.metric(
            "Temperature",
            f"{latest_measurement.get('temperature', 0):.1f}°C"
        )

# Scan configuration quick settings
with st.expander("⚙️ Quick Scan Settings"):
    scan_config = config_manager.get_scan_config()
    
    col_quick1, col_quick2 = st.columns(2)
    
    with col_quick1:
        # Quick frequency adjustment
        quick_freq = st.selectbox(
            "Measurement Frequency",
            options=[10, 50, 100, 200, 500],
            index=2,  # Default 100 Hz
            help="Quickly adjust measurement frequency"
        )
        
        # Quality filter
        enable_filter = st.checkbox(
            "Filter Low Quality Measurements",
            value=scan_config.get('quality_filter', True)
        )
    
    with col_quick2:
        # Buffer management
        if st.button("🗑️ Clear Data Buffer"):
            st.session_state.scan_data.clear()
            data_processor.clear_data()
            st.session_state.scan_measurements_count = 0
            st.success("✅ Data buffer cleared")
            st.rerun()
        
        # Auto-save toggle
        auto_save = st.checkbox(
            "Auto-save During Scan",
            value=scan_config.get('auto_save', False)
        )
    
    if st.button("✅ Apply Quick Settings"):
        # Update measurement frequency
        meas_config = config_manager.get_measurement_config()
        meas_config['frequency'] = quick_freq
        config_manager.update_section('measurement', meas_config)
        
        # Update scan settings
        scan_config['quality_filter'] = enable_filter
        scan_config['auto_save'] = auto_save
        config_manager.update_section('scan', scan_config)
        
        # Apply to device if connected and not scanning
        if not st.session_state.scan_running:
            success = device_manager.configure_measurement(meas_config)
            if success:
                st.success("✅ Settings applied successfully")
            else:
                st.warning("⚠️ Settings saved but not applied to device")

# Data statistics
if st.session_state.scan_data:
    stats = data_processor.get_statistics()
    
    if stats:
        st.subheader("📊 Scan Statistics")
        
        col_stat1, col_stat2 = st.columns(2)
        
        with col_stat1:
            st.markdown("**Distance Statistics**")
            if 'distance' in stats:
                dist_stats = stats['distance']
                st.write(f"• Average: {dist_stats['mean']:.2f} mm")
                st.write(f"• Standard Deviation: {dist_stats['std']:.2f} mm")
                st.write(f"• Range: {dist_stats['min']:.2f} - {dist_stats['max']:.2f} mm")
            
            st.markdown("**Quality Statistics**")
            if 'quality' in stats:
                qual_stats = stats['quality']
                st.write(f"• Average Quality: {qual_stats['mean']:.1f}%")
                st.write(f"• Minimum Quality: {qual_stats['min']:.1f}%")
        
        with col_stat2:
            st.markdown("**Scan Performance**")
            st.write(f"• Total Measurements: {stats.get('total_measurements', 0)}")
            st.write(f"• Duration: {stats.get('duration_seconds', 0):.1f} seconds")
            st.write(f"• Measurement Rate: {stats.get('measurement_rate', 0):.1f} Hz")
            
            # Data quality assessment
            if 'quality' in stats:
                avg_quality = stats['quality']['mean']
                if avg_quality >= 80:
                    st.success("🟢 Excellent data quality")
                elif avg_quality >= 60:
                    st.warning("🟡 Good data quality")
                else:
                    st.error("🔴 Poor data quality")

# Error monitoring
if st.session_state.get('scan_errors', []):
    st.subheader("⚠️ Scan Errors")
    
    with st.expander("View Recent Errors"):
        for error in st.session_state.scan_errors[-10:]:  # Show last 10 errors
            st.error(f"**{error.get('timestamp', 'Unknown time')}**: {error.get('message', 'Unknown error')}")

# Auto-refresh for real-time updates
if st.session_state.scan_running:
    time.sleep(0.1)  # Small delay for real-time updates
    st.rerun()
