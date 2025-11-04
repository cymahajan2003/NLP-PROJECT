from flask import Flask, request, jsonify, render_template
from PIL import Image
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
import io
import re

app = Flask(__name__)

# Initialize BLIP model
def load_model():
    print("Loading BLIP model...")
    processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
    model = BlipForConditionalGeneration.from_pretrained(
        "Salesforce/blip-image-captioning-base",
        torch_dtype=torch.float16,
        device_map="auto"
    )
    print("Model loaded successfully!")
    return processor, model

try:
    processor, model = load_model()
    MODEL_LOADED = True
except Exception as e:
    print(f"Error loading model: {e}")
    MODEL_LOADED = False
    processor, model = None, None

def generate_image_caption(image):
    """Generate caption using BLIP model"""
    if not MODEL_LOADED:
        return "A beautiful image"
    
    inputs = processor(image, return_tensors="pt").to(model.device, torch.float16)
    
    with torch.no_grad():
        out = model.generate(**inputs, max_length=50, num_beams=5)
    
    caption = processor.decode(out[0], skip_special_tokens=True)
    return caption

def generate_hashtags(description, context=""):
    """Generate relevant hashtags based on description and context"""
    # Combine description and context
    text = f"{description} {context}".lower()
    
    # Remove special characters and split into words
    words = re.findall(r'\b[a-z]{3,}\b', text)
    
    # Filter out common words
    common_words = {'the', 'and', 'for', 'with', 'this', 'that', 'from', 'have', 'has', 'was', 'were', 'are', 'you', 'your'}
    filtered_words = [w for w in words if w not in common_words and len(w) > 2]
    
    # Get unique words and create hashtags
    unique_words = list(set(filtered_words))[:7]
    hashtags = ' '.join([f'#{word}' for word in unique_words])
    
    return hashtags if hashtags else "#photo #image #pic #beautiful #art"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_caption():
    try:
        # Check if model is loaded
        if not MODEL_LOADED:
            return jsonify({
                'description': 'Model not loaded',
                'caption': 'Please check that the BLIP model loaded correctly',
                'hashtags': '#error #model'
            })
        
        # Get uploaded file
        if 'image' not in request.files:
            return jsonify({'error': 'No image uploaded'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No image selected'}), 400
        
        # Get context text
        context = request.form.get('context', '')
        
        # Process image
        image = Image.open(io.BytesIO(file.read())).convert('RGB')
        
        # Generate image description
        description = generate_image_caption(image)
        
        # Generate engaging caption (using description + context)
        caption = f"{description}"
        if context:
            caption = f"{context}: {description}"
        
        # Generate hashtags
        hashtags = generate_hashtags(description, context)
        
        return jsonify({
            'description': description,
            'caption': caption,
            'hashtags': hashtags
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Image Caption Generator...")
    print("Access the app at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)