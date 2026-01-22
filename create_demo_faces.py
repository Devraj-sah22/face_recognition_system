# create_demo_faces.py
import os
import cv2
import numpy as np

def create_demo_faces():
    """Create some demo face images for testing"""
    demo_dir = "data/faces"
    
    # Create demo faces directory
    if not os.path.exists(demo_dir):
        os.makedirs(demo_dir)
    
    # Create sample face images (simple colored squares as placeholders)
    for i, name in enumerate(["John", "Jane", "Admin"]):
        person_dir = os.path.join(demo_dir, name)
        os.makedirs(person_dir, exist_ok=True)
        
        for j in range(3):  # Create 3 images per person
            # Create a simple image (200x200 colored square)
            img = np.zeros((200, 200, 3), dtype=np.uint8)
            color = [(0, 0, 255), (0, 255, 0), (255, 0, 0)][i]  # Different color for each person
            img[:] = color
            
            # Add text
            cv2.putText(img, name, (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(img, f"Sample {j+1}", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Save image
            filename = f"{name}_sample_{j+1}.jpg"
            filepath = os.path.join(person_dir, filename)
            cv2.imwrite(filepath, img)
            print(f"Created: {filepath}")
    
    print(f"\nDemo faces created in {demo_dir}")
    print("You can now train the model and test recognition!")

if __name__ == "__main__":
    create_demo_faces()