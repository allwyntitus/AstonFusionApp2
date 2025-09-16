import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(page_title="Data Visualization", page_icon="📈")

st.title("📈 Data Visualization")
st.markdown("### Interactive charts and analysis of measurement data")

# Get managers from session state
device_manager = st.session_state.device_manager
data_processor = st.session_state.data_processor
config_manager = st.session_state.config_manager

# Check if there's data to visualize
if not st.session_state.scan_data:
    st.info("📊 No measurement data available yet.")
    st.markdown("Start a scan to collect data for visualization.")
    st.page_link("pages/3_Scan_Control.py", label="Go to Scan Control", icon="🔍")
    
    # Show sample/demo visualization
    with st.expander("📋 Visualization Features"):
        st.markdown("""
        **Available Visualizations:**
        - 📈 Real-time measurement plots
        - 📊 Statistical analysis charts
        - 🔍 Data filtering and zoom
        - 📉 Trend analysis
        - 🎯 Quality assessment
        - 📋 Comparative analysis
        
        **Interactive Features:**
        - Zoom and pan on charts
        - Data point hover information
        - Time range selection
        - Export chart images
        - Custom chart configurations
        """)
    st.stop()

# Get the data
df = data_processor.get_dataframe()
if df is None or df.empty:
    st.error("❌ Error processing measurement data")
    st.stop()

# Visualization configuration
viz_config = config_manager.get_visualization_config()

# Sidebar controls
with st.sidebar:
    st.header("📊 Visualization Controls")
    
    # Data selection
    st.subheader("Data Selection")
    
    # Time range selection
    if len(df) > 1:
        min_time = df['datetime'].min()
        max_time = df['datetime'].max()
        
        time_range = st.date_input(
            "Date Range",
            value=(min_time.date(), max_time.date()),
            min_value=min_time.date(),
            max_value=max_time.date()
        )
        
        if len(time_range) == 2:
            start_date, end_date = time_range
            # Filter data by date range
            df_filtered = df[
                (df['datetime'].dt.date >= start_date) & 
                (df['datetime'].dt.date <= end_date)
            ]
        else:
            df_filtered = df
    else:
        df_filtered = df
    
    # Data points limit
    max_points = st.number_input(
        "Max Data Points",
        min_value=100,
        max_value=len(df_filtered),
        value=min(viz_config.get('max_points', 1000), len(df_filtered)),
        help="Limit number of points for better performance"
    )
    
    # Quality filter
    min_quality = st.slider(
        "Minimum Quality (%)",
        min_value=0,
        max_value=100,
        value=0,
        help="Filter measurements by quality threshold"
    )
    
    # Apply filters
    if min_quality > 0:
        df_filtered = df_filtered[df_filtered['quality'] >= min_quality]
    
    # Limit data points
    if len(df_filtered) > max_points:
        df_filtered = df_filtered.tail(max_points)
    
    st.divider()
    
    # Chart options
    st.subheader("Chart Options")
    
    show_grid = st.checkbox("Show Grid", value=viz_config.get('show_grid', True))
    smooth_lines = st.checkbox("Smooth Lines", value=viz_config.get('smooth_lines', False))
    show_markers = st.checkbox("Show Data Points", value=False)
    
    # Color scheme
    color_scheme = st.selectbox(
        "Color Scheme",
        options=['default', 'viridis', 'plasma', 'blues', 'reds'],
        index=0
    )

# Main visualization area
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📈 Time Series", "📊 Statistics", "🔍 Analysis", "🎯 Quality", "📋 Comparison"])

# Tab 1: Time Series Plots
with tab1:
    st.subheader("Time Series Measurements")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Create main time series plot
        fig = make_subplots(
            rows=4, cols=1,
            subplot_titles=('Distance (mm)', 'Amplitude', 'Quality (%)', 'Temperature (°C)'),
            vertical_spacing=0.08,
            shared_xaxes=True
        )
        
        # Extract data
        timestamps = df_filtered['datetime']
        
        # Distance plot
        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=df_filtered['distance'],
                mode='lines+markers' if show_markers else 'lines',
                name='Distance',
                line=dict(
                    color=viz_config.get('distance_color', '#1f77b4'),
                    width=2,
                    smoothing=1.3 if smooth_lines else 0
                ),
                marker=dict(size=3) if show_markers else None
            ),
            row=1, col=1
        )
        
        # Amplitude plot
        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=df_filtered['amplitude'],
                mode='lines+markers' if show_markers else 'lines',
                name='Amplitude',
                line=dict(
                    color=viz_config.get('amplitude_color', '#ff7f0e'),
                    width=2,
                    smoothing=1.3 if smooth_lines else 0
                ),
                marker=dict(size=3) if show_markers else None
            ),
            row=2, col=1
        )
        
        # Quality plot
        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=df_filtered['quality'],
                mode='lines+markers' if show_markers else 'lines',
                name='Quality',
                line=dict(
                    color=viz_config.get('quality_color', '#2ca02c'),
                    width=2,
                    smoothing=1.3 if smooth_lines else 0
                ),
                marker=dict(size=3) if show_markers else None
            ),
            row=3, col=1
        )
        
        # Temperature plot
        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=df_filtered['temperature'],
                mode='lines+markers' if show_markers else 'lines',
                name='Temperature',
                line=dict(color='#d62728', width=2, smoothing=1.3 if smooth_lines else 0),
                marker=dict(size=3) if show_markers else None
            ),
            row=4, col=1
        )
        
        # Update layout
        fig.update_layout(
            height=800,
            showlegend=False,
            title_text=f"Time Series Data ({len(df_filtered)} points)",
            title_x=0.5,
            plot_bgcolor=viz_config.get('background_color', '#ffffff')
        )
        
        # Update axes
        fig.update_xaxes(title_text="Time", row=4, col=1, showgrid=show_grid)
        fig.update_yaxes(title_text="Distance (mm)", row=1, col=1, showgrid=show_grid)
        fig.update_yaxes(title_text="Amplitude", row=2, col=1, showgrid=show_grid)
        fig.update_yaxes(title_text="Quality (%)", row=3, col=1, showgrid=show_grid)
        fig.update_yaxes(title_text="Temperature (°C)", row=4, col=1, showgrid=show_grid)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Summary statistics for current view
        col_summary1, col_summary2, col_summary3 = st.columns(3)
        
        with col_summary1:
            st.metric("Data Points", len(df_filtered))
            st.metric("Avg Distance", f"{df_filtered['distance'].mean():.2f} mm")
        
        with col_summary2:
            st.metric("Distance Range", f"{df_filtered['distance'].max() - df_filtered['distance'].min():.2f} mm")
            st.metric("Avg Quality", f"{df_filtered['quality'].mean():.1f}%")
        
        with col_summary3:
            duration = (df_filtered['datetime'].max() - df_filtered['datetime'].min()).total_seconds()
            st.metric("Time Span", f"{duration:.1f}s")
            st.metric("Avg Temperature", f"{df_filtered['temperature'].mean():.1f}°C")

# Tab 2: Statistical Analysis
with tab2:
    st.subheader("Statistical Analysis")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Distribution plots
        col_dist1, col_dist2 = st.columns(2)
        
        with col_dist1:
            # Distance distribution
            fig_dist = go.Figure()
            fig_dist.add_trace(go.Histogram(
                x=df_filtered['distance'],
                nbinsx=30,
                name='Distance Distribution',
                marker_color=viz_config.get('distance_color', '#1f77b4')
            ))
            fig_dist.update_layout(
                title="Distance Distribution",
                xaxis_title="Distance (mm)",
                yaxis_title="Frequency",
                showlegend=False
            )
            st.plotly_chart(fig_dist, use_container_width=True)
        
        with col_dist2:
            # Quality distribution
            fig_qual = go.Figure()
            fig_qual.add_trace(go.Histogram(
                x=df_filtered['quality'],
                nbinsx=20,
                name='Quality Distribution',
                marker_color=viz_config.get('quality_color', '#2ca02c')
            ))
            fig_qual.update_layout(
                title="Quality Distribution",
                xaxis_title="Quality (%)",
                yaxis_title="Frequency",
                showlegend=False
            )
            st.plotly_chart(fig_qual, use_container_width=True)
        
        # Statistical summary table
        st.subheader("Statistical Summary")
        
        numeric_columns = ['distance', 'amplitude', 'quality', 'temperature']
        stats_df = df_filtered[numeric_columns].describe()
        
        # Format the statistics table
        stats_df = stats_df.round(3)
        st.dataframe(stats_df, use_container_width=True)
        
        # Box plots
        st.subheader("Box Plots")
        
        col_box1, col_box2 = st.columns(2)
        
        with col_box1:
            fig_box1 = go.Figure()
            fig_box1.add_trace(go.Box(
                y=df_filtered['distance'],
                name='Distance',
                marker_color=viz_config.get('distance_color', '#1f77b4')
            ))
            fig_box1.update_layout(
                title="Distance Distribution",
                yaxis_title="Distance (mm)"
            )
            st.plotly_chart(fig_box1, use_container_width=True)
        
        with col_box2:
            fig_box2 = go.Figure()
            fig_box2.add_trace(go.Box(
                y=df_filtered['quality'],
                name='Quality',
                marker_color=viz_config.get('quality_color', '#2ca02c')
            ))
            fig_box2.update_layout(
                title="Quality Distribution",
                yaxis_title="Quality (%)"
            )
            st.plotly_chart(fig_box2, use_container_width=True)

# Tab 3: Advanced Analysis
with tab3:
    st.subheader("Advanced Data Analysis")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Correlation analysis
        st.subheader("📊 Correlation Analysis")
        
        numeric_cols = ['distance', 'amplitude', 'quality', 'temperature']
        correlation_matrix = df_filtered[numeric_cols].corr()
        
        fig_corr = go.Figure(data=go.Heatmap(
            z=correlation_matrix.values,
            x=correlation_matrix.columns,
            y=correlation_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=correlation_matrix.round(3).values,
            texttemplate="%{text}",
            textfont={"size": 12},
            colorbar=dict(title="Correlation")
        ))
        
        fig_corr.update_layout(
            title="Parameter Correlation Matrix",
            width=500,
            height=500
        )
        
        st.plotly_chart(fig_corr, use_container_width=True)
        
        # Trend analysis
        st.subheader("📈 Trend Analysis")
        
        # Calculate moving averages
        window_size = st.slider("Moving Average Window", min_value=5, max_value=100, value=20)
        
        df_trend = df_filtered.copy()
        df_trend['distance_ma'] = df_trend['distance'].rolling(window=window_size).mean()
        df_trend['quality_ma'] = df_trend['quality'].rolling(window=window_size).mean()
        
        fig_trend = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Distance with Moving Average', 'Quality with Moving Average'),
            vertical_spacing=0.1
        )
        
        # Distance trend
        fig_trend.add_trace(
            go.Scatter(
                x=df_trend['datetime'],
                y=df_trend['distance'],
                mode='lines',
                name='Distance',
                line=dict(color='lightblue', width=1),
                opacity=0.6
            ),
            row=1, col=1
        )
        
        fig_trend.add_trace(
            go.Scatter(
                x=df_trend['datetime'],
                y=df_trend['distance_ma'],
                mode='lines',
                name='Distance MA',
                line=dict(color='blue', width=3)
            ),
            row=1, col=1
        )
        
        # Quality trend
        fig_trend.add_trace(
            go.Scatter(
                x=df_trend['datetime'],
                y=df_trend['quality'],
                mode='lines',
                name='Quality',
                line=dict(color='lightgreen', width=1),
                opacity=0.6
            ),
            row=2, col=1
        )
        
        fig_trend.add_trace(
            go.Scatter(
                x=df_trend['datetime'],
                y=df_trend['quality_ma'],
                mode='lines',
                name='Quality MA',
                line=dict(color='green', width=3)
            ),
            row=2, col=1
        )
        
        fig_trend.update_layout(
            height=600,
            showlegend=False,
            title_text="Trend Analysis with Moving Averages"
        )
        
        st.plotly_chart(fig_trend, use_container_width=True)
        
        # Outlier detection
        st.subheader("🎯 Outlier Detection")
        
        outliers_df = data_processor.detect_outliers('distance', threshold=2.0)
        
        if outliers_df is not None and not outliers_df.empty:
            st.write(f"Found {len(outliers_df)} outliers in distance measurements:")
            
            # Plot outliers
            fig_outliers = go.Figure()
            
            fig_outliers.add_trace(go.Scatter(
                x=df_filtered['datetime'],
                y=df_filtered['distance'],
                mode='markers',
                name='Normal',
                marker=dict(color='blue', size=4)
            ))
            
            fig_outliers.add_trace(go.Scatter(
                x=outliers_df['datetime'],
                y=outliers_df['distance'],
                mode='markers',
                name='Outliers',
                marker=dict(color='red', size=8, symbol='x')
            ))
            
            fig_outliers.update_layout(
                title="Distance Measurements with Outliers",
                xaxis_title="Time",
                yaxis_title="Distance (mm)"
            )
            
            st.plotly_chart(fig_outliers, use_container_width=True)
            
            # Show outlier details
            with st.expander("Outlier Details"):
                st.dataframe(outliers_df[['datetime', 'distance', 'quality']])
        else:
            st.success("✅ No significant outliers detected")

# Tab 4: Quality Assessment
with tab4:
    st.subheader("Quality Assessment")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Quality metrics
        col_qual1, col_qual2, col_qual3 = st.columns(3)
        
        quality_data = df_filtered['quality']
        
        with col_qual1:
            avg_quality = quality_data.mean()
            st.metric("Average Quality", f"{avg_quality:.1f}%")
            
            if avg_quality >= 80:
                st.success("🟢 Excellent")
            elif avg_quality >= 60:
                st.warning("🟡 Good")
            else:
                st.error("🔴 Poor")
        
        with col_qual2:
            min_quality = quality_data.min()
            st.metric("Minimum Quality", f"{min_quality:.1f}%")
        
        with col_qual3:
            low_quality_count = (quality_data < 50).sum()
            low_quality_pct = low_quality_count / len(quality_data) * 100
            st.metric("Low Quality %", f"{low_quality_pct:.1f}%")
        
        # Quality over time
        fig_qual_time = go.Figure()
        
        # Add quality threshold lines
        fig_qual_time.add_hline(y=80, line_dash="dash", line_color="green", 
                               annotation_text="Excellent (80%)")
        fig_qual_time.add_hline(y=60, line_dash="dash", line_color="orange", 
                               annotation_text="Good (60%)")
        fig_qual_time.add_hline(y=40, line_dash="dash", line_color="red", 
                               annotation_text="Poor (40%)")
        
        # Add quality data
        fig_qual_time.add_trace(go.Scatter(
            x=df_filtered['datetime'],
            y=df_filtered['quality'],
            mode='lines',
            name='Quality',
            line=dict(color='blue', width=2)
        ))
        
        fig_qual_time.update_layout(
            title="Quality Over Time",
            xaxis_title="Time",
            yaxis_title="Quality (%)",
            yaxis=dict(range=[0, 100])
        )
        
        st.plotly_chart(fig_qual_time, use_container_width=True)
        
        # Quality distribution by ranges
        st.subheader("Quality Distribution")
        
        excellent = (quality_data >= 80).sum()
        good = ((quality_data >= 60) & (quality_data < 80)).sum()
        fair = ((quality_data >= 40) & (quality_data < 60)).sum()
        poor = (quality_data < 40).sum()
        
        labels = ['Excellent (≥80%)', 'Good (60-79%)', 'Fair (40-59%)', 'Poor (<40%)']
        values = [excellent, good, fair, poor]
        colors = ['#2ca02c', '#ff7f0e', '#ffcc00', '#d62728']
        
        fig_pie = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            marker_colors=colors,
            textinfo='label+percent',
            textposition='outside'
        )])
        
        fig_pie.update_layout(
            title="Quality Distribution",
            showlegend=True
        )
        
        st.plotly_chart(fig_pie, use_container_width=True)

# Tab 5: Comparison Analysis
with tab5:
    st.subheader("Comparison Analysis")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Time-based comparison
        st.subheader("📅 Time-based Comparison")
        
        # Split data into time periods for comparison
        if len(df_filtered) > 100:
            mid_point = len(df_filtered) // 2
            first_half = df_filtered.iloc[:mid_point]
            second_half = df_filtered.iloc[mid_point:]
            
            col_comp1, col_comp2 = st.columns(2)
            
            with col_comp1:
                st.markdown("**First Half Statistics**")
                st.metric("Avg Distance", f"{first_half['distance'].mean():.2f} mm")
                st.metric("Avg Quality", f"{first_half['quality'].mean():.1f}%")
                st.metric("Measurements", len(first_half))
            
            with col_comp2:
                st.markdown("**Second Half Statistics**")
                st.metric("Avg Distance", f"{second_half['distance'].mean():.2f} mm")
                st.metric("Avg Quality", f"{second_half['quality'].mean():.1f}%")
                st.metric("Measurements", len(second_half))
            
            # Comparison chart
            fig_comp = go.Figure()
            
            fig_comp.add_trace(go.Scatter(
                x=first_half['datetime'],
                y=first_half['distance'],
                mode='lines',
                name='First Half',
                line=dict(color='blue')
            ))
            
            fig_comp.add_trace(go.Scatter(
                x=second_half['datetime'],
                y=second_half['distance'],
                mode='lines',
                name='Second Half',
                line=dict(color='red')
            ))
            
            fig_comp.update_layout(
                title="Distance Comparison: First Half vs Second Half",
                xaxis_title="Time",
                yaxis_title="Distance (mm)"
            )
            
            st.plotly_chart(fig_comp, use_container_width=True)
        
        else:
            st.info("Need more data points for meaningful comparison analysis")
        
        # Parameter relationships
        st.subheader("📊 Parameter Relationships")
        
        # Distance vs Quality scatter plot
        fig_scatter = go.Figure()
        
        # Color by amplitude
        fig_scatter.add_trace(go.Scatter(
            x=df_filtered['distance'],
            y=df_filtered['quality'],
            mode='markers',
            marker=dict(
                size=8,
                color=df_filtered['amplitude'],
                colorscale='viridis',
                showscale=True,
                colorbar=dict(title="Amplitude")
            ),
            text=[f"Time: {t}<br>Temp: {temp:.1f}°C" 
                  for t, temp in zip(df_filtered['datetime'], df_filtered['temperature'])],
            name='Measurements'
        ))
        
        fig_scatter.update_layout(
            title="Distance vs Quality (colored by Amplitude)",
            xaxis_title="Distance (mm)",
            yaxis_title="Quality (%)"
        )
        
        st.plotly_chart(fig_scatter, use_container_width=True)

# Export chart functionality
st.markdown("---")
st.subheader("💾 Export Charts")

col_export1, col_export2 = st.columns(2)

with col_export1:
    chart_format = st.selectbox(
        "Export Format",
        options=['PNG', 'PDF', 'SVG', 'HTML'],
        index=0
    )

with col_export2:
    if st.button("📸 Export Current Charts"):
        st.info("Chart export functionality would be implemented here")
        # In a real implementation, you would generate and download the charts

# Data validation results
validation_results = data_processor.validate_data_quality()

if not validation_results['valid']:
    st.warning("⚠️ Data Quality Issues Detected")
    with st.expander("View Data Quality Issues"):
        for issue in validation_results['issues']:
            st.warning(f"• {issue}")
