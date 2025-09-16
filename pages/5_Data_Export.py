import streamlit as st
import pandas as pd
import json
import csv
import io
from datetime import datetime
import zipfile

st.set_page_config(page_title="Data Export", page_icon="💾")

st.title("💾 Data Export")
st.markdown("### Export collected measurement data in various formats")

# Get managers from session state
device_manager = st.session_state.device_manager
data_processor = st.session_state.data_processor
config_manager = st.session_state.config_manager

# Check if there's data to export
if not st.session_state.scan_data:
    st.info("📊 No measurement data available for export.")
    st.markdown("Start a scan to collect data for export.")
    st.page_link("pages/3_Scan_Control.py", label="Go to Scan Control", icon="🔍")
    st.stop()

# Get the data
df = data_processor.get_dataframe()
if df is None or df.empty:
    st.error("❌ Error processing measurement data")
    st.stop()

# Export configuration
export_config = config_manager.get_export_config()

# Data summary
st.subheader("📋 Data Summary")

col_summary1, col_summary2, col_summary3, col_summary4 = st.columns(4)

with col_summary1:
    st.metric("Total Measurements", len(df))

with col_summary2:
    duration = (df['datetime'].max() - df['datetime'].min()).total_seconds()
    st.metric("Duration", f"{duration:.1f}s")

with col_summary3:
    avg_distance = df['distance'].mean()
    st.metric("Avg Distance", f"{avg_distance:.2f} mm")

with col_summary4:
    avg_quality = df['quality'].mean()
    st.metric("Avg Quality", f"{avg_quality:.1f}%")

# Export options
st.subheader("⚙️ Export Configuration")

col_config1, col_config2 = st.columns(2)

with col_config1:
    # File format selection
    export_format = st.selectbox(
        "Export Format",
        options=['CSV', 'JSON', 'Excel', 'XML'],
        index=['csv', 'json', 'excel', 'xml'].index(export_config.get('default_format', 'csv')),
        help="Choose the file format for export"
    )
    
    # Data selection
    export_all = st.checkbox(
        "Export All Data",
        value=True,
        help="Export all collected measurements"
    )
    
    if not export_all:
        # Time range selection
        min_time = df['datetime'].min()
        max_time = df['datetime'].max()
        
        time_range = st.date_input(
            "Date Range",
            value=(min_time.date(), max_time.date()),
            min_value=min_time.date(),
            max_value=max_time.date()
        )
        
        # Quality filter
        min_quality = st.slider(
            "Minimum Quality (%)",
            min_value=0,
            max_value=100,
            value=0,
            help="Filter measurements by quality threshold"
        )

with col_config2:
    # Include options
    include_statistics = st.checkbox(
        "Include Statistics",
        value=export_config.get('include_statistics', True),
        help="Include statistical analysis in export"
    )
    
    include_metadata = st.checkbox(
        "Include Metadata",
        value=export_config.get('include_metadata', True),
        help="Include device and configuration information"
    )
    
    include_charts = st.checkbox(
        "Include Charts",
        value=False,
        help="Include chart images in export package"
    )
    
    # Timestamp format
    timestamp_format = st.selectbox(
        "Timestamp Format",
        options=['ISO 8601', 'Unix Timestamp', 'Human Readable'],
        index=['iso', 'unix', 'readable'].index(export_config.get('timestamp_format', 'iso')),
        help="Format for timestamps in exported data"
    )

# Data filtering and preparation
if export_all:
    export_df = df.copy()
else:
    # Apply filters
    export_df = df.copy()
    
    # Time range filter
    if len(time_range) == 2:
        start_date, end_date = time_range
        export_df = export_df[
            (export_df['datetime'].dt.date >= start_date) & 
            (export_df['datetime'].dt.date <= end_date)
        ]
    
    # Quality filter
    if min_quality > 0:
        export_df = export_df[export_df['quality'] >= min_quality]

# Show filtered data info
st.subheader("📊 Export Preview")

col_preview1, col_preview2 = st.columns(2)

with col_preview1:
    st.metric("Measurements to Export", len(export_df))
    st.metric("Filtered Data", f"{len(export_df)/len(df)*100:.1f}% of total")

with col_preview2:
    if len(export_df) > 0:
        file_size_est = len(export_df) * 100  # Rough estimate in bytes
        st.metric("Estimated File Size", f"{file_size_est/1024:.1f} KB")
        st.metric("Date Range", f"{(export_df['datetime'].max() - export_df['datetime'].min()).days} days")

# Preview data
with st.expander("📋 Data Preview"):
    if len(export_df) > 0:
        st.dataframe(export_df.head(10), use_container_width=True)
        if len(export_df) > 10:
            st.caption(f"Showing first 10 rows of {len(export_df)} total measurements")
    else:
        st.warning("No data matches the selected filters")

# Export functions
def prepare_export_data(df, timestamp_fmt='iso'):
    """Prepare data for export with proper formatting"""
    export_data = df.copy()
    
    # Format timestamps
    if timestamp_fmt == 'iso':
        export_data['timestamp_formatted'] = export_data['datetime'].dt.isoformat()
    elif timestamp_fmt == 'unix':
        export_data['timestamp_formatted'] = export_data['timestamp']
    else:  # readable
        export_data['timestamp_formatted'] = export_data['datetime'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    # Reorder columns
    column_order = ['timestamp_formatted', 'distance', 'amplitude', 'quality', 'temperature']
    export_data = export_data[column_order]
    
    # Rename columns for clarity
    export_data.columns = ['Timestamp', 'Distance_mm', 'Amplitude', 'Quality_percent', 'Temperature_C']
    
    return export_data

def create_metadata():
    """Create metadata dictionary"""
    metadata = {
        'export_info': {
            'export_date': datetime.now().isoformat(),
            'total_measurements': len(export_df),
            'measurement_period': {
                'start': export_df['datetime'].min().isoformat() if len(export_df) > 0 else None,
                'end': export_df['datetime'].max().isoformat() if len(export_df) > 0 else None,
                'duration_seconds': (export_df['datetime'].max() - export_df['datetime'].min()).total_seconds() if len(export_df) > 0 else 0
            }
        },
        'device_info': device_manager.device_info if device_manager.is_connected() else {},
        'configuration': config_manager.get_config(),
        'data_quality': data_processor.validate_data_quality()
    }
    return metadata

def create_statistics():
    """Create statistics summary"""
    if len(export_df) == 0:
        return {}
    
    stats = data_processor.get_statistics()
    return stats

# Export buttons and functionality
st.subheader("📤 Export Data")

if len(export_df) == 0:
    st.error("❌ No data available for export with current filters")
else:
    # Prepare data
    timestamp_fmt_map = {'ISO 8601': 'iso', 'Unix Timestamp': 'unix', 'Human Readable': 'readable'}
    formatted_data = prepare_export_data(export_df, timestamp_fmt_map[timestamp_format])
    
    col_export1, col_export2, col_export3 = st.columns(3)
    
    # CSV Export
    with col_export1:
        if export_format == 'CSV' or st.button("📄 Export as CSV"):
            csv_buffer = io.StringIO()
            formatted_data.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue()
            
            filename = f"afbr_measurements_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            st.download_button(
                label="💾 Download CSV",
                data=csv_data,
                file_name=filename,
                mime="text/csv",
                key="csv_download"
            )
    
    # JSON Export
    with col_export2:
        if export_format == 'JSON' or st.button("📄 Export as JSON"):
            # Create comprehensive JSON export
            json_export = {
                'data': formatted_data.to_dict('records')
            }
            
            if include_metadata:
                json_export['metadata'] = create_metadata()
            
            if include_statistics:
                json_export['statistics'] = create_statistics()
            
            json_data = json.dumps(json_export, indent=2, default=str)
            
            filename = f"afbr_measurements_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            st.download_button(
                label="💾 Download JSON",
                data=json_data,
                file_name=filename,
                mime="application/json",
                key="json_download"
            )
    
    # Excel Export
    with col_export3:
        if export_format == 'Excel' or st.button("📄 Export as Excel"):
            excel_buffer = io.BytesIO()
            
            with pd.ExcelWriter(excel_buffer, engine='xlsxwriter') as writer:
                # Main data sheet
                formatted_data.to_excel(writer, sheet_name='Measurements', index=False)
                
                # Statistics sheet
                if include_statistics:
                    stats = create_statistics()
                    if stats:
                        stats_df = pd.DataFrame.from_dict(stats, orient='index')
                        stats_df.to_excel(writer, sheet_name='Statistics')
                
                # Metadata sheet
                if include_metadata:
                    metadata = create_metadata()
                    metadata_df = pd.json_normalize(metadata)
                    metadata_df.to_excel(writer, sheet_name='Metadata', index=False)
            
            excel_buffer.seek(0)
            
            filename = f"afbr_measurements_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            st.download_button(
                label="💾 Download Excel",
                data=excel_buffer.getvalue(),
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="excel_download"
            )

# Comprehensive export package
st.subheader("📦 Comprehensive Export Package")

if st.button("📦 Create Complete Export Package"):
    if len(export_df) > 0:
        # Create ZIP file with all exports
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Add CSV data
            csv_buffer = io.StringIO()
            formatted_data.to_csv(csv_buffer, index=False)
            zip_file.writestr('measurements.csv', csv_buffer.getvalue())
            
            # Add JSON data
            json_export = {
                'data': formatted_data.to_dict('records'),
                'metadata': create_metadata() if include_metadata else {},
                'statistics': create_statistics() if include_statistics else {}
            }
            zip_file.writestr('measurements.json', json.dumps(json_export, indent=2, default=str))
            
            # Add metadata file
            if include_metadata:
                metadata = create_metadata()
                zip_file.writestr('metadata.json', json.dumps(metadata, indent=2, default=str))
            
            # Add statistics file
            if include_statistics:
                stats = create_statistics()
                zip_file.writestr('statistics.json', json.dumps(stats, indent=2, default=str))
            
            # Add configuration file
            config = config_manager.get_config()
            zip_file.writestr('configuration.json', json.dumps(config, indent=2, default=str))
            
            # Add data quality report
            quality_report = data_processor.validate_data_quality()
            zip_file.writestr('quality_report.json', json.dumps(quality_report, indent=2, default=str))
        
        zip_buffer.seek(0)
        
        filename = f"afbr_complete_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        
        st.download_button(
            label="💾 Download Complete Package",
            data=zip_buffer.getvalue(),
            file_name=filename,
            mime="application/zip",
            key="zip_download"
        )
    else:
        st.error("❌ No data available for export")

# Quick export templates
st.subheader("🚀 Quick Export Templates")

col_template1, col_template2, col_template3 = st.columns(3)

with col_template1:
    if st.button("📊 Data Only (CSV)", use_container_width=True):
        if len(export_df) > 0:
            csv_data = formatted_data.to_csv(index=False)
            filename = f"afbr_data_only_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            st.download_button(
                label="💾 Download Data Only",
                data=csv_data,
                file_name=filename,
                mime="text/csv",
                key="data_only_download"
            )

with col_template2:
    if st.button("📈 With Statistics (JSON)", use_container_width=True):
        if len(export_df) > 0:
            json_export = {
                'data': formatted_data.to_dict('records'),
                'statistics': create_statistics()
            }
            json_data = json.dumps(json_export, indent=2, default=str)
            filename = f"afbr_with_stats_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            st.download_button(
                label="💾 Download with Stats",
                data=json_data,
                file_name=filename,
                mime="application/json",
                key="with_stats_download"
            )

with col_template3:
    if st.button("🔧 Complete Report", use_container_width=True):
        if len(export_df) > 0:
            # Create a comprehensive report
            report = {
                'report_info': {
                    'generated': datetime.now().isoformat(),
                    'data_points': len(export_df),
                    'measurement_period': {
                        'start': export_df['datetime'].min().isoformat(),
                        'end': export_df['datetime'].max().isoformat()
                    }
                },
                'data': formatted_data.to_dict('records'),
                'statistics': create_statistics(),
                'metadata': create_metadata(),
                'quality_assessment': data_processor.validate_data_quality()
            }
            
            report_data = json.dumps(report, indent=2, default=str)
            filename = f"afbr_complete_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            st.download_button(
                label="💾 Download Complete Report",
                data=report_data,
                file_name=filename,
                mime="application/json",
                key="complete_report_download"
            )

# Export history
if 'export_history' not in st.session_state:
    st.session_state.export_history = []

# Export settings persistence
st.subheader("💾 Export Settings")

col_settings1, col_settings2 = st.columns(2)

with col_settings1:
    if st.button("💾 Save Export Settings"):
        new_export_config = {
            'default_format': export_format.lower(),
            'include_statistics': include_statistics,
            'include_metadata': include_metadata,
            'timestamp_format': timestamp_fmt_map[timestamp_format]
        }
        
        config_manager.update_section('export', new_export_config)
        config_manager.save_config()
        st.success("✅ Export settings saved")

with col_settings2:
    if st.button("🔄 Reset to Defaults"):
        config_manager.reset_to_defaults('export')
        config_manager.save_config()
        st.success("✅ Export settings reset to defaults")
        st.rerun()

# Tips for data export
with st.expander("💡 Export Tips"):
    st.markdown("""
    **File Format Recommendations:**
    - **CSV**: Best for spreadsheet applications and data analysis tools
    - **JSON**: Ideal for programming applications and APIs
    - **Excel**: Perfect for detailed reports with multiple sheets
    - **ZIP Package**: Complete backup with all data and metadata
    
    **Performance Tips:**
    - Large datasets (>10,000 points) may take longer to export
    - Use quality filtering to reduce file sizes
    - JSON exports with metadata can be quite large
    
    **Data Integrity:**
    - Always include metadata for complete traceability
    - Statistics provide quick data quality assessment
    - Export regularly during long measurement sessions
    """)
