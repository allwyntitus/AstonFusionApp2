import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from scipy import stats
from scipy.signal import savgol_filter, find_peaks
from typing import Dict, List, Any, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

class AdvancedAnalytics:
    def __init__(self):
        self.scaler = StandardScaler()
        
    def calculate_advanced_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate advanced statistical metrics"""
        if df.empty:
            return {}
        
        stats_dict = {}
        numeric_columns = ['distance', 'amplitude', 'quality', 'temperature']
        
        for col in numeric_columns:
            if col in df.columns:
                series = df[col].dropna()
                if not series.empty:
                    stats_dict[col] = {
                        'basic_stats': {
                            'count': len(series),
                            'mean': float(series.mean()),
                            'median': float(series.median()),
                            'mode': float(series.mode().iloc[0] if len(series.mode()) > 0 else series.median()),
                            'std': float(series.std()),
                            'var': float(series.var()),
                            'min': float(series.min()),
                            'max': float(series.max()),
                            'range': float(series.max() - series.min()),
                            'q25': float(series.quantile(0.25)),
                            'q75': float(series.quantile(0.75)),
                            'iqr': float(series.quantile(0.75) - series.quantile(0.25))
                        },
                        'distribution_stats': {
                            'skewness': float(stats.skew(series)),
                            'kurtosis': float(stats.kurtosis(series)),
                            'cv': float(series.std() / series.mean() if series.mean() != 0 else 0)
                        },
                        'normality_test': {
                            'shapiro_p_value': float(stats.shapiro(series.sample(min(5000, len(series))).values)[1]),
                            'is_normal': stats.shapiro(series.sample(min(5000, len(series))).values)[1] > 0.05
                        }
                    }
        
        return stats_dict
    
    def detect_anomalies(self, df: pd.DataFrame, column: str = 'distance', method: str = 'isolation_forest') -> Dict[str, Any]:
        """Detect anomalies using various methods"""
        if df.empty or column not in df.columns:
            return {}
        
        series = df[column].dropna()
        if len(series) < 10:
            return {}
        
        anomalies = {}
        
        # Z-score method
        z_scores = np.abs(stats.zscore(series.values))
        z_threshold = 3.0
        z_anomaly_mask = z_scores > z_threshold
        z_anomaly_indices = series.index[z_anomaly_mask]
        z_anomalies = df.loc[z_anomaly_indices].copy()
        anomalies['z_score'] = {
            'method': 'Z-Score (threshold: 3.0)',
            'count': len(z_anomalies),
            'indices': z_anomaly_indices.tolist(),
            'values': z_anomalies[column].tolist()
        }
        
        # IQR method
        q1, q3 = series.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        iqr_anomaly_mask = (series < lower_bound) | (series > upper_bound)
        iqr_anomaly_indices = series.index[iqr_anomaly_mask]
        iqr_anomalies = df.loc[iqr_anomaly_indices].copy()
        anomalies['iqr'] = {
            'method': 'Interquartile Range (1.5 * IQR)',
            'count': len(iqr_anomalies),
            'indices': iqr_anomaly_indices.tolist(),
            'values': iqr_anomalies[column].tolist(),
            'bounds': {'lower': float(lower_bound), 'upper': float(upper_bound)}
        }
        
        # Modified Z-score (using median)
        median = series.median()
        mad = np.median(np.abs(series - median))
        if mad != 0:
            modified_z_scores = 0.6745 * (series - median) / mad
        else:
            modified_z_scores = pd.Series(np.zeros(len(series)), index=series.index)
        mod_z_threshold = 3.5
        mod_z_anomaly_mask = np.abs(modified_z_scores) > mod_z_threshold
        mod_z_anomaly_indices = series.index[mod_z_anomaly_mask]
        mod_z_anomalies = df.loc[mod_z_anomaly_indices].copy()
        anomalies['modified_z_score'] = {
            'method': 'Modified Z-Score (threshold: 3.5)',
            'count': len(mod_z_anomalies),
            'indices': mod_z_anomaly_indices.tolist(),
            'values': mod_z_anomalies[column].tolist()
        }
        
        return anomalies
    
    def perform_trend_analysis(self, df: pd.DataFrame, column: str = 'distance') -> Dict[str, Any]:
        """Perform comprehensive trend analysis"""
        if df.empty or column not in df.columns:
            return {}
        
        # Prepare data
        series = df[column].dropna()
        if len(series) < 5:  # Need at least 5 points for meaningful analysis
            return {}
        
        x = np.arange(len(series))
        y = series.values
        
        # Linear trend
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        
        # Polynomial trends
        poly2_coef = np.polyfit(x, y.astype(float), 2)
        poly3_coef = np.polyfit(x, y.astype(float), 3)
        
        # Calculate R-squared for polynomials
        poly2_pred = np.polyval(poly2_coef, x)
        poly3_pred = np.polyval(poly3_coef, x)
        r2_poly2 = r2_score(y, poly2_pred)
        r2_poly3 = r2_score(y, poly3_pred)
        
        # Smoothed trend using Savitzky-Golay filter
        if len(y) > 5:
            window_length = min(len(y) // 4 * 2 + 1, 51)  # Odd number, max 51
            if window_length >= 5:
                smoothed = savgol_filter(y, window_length, 3)
            else:
                smoothed = y
        else:
            smoothed = y
        
        # Detect peaks and valleys
        y_array = np.array(y, dtype=float)
        peaks, peak_properties = find_peaks(y_array, height=np.percentile(y_array, 75))
        valleys, valley_properties = find_peaks(-y_array, height=-np.percentile(y_array, 25))
        
        # Calculate moving statistics
        window_size = max(len(y) // 10, 5)
        rolling_mean = pd.Series(y).rolling(window=window_size).mean()
        rolling_std = pd.Series(y).rolling(window=window_size).std()
        
        return {
            'linear_trend': {
                'slope': float(slope),
                'intercept': float(intercept),
                'r_squared': float(r_value**2),
                'p_value': float(p_value),
                'trend_direction': 'increasing' if slope > 0 else 'decreasing' if slope < 0 else 'stable',
                'significance': 'significant' if p_value < 0.05 else 'not_significant'
            },
            'polynomial_trends': {
                'quadratic': {
                    'coefficients': poly2_coef.tolist(),
                    'r_squared': float(r2_poly2)
                },
                'cubic': {
                    'coefficients': poly3_coef.tolist(),
                    'r_squared': float(r2_poly3)
                }
            },
            'smoothed_data': {
                'values': smoothed.tolist(),
                'method': 'Savitzky-Golay filter'
            },
            'peaks_and_valleys': {
                'peaks': {
                    'indices': peaks.tolist(),
                    'values': y_array[peaks].tolist(),
                    'count': len(peaks)
                },
                'valleys': {
                    'indices': valleys.tolist(),
                    'values': y_array[valleys].tolist(),
                    'count': len(valleys)
                }
            },
            'moving_statistics': {
                'rolling_mean': rolling_mean.tolist(),
                'rolling_std': rolling_std.tolist(),
                'window_size': window_size
            }
        }
    
    def perform_correlation_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform correlation analysis between different parameters"""
        if df.empty:
            return {}
        
        numeric_columns = ['distance', 'amplitude', 'quality', 'temperature']
        available_columns = [col for col in numeric_columns if col in df.columns]
        
        if len(available_columns) < 2:
            return {}
        
        correlation_data = df[available_columns].corr()
        
        # Find strongest correlations
        correlations = []
        for i, col1 in enumerate(available_columns):
            for j, col2 in enumerate(available_columns):
                if i < j:  # Avoid duplicates
                    corr_value = correlation_data.loc[col1, col2]
                    correlations.append({
                        'var1': col1,
                        'var2': col2,
                        'correlation': float(corr_value),
                        'strength': self._interpret_correlation(abs(corr_value)),
                        'direction': 'positive' if corr_value > 0 else 'negative'
                    })
        
        # Sort by absolute correlation strength
        correlations.sort(key=lambda x: abs(x['correlation']), reverse=True)
        
        return {
            'correlation_matrix': correlation_data.to_dict(),
            'strongest_correlations': correlations[:5],  # Top 5
            'summary': {
                'total_pairs': len(correlations),
                'strong_correlations': len([c for c in correlations if abs(c['correlation']) > 0.7]),
                'moderate_correlations': len([c for c in correlations if 0.3 < abs(c['correlation']) <= 0.7])
            }
        }
    
    def _interpret_correlation(self, corr_value: float) -> str:
        """Interpret correlation strength"""
        if corr_value >= 0.8:
            return 'very_strong'
        elif corr_value >= 0.6:
            return 'strong'
        elif corr_value >= 0.4:
            return 'moderate'
        elif corr_value >= 0.2:
            return 'weak'
        else:
            return 'very_weak'
    
    def perform_clustering_analysis(self, df: pd.DataFrame, n_clusters: int = 3) -> Dict[str, Any]:
        """Perform K-means clustering on measurement data"""
        if df.empty:
            return {}
        
        numeric_columns = ['distance', 'amplitude', 'quality', 'temperature']
        available_columns = [col for col in numeric_columns if col in df.columns]
        
        if len(available_columns) < 2:
            return {}
        
        # Prepare data
        data = df[available_columns].dropna()
        if len(data) < n_clusters:
            return {}
        
        # Standardize data
        scaled_data = self.scaler.fit_transform(data)
        
        # Perform K-means clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(scaled_data)
        
        # Calculate cluster statistics
        cluster_stats = {}
        for i in range(n_clusters):
            cluster_data = data[clusters == i]
            cluster_stats[f'cluster_{i}'] = {
                'size': len(cluster_data),
                'percentage': float(len(cluster_data) / len(data) * 100),
                'center': kmeans.cluster_centers_[i].tolist(),
                'statistics': cluster_data.describe().to_dict()
            }
        
        # Calculate silhouette score
        try:
            from sklearn.metrics import silhouette_score
            sil_score = silhouette_score(scaled_data, clusters)
        except:
            sil_score = None
        
        return {
            'n_clusters': n_clusters,
            'cluster_labels': clusters.tolist(),
            'cluster_centers': kmeans.cluster_centers_.tolist(),
            'cluster_statistics': cluster_stats,
            'silhouette_score': float(sil_score) if sil_score is not None else None,
            'inertia': float(kmeans.inertia_)
        }
    
    def perform_frequency_analysis(self, df: pd.DataFrame, column: str = 'distance') -> Dict[str, Any]:
        """Perform frequency domain analysis"""
        if df.empty or column not in df.columns:
            return {}
        
        series = df[column].dropna()
        if len(series) < 10:
            return {}
        
        # Calculate sampling rate (approximate)
        if 'timestamp' in df.columns:
            time_diffs = df['timestamp'].diff().dropna()
            sampling_rate = 1.0 / time_diffs.mean() if time_diffs.mean() > 0 else 1.0
        else:
            sampling_rate = 1.0
        
        # Perform FFT
        fft_values = np.fft.fft(series.values.astype(float))
        frequencies = np.fft.fftfreq(len(series), 1.0 / sampling_rate)
        
        # Get magnitude spectrum (positive frequencies only)
        n = len(frequencies)
        magnitude = np.abs(fft_values[:n//2])
        freq_positive = frequencies[:n//2]
        
        # Find dominant frequencies
        peak_indices = find_peaks(magnitude, height=np.max(magnitude) * 0.1)[0]
        dominant_frequencies = []
        for idx in peak_indices:
            if idx < len(freq_positive):
                dominant_frequencies.append({
                    'frequency': float(freq_positive[idx]),
                    'magnitude': float(magnitude[idx]),
                    'period': float(1.0 / freq_positive[idx]) if freq_positive[idx] != 0 else float('inf')
                })
        
        # Sort by magnitude
        dominant_frequencies.sort(key=lambda x: x['magnitude'], reverse=True)
        
        return {
            'sampling_rate': float(sampling_rate),
            'frequencies': freq_positive.tolist(),
            'magnitude_spectrum': magnitude.tolist(),
            'dominant_frequencies': dominant_frequencies[:5],  # Top 5
            'total_power': float(np.sum(magnitude**2)),
            'spectral_centroid': float(np.sum(freq_positive * magnitude) / np.sum(magnitude)) if np.sum(magnitude) > 0 else 0
        }
    
    def generate_data_quality_report(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate comprehensive data quality report"""
        if df.empty:
            return {}
        
        report = {
            'overview': {
                'total_records': len(df),
                'time_span_seconds': 0,
                'columns': list(df.columns)
            },
            'completeness': {},
            'consistency': {},
            'accuracy': {},
            'timeliness': {}
        }
        
        # Calculate time span
        if 'timestamp' in df.columns:
            time_span = df['timestamp'].max() - df['timestamp'].min()
            report['overview']['time_span_seconds'] = float(time_span)
        
        # Completeness analysis
        for col in df.columns:
            total_count = len(df)
            missing_count = df[col].isnull().sum()
            report['completeness'][col] = {
                'missing_count': int(missing_count),
                'missing_percentage': float(missing_count / total_count * 100),
                'completeness_score': float((total_count - missing_count) / total_count * 100)
            }
        
        # Consistency analysis (for numeric columns)
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            series = df[col].dropna()
            if not series.empty:
                # Check for unrealistic values
                q1, q3 = series.quantile([0.25, 0.75])
                iqr = q3 - q1
                outlier_count = len(series[(series < q1 - 3*iqr) | (series > q3 + 3*iqr)])
                
                report['consistency'][col] = {
                    'outlier_count': int(outlier_count),
                    'outlier_percentage': float(outlier_count / len(series) * 100),
                    'consistency_score': float((len(series) - outlier_count) / len(series) * 100)
                }
        
        # Calculate overall quality score
        completeness_scores = [v['completeness_score'] for v in report['completeness'].values()]
        consistency_scores = [v['consistency_score'] for v in report['consistency'].values()]
        
        overall_completeness = np.mean(completeness_scores) if completeness_scores else 0
        overall_consistency = np.mean(consistency_scores) if consistency_scores else 100
        
        report['overall_quality'] = {
            'completeness_score': float(overall_completeness),
            'consistency_score': float(overall_consistency),
            'combined_score': float((overall_completeness + overall_consistency) / 2),
            'quality_grade': self._get_quality_grade((overall_completeness + overall_consistency) / 2)
        }
        
        return report
    
    def _get_quality_grade(self, score) -> str:
        """Convert quality score to letter grade"""
        if score >= 95:
            return 'A+'
        elif score >= 90:
            return 'A'
        elif score >= 85:
            return 'B+'
        elif score >= 80:
            return 'B'
        elif score >= 75:
            return 'C+'
        elif score >= 70:
            return 'C'
        elif score >= 65:
            return 'D+'
        elif score >= 60:
            return 'D'
        else:
            return 'F'