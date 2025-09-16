import streamlit as st
import json

st.set_page_config(page_title="Configuration", page_icon="⚙️")

st.title("⚙️ Device Configuration")
st.markdown("### Configure measurement parameters and device settings")

# Get managers from session state
device_manager = st.session_state.device_manager
config_manager = st.session_state.config_manager

# Check if device is connected
if not device_manager.is_connected():
    st.error("❌ Device not connected. Please connect to your device first.")
    st.page_link("pages/1_Device_Connection.py", label="Go to Device Connection", icon="🔌")
    st.stop()

# Configuration tabs
tab1, tab2, tab3, tab4 = st.tabs(["📏 Measurement", "🔄 Scan Settings", "📊 Visualization", "💾 Export"])

# Tab 1: Measurement Configuration
with tab1:
    st.subheader("Measurement Parameters")
    
    meas_config = config_manager.get_measurement_config()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Measurement range
        range_options = {
            'auto': 'Auto (Automatic range selection)',
            'short': 'Short Range (0-1m)',
            'medium': 'Medium Range (0-5m)',
            'long': 'Long Range (0-10m)'
        }
        
        current_range = meas_config.get('range', 'auto')
        selected_range = st.selectbox(
            "Measurement Range",
            options=list(range_options.keys()),
            index=list(range_options.keys()).index(current_range),
            format_func=lambda x: range_options[x],
            help="Select the measurement range based on your application"
        )
        
        # Measurement frequency
        frequency = st.number_input(
            "Measurement Frequency (Hz)",
            min_value=1,
            max_value=1000,
            value=meas_config.get('frequency', 100),
            step=1,
            help="Number of measurements per second"
        )
        
        if frequency > 500:
            st.warning("⚠️ High frequencies may affect measurement accuracy")
    
    with col2:
        # Averaging
        averaging = st.number_input(
            "Sample Averaging",
            min_value=1,
            max_value=100,
            value=meas_config.get('averaging', 1),
            step=1,
            help="Number of samples to average for each measurement"
        )
        
        # Signal threshold
        threshold = st.number_input(
            "Signal Threshold",
            min_value=0,
            max_value=100,
            value=meas_config.get('threshold', 50),
            step=1,
            help="Minimum signal quality threshold (0-100)"
        )
    
    # Advanced settings
    with st.expander("🔧 Advanced Settings"):
        st.markdown("**Filter Settings**")
        
        col_adv1, col_adv2 = st.columns(2)
        
        with col_adv1:
            enable_filtering = st.checkbox(
                "Enable Signal Filtering",
                value=meas_config.get('enable_filtering', True),
                help="Apply noise filtering to measurements"
            )
            
            filter_strength = st.slider(
                "Filter Strength",
                min_value=1,
                max_value=10,
                value=meas_config.get('filter_strength', 5),
                disabled=not enable_filtering,
                help="Strength of the noise filter"
            )
        
        with col_adv2:
            enable_calibration = st.checkbox(
                "Auto Calibration",
                value=meas_config.get('auto_calibration', True),
                help="Automatically calibrate the sensor"
            )
            
            calibration_interval = st.number_input(
                "Calibration Interval (minutes)",
                min_value=1,
                max_value=60,
                value=meas_config.get('calibration_interval', 10),
                disabled=not enable_calibration,
                help="Time between automatic calibrations"
            )
    
    # Apply measurement configuration
    if st.button("✅ Apply Measurement Configuration", type="primary"):
        new_config = {
            'range': selected_range,
            'frequency': frequency,
            'averaging': averaging,
            'threshold': threshold,
            'enable_filtering': enable_filtering,
            'filter_strength': filter_strength,
            'auto_calibration': enable_calibration,
            'calibration_interval': calibration_interval
        }
        
        config_manager.update_section('measurement', new_config)
        
        with st.spinner("Applying configuration to device..."):
            success = device_manager.configure_measurement(new_config)
            
            if success:
                st.success("✅ Configuration applied successfully")
                config_manager.save_config()
            else:
                st.error("❌ Failed to apply configuration")

# Tab 2: Scan Settings
with tab2:
    st.subheader("Scan Control Settings")
    
    scan_config = config_manager.get_scan_config()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Scan mode
        continuous_scan = st.checkbox(
            "Continuous Scanning",
            value=scan_config.get('continuous', True),
            help="Enable continuous measurement mode"
        )
        
        # Scan interval
        scan_interval = st.number_input(
            "Scan Interval (seconds)",
            min_value=0.001,
            max_value=10.0,
            value=scan_config.get('interval', 0.01),
            step=0.001,
            format="%.3f",
            help="Time between individual measurements"
        )
        
        # Auto-save settings
        auto_save = st.checkbox(
            "Auto-save Data",
            value=scan_config.get('auto_save', False),
            help="Automatically save data during scanning"
        )
    
    with col2:
        # Buffer size
        buffer_size = st.number_input(
            "Data Buffer Size",
            min_value=100,
            max_value=100000,
            value=scan_config.get('buffer_size', 10000),
            step=100,
            help="Maximum number of measurements to keep in memory"
        )
        
        # Save interval
        save_interval = st.number_input(
            "Auto-save Interval",
            min_value=10,
            max_value=10000,
            value=scan_config.get('save_interval', 1000),
            step=10,
            disabled=not auto_save,
            help="Number of measurements between auto-saves"
        )
        
        # Quality filtering
        quality_filter = st.checkbox(
            "Enable Quality Filtering",
            value=scan_config.get('quality_filter', True),
            help="Filter out low-quality measurements"
        )
    
    # Error handling settings
    with st.expander("🛠️ Error Handling"):
        col_err1, col_err2 = st.columns(2)
        
        with col_err1:
            auto_reconnect = st.checkbox(
                "Auto-reconnect on Error",
                value=scan_config.get('auto_reconnect', True),
                help="Automatically reconnect if connection is lost"
            )
            
            max_retries = st.number_input(
                "Max Reconnection Attempts",
                min_value=1,
                max_value=10,
                value=scan_config.get('max_retries', 3),
                disabled=not auto_reconnect
            )
        
        with col_err2:
            error_logging = st.checkbox(
                "Enable Error Logging",
                value=scan_config.get('error_logging', True),
                help="Log errors to file for debugging"
            )
            
            timeout_handling = st.selectbox(
                "Timeout Handling",
                options=['ignore', 'retry', 'stop'],
                index=['ignore', 'retry', 'stop'].index(scan_config.get('timeout_handling', 'retry')),
                help="How to handle communication timeouts"
            )
    
    # Apply scan configuration
    if st.button("✅ Apply Scan Configuration", type="primary"):
        new_scan_config = {
            'continuous': continuous_scan,
            'interval': scan_interval,
            'auto_save': auto_save,
            'buffer_size': buffer_size,
            'save_interval': save_interval,
            'quality_filter': quality_filter,
            'auto_reconnect': auto_reconnect,
            'max_retries': max_retries,
            'error_logging': error_logging,
            'timeout_handling': timeout_handling
        }
        
        config_manager.update_section('scan', new_scan_config)
        config_manager.save_config()
        st.success("✅ Scan configuration saved successfully")

# Tab 3: Visualization Settings
with tab3:
    st.subheader("Data Visualization Settings")
    
    viz_config = config_manager.get_visualization_config()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Chart settings
        max_points = st.number_input(
            "Maximum Data Points to Display",
            min_value=100,
            max_value=10000,
            value=viz_config.get('max_points', 1000),
            step=100,
            help="Maximum number of points shown in real-time charts"
        )
        
        update_rate = st.number_input(
            "Chart Update Rate (Hz)",
            min_value=1,
            max_value=60,
            value=viz_config.get('update_rate', 10),
            step=1,
            help="How often charts are refreshed"
        )
        
        auto_scale = st.checkbox(
            "Auto-scale Charts",
            value=viz_config.get('auto_scale', True),
            help="Automatically adjust chart scales"
        )
    
    with col2:
        # Display options
        show_statistics = st.checkbox(
            "Show Statistics Panel",
            value=viz_config.get('show_statistics', True),
            help="Display real-time statistics"
        )
        
        show_grid = st.checkbox(
            "Show Chart Grid",
            value=viz_config.get('show_grid', True),
            help="Display grid lines on charts"
        )
        
        smooth_lines = st.checkbox(
            "Smooth Chart Lines",
            value=viz_config.get('smooth_lines', False),
            help="Apply smoothing to chart lines"
        )
    
    # Color settings
    with st.expander("🎨 Chart Appearance"):
        col_color1, col_color2 = st.columns(2)
        
        with col_color1:
            distance_color = st.color_picker(
                "Distance Chart Color",
                value=viz_config.get('distance_color', '#1f77b4'),
                help="Color for distance measurements"
            )
            
            amplitude_color = st.color_picker(
                "Amplitude Chart Color",
                value=viz_config.get('amplitude_color', '#ff7f0e'),
                help="Color for amplitude measurements"
            )
        
        with col_color2:
            quality_color = st.color_picker(
                "Quality Chart Color",
                value=viz_config.get('quality_color', '#2ca02c'),
                help="Color for quality measurements"
            )
            
            background_color = st.color_picker(
                "Chart Background",
                value=viz_config.get('background_color', '#ffffff'),
                help="Chart background color"
            )
    
    # Apply visualization configuration
    if st.button("✅ Apply Visualization Configuration", type="primary"):
        new_viz_config = {
            'max_points': max_points,
            'update_rate': update_rate,
            'auto_scale': auto_scale,
            'show_statistics': show_statistics,
            'show_grid': show_grid,
            'smooth_lines': smooth_lines,
            'distance_color': distance_color,
            'amplitude_color': amplitude_color,
            'quality_color': quality_color,
            'background_color': background_color
        }
        
        config_manager.update_section('visualization', new_viz_config)
        config_manager.save_config()
        st.success("✅ Visualization configuration saved successfully")

# Tab 4: Export Settings
with tab4:
    st.subheader("Data Export Settings")
    
    export_config = config_manager.get_export_config()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Export format
        default_format = st.selectbox(
            "Default Export Format",
            options=['csv', 'json', 'excel'],
            index=['csv', 'json', 'excel'].index(export_config.get('default_format', 'csv')),
            help="Default format for data export"
        )
        
        # Include options
        include_statistics = st.checkbox(
            "Include Statistics in Export",
            value=export_config.get('include_statistics', True),
            help="Include statistical analysis in exported files"
        )
        
        include_metadata = st.checkbox(
            "Include Metadata",
            value=export_config.get('include_metadata', True),
            help="Include device and configuration metadata"
        )
    
    with col2:
        # Timestamp format
        timestamp_format = st.selectbox(
            "Timestamp Format",
            options=['iso', 'unix', 'readable'],
            index=['iso', 'unix', 'readable'].index(export_config.get('timestamp_format', 'iso')),
            help="Format for timestamps in exported data"
        )
        
        # Data precision
        decimal_precision = st.number_input(
            "Decimal Precision",
            min_value=1,
            max_value=10,
            value=export_config.get('decimal_precision', 3),
            step=1,
            help="Number of decimal places for numerical values"
        )
        
        # Compression
        compress_files = st.checkbox(
            "Compress Exported Files",
            value=export_config.get('compress_files', False),
            help="Apply compression to reduce file size"
        )
    
    # Apply export configuration
    if st.button("✅ Apply Export Configuration", type="primary"):
        new_export_config = {
            'default_format': default_format,
            'include_statistics': include_statistics,
            'include_metadata': include_metadata,
            'timestamp_format': timestamp_format,
            'decimal_precision': decimal_precision,
            'compress_files': compress_files
        }
        
        config_manager.update_section('export', new_export_config)
        config_manager.save_config()
        st.success("✅ Export configuration saved successfully")

# Configuration Management Section
st.markdown("---")
st.subheader("⚙️ Configuration Management")

col_mgmt1, col_mgmt2, col_mgmt3 = st.columns(3)

with col_mgmt1:
    if st.button("💾 Save All Configurations"):
        success = config_manager.save_config()
        if success:
            st.success("✅ All configurations saved")
        else:
            st.error("❌ Failed to save configurations")

with col_mgmt2:
    if st.button("🔄 Reset to Defaults"):
        if st.confirm("Are you sure you want to reset all configurations to defaults?"):
            config_manager.reset_to_defaults()
            config_manager.save_config()
            st.success("✅ Configurations reset to defaults")
            st.rerun()

with col_mgmt3:
    if st.button("🔍 Validate Configuration"):
        validation = config_manager.validate_config()
        
        if validation['valid']:
            st.success("✅ Configuration is valid")
        else:
            st.error("❌ Configuration has errors:")
            for error in validation['errors']:
                st.error(f"• {error}")
        
        if validation['warnings']:
            st.warning("⚠️ Warnings:")
            for warning in validation['warnings']:
                st.warning(f"• {warning}")

# Export/Import Configuration
with st.expander("📤 Export/Import Configuration"):
    col_exp1, col_exp2 = st.columns(2)
    
    with col_exp1:
        st.markdown("**Export Configuration**")
        if st.button("📤 Export to JSON"):
            config_json = config_manager.export_config()
            st.download_button(
                label="💾 Download Configuration",
                data=config_json,
                file_name=f"afbr_config_{int(time.time())}.json",
                mime="application/json"
            )
    
    with col_exp2:
        st.markdown("**Import Configuration**")
        uploaded_file = st.file_uploader(
            "Choose configuration file",
            type=['json'],
            help="Upload a previously exported configuration file"
        )
        
        if uploaded_file is not None:
            try:
                config_data = uploaded_file.read().decode('utf-8')
                if st.button("📥 Import Configuration"):
                    success = config_manager.import_config(config_data)
                    if success:
                        st.success("✅ Configuration imported successfully")
                        config_manager.save_config()
                        st.rerun()
                    else:
                        st.error("❌ Invalid configuration file")
            except Exception as e:
                st.error(f"Error reading file: {e}")

# Current Configuration Display
with st.expander("📋 View Current Configuration"):
    current_config = config_manager.get_config()
    st.json(current_config)
