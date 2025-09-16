import serial
import serial.tools.list_ports
import time
import json
import threading
from typing import Dict, List, Optional, Any

class DeviceManager:
    def __init__(self):
        self.connection: Optional[serial.Serial] = None
        self.current_port: Optional[str] = None
        self.device_info: Dict[str, Any] = {}
        self.is_scanning = False
        self.scan_thread: Optional[threading.Thread] = None
        self.scan_callback = None
        
    def get_available_ports(self) -> List[Dict[str, str]]:
        """Get list of available COM ports"""
        ports = []
        for port in serial.tools.list_ports.comports():
            ports.append({
                'port': port.device,
                'description': port.description,
                'hwid': port.hwid
            })
        return ports
    
    def refresh_ports(self):
        """Refresh the list of available ports"""
        return self.get_available_ports()
    
    def connect(self, port: str, baudrate: int = 115200, timeout: float = 1.0) -> bool:
        """Connect to the AFBR-S20W2VI device"""
        try:
            if self.connection and self.connection.is_open:
                self.disconnect()
            
            self.connection = serial.Serial(
                port=port,
                baudrate=baudrate,
                timeout=timeout,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                bytesize=serial.EIGHTBITS
            )
            
            # Wait for connection to stabilize
            time.sleep(0.5)
            
            # Verify device identity
            if self._verify_device():
                self.current_port = port
                self._initialize_device()
                return True
            else:
                self.connection.close()
                self.connection = None
                return False
                
        except Exception as e:
            print(f"Connection error: {e}")
            if self.connection:
                self.connection.close()
                self.connection = None
            return False
    
    def disconnect(self):
        """Disconnect from the device"""
        if self.is_scanning:
            self.stop_scan()
        
        if self.connection and self.connection.is_open:
            self.connection.close()
        
        self.connection = None
        self.current_port = None
        self.device_info = {}
    
    def is_connected(self) -> bool:
        """Check if device is connected"""
        return self.connection is not None and self.connection.is_open
    
    def _verify_device(self) -> bool:
        """Verify that connected device is AFBR-S20W2VI"""
        try:
            # Send identification command
            self._send_command("ID")
            response = self._read_response()
            
            if response and "AFBR-S20W2VI" in response:
                return True
            return False
        except:
            return False
    
    def _initialize_device(self):
        """Initialize device and get device information"""
        try:
            # Get device info
            self._send_command("INFO")
            info_response = self._read_response()
            
            if info_response:
                self.device_info = self._parse_device_info(info_response)
            
            # Set default configuration
            self._send_command("RESET")
            time.sleep(0.1)
            
        except Exception as e:
            print(f"Initialization error: {e}")
    
    def _parse_device_info(self, response: str) -> Dict[str, Any]:
        """Parse device information response"""
        info = {
            'id': 'AFBR-S20W2VI',
            'firmware': '1.0.0',
            'serial': 'Unknown',
            'calibration': 'Factory'
        }
        
        # Parse actual response (implementation depends on device protocol)
        lines = response.split('\n')
        for line in lines:
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower()
                value = value.strip()
                
                if 'firmware' in key:
                    info['firmware'] = value
                elif 'serial' in key:
                    info['serial'] = value
                elif 'calibration' in key:
                    info['calibration'] = value
        
        return info
    
    def _send_command(self, command: str):
        """Send command to device"""
        if not self.is_connected():
            raise Exception("Device not connected")
        
        cmd_bytes = f"{command}\r\n".encode('utf-8')
        self.connection.write(cmd_bytes)
        self.connection.flush()
    
    def _read_response(self, timeout: float = 1.0) -> Optional[str]:
        """Read response from device"""
        if not self.is_connected():
            return None
        
        start_time = time.time()
        response = ""
        
        while time.time() - start_time < timeout:
            if self.connection.in_waiting > 0:
                data = self.connection.read(self.connection.in_waiting)
                response += data.decode('utf-8', errors='ignore')
                
                if '\n' in response:
                    break
            
            time.sleep(0.01)
        
        return response.strip() if response else None
    
    def configure_measurement(self, config: Dict[str, Any]) -> bool:
        """Configure measurement parameters"""
        try:
            if not self.is_connected():
                return False
            
            # Set measurement range
            if 'range' in config:
                self._send_command(f"RANGE {config['range']}")
                self._read_response()
            
            # Set measurement frequency
            if 'frequency' in config:
                self._send_command(f"FREQ {config['frequency']}")
                self._read_response()
            
            # Set averaging
            if 'averaging' in config:
                self._send_command(f"AVG {config['averaging']}")
                self._read_response()
            
            # Set threshold
            if 'threshold' in config:
                self._send_command(f"THRESH {config['threshold']}")
                self._read_response()
            
            return True
            
        except Exception as e:
            print(f"Configuration error: {e}")
            return False
    
    def start_scan(self, callback=None):
        """Start continuous scanning"""
        if not self.is_connected() or self.is_scanning:
            return False
        
        self.scan_callback = callback
        self.is_scanning = True
        
        # Start scan command
        self._send_command("START")
        
        # Start reading thread
        self.scan_thread = threading.Thread(target=self._scan_loop)
        self.scan_thread.daemon = True
        self.scan_thread.start()
        
        return True
    
    def stop_scan(self):
        """Stop scanning"""
        if not self.is_scanning:
            return
        
        self.is_scanning = False
        
        if self.is_connected():
            self._send_command("STOP")
        
        if self.scan_thread:
            self.scan_thread.join(timeout=1.0)
            self.scan_thread = None
    
    def _scan_loop(self):
        """Continuous scanning loop"""
        while self.is_scanning and self.is_connected():
            try:
                # Request measurement
                self._send_command("MEAS")
                response = self._read_response()
                
                if response and self.scan_callback:
                    measurement = self._parse_measurement(response)
                    if measurement:
                        self.scan_callback(measurement)
                
                time.sleep(0.01)  # Small delay between measurements
                
            except Exception as e:
                print(f"Scan error: {e}")
                break
        
        self.is_scanning = False
    
    def _parse_measurement(self, response: str) -> Optional[Dict[str, Any]]:
        """Parse measurement response"""
        try:
            # Parse measurement data (format depends on device protocol)
            # Example format: "DIST:1234.5,AMP:567.8,QUAL:89"
            
            measurement = {
                'timestamp': time.time(),
                'distance': 0.0,
                'amplitude': 0.0,
                'quality': 0,
                'temperature': 25.0
            }
            
            parts = response.split(',')
            for part in parts:
                if ':' in part:
                    key, value = part.split(':', 1)
                    key = key.strip().upper()
                    
                    try:
                        if key == 'DIST':
                            measurement['distance'] = float(value)
                        elif key == 'AMP':
                            measurement['amplitude'] = float(value)
                        elif key == 'QUAL':
                            measurement['quality'] = int(value)
                        elif key == 'TEMP':
                            measurement['temperature'] = float(value)
                    except ValueError:
                        continue
            
            return measurement
            
        except Exception as e:
            print(f"Parse error: {e}")
            return None
    
    def get_single_measurement(self) -> Optional[Dict[str, Any]]:
        """Get a single measurement"""
        try:
            if not self.is_connected():
                return None
            
            self._send_command("MEAS")
            response = self._read_response()
            
            if response:
                return self._parse_measurement(response)
            
            return None
            
        except Exception as e:
            print(f"Measurement error: {e}")
            return None
    
    def get_device_health(self) -> Dict[str, Any]:
        """Get device health status"""
        if not self.is_connected():
            return {
                'temperature': 0.0,
                'signal_quality': 0,
                'power_status': 'Unknown'
            }
        
        try:
            self._send_command("STATUS")
            response = self._read_response()
            
            health = {
                'temperature': 25.0,
                'signal_quality': 95,
                'power_status': 'Good'
            }
            
            if response:
                # Parse health data
                parts = response.split(',')
                for part in parts:
                    if ':' in part:
                        key, value = part.split(':', 1)
                        key = key.strip().upper()
                        
                        try:
                            if key == 'TEMP':
                                health['temperature'] = float(value)
                            elif key == 'QUAL':
                                health['signal_quality'] = int(value)
                            elif key == 'PWR':
                                health['power_status'] = value.strip()
                        except ValueError:
                            continue
            
            return health
            
        except Exception as e:
            print(f"Health check error: {e}")
            return {
                'temperature': 0.0,
                'signal_quality': 0,
                'power_status': 'Error'
            }
