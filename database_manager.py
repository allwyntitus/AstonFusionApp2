"""
Database Manager for AFBR-S20W2VI Control Application
Handles data logging, session management, and measurement persistence
"""

import os
import pandas as pd
import sqlalchemy as sa
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from typing import List, Dict, Any, Optional
import json

# Base class for database models
Base = declarative_base()

class MeasurementSession(Base):
    """Database model for measurement sessions"""
    __tablename__ = 'measurement_sessions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_name = Column(String(255), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    device_serial = Column(String(50), nullable=True)
    configuration = Column(Text, nullable=True)  # JSON string
    notes = Column(Text, nullable=True)
    total_measurements = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)

class MeasurementData(Base):
    """Database model for individual measurements"""
    __tablename__ = 'measurement_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, sa.ForeignKey('measurement_sessions.id'), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    distance = Column(Float, nullable=False)
    amplitude = Column(Float, nullable=True)
    temperature = Column(Float, nullable=True)
    raw_data = Column(Text, nullable=True)  # JSON string for additional data
    measurement_index = Column(Integer, nullable=False)

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self):
        self.engine = None
        self.Session = None
        self.current_session_id = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database connection and create tables"""
        try:
            # Get database URL from environment
            database_url = os.getenv('DATABASE_URL')
            if not database_url:
                raise ValueError("DATABASE_URL environment variable not found")
            
            # Create engine
            self.engine = create_engine(database_url, echo=False)
            
            # Create all tables
            Base.metadata.create_all(self.engine)
            
            # Create session factory
            self.Session = sessionmaker(bind=self.engine)
            
            print("Database initialized successfully")
            
        except Exception as e:
            print(f"Database initialization error: {e}")
            # Fallback to SQLite for development
            self._initialize_sqlite_fallback()
    
    def _initialize_sqlite_fallback(self):
        """Initialize SQLite fallback database"""
        try:
            self.engine = create_engine('sqlite:///sensor_data.db', echo=False)
            Base.metadata.create_all(self.engine)
            self.Session = sessionmaker(bind=self.engine)
            print("Using SQLite fallback database")
        except Exception as e:
            print(f"SQLite fallback initialization error: {e}")
            self.engine = None
            self.Session = None
    
    def create_session(self, session_name: str, device_serial: str = None, 
                      configuration: Dict = None, notes: str = None) -> Optional[int]:
        """Create a new measurement session"""
        if not self.Session:
            return None
        
        try:
            session = self.Session()
            
            new_session = MeasurementSession(
                session_name=session_name,
                start_time=datetime.now(),
                device_serial=device_serial,
                configuration=json.dumps(configuration) if configuration else None,
                notes=notes
            )
            
            session.add(new_session)
            session.commit()
            
            session_id = new_session.id
            self.current_session_id = session_id
            
            session.close()
            return session_id
            
        except Exception as e:
            print(f"Error creating session: {e}")
            return None
    
    def end_session(self, session_id: int = None) -> bool:
        """End a measurement session"""
        if not self.Session:
            return False
        
        try:
            session = self.Session()
            target_id = session_id or self.current_session_id
            
            if target_id:
                measurement_session = session.query(MeasurementSession).filter_by(id=target_id).first()
                if measurement_session:
                    measurement_session.end_time = datetime.now()
                    measurement_session.is_active = False
                    
                    # Count total measurements
                    total = session.query(MeasurementData).filter_by(session_id=target_id).count()
                    measurement_session.total_measurements = total
                    
                    session.commit()
                    
                    if target_id == self.current_session_id:
                        self.current_session_id = None
                    
                    session.close()
                    return True
            
            session.close()
            return False
            
        except Exception as e:
            print(f"Error ending session: {e}")
            return False
    
    def log_measurement(self, distance: float, amplitude: float = None, 
                       temperature: float = None, raw_data: Dict = None,
                       session_id: int = None) -> bool:
        """Log a single measurement to database"""
        if not self.Session:
            return False
        
        try:
            session = self.Session()
            target_id = session_id or self.current_session_id
            
            if not target_id:
                session.close()
                return False
            
            # Get measurement index
            measurement_count = session.query(MeasurementData).filter_by(session_id=target_id).count()
            
            measurement = MeasurementData(
                session_id=target_id,
                timestamp=datetime.now(),
                distance=distance,
                amplitude=amplitude,
                temperature=temperature,
                raw_data=json.dumps(raw_data) if raw_data else None,
                measurement_index=measurement_count
            )
            
            session.add(measurement)
            session.commit()
            session.close()
            return True
            
        except Exception as e:
            print(f"Error logging measurement: {e}")
            return False
    
    def log_measurements_batch(self, measurements: List[Dict[str, Any]], 
                              session_id: int = None) -> bool:
        """Log multiple measurements in batch"""
        if not self.Session or not measurements:
            return False
        
        try:
            session = self.Session()
            target_id = session_id or self.current_session_id
            
            if not target_id:
                session.close()
                return False
            
            # Get starting measurement index
            measurement_count = session.query(MeasurementData).filter_by(session_id=target_id).count()
            
            measurement_objects = []
            for i, measurement in enumerate(measurements):
                measurement_obj = MeasurementData(
                    session_id=target_id,
                    timestamp=measurement.get('timestamp', datetime.now()),
                    distance=measurement['distance'],
                    amplitude=measurement.get('amplitude'),
                    temperature=measurement.get('temperature'),
                    raw_data=json.dumps(measurement.get('raw_data')) if measurement.get('raw_data') else None,
                    measurement_index=measurement_count + i
                )
                measurement_objects.append(measurement_obj)
            
            session.add_all(measurement_objects)
            session.commit()
            session.close()
            return True
            
        except Exception as e:
            print(f"Error logging batch measurements: {e}")
            return False
    
    def get_session_data(self, session_id: int) -> Optional[pd.DataFrame]:
        """Retrieve all measurements for a session"""
        if not self.Session:
            return None
        
        try:
            session = self.Session()
            
            measurements = session.query(MeasurementData).filter_by(
                session_id=session_id
            ).order_by(MeasurementData.measurement_index).all()
            
            if not measurements:
                session.close()
                return None
            
            data = []
            for measurement in measurements:
                row = {
                    'timestamp': measurement.timestamp,
                    'distance': measurement.distance,
                    'amplitude': measurement.amplitude,
                    'temperature': measurement.temperature,
                    'measurement_index': measurement.measurement_index
                }
                
                # Add raw_data if available
                if measurement.raw_data:
                    try:
                        raw_data = json.loads(measurement.raw_data)
                        row.update(raw_data)
                    except:
                        pass
                
                data.append(row)
            
            session.close()
            return pd.DataFrame(data)
            
        except Exception as e:
            print(f"Error retrieving session data: {e}")
            return None
    
    def get_sessions(self, active_only: bool = False) -> List[Dict[str, Any]]:
        """Get list of all measurement sessions"""
        if not self.Session:
            return []
        
        try:
            session = self.Session()
            
            query = session.query(MeasurementSession)
            if active_only:
                query = query.filter_by(is_active=True)
            
            sessions = query.order_by(MeasurementSession.start_time.desc()).all()
            
            result = []
            for sess in sessions:
                session_data = {
                    'id': sess.id,
                    'session_name': sess.session_name,
                    'start_time': sess.start_time,
                    'end_time': sess.end_time,
                    'device_serial': sess.device_serial,
                    'total_measurements': sess.total_measurements,
                    'is_active': sess.is_active,
                    'notes': sess.notes
                }
                
                if sess.configuration:
                    try:
                        session_data['configuration'] = json.loads(sess.configuration)
                    except:
                        session_data['configuration'] = {}
                
                result.append(session_data)
            
            session.close()
            return result
            
        except Exception as e:
            print(f"Error retrieving sessions: {e}")
            return []
    
    def delete_session(self, session_id: int) -> bool:
        """Delete a measurement session and all its data"""
        if not self.Session:
            return False
        
        try:
            session = self.Session()
            
            # Delete measurements first
            session.query(MeasurementData).filter_by(session_id=session_id).delete()
            
            # Delete session
            session.query(MeasurementSession).filter_by(id=session_id).delete()
            
            session.commit()
            session.close()
            return True
            
        except Exception as e:
            print(f"Error deleting session: {e}")
            return False
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        if not self.Session:
            return {}
        
        try:
            session = self.Session()
            
            total_sessions = session.query(MeasurementSession).count()
            active_sessions = session.query(MeasurementSession).filter_by(is_active=True).count()
            total_measurements = session.query(MeasurementData).count()
            
            # Get latest session
            latest_session = session.query(MeasurementSession).order_by(
                MeasurementSession.start_time.desc()
            ).first()
            
            stats = {
                'total_sessions': total_sessions,
                'active_sessions': active_sessions,
                'total_measurements': total_measurements,
                'latest_session': {
                    'name': latest_session.session_name if latest_session else None,
                    'start_time': latest_session.start_time if latest_session else None
                } if latest_session else None
            }
            
            session.close()
            return stats
            
        except Exception as e:
            print(f"Error getting database stats: {e}")
            return {}