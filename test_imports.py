#!/usr/bin/env python3
"""
Test file to verify imports work correctly
This script checks if all required Python packages are properly installed
and can be imported without errors. It tests:
- TensorFlow core package
- TensorFlow Keras module
- Specific Keras components (layers and models)
- Flask web framework
"""

# Test basic imports - verifies TensorFlow installation
# This is the foundation for all ML functionality in the project
try:
    import tensorflow as tf  # type: ignore
    print(f"✓ TensorFlow version: {tf.__version__}")
except ImportError as e:
    print(f"✗ TensorFlow import failed: {e}")

# Test keras import - verifies Keras API availability
# Keras provides high-level neural network building blocks
try:
    from tensorflow import keras  # type: ignore
    print(f"✓ TensorFlow Keras imported successfully")
except ImportError as e:
    print(f"✗ TensorFlow Keras import failed: {e}")

# Test specific keras imports - checks for essential components
# Layers and models are fundamental for building neural networks
try:
    from tensorflow.keras import layers, models  # type: ignore
    print(f"✓ TensorFlow Keras layers and models imported successfully")
except ImportError as e:
    print(f"✗ TensorFlow Keras layers/models import failed: {e}")

# Test flask import - verifies web framework installation
# Flask is used for the web interface components of the project
try:
    import flask
    print(f"✓ Flask imported successfully")
except ImportError as e:
    print(f"✗ Flask import failed: {e}")

print("\nAll import tests completed!")
