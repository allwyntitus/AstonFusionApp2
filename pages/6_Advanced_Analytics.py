import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime
from advanced_analytics import AdvancedAnalytics

st.set_page_config(page_title="Advanced Analytics", page_icon="🔬")

st.title("🔬 Advanced Analytics")
st.markdown("### In-depth data analysis and insights")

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

if 'scan_data' not in st.session_state:
    st.session_state.scan_data = []

device_manager = st.session_state.device_manager
data_processor = st.session_state.data_processor
config_manager = st.session_state.config_manager

# Initialize advanced analytics
if 'advanced_analytics' not in st.session_state:
    st.session_state.advanced_analytics = AdvancedAnalytics()

analytics = st.session_state.advanced_analytics

# Check if there's data to analyze
if not st.session_state.scan_data:
    st.info("📊 No measurement data available for analysis.")
    st.markdown("Start a scan to collect data for advanced analytics.")
    st.page_link("pages/3_Scan_Control.py", label="Go to Scan Control", icon="🔍")
    
    # Show capabilities
    with st.expander("🔬 Advanced Analytics Features"):
        st.markdown("""
        **Statistical Analysis:**
        - Advanced descriptive statistics (skewness, kurtosis, distribution tests)
        - Normality testing and distribution analysis
        - Confidence intervals and hypothesis testing
        
        **Anomaly Detection:**
        - Z-score based outlier detection
        - IQR (Interquartile Range) method
        - Modified Z-score for robust detection
        
        **Trend Analysis:**
        - Linear and polynomial trend fitting
        - Peak and valley detection
        - Moving averages and smoothing
        
        **Correlation Analysis:**
        - Parameter correlation matrix
        - Strongest correlation identification
        
        **Clustering Analysis:**
        - K-means clustering of measurement patterns
        - Cluster characterization and insights
        - Silhouette score evaluation
        
        **Frequency Analysis:**
        - FFT-based spectral analysis
        - Dominant frequency identification
        - Periodicity detection
        
        **Data Quality Assessment:**
        - Completeness and consistency metrics
        - Quality scoring and grading
        - Data integrity validation
        """)
    st.stop()

# Get the data
df = data_processor.get_dataframe()
if df is None or df.empty:
    st.error("❌ Error processing measurement data")
    st.stop()

# Sidebar controls
with st.sidebar:
    st.header("🔬 Analytics Controls")
    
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
            df_filtered = df[
                (df['datetime'].dt.date >= start_date) & 
                (df['datetime'].dt.date <= end_date)
            ]
        else:
            df_filtered = df
    else:
        df_filtered = df
    
    # Sample size for performance
    max_samples = st.number_input(
        "Max Samples for Analysis",
        min_value=100,
        max_value=len(df_filtered),
        value=min(5000, len(df_filtered)),
        help="Limit samples for better performance"
    )
    
    if len(df_filtered) > max_samples:
        df_filtered = df_filtered.sample(n=max_samples, random_state=42).sort_values('timestamp')
    
    # Analysis parameters
    st.subheader("Analysis Parameters")
    
    primary_column = st.selectbox(
        "Primary Analysis Column",
        options=['distance', 'amplitude', 'quality', 'temperature'],
        index=0,
        help="Main column for detailed analysis"
    )
    
    confidence_level = st.slider(
        "Confidence Level",
        min_value=0.90,
        max_value=0.99,
        value=0.95,
        step=0.01,
        format="%.2f",
        help="Confidence level for statistical tests"
    )

# Main analytics tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Advanced Statistics", 
    "🚨 Anomaly Detection", 
    "📈 Trend Analysis", 
    "🔗 Correlation Analysis", 
    "📦 Clustering", 
    "📋 Quality Report"
])

# Tab 1: Advanced Statistics
with tab1:
    st.subheader("Advanced Statistical Analysis")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Calculate advanced statistics
        with st.spinner("Calculating advanced statistics..."):
            advanced_stats = analytics.calculate_advanced_statistics(df_filtered)
        
        if advanced_stats:
            col_stat1, col_stat2 = st.columns(2)
            
            # Statistics for primary column
            if primary_column in advanced_stats:
                stats_data = advanced_stats[primary_column]
                
                with col_stat1:
                    st.subheader(f"{primary_column.title()} - Basic Statistics")
                    
                    basic = stats_data['basic_stats']
                    
                    # Create metrics
                    col_m1, col_m2, col_m3 = st.columns(3)
                    with col_m1:
                        st.metric("Mean", f"{basic['mean']:.3f}")
                        st.metric("Median", f"{basic['median']:.3f}")
                        st.metric("Mode", f"{basic['mode']:.3f}")
                    
                    with col_m2:
                        st.metric("Std Dev", f"{basic['std']:.3f}")
                        st.metric("Variance", f"{basic['var']:.3f}")
                        st.metric("Range", f"{basic['range']:.3f}")
                    
                    with col_m3:
                        st.metric("Q1 (25%)", f"{basic['q25']:.3f}")
                        st.metric("Q3 (75%)", f"{basic['q75']:.3f}")
                        st.metric("IQR", f"{basic['iqr']:.3f}")
                
                with col_stat2:
                    st.subheader(f"{primary_column.title()} - Distribution Analysis")
                    
                    dist = stats_data['distribution_stats']
                    norm = stats_data['normality_test']
                    
                    # Distribution metrics
                    st.metric("Skewness", f"{dist['skewness']:.3f}")
                    if abs(dist['skewness']) < 0.5:
                        st.success("📊 Approximately symmetric distribution")
                    elif dist['skewness'] > 0:
                        st.info("📈 Positively skewed (right tail)")
                    else:
                        st.info("📉 Negatively skewed (left tail)")
                    
                    st.metric("Kurtosis", f"{dist['kurtosis']:.3f}")
                    if abs(dist['kurtosis']) < 0.5:
                        st.success("📊 Normal kurtosis (mesokurtic)")
                    elif dist['kurtosis'] > 0:
                        st.info("🔺 Heavy tails (leptokurtic)")
                    else:
                        st.info("📊 Light tails (platykurtic)")
                    
                    st.metric("Coefficient of Variation", f"{dist['cv']:.3f}")
                    
                    # Normality test
                    st.subheader("Normality Test")
                    if norm['is_normal']:
                        st.success(f"✅ Data appears normally distributed (p={norm['shapiro_p_value']:.4f})")
                    else:
                        st.warning(f"⚠️ Data may not be normally distributed (p={norm['shapiro_p_value']:.4f})")
            
            # Distribution comparison chart
            st.subheader("Distribution Comparison")
            
            fig_dist = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Distance Distribution', 'Amplitude Distribution', 
                               'Quality Distribution', 'Temperature Distribution')
            )
            
            positions = [(1,1), (1,2), (2,1), (2,2)]
            columns = ['distance', 'amplitude', 'quality', 'temperature']
            colors = ['blue', 'orange', 'green', 'red']
            
            for i, (col, color) in enumerate(zip(columns, colors)):
                if col in df_filtered.columns:
                    row, col_pos = positions[i]
                    fig_dist.add_trace(
                        go.Histogram(
                            x=df_filtered[col],
                            nbinsx=30,
                            name=col.title(),
                            marker_color=color,
                            opacity=0.7
                        ),
                        row=row, col=col_pos
                    )
            
            fig_dist.update_layout(
                height=600,
                showlegend=False,
                title_text="Parameter Distributions"
            )
            
            st.plotly_chart(fig_dist, use_container_width=True)

# Tab 2: Anomaly Detection
with tab2:
    st.subheader("Anomaly Detection Analysis")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Anomaly detection controls
        col_anom1, col_anom2 = st.columns(2)
        
        with col_anom1:
            anomaly_method = st.selectbox(
                "Detection Method",
                options=['z_score', 'iqr', 'modified_z_score'],
                format_func=lambda x: {
                    'z_score': 'Z-Score Method',
                    'iqr': 'Interquartile Range',
                    'modified_z_score': 'Modified Z-Score'
                }[x]
            )
        
        with col_anom2:
            show_all_methods = st.checkbox("Compare All Methods", value=False)
        
        # Perform anomaly detection
        with st.spinner("Detecting anomalies..."):
            anomalies = analytics.detect_anomalies(df_filtered, primary_column)
        
        if anomalies:
            if show_all_methods:
                # Show all methods comparison
                st.subheader("Anomaly Detection Comparison")
                
                col_comp1, col_comp2, col_comp3 = st.columns(3)
                
                with col_comp1:
                    z_data = anomalies.get('z_score', {})
                    st.metric("Z-Score Method", z_data.get('count', 0))
                    if z_data.get('count', 0) > 0:
                        st.caption(f"{z_data.get('count', 0)/len(df_filtered)*100:.1f}% of data")
                
                with col_comp2:
                    iqr_data = anomalies.get('iqr', {})
                    st.metric("IQR Method", iqr_data.get('count', 0))
                    if iqr_data.get('count', 0) > 0:
                        st.caption(f"{iqr_data.get('count', 0)/len(df_filtered)*100:.1f}% of data")
                
                with col_comp3:
                    mod_z_data = anomalies.get('modified_z_score', {})
                    st.metric("Modified Z-Score", mod_z_data.get('count', 0))
                    if mod_z_data.get('count', 0) > 0:
                        st.caption(f"{mod_z_data.get('count', 0)/len(df_filtered)*100:.1f}% of data")
            
            # Show selected method details
            if anomaly_method in anomalies:
                method_data = anomalies[anomaly_method]
                
                st.subheader(f"Detected Anomalies - {method_data['method']}")
                
                col_detail1, col_detail2 = st.columns(2)
                
                with col_detail1:
                    st.metric("Total Anomalies", method_data['count'])
                    st.metric("Percentage", f"{method_data['count']/len(df_filtered)*100:.2f}%")
                
                with col_detail2:
                    if 'bounds' in method_data:
                        st.metric("Lower Bound", f"{method_data['bounds']['lower']:.3f}")
                        st.metric("Upper Bound", f"{method_data['bounds']['upper']:.3f}")
                
                # Visualization
                fig_anom = go.Figure()
                
                # Plot all data points
                fig_anom.add_trace(go.Scatter(
                    x=df_filtered['datetime'],
                    y=df_filtered[primary_column],
                    mode='markers',
                    name='Normal Data',
                    marker=dict(color='blue', size=4, opacity=0.6)
                ))
                
                # Highlight anomalies
                if method_data['indices']:
                    anomaly_data = df_filtered.iloc[method_data['indices']]
                    fig_anom.add_trace(go.Scatter(
                        x=anomaly_data['datetime'],
                        y=anomaly_data[primary_column],
                        mode='markers',
                        name='Anomalies',
                        marker=dict(color='red', size=8, symbol='x')
                    ))
                
                # Add bounds if available
                if 'bounds' in method_data:
                    fig_anom.add_hline(
                        y=method_data['bounds']['upper'],
                        line_dash="dash",
                        line_color="red",
                        annotation_text="Upper Bound"
                    )
                    fig_anom.add_hline(
                        y=method_data['bounds']['lower'],
                        line_dash="dash",
                        line_color="red",
                        annotation_text="Lower Bound"
                    )
                
                fig_anom.update_layout(
                    title=f"{primary_column.title()} - Anomaly Detection ({method_data['method']})",
                    xaxis_title="Time",
                    yaxis_title=primary_column.title(),
                    height=500
                )
                
                st.plotly_chart(fig_anom, use_container_width=True)
                
                # Show anomaly details
                if method_data['indices'] and st.checkbox("Show Anomaly Details"):
                    anomaly_details = df_filtered.iloc[method_data['indices']][
                        ['datetime', primary_column, 'quality']
                    ].copy()
                    anomaly_details['anomaly_value'] = method_data['values']
                    st.dataframe(anomaly_details, use_container_width=True)

# Tab 3: Trend Analysis
with tab3:
    st.subheader("Trend Analysis")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Perform trend analysis
        with st.spinner("Analyzing trends..."):
            trend_analysis = analytics.perform_trend_analysis(df_filtered, primary_column)
        
        if trend_analysis:
            # Linear trend summary
            linear_trend = trend_analysis['linear_trend']
            
            col_trend1, col_trend2, col_trend3 = st.columns(3)
            
            with col_trend1:
                st.metric("Trend Direction", linear_trend['trend_direction'].title())
                if linear_trend['trend_direction'] == 'increasing':
                    st.success("📈 Increasing trend detected")
                elif linear_trend['trend_direction'] == 'decreasing':
                    st.error("📉 Decreasing trend detected")
                else:
                    st.info("➡️ Stable trend")
            
            with col_trend2:
                st.metric("Slope", f"{linear_trend['slope']:.6f}")
                st.metric("R² Score", f"{linear_trend['r_squared']:.4f}")
            
            with col_trend3:
                st.metric("Statistical Significance", linear_trend['significance'])
                if linear_trend['significance'] == 'significant':
                    st.success("✅ Statistically significant")
                else:
                    st.warning("⚠️ Not statistically significant")
            
            # Trend visualization
            fig_trend = go.Figure()
            
            # Original data
            fig_trend.add_trace(go.Scatter(
                x=df_filtered['datetime'],
                y=df_filtered[primary_column],
                mode='lines',
                name='Original Data',
                line=dict(color='lightblue', width=1),
                opacity=0.7
            ))
            
            # Linear trend line
            x_numeric = np.arange(len(df_filtered))
            trend_line = linear_trend['slope'] * x_numeric + linear_trend['intercept']
            
            fig_trend.add_trace(go.Scatter(
                x=df_filtered['datetime'],
                y=trend_line,
                mode='lines',
                name=f'Linear Trend (R²={linear_trend["r_squared"]:.3f})',
                line=dict(color='red', width=3)
            ))
            
            # Smoothed data
            if 'smoothed_data' in trend_analysis:
                fig_trend.add_trace(go.Scatter(
                    x=df_filtered['datetime'],
                    y=trend_analysis['smoothed_data']['values'],
                    mode='lines',
                    name='Smoothed Trend',
                    line=dict(color='green', width=2)
                ))
            
            # Mark peaks and valleys
            if 'peaks_and_valleys' in trend_analysis:
                peaks_data = trend_analysis['peaks_and_valleys']['peaks']
                if peaks_data['indices']:
                    peak_times = df_filtered.iloc[peaks_data['indices']]['datetime']
                    fig_trend.add_trace(go.Scatter(
                        x=peak_times,
                        y=peaks_data['values'],
                        mode='markers',
                        name=f'Peaks ({len(peaks_data["indices"])})',
                        marker=dict(color='orange', size=8, symbol='triangle-up')
                    ))
                
                valleys_data = trend_analysis['peaks_and_valleys']['valleys']
                if valleys_data['indices']:
                    valley_times = df_filtered.iloc[valleys_data['indices']]['datetime']
                    fig_trend.add_trace(go.Scatter(
                        x=valley_times,
                        y=valleys_data['values'],
                        mode='markers',
                        name=f'Valleys ({len(valleys_data["indices"])})',
                        marker=dict(color='purple', size=8, symbol='triangle-down')
                    ))
            
            fig_trend.update_layout(
                title=f"{primary_column.title()} - Trend Analysis",
                xaxis_title="Time",
                yaxis_title=primary_column.title(),
                height=600
            )
            
            st.plotly_chart(fig_trend, use_container_width=True)
            
            # Polynomial trend comparison
            st.subheader("Polynomial Trend Comparison")
            
            poly_trends = trend_analysis.get('polynomial_trends', {})
            col_poly1, col_poly2 = st.columns(2)
            
            with col_poly1:
                if 'quadratic' in poly_trends:
                    quad_r2 = poly_trends['quadratic']['r_squared']
                    st.metric("Quadratic R²", f"{quad_r2:.4f}")
                    if quad_r2 > linear_trend['r_squared']:
                        st.success("Better fit than linear")
                    else:
                        st.info("Linear fit is better")
            
            with col_poly2:
                if 'cubic' in poly_trends:
                    cubic_r2 = poly_trends['cubic']['r_squared']
                    st.metric("Cubic R²", f"{cubic_r2:.4f}")
                    if cubic_r2 > linear_trend['r_squared']:
                        st.success("Better fit than linear")
                    else:
                        st.info("Linear fit is better")

# Tab 4: Correlation Analysis
with tab4:
    st.subheader("Correlation Analysis")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Perform correlation analysis
        with st.spinner("Calculating correlations..."):
            correlation_analysis = analytics.perform_correlation_analysis(df_filtered)
        
        if correlation_analysis:
            # Correlation summary
            summary = correlation_analysis['summary']
            
            col_corr1, col_corr2, col_corr3 = st.columns(3)
            
            with col_corr1:
                st.metric("Total Parameter Pairs", summary['total_pairs'])
            
            with col_corr2:
                st.metric("Strong Correlations", summary['strong_correlations'])
                if summary['strong_correlations'] > 0:
                    st.success("Strong relationships found")
            
            with col_corr3:
                st.metric("Moderate Correlations", summary['moderate_correlations'])
            
            # Correlation matrix heatmap
            st.subheader("Correlation Matrix")
            
            corr_matrix = pd.DataFrame(correlation_analysis['correlation_matrix'])
            
            fig_corr = go.Figure(data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns,
                y=corr_matrix.columns,
                colorscale='RdBu',
                zmid=0,
                text=corr_matrix.round(3).values,
                texttemplate="%{text}",
                textfont={"size": 12},
                colorbar=dict(title="Correlation Coefficient")
            ))
            
            fig_corr.update_layout(
                title="Parameter Correlation Matrix",
                width=600,
                height=600
            )
            
            st.plotly_chart(fig_corr, use_container_width=True)
            
            # Strongest correlations
            st.subheader("Strongest Correlations")
            
            strongest_corrs = correlation_analysis['strongest_correlations']
            for i, corr in enumerate(strongest_corrs):
                with st.expander(f"#{i+1}: {corr['var1']} ↔ {corr['var2']} (r = {corr['correlation']:.3f})"):
                    col_corr_detail1, col_corr_detail2 = st.columns(2)
                    
                    with col_corr_detail1:
                        st.metric("Correlation Strength", corr['strength'].replace('_', ' ').title())
                        st.metric("Direction", corr['direction'].title())
                    
                    with col_corr_detail2:
                        st.metric("Correlation Value", f"{corr['correlation']:.4f}")
                        
                        # Interpretation
                        abs_corr = abs(corr['correlation'])
                        if abs_corr >= 0.8:
                            st.success("🔗 Very strong relationship")
                        elif abs_corr >= 0.6:
                            st.success("🔗 Strong relationship")
                        elif abs_corr >= 0.4:
                            st.info("🔗 Moderate relationship")
                        else:
                            st.warning("🔗 Weak relationship")
                    
                    # Scatter plot for this correlation
                    fig_scatter = go.Figure()
                    fig_scatter.add_trace(go.Scatter(
                        x=df_filtered[corr['var1']],
                        y=df_filtered[corr['var2']],
                        mode='markers',
                        marker=dict(size=6, opacity=0.6),
                        name=f"{corr['var1']} vs {corr['var2']}"
                    ))
                    
                    # Add trend line
                    z = np.polyfit(df_filtered[corr['var1']], df_filtered[corr['var2']], 1)
                    p = np.poly1d(z)
                    x_trend = np.linspace(df_filtered[corr['var1']].min(), df_filtered[corr['var1']].max(), 100)
                    
                    fig_scatter.add_trace(go.Scatter(
                        x=x_trend,
                        y=p(x_trend),
                        mode='lines',
                        name='Trend Line',
                        line=dict(color='red', width=2)
                    ))
                    
                    fig_scatter.update_layout(
                        title=f"{corr['var1'].title()} vs {corr['var2'].title()}",
                        xaxis_title=corr['var1'].title(),
                        yaxis_title=corr['var2'].title(),
                        height=400
                    )
                    
                    st.plotly_chart(fig_scatter, use_container_width=True)

# Tab 5: Clustering Analysis
with tab5:
    st.subheader("Clustering Analysis")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Clustering controls
        col_clust1, col_clust2 = st.columns(2)
        
        with col_clust1:
            n_clusters = st.number_input(
                "Number of Clusters",
                min_value=2,
                max_value=10,
                value=3,
                help="Number of clusters for K-means analysis"
            )
        
        with col_clust2:
            if st.button("🔍 Run Clustering Analysis"):
                st.session_state.run_clustering = True
        
        if st.session_state.get('run_clustering', False):
            # Perform clustering analysis
            with st.spinner("Performing clustering analysis..."):
                clustering_results = analytics.perform_clustering_analysis(df_filtered, n_clusters)
            
            if clustering_results:
                # Clustering summary
                col_clust_sum1, col_clust_sum2, col_clust_sum3 = st.columns(3)
                
                with col_clust_sum1:
                    st.metric("Number of Clusters", clustering_results['n_clusters'])
                
                with col_clust_sum2:
                    if clustering_results['silhouette_score']:
                        st.metric("Silhouette Score", f"{clustering_results['silhouette_score']:.3f}")
                        score = clustering_results['silhouette_score']
                        if score > 0.7:
                            st.success("Excellent clustering")
                        elif score > 0.5:
                            st.success("Good clustering")
                        elif score > 0.3:
                            st.warning("Fair clustering")
                        else:
                            st.error("Poor clustering")
                
                with col_clust_sum3:
                    st.metric("Inertia", f"{clustering_results['inertia']:.2f}")
                
                # Cluster statistics
                st.subheader("Cluster Statistics")
                
                cluster_stats = clustering_results['cluster_statistics']
                for cluster_id, stats in cluster_stats.items():
                    with st.expander(f"Cluster {cluster_id.split('_')[1]} ({stats['size']} points, {stats['percentage']:.1f}%)"):
                        
                        # Show cluster characteristics
                        if 'distance' in stats['statistics']:
                            col_clust_stat1, col_clust_stat2 = st.columns(2)
                            
                            with col_clust_stat1:
                                dist_stats = stats['statistics']['distance']
                                st.metric("Avg Distance", f"{dist_stats['mean']:.2f} mm")
                                st.metric("Distance Range", f"{dist_stats['max'] - dist_stats['min']:.2f} mm")
                            
                            with col_clust_stat2:
                                if 'quality' in stats['statistics']:
                                    qual_stats = stats['statistics']['quality']
                                    st.metric("Avg Quality", f"{qual_stats['mean']:.1f}%")
                                    st.metric("Quality Range", f"{qual_stats['max'] - qual_stats['min']:.1f}%")
                
                # Visualization
                st.subheader("Cluster Visualization")
                
                # 2D scatter plot of clusters
                fig_clusters = go.Figure()
                
                cluster_labels = clustering_results['cluster_labels']
                colors = px.colors.qualitative.Set1
                
                for i in range(n_clusters):
                    cluster_data = df_filtered[np.array(cluster_labels) == i]
                    
                    fig_clusters.add_trace(go.Scatter(
                        x=cluster_data['distance'],
                        y=cluster_data['quality'],
                        mode='markers',
                        name=f'Cluster {i}',
                        marker=dict(
                            color=colors[i % len(colors)],
                            size=8,
                            opacity=0.7
                        ),
                        text=[f"Time: {t}<br>Amplitude: {a:.1f}<br>Temp: {temp:.1f}°C" 
                              for t, a, temp in zip(cluster_data['datetime'], 
                                                   cluster_data['amplitude'], 
                                                   cluster_data['temperature'])]
                    ))
                
                fig_clusters.update_layout(
                    title="Measurement Clusters (Distance vs Quality)",
                    xaxis_title="Distance (mm)",
                    yaxis_title="Quality (%)",
                    height=500
                )
                
                st.plotly_chart(fig_clusters, use_container_width=True)
                
                # Time series with cluster colors
                fig_time_clusters = go.Figure()
                
                for i in range(n_clusters):
                    cluster_data = df_filtered[np.array(cluster_labels) == i]
                    
                    fig_time_clusters.add_trace(go.Scatter(
                        x=cluster_data['datetime'],
                        y=cluster_data[primary_column],
                        mode='markers',
                        name=f'Cluster {i}',
                        marker=dict(
                            color=colors[i % len(colors)],
                            size=6,
                            opacity=0.8
                        )
                    ))
                
                fig_time_clusters.update_layout(
                    title=f"{primary_column.title()} Over Time (Colored by Cluster)",
                    xaxis_title="Time",
                    yaxis_title=primary_column.title(),
                    height=400
                )
                
                st.plotly_chart(fig_time_clusters, use_container_width=True)

# Tab 6: Quality Report
with tab6:
    st.subheader("Data Quality Assessment Report")
    
    if len(df_filtered) == 0:
        st.warning("No data available for the selected filters")
    else:
        # Generate quality report
        with st.spinner("Generating quality report..."):
            quality_report = analytics.generate_data_quality_report(df_filtered)
        
        if quality_report:
            # Overall quality score
            overall_quality = quality_report['overall_quality']
            
            st.subheader("📊 Overall Quality Score")
            
            col_qual1, col_qual2, col_qual3 = st.columns(3)
            
            with col_qual1:
                st.metric("Combined Score", f"{overall_quality['combined_score']:.1f}/100")
                
                grade = overall_quality['quality_grade']
                if grade in ['A+', 'A']:
                    st.success(f"🌟 Grade: {grade}")
                elif grade in ['B+', 'B']:
                    st.success(f"✅ Grade: {grade}")
                elif grade in ['C+', 'C']:
                    st.warning(f"⚠️ Grade: {grade}")
                else:
                    st.error(f"❌ Grade: {grade}")
            
            with col_qual2:
                st.metric("Completeness", f"{overall_quality['completeness_score']:.1f}%")
                if overall_quality['completeness_score'] >= 95:
                    st.success("🟢 Excellent")
                elif overall_quality['completeness_score'] >= 80:
                    st.warning("🟡 Good")
                else:
                    st.error("🔴 Needs improvement")
            
            with col_qual3:
                st.metric("Consistency", f"{overall_quality['consistency_score']:.1f}%")
                if overall_quality['consistency_score'] >= 95:
                    st.success("🟢 Excellent")
                elif overall_quality['consistency_score'] >= 80:
                    st.warning("🟡 Good")
                else:
                    st.error("🔴 Needs improvement")
            
            # Detailed completeness analysis
            st.subheader("📋 Data Completeness Analysis")
            
            completeness_data = []
            for col, metrics in quality_report['completeness'].items():
                completeness_data.append({
                    'Column': col,
                    'Missing Count': metrics['missing_count'],
                    'Missing %': f"{metrics['missing_percentage']:.2f}%",
                    'Completeness Score': f"{metrics['completeness_score']:.1f}%"
                })
            
            completeness_df = pd.DataFrame(completeness_data)
            st.dataframe(completeness_df, use_container_width=True)
            
            # Consistency analysis
            if quality_report['consistency']:
                st.subheader("🔍 Data Consistency Analysis")
                
                consistency_data = []
                for col, metrics in quality_report['consistency'].items():
                    consistency_data.append({
                        'Column': col,
                        'Outlier Count': metrics['outlier_count'],
                        'Outlier %': f"{metrics['outlier_percentage']:.2f}%",
                        'Consistency Score': f"{metrics['consistency_score']:.1f}%"
                    })
                
                consistency_df = pd.DataFrame(consistency_data)
                st.dataframe(consistency_df, use_container_width=True)
            
            # Quality recommendations
            st.subheader("💡 Quality Improvement Recommendations")
            
            recommendations = []
            
            # Check completeness issues
            for col, metrics in quality_report['completeness'].items():
                if metrics['missing_percentage'] > 5:
                    recommendations.append(f"🔶 **{col}**: {metrics['missing_percentage']:.1f}% missing data - consider data imputation or sensor calibration")
            
            # Check consistency issues
            for col, metrics in quality_report.get('consistency', {}).items():
                if metrics['outlier_percentage'] > 10:
                    recommendations.append(f"🔶 **{col}**: {metrics['outlier_percentage']:.1f}% outliers detected - review measurement conditions")
            
            # General recommendations
            if overall_quality['combined_score'] < 80:
                recommendations.append("📈 **Overall**: Consider implementing more rigorous data validation and cleaning procedures")
            
            if overall_quality['completeness_score'] < 90:
                recommendations.append("🔧 **Completeness**: Check sensor connectivity and data transmission reliability")
            
            if overall_quality['consistency_score'] < 90:
                recommendations.append("⚖️ **Consistency**: Review environmental conditions and sensor calibration status")
            
            if recommendations:
                for rec in recommendations:
                    st.markdown(rec)
            else:
                st.success("✅ **Excellent data quality!** No significant issues detected.")
            
            # Export quality report
            st.subheader("📤 Export Quality Report")
            
            if st.button("📋 Generate Quality Report Summary"):
                report_summary = {
                    'timestamp': datetime.now().isoformat(),
                    'data_points_analyzed': len(df_filtered),
                    'overall_quality': overall_quality,
                    'completeness_analysis': quality_report['completeness'],
                    'consistency_analysis': quality_report.get('consistency', {}),
                    'recommendations': recommendations
                }
                
                import json
                report_json = json.dumps(report_summary, indent=2)
                
                st.download_button(
                    label="💾 Download Quality Report",
                    data=report_json,
                    file_name=f"quality_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )

# Analytics summary sidebar
with st.sidebar:
    st.divider()
    st.subheader("📈 Analysis Summary")
    
    if len(df_filtered) > 0:
        st.metric("Data Points Analyzed", len(df_filtered))
        st.metric("Time Range", f"{(df_filtered['datetime'].max() - df_filtered['datetime'].min()).total_seconds():.0f}s")
        
        # Quick quality indicators
        avg_quality = df_filtered['quality'].mean()
        if avg_quality >= 80:
            st.success(f"🟢 Quality: {avg_quality:.1f}%")
        elif avg_quality >= 60:
            st.warning(f"🟡 Quality: {avg_quality:.1f}%")
        else:
            st.error(f"🔴 Quality: {avg_quality:.1f}%")
    
    st.divider()
    
    if st.button("🔄 Refresh Analysis"):
        # Clear cached analysis results
        if 'run_clustering' in st.session_state:
            del st.session_state.run_clustering
        st.rerun()