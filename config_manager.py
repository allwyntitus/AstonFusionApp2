import json
import os
from typing import Dict, Any, Optional

class ConfigManager:
    def __init__(self, config_file: str = "device_config.json"):
        self.config_file = config_file
        self.default_config = {
            'connection': {
                'baudrate': 115200,
                'timeout': 1.0,
                'auto_reconnect': True
            },
            'measurement': {
                'range': 'auto',  # auto, short, medium, long
                'frequency': 100,  # Hz
                'averaging': 1,    # Number of samples to average
                'threshold': 50    # Signal threshold
            },
            'scan': {
                'continuous': True,
                'interval': 0.01,  # seconds between measurements
                'auto_save': False,
                'save_interval': 1000  # measurements
            },
            'visualization': {
                'max_points': 1000,
                'update_rate': 10,  # Hz
                'auto_scale': True,
                'show_statistics': True
            },
            'export': {
                'default_format': 'csv',
                'include_statistics': True,
                'timestamp_format': 'iso'
            }
        }
        self.current_config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                
                # Merge with defaults to ensure all keys exist
                config = self._merge_configs(self.default_config, loaded_config)
                return config
            else:
                # Create default config file
                self.save_config(self.default_config)
                return self.default_config.copy()
        
        except Exception as e:
            print(f"Error loading config: {e}")
            return self.default_config.copy()
    
    def save_config(self, config: Optional[Dict[str, Any]] = None):
        """Save configuration to file"""
        try:
            config_to_save = config if config is not None else self.current_config
            
            with open(self.config_file, 'w') as f:
                json.dump(config_to_save, f, indent=2)
            
            if config is not None:
                self.current_config = config.copy()
            
            return True
        
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def _merge_configs(self, default: Dict[str, Any], loaded: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively merge loaded config with defaults"""
        result = default.copy()
        
        for key, value in loaded.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def get_config(self, section: Optional[str] = None) -> Dict[str, Any]:
        """Get configuration section or entire config"""
        if section is None:
            return self.current_config.copy()
        
        return self.current_config.get(section, {}).copy()
    
    def set_config(self, section: str, key: str, value: Any) -> bool:
        """Set a specific configuration value"""
        try:
            if section not in self.current_config:
                self.current_config[section] = {}
            
            self.current_config[section][key] = value
            return True
        
        except Exception as e:
            print(f"Error setting config: {e}")
            return False
    
    def update_section(self, section: str, updates: Dict[str, Any]) -> bool:
        """Update an entire configuration section"""
        try:
            if section not in self.current_config:
                self.current_config[section] = {}
            
            self.current_config[section].update(updates)
            return True
        
        except Exception as e:
            print(f"Error updating config section: {e}")
            return False
    
    def reset_to_defaults(self, section: Optional[str] = None) -> bool:
        """Reset configuration to defaults"""
        try:
            if section is None:
                self.current_config = self.default_config.copy()
            else:
                if section in self.default_config:
                    self.current_config[section] = self.default_config[section].copy()
            
            return True
        
        except Exception as e:
            print(f"Error resetting config: {e}")
            return False
    
    def validate_config(self) -> Dict[str, Any]:
        """Validate current configuration"""
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Validate connection settings
        conn_config = self.current_config.get('connection', {})
        
        if not isinstance(conn_config.get('baudrate'), int) or conn_config.get('baudrate') <= 0:
            validation_result['errors'].append("Invalid baudrate")
            validation_result['valid'] = False
        
        if not isinstance(conn_config.get('timeout'), (int, float)) or conn_config.get('timeout') <= 0:
            validation_result['errors'].append("Invalid timeout")
            validation_result['valid'] = False
        
        # Validate measurement settings
        meas_config = self.current_config.get('measurement', {})
        
        valid_ranges = ['auto', 'short', 'medium', 'long']
        if meas_config.get('range') not in valid_ranges:
            validation_result['errors'].append(f"Invalid range. Must be one of: {valid_ranges}")
            validation_result['valid'] = False
        
        if not isinstance(meas_config.get('frequency'), (int, float)) or meas_config.get('frequency') <= 0:
            validation_result['errors'].append("Invalid frequency")
            validation_result['valid'] = False
        
        if meas_config.get('frequency', 0) > 1000:
            validation_result['warnings'].append("High frequency may affect performance")
        
        if not isinstance(meas_config.get('averaging'), int) or meas_config.get('averaging') < 1:
            validation_result['errors'].append("Invalid averaging value")
            validation_result['valid'] = False
        
        # Validate scan settings
        scan_config = self.current_config.get('scan', {})
        
        if not isinstance(scan_config.get('interval'), (int, float)) or scan_config.get('interval') <= 0:
            validation_result['errors'].append("Invalid scan interval")
            validation_result['valid'] = False
        
        # Validate visualization settings
        viz_config = self.current_config.get('visualization', {})
        
        if not isinstance(viz_config.get('max_points'), int) or viz_config.get('max_points') <= 0:
            validation_result['errors'].append("Invalid max_points")
            validation_result['valid'] = False
        
        return validation_result
    
    def get_measurement_config(self) -> Dict[str, Any]:
        """Get measurement configuration for device"""
        return self.get_config('measurement')
    
    def get_connection_config(self) -> Dict[str, Any]:
        """Get connection configuration"""
        return self.get_config('connection')
    
    def get_scan_config(self) -> Dict[str, Any]:
        """Get scan configuration"""
        return self.get_config('scan')
    
    def get_visualization_config(self) -> Dict[str, Any]:
        """Get visualization configuration"""
        return self.get_config('visualization')
    
    def get_export_config(self) -> Dict[str, Any]:
        """Get export configuration"""
        return self.get_config('export')
    
    def export_config(self) -> str:
        """Export current configuration as JSON string"""
        return json.dumps(self.current_config, indent=2)
    
    def import_config(self, config_json: str) -> bool:
        """Import configuration from JSON string"""
        try:
            imported_config = json.loads(config_json)
            
            # Validate imported config
            temp_config = self.current_config
            self.current_config = imported_config
            validation = self.validate_config()
            
            if validation['valid']:
                return True
            else:
                # Restore previous config if validation fails
                self.current_config = temp_config
                return False
        
        except Exception as e:
            print(f"Error importing config: {e}")
            return False
