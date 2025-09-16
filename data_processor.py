import pandas as pd
import numpy as np
import json
import csv
from typing import List, Dict, Any, Optional
from datetime import datetime
import io
from database_manager import DatabaseManager

class DataProcessor:
    def __init__(self):
        self.data_buffer: List[Dict[str, Any]] = []
        self.processed_data: Optional[pd.DataFrame] = None
        self.db_manager = DatabaseManager()
        self.logging_enabled = False
        self.current_session_id = None
        
    def add_measurement(self, measurement: Dict[str, Any]):
        """Add a new measurement to the data buffer"""
        # Add readable timestamp
        measurement['datetime'] = datetime.fromtimestamp(measurement['timestamp'])
        self.data_buffer.append(measurement)
        
        # Log to database if enabled
        if self.logging_enabled and self.current_session_id:
            self.db_manager.log_measurement(
                distance=measurement.get('distance', 0),
                amplitude=measurement.get('amplitude'),
                temperature=measurement.get('temperature'),
                raw_data={k: v for k, v in measurement.items() 
                         if k not in ['distance', 'amplitude', 'temperature']},
                session_id=self.current_session_id
            )
        
        # Update processed data
        self._update_processed_data()
    
    def add_measurements(self, measurements: List[Dict[str, Any]]):
        """Add multiple measurements to the data buffer"""
        for measurement in measurements:
            measurement['datetime'] = datetime.fromtimestamp(measurement['timestamp'])
        
        self.data_buffer.extend(measurements)
        self._update_processed_data()
    
    def _update_processed_data(self):
        """Update the processed DataFrame"""
        if self.data_buffer:
            self.processed_data = pd.DataFrame(self.data_buffer)
            
            # Ensure proper data types
            numeric_columns = ['distance', 'amplitude', 'quality', 'temperature', 'timestamp']
            for col in numeric_columns:
                if col in self.processed_data.columns:
                    self.processed_data[col] = pd.to_numeric(self.processed_data[col], errors='coerce')
            
            # Sort by timestamp
            self.processed_data = self.processed_data.sort_values('timestamp')
    
    def get_dataframe(self) -> Optional[pd.DataFrame]:
        """Get the processed data as a pandas DataFrame"""
        return self.processed_data.copy() if self.processed_data is not None else None
    
    def get_statistics(self) -> Dict[str, Any]:
        """Calculate basic statistics for the collected data"""
        if self.processed_data is None or self.processed_data.empty:
            return {}
        
        stats = {}
        
        numeric_columns = ['distance', 'amplitude', 'quality', 'temperature']
        for col in numeric_columns:
            if col in self.processed_data.columns:
                series = self.processed_data[col].dropna()
                if not series.empty:
                    stats[col] = {
                        'count': len(series),
                        'mean': float(series.mean()),
                        'std': float(series.std()),
                        'min': float(series.min()),
                        'max': float(series.max()),
                        'median': float(series.median())
                    }
        
        # Overall statistics
        stats['total_measurements'] = len(self.processed_data)
        if len(self.processed_data) > 0:
            duration = self.processed_data['timestamp'].max() - self.processed_data['timestamp'].min()
            stats['duration_seconds'] = float(duration)
            stats['measurement_rate'] = len(self.processed_data) / max(duration, 1)
        
        return stats
    
    def get_recent_data(self, count: int = 100) -> Optional[pd.DataFrame]:
        """Get the most recent N measurements"""
        if self.processed_data is None or self.processed_data.empty:
            return None
        
        return self.processed_data.tail(count).copy()
    
    def get_data_in_range(self, start_time: float, end_time: float) -> Optional[pd.DataFrame]:
        """Get data within a specific time range"""
        if self.processed_data is None or self.processed_data.empty:
            return None
        
        mask = (self.processed_data['timestamp'] >= start_time) & (self.processed_data['timestamp'] <= end_time)
        return self.processed_data[mask].copy()
    
    def filter_by_quality(self, min_quality: int = 50) -> Optional[pd.DataFrame]:
        """Filter data by minimum quality threshold"""
        if self.processed_data is None or self.processed_data.empty:
            return None
        
        return self.processed_data[self.processed_data['quality'] >= min_quality].copy()
    
    def apply_smoothing(self, column: str = 'distance', window_size: int = 5) -> Optional[pd.Series]:
        """Apply moving average smoothing to a column"""
        if self.processed_data is None or column not in self.processed_data.columns:
            return None
        
        return self.processed_data[column].rolling(window=window_size, center=True).mean()
    
    def detect_outliers(self, column: str = 'distance', threshold: float = 3.0) -> Optional[pd.DataFrame]:
        """Detect outliers using z-score method"""
        if self.processed_data is None or column not in self.processed_data.columns:
            return None
        
        z_scores = np.abs((self.processed_data[column] - self.processed_data[column].mean()) / self.processed_data[column].std())
        outliers = self.processed_data[z_scores > threshold].copy()
        
        return outliers
    
    def export_to_csv(self) -> str:
        """Export data to CSV format"""
        if self.processed_data is None or self.processed_data.empty:
            return ""
        
        output = io.StringIO()
        self.processed_data.to_csv(output, index=False)
        return output.getvalue()
    
    def export_to_json(self, orient: str = 'records') -> str:
        """Export data to JSON format"""
        if self.processed_data is None or self.processed_data.empty:
            return "[]"
        
        # Convert datetime objects for JSON serialization
        export_data = self.processed_data.copy()
        export_data['datetime'] = export_data['datetime'].dt.isoformat()
        
        return export_data.to_json(orient=orient, date_format='iso')
    
    def export_statistics(self) -> str:
        """Export statistics as JSON"""
        stats = self.get_statistics()
        return json.dumps(stats, indent=2)
    
    def clear_data(self):
        """Clear all collected data"""
        self.data_buffer.clear()
        self.processed_data = None
    
    def get_data_summary(self) -> Dict[str, Any]:
        """Get a summary of the current data"""
        if self.processed_data is None or self.processed_data.empty:
            return {
                'total_measurements': 0,
                'time_span': 0,
                'has_data': False
            }
        
        return {
            'total_measurements': len(self.processed_data),
            'time_span': float(self.processed_data['timestamp'].max() - self.processed_data['timestamp'].min()),
            'first_measurement': self.processed_data['datetime'].min().isoformat(),
            'last_measurement': self.processed_data['datetime'].max().isoformat(),
            'has_data': True,
            'columns': list(self.processed_data.columns)
        }
    
    def validate_data_quality(self) -> Dict[str, Any]:
        """Validate data quality and return quality metrics"""
        if self.processed_data is None or self.processed_data.empty:
            return {'valid': False, 'issues': ['No data available']}
        
        issues = []
        metrics = {}
        
        # Check for missing values
        missing_counts = self.processed_data.isnull().sum()
        for col, count in missing_counts.items():
            if count > 0:
                issues.append(f"Missing values in {col}: {count}")
        
        # Check data continuity
        if 'timestamp' in self.processed_data.columns:
            time_diffs = self.processed_data['timestamp'].diff().dropna()
            if len(time_diffs) > 0:
                avg_interval = time_diffs.mean()
                max_gap = time_diffs.max()
                
                metrics['average_interval'] = float(avg_interval)
                metrics['max_gap'] = float(max_gap)
                
                if max_gap > avg_interval * 10:  # Gap more than 10x average
                    issues.append(f"Large time gap detected: {max_gap:.2f}s")
        
        # Check for reasonable ranges
        if 'distance' in self.processed_data.columns:
            dist_stats = self.processed_data['distance'].describe()
            if dist_stats['min'] < 0:
                issues.append("Negative distance values detected")
            if dist_stats['max'] > 10000:  # Assuming max range of 10m
                issues.append("Distance values exceed expected range")
        
        if 'quality' in self.processed_data.columns:
            quality_stats = self.processed_data['quality'].describe()
            low_quality_count = (self.processed_data['quality'] < 50).sum()
            metrics['low_quality_percentage'] = float(low_quality_count / len(self.processed_data) * 100)
            
            if metrics['low_quality_percentage'] > 20:
                issues.append(f"High percentage of low quality measurements: {metrics['low_quality_percentage']:.1f}%")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'metrics': metrics,
            'total_measurements': len(self.processed_data)
        }
    
    # Database logging methods
    def start_logging_session(self, session_name: str, device_serial: str = None, 
                             configuration: Dict = None, notes: str = None) -> bool:
        """Start a new logging session"""
        try:
            session_id = self.db_manager.create_session(
                session_name=session_name,
                device_serial=device_serial,
                configuration=configuration,
                notes=notes
            )
            
            if session_id:
                self.current_session_id = session_id
                self.logging_enabled = True
                return True
            return False
        except Exception as e:
            print(f"Error starting logging session: {e}")
            return False
    
    def stop_logging_session(self) -> bool:
        """Stop the current logging session"""
        try:
            if self.current_session_id:
                success = self.db_manager.end_session(self.current_session_id)
                if success:
                    self.current_session_id = None
                    self.logging_enabled = False
                return success
            return True
        except Exception as e:
            print(f"Error stopping logging session: {e}")
            return False
    
    def get_logging_sessions(self, active_only: bool = False) -> List[Dict[str, Any]]:
        """Get list of all logging sessions"""
        return self.db_manager.get_sessions(active_only=active_only)
    
    def load_session_data(self, session_id: int) -> Optional[pd.DataFrame]:
        """Load data from a specific session"""
        return self.db_manager.get_session_data(session_id)
    
    def delete_logging_session(self, session_id: int) -> bool:
        """Delete a logging session and all its data"""
        return self.db_manager.delete_session(session_id)
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        return self.db_manager.get_database_stats()
