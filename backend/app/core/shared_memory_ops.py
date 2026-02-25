"""
SOTA Zero-Copy Shared Memory Bridge
Optimized for 2026 Multimodal AI Pipelines
Eliminates serialization latency for large NumPy/Torch buffers.
"""

import numpy as np
import logging
from multiprocessing import shared_memory
from typing import Optional, Tuple, Any

logger = logging.getLogger(__name__)

class SharedMemoryBridge:
    """
    Manages named shared memory segments for zero-copy data transfer.
    """
    
    @staticmethod
    def create_buffer(name: str, size_mb: int) -> shared_memory.SharedMemory:
        """Create a new shared memory block"""
        try:
            size_bytes = size_mb * 1024 * 1024
            shm = shared_memory.SharedMemory(name=name, create=True, size=size_bytes)
            logger.info(f"💾 Created SharedMemory block: {name} ({size_mb} MB)")
            return shm
        except FileExistsError:
            logger.debug(f"SharedMemory block {name} already exists, attaching...")
            return shared_memory.SharedMemory(name=name)
        except Exception as e:
            logger.error(f"Failed to create SharedMemory: {e}")
            raise

    @staticmethod
    def write_array(name: str, arr: np.ndarray):
        """Write a numpy array to a shared memory block zero-copy style (view)"""
        shm = shared_memory.SharedMemory(name=name)
        # Create a view of the shared memory as a numpy array
        shm_arr = np.ndarray(arr.shape, dtype=arr.dtype, buffer=shm.buf)
        shm_arr[:] = arr[:]
        shm.close()

    @staticmethod
    def read_array(name: str, shape: Tuple, dtype: Any) -> np.ndarray:
        """Read a numpy array from shared memory without copying"""
        shm = shared_memory.SharedMemory(name=name)
        # Return a view, not a copy
        return np.ndarray(shape, dtype=dtype, buffer=shm.buf)

    @staticmethod
    def release_buffer(name: str):
        """Cleanup and unlink shared memory"""
        try:
            shm = shared_memory.SharedMemory(name=name)
            shm.close()
            shm.unlink()
            logger.info(f"🗑️ Released SharedMemory block: {name}")
        except Exception as e:
            logger.debug(f"Release failed (likely already gone): {e}")

def get_buffer_name_for_task(task_id: str) -> str:
    """Standardized naming for task-specific shared buffers"""
    return f"vf_buf_{task_id}"
