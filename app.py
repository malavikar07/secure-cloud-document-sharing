from flask import Flask, request, render_template
import os

from crypto.aes import encrypt_file, decrypt_file
from crypto.hash import generate_hash
from flask import render_template

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    data = file.read()

    key, nonce, encrypted = encrypt_file(data)

    # Save encrypted file
    with open("storage/encrypted.bin", "wb") as f:
        f.write(encrypted)

    # ✅ Save ORIGINAL file (for SHA verification)
    with open("storage/original.bin", "wb") as f:
        f.write(data)

    # Save hash of original
    file_hash = generate_hash(data)
    with open("storage/hash.txt", "w") as f:
        f.write(file_hash)

    # Save key + nonce
    with open("storage/key.bin", "wb") as f:
        f.write(key)

    with open("storage/nonce.bin", "wb") as f:
        f.write(nonce)

    return "File uploaded successfully!"
@app.route('/decrypt')
def decrypt():
    from crypto.aes import decrypt_file

    with open("storage/encrypted.bin", "rb") as f:
        encrypted = f.read()

    with open("storage/key.bin", "rb") as f:
        key = f.read()

    with open("storage/nonce.bin", "rb") as f:
        nonce = f.read()

    decrypted_data = decrypt_file(key, nonce, encrypted)

    print(decrypted_data)  # 👈 DEBUG

    return render_template(
        "decrypt.html",
        content=decrypted_data.decode(errors="ignore")
    )

@app.route('/verify')
def verify():
    from crypto.hash import generate_hash

    with open("storage/original.bin", "rb") as f:
        data = f.read()

    new_hash = generate_hash(data)

    with open("storage/hash.txt", "r") as f:
        original_hash = f.read()

    if new_hash == original_hash:
        status = "success"
        message = "✅ File is intact. Hash matches"
    else:
        status = "fail"
        message = "❌ File has been modified!"

    return render_template(
        "verify.html",
        message=message,
        status=status,
        original_hash=original_hash,
        new_hash=new_hash
    )
if __name__ == '__main__':
    app.run(debug=True)