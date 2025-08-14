"""EEG Headband Integration Client"""
import asyncio
import json
import logging
import time
from typing import Dict, List, Optional, Callable
import websockets
import numpy as np
from collections import deque

logger = logging.getLogger(__name__)

class EEGClient:
    """Client for connecting to EEG headbands (Muse, OpenBCI, etc.)"""
    
    def __init__(self, device_type: str = "muse", host: str = "localhost", port: int = 8080):
        self.device_type = device_type
        self.host = host
        self.port = port
        self.ws = None
        self.is_connected = False
        self.callbacks = []
        self.data_buffer = deque(maxlen=1000)
        self.band_powers = {
            'delta': 0, 'theta': 0, 'alpha': 0, 'beta': 0, 'gamma': 0
        }
        
    async def connect(self):
        """Establish connection to EEG device"""
        try:
            uri = f"ws://{self.host}:{self.port}"
            self.ws = await websockets.connect(uri)
            self.is_connected = True
            logger.info(f"Connected to EEG device at {uri}")
            await self._start_data_stream()
        except Exception as e:
            logger.error(f"Failed to connect to EEG: {e}")
            self.is_connected = False
            
    async def disconnect(self):
        """Close connection to EEG device"""
        if self.ws:
            await self.ws.close()
            self.is_connected = False
            
    async def _start_data_stream(self):
        """Start receiving EEG data stream"""
        while self.is_connected:
            try:
                message = await self.ws.recv()
                data = json.loads(message)
                self.data_buffer.append(data)
                await self._process_eeg_data(data)
            except websockets.exceptions.ConnectionClosed:
                logger.warning("EEG connection closed")
                self.is_connected = False
                break
                
    async def _process_eeg_data(self, data: Dict):
        """Process raw EEG data and extract features"""
        if 'eeg' in data:
            eeg_data = np.array(data['eeg'])
            
            # Calculate band powers
            self.band_powers = self._calculate_band_powers(eeg_data)
            
            # Calculate focus metrics
            focus_score = self._calculate_focus_score()
            stress_level = self._calculate_stress_level()
            
            # Trigger callbacks
            for callback in self.callbacks:
                await callback({
                    'timestamp': time.time(),
                    'focus_score': focus_score,
                    'stress_level': stress_level,
                    'band_powers': self.band_powers,
                    'raw_eeg': eeg_data
                })
                
    def _calculate_band_powers(self, eeg_data: np.ndarray) -> Dict[str, float]:
        """Calculate power in different frequency bands"""
        # FFT to get frequency spectrum
        fft = np.fft.fft(eeg_data)
        power = np.abs(fft) ** 2
        
        # Define frequency bands (Hz)
        freqs = np.fft.fftfreq(len(eeg_data), d=1/256)  # Assuming 256Hz sampling
        
        bands = {
            'delta': (0.5, 4),
            'theta': (4, 8),
            'alpha': (8, 13),
            'beta': (13, 30),
            'gamma': (30, 45)
        }
        
        band_powers = {}
        for band, (low, high) in bands.items():
            mask = (freqs >= low) & (freqs <= high)
            band_powers[band] = np.mean(power[mask])
            
        return band_powers
        
    def _calculate_focus_score(self) -> float:
        """Calculate focus score based on beta/alpha ratio"""
        alpha = self.band_powers.get('alpha', 1)
        beta = self.band_powers.get('beta', 1)
        
        # Beta/alpha ratio indicates focus
        focus_ratio = beta / alpha if alpha > 0 else 0
        return min(focus_ratio * 10, 100)  # Scale to 0-100
        
    def _calculate_stress_level(self) -> float:
        """Calculate stress level based on gamma activity"""
        gamma = self.band_powers.get('gamma', 0)
        theta = self.band_powers.get('theta', 1)
        
        # High gamma/theta ratio indicates stress
        stress_ratio = gamma / theta if theta > 0 else 0
        return min(stress_ratio * 5, 100)  # Scale to 0-100
        
    def add_callback(self, callback: Callable):
        """Add callback function for EEG data processing"""
        self.callbacks.append(callback)
        
    def get_current_state(self) -> Dict:
        """Get current EEG state"""
        return {
            'is_connected': self.is_connected,
            'focus_score': self._calculate_focus_score(),
            'stress_level': self._calculate_stress_level(),
            'band_powers': self.band_powers
        }
        
    async def simulate_data(self):
        """Simulate EEG data for testing without hardware"""
        import random
        while True:
            # Simulate realistic EEG patterns
            base_alpha = 50 + random.gauss(0, 10)
            base_beta = 30 + random.gauss(0, 5)
            
            # Simulate focus changes
            if random.random() < 0.3:  # 30% chance of focus drop
                base_beta *= 0.7
                
            self.band_powers = {
                'delta': 20 + random.gauss(0, 5),
                'theta': 15 + random.gauss(0, 3),
                'alpha': base_alpha,
                'beta': base_beta,
                'gamma': 10 + random.gauss(0, 2)
            }
            
            for callback in self.callbacks:
                await callback({
                    'timestamp': time.time(),
                    'focus_score': self._calculate_focus_score(),
                    'stress_level': self._calculate_stress_level(),
                    'band_powers': self.band_powers,
                    'simulated': True
                })
                
            await asyncio.sleep(1)  # Update every second
