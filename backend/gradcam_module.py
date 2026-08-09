"""
Grad-CAM Module
Gradient-weighted Class Activation Mapping for explainable AI
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
import cv2

class GradCAM:
    """
    Generates Grad-CAM visualizations for model predictions.
    Shows which parts of the image influenced the model's decision.
    """
    
    def __init__(self, model):
        """Initialize Grad-CAM with a trained model."""
        self.model = model
        self.layer_name = self._find_last_conv_layer()
        
    def _find_last_conv_layer(self):
        """Find the name of the last convolutional layer."""
        for layer in reversed(self.model.layers):
            if 'conv' in layer.name.lower():
                return layer.name
        
        # Fallback to layer before last
        return self.model.layers[-2].name
    
    def _compute_gradients(self, img_array, class_idx):
        """Compute gradients for the specified class."""
        img_tensor = tf.convert_to_tensor(img_array, dtype=tf.float32)
        
        with tf.GradientTape() as tape:
            tape.watch(img_tensor)
            
            # Forward pass
            conv_outputs, predictions = self._forward_pass(img_tensor)
            
            # Get loss for the target class
            loss = predictions[:, class_idx]
        
        # Compute gradients
        grads = tape.gradient(loss, conv_outputs)
        
        return conv_outputs, grads, predictions
    
    def _forward_pass(self, img_tensor):
        """Forward pass to get conv layer output and predictions."""
        # Create intermediate model
        conv_layer = self.model.get_layer(self.layer_name)
        model_intermediate = keras.Model(
            inputs=self.model.input,
            outputs=[conv_layer.output, self.model.output]
        )
        
        return model_intermediate(img_tensor)
    
    def generate(self, img_array, class_idx):
        """
        Generate Grad-CAM heatmap.
        
        Args:
            img_array: Input image array (1, 224, 224, 3)
            class_idx: Class index for which to generate CAM
        
        Returns:
            Heatmap as numpy array (224, 224, 3)
        """
        # Compute gradients
        conv_outputs, grads, predictions = self._compute_gradients(img_array, class_idx)
        
        # Compute channel-wise average of gradients
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        
        # Weight conv layer outputs by gradients
        conv_outputs = conv_outputs[0]
        heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
        heatmap = tf.squeeze(heatmap)
        
        # Normalize heatmap
        heatmap = tf.maximum(heatmap, 0) / (tf.math.reduce_max(heatmap) + 1e-10)
        heatmap = heatmap.numpy()
        
        # Resize to original image size
        heatmap = cv2.resize(heatmap, (224, 224))
        
        # Normalize to 0-255
        heatmap = np.uint8(255 * heatmap)
        
        # Apply colormap
        heatmap_color = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
        heatmap_color = cv2.cvtColor(heatmap_color, cv2.COLOR_BGR2RGB)
        
        # Overlay on original image
        original_img = (img_array[0] * 255).astype(np.uint8)
        
        # Create overlay
        overlay = cv2.addWeighted(original_img, 0.6, heatmap_color, 0.4, 0)
        
        # Normalize to 0-1
        overlay = overlay / 255.0
        
        return overlay
    
    def generate_with_original(self, img_array, class_idx):
        """Generate Grad-CAM with side-by-side original image."""
        gradcam_img = self.generate(img_array, class_idx)
        original_img = img_array[0]
        
        # Create comparison
        comparison = np.hstack([original_img, gradcam_img])
        
        return comparison
    
    def generate_multi_class(self, img_array):
        """Generate Grad-CAM for all classes."""
        results = {}
        
        for class_idx in range(4):  # 4 classes
            heatmap = self.generate(img_array, class_idx)
            results[class_idx] = heatmap
        
        return results
