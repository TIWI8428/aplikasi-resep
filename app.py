from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, make_response, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask_wtf.csrf import CSRFProtect, CSRFError
import json
import os
from datetime import datetime
import uuid

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key')
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Enable CSRF protection
csrf = CSRFProtect(app)

# Data files
USERS_FILE = 'data/users.json'
RECIPES_FILE = 'data/recipes.json'

# Initialize data files if they don't exist
def init_data_files():
    os.makedirs('data', exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w') as f:
            json.dump({}, f)
    
    if not os.path.exists(RECIPES_FILE):
        with open(RECIPES_FILE, 'w') as f:
            json.dump([], f)

# Helper functions
def load_users():
    try:
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def load_recipes():
    try:
        with open(RECIPES_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_recipes(recipes):
    with open(RECIPES_FILE, 'w') as f:
        json.dump(recipes, f, indent=2)

@app.route('/')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    recipes = load_recipes()
    response = make_response(render_template('home.html', recipes=recipes))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        users = load_users()
        
        if username in users and check_password_hash(users[username]['password'], password):
            session['username'] = username
            session['user_id'] = users[username]['id']
            return redirect(url_for('index'))
        else:
            flash('Username atau password salah')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if password != confirm_password:
            flash('Password dan konfirmasi password tidak sama')
            return render_template('register.html')
        
        users = load_users()
        
        if username in users:
            flash('Username sudah digunakan')
            return render_template('register.html')
        
        users[username] = {
            'id': str(uuid.uuid4()),
            'password': generate_password_hash(password),
            'created_at': datetime.now().isoformat()
        }
        
        save_users(users)
        flash('Registrasi berhasil! Silakan login.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('user_id', None)
    return redirect(url_for('login'))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        new_username = request.form['username'].strip()
        current_username = session['username']
        
        if not new_username:
            flash('Username tidak boleh kosong!')
            return redirect(url_for('profile'))
        
        users = load_users()
        
        # Check if new username already exists (except current user)
        if new_username != current_username and new_username in users:
            flash('Username sudah digunakan!')
            return redirect(url_for('profile'))
        
        # Update username in users file
        if new_username != current_username:
            user_data = users[current_username]
            del users[current_username]
            users[new_username] = user_data
            save_users(users)
            
            # Update recipes author field
            recipes = load_recipes()
            for recipe in recipes:
                if recipe['author'] == current_username:
                    recipe['author'] = new_username
            save_recipes(recipes)
            
            # Update session
            session['username'] = new_username
            flash('Username berhasil diupdate!')
        
        return redirect(url_for('profile'))
    
    # Get user's recipes
    recipes = load_recipes()
    user_recipes = [recipe for recipe in recipes if recipe['author'] == session['username']]
    
    return render_template('profile.html', user_recipes=user_recipes)

@app.route('/add_recipe', methods=['GET', 'POST'])
def add_recipe():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Handle image upload
        image_filename = ''
        print(f"DEBUG: request.files keys: {list(request.files.keys())}")
        if 'image' in request.files:
            file = request.files['image']
            print(f"DEBUG: file object: {file}")
            print(f"DEBUG: file.filename: {file.filename}")
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                print(f"DEBUG: secure filename: {filename}")
                # Create unique filename to prevent conflicts
                unique_filename = f"{uuid.uuid4().hex}_{filename}"
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                print(f"DEBUG: full file path: {file_path}")
                # Ensure upload directory exists
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                file.save(file_path)
                image_filename = unique_filename
                print(f"DEBUG: saved image as: {image_filename}")
            else:
                print(f"DEBUG: file validation failed - file: {file}, filename: {file.filename if file else 'None'}")
        else:
            print("DEBUG: no 'image' key in request.files")
        
        # Get and filter form data
        ingredients = [ing.strip() for ing in request.form.getlist('ingredients[]') if ing.strip()]
        steps = [step.strip() for step in request.form.getlist('steps[]') if step.strip()]
        recipe_name = request.form['name'].strip()
        
        # Server-side validation: require at least one ingredient and one step
        if not ingredients:
            flash('Harap tambahkan minimal satu bahan!')
            return render_template('add_recipe.html')
        
        if not steps:
            flash('Harap tambahkan minimal satu langkah!')
            return render_template('add_recipe.html')
        
        if not recipe_name:
            flash('Nama resep tidak boleh kosong!')
            return render_template('add_recipe.html')
        
        recipe = {
            'id': str(uuid.uuid4()),
            'name': recipe_name,
            'image': image_filename,
            'ingredients': ingredients,
            'steps': steps,
            'author': session['username'],
            'author_id': session['user_id'],
            'created_at': datetime.now().isoformat()
        }
        
        recipes = load_recipes()
        recipes.append(recipe)
        save_recipes(recipes)
        
        flash('Resep berhasil ditambahkan!')
        return redirect(url_for('index'))
    
    return render_template('add_recipe.html')

@app.route('/recipe/<recipe_id>')
def recipe_detail(recipe_id):
    """Display detailed view of a recipe"""
    recipes = load_recipes()
    recipe = None
    
    for r in recipes:
        if r['id'] == recipe_id:
            recipe = r
            break
    
    if not recipe:
        flash('Resep tidak ditemukan')
        return redirect(url_for('index'))
    
    return render_template('recipe_detail.html', recipe=recipe)

@app.route('/edit_recipe/<recipe_id>', methods=['GET', 'POST'])
def edit_recipe(recipe_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    
    recipes = load_recipes()
    recipe = None
    
    for r in recipes:
        if r['id'] == recipe_id and r['author'] == session['username']:
            recipe = r
            break
    
    if not recipe:
        flash('Resep tidak ditemukan atau Anda tidak memiliki akses!')
        return redirect(url_for('profile'))
    
    if request.method == 'POST':
        # Handle image upload
        image_filename = recipe['image']  # Keep existing image by default
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                # Delete old image if exists
                if recipe['image']:
                    old_file_path = os.path.join(app.config['UPLOAD_FOLDER'], recipe['image'])
                    if os.path.exists(old_file_path):
                        os.remove(old_file_path)
                
                filename = secure_filename(file.filename)
                unique_filename = f"{uuid.uuid4().hex}_{filename}"
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                file.save(file_path)
                image_filename = unique_filename
        
        # Get and filter form data
        ingredients = [ing.strip() for ing in request.form.getlist('ingredients[]') if ing.strip()]
        steps = [step.strip() for step in request.form.getlist('steps[]') if step.strip()]
        recipe_name = request.form['name'].strip()
        
        # Server-side validation
        if not ingredients:
            flash('Harap tambahkan minimal satu bahan!')
            return render_template('edit_recipe.html', recipe=recipe)
        
        if not steps:
            flash('Harap tambahkan minimal satu langkah!')
            return render_template('edit_recipe.html', recipe=recipe)
        
        if not recipe_name:
            flash('Nama resep tidak boleh kosong!')
            return render_template('edit_recipe.html', recipe=recipe)
        
        # Update recipe
        recipe['name'] = recipe_name
        recipe['image'] = image_filename
        recipe['ingredients'] = ingredients
        recipe['steps'] = steps
        
        save_recipes(recipes)
        flash('Resep berhasil diupdate!')
        return redirect(url_for('profile'))
    
    return render_template('edit_recipe.html', recipe=recipe)

@app.route('/delete_recipe/<recipe_id>', methods=['POST'])
def delete_recipe(recipe_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    
    recipes = load_recipes()
    recipe_to_delete = None
    recipe_index = None
    
    for i, recipe in enumerate(recipes):
        if recipe['id'] == recipe_id and recipe['author'] == session['username']:
            recipe_to_delete = recipe
            recipe_index = i
            break
    
    if not recipe_to_delete:
        flash('Resep tidak ditemukan atau Anda tidak memiliki akses!')
        return redirect(url_for('profile'))
    
    # Delete image file if exists
    if recipe_to_delete['image']:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], recipe_to_delete['image'])
        if os.path.exists(file_path):
            os.remove(file_path)
    
    # Remove recipe from list
    recipes.pop(recipe_index)
    save_recipes(recipes)
    
    flash('Resep berhasil dihapus!')
    return redirect(url_for('profile'))

@app.errorhandler(CSRFError)
def csrf_error(e):
    flash('Sesi telah berakhir. Silakan coba lagi.')
    return redirect(url_for('login'))

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.errorhandler(413)
def request_too_large(e):
    flash('File terlalu besar. Maksimal 16MB.')
    return redirect(url_for('add_recipe'))

@app.errorhandler(500)
def internal_error(error):
    flash('Terjadi kesalahan server. Silakan coba lagi.')
    return redirect(url_for('index') if 'username' in session else url_for('login'))

if __name__ == '__main__':
    init_data_files()
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)