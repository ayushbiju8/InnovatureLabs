import requests
import io
import os
import sys

# Start by checking if we have any products via API, if not, we stop.
base_url = 'http://127.0.0.1:8000/api'
products_res = requests.get(f'{base_url}/products/')
if products_res.status_code != 200:
    print(f"Error fetching products: {products_res.text}")
    sys.exit(1)

products = products_res.json().get('results', [])
if not products:
    print("No products found, please create one first.")
    
    # Let me try to create a Category and a Product directly without auth if possible, or I will use sqlite3
    sys.exit(1)

product_id = products[0]['id']

# Create two dummy images
img1 = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xfc\xff\xff\xff\x7f\x06\x00\x0b\xf6\x02\xfe\xab\xd4\'\x00\x00\x00\x00IEND\xaeB`\x82'
img2ByteArray = io.BytesIO(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xda\x00\x08\x01\x01\x00\x00?\x00\x00\xff\xd9')

files = [
    ('images', ('test1.png', img1, 'image/png')),
    ('images', ('test2.jpg', img2ByteArray.getvalue(), 'image/jpeg'))
]

response = requests.post(f"{base_url}/products/{product_id}/upload-images/", files=files)
print("Valid Upload Response:")
print(response.status_code)
print(response.json())

print("\nTesting Invalid Image Extension:")
bad_files = [
    ('images', ('test.txt', b'this is a text file', 'text/plain'))
]
bad_response = requests.post(f"{base_url}/products/{product_id}/upload-images/", files=bad_files)
print(bad_response.status_code)
print(bad_response.json())
