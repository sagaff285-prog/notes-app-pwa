#!/usr/bin/env python3
from flask import Flask, render_template, request, redirect, url_for, send_file, flash, abort, make_response, send_from_directory
import os
from datetime import datetime
import html
import json

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Use /tmp for PythonAnywhere (writable)
if 'pythonanywhere' in os.environ.get('HOME', ''):
    NOTES_DIR = f'/home/{PYTHONANYWHERE_USER}/notes-data'
else:
    NOTES_DIR = os.path.join(BASE_DIR, 'notes')

os.makedirs(NOTES_DIR, exist_ok=True)

DEFAULT_FOLDERS = ['personal', 'work', 'ideas', 'archive']
for folder in DEFAULT_FOLDERS:
    os.makedirs(os.path.join(NOTES_DIR, folder), exist_ok=True)

def get_folders():
    folders = []
    for item in os.listdir(NOTES_DIR):
        if os.path.isdir(os.path.join(NOTES_DIR, item)):
            folders.append(item)
    return sorted(folders)

def get_notes_in_folder(folder_name):
    folder_path = os.path.join(NOTES_DIR, folder_name)
    notes = []
    if os.path.exists(folder_path):
        for filename in os.listdir(folder_path):
            if filename.endswith('.txt'):
                filepath = os.path.join(folder_path, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                created = datetime.fromtimestamp(os.path.getctime(filepath))
                notes.append({
                    'filename': filename,
                    'title': filename[:-4],
                    'content': content,
                    'created': created.strftime('%Y-%m-%d %H:%M'),
                    'folder': folder_name
                })
    return sorted(notes, key=lambda x: x['created'], reverse=True)

def save_note(folder_name, title, content):
    if not folder_name or folder_name not in get_folders():
        return False
    
    safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
    if not safe_title:
        safe_title = "untitled"
    
    filename = f"{safe_title}.txt"
    folder_path = os.path.join(NOTES_DIR, folder_name)
    filepath = os.path.join(folder_path, filename)
    
    counter = 1
    while os.path.exists(filepath):
        filename = f"{safe_title}_{counter}.txt"
        filepath = os.path.join(folder_path, filename)
        counter += 1
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filename

def delete_note(folder_name, filename):
    filepath = os.path.join(NOTES_DIR, folder_name, filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False

def create_folder(folder_name):
    safe_name = "".join(c for c in folder_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
    if safe_name:
        folder_path = os.path.join(NOTES_DIR, safe_name)
        os.makedirs(folder_path, exist_ok=True)
        return safe_name
    return None

@app.route('/')
def index():
    folders = get_folders()
    folder_stats = {}
    for folder in folders:
        notes = get_notes_in_folder(folder)
        folder_stats[folder] = len(notes)
    return render_template('index.html', folders=folders, folder_stats=folder_stats)

@app.route('/folder/<folder_name>')
def view_folder(folder_name):
    if folder_name not in get_folders():
        abort(404)
    notes = get_notes_in_folder(folder_name)
    return render_template('folder.html', folder_name=folder_name, notes=notes, folders=get_folders())

@app.route('/note/<folder_name>/<filename>')
def view_note(folder_name, filename):
    if folder_name not in get_folders():
        abort(404)
    filepath = os.path.join(NOTES_DIR, folder_name, filename)
    if not os.path.exists(filepath) or not filename.endswith('.txt'):
        abort(404)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    return render_template('note.html',
                         folder_name=folder_name,
                         filename=filename,
                         title=filename[:-4],
                         content=content,
                         folders=get_folders())

@app.route('/create', methods=['GET', 'POST'])
def create_note():
    folders = get_folders()
    if request.method == 'POST':
        folder_name = request.form.get('folder')
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        if not title:
            flash('Please enter a title', 'error')
            return redirect(url_for('create_note'))
        filename = save_note(folder_name, title, content)
        if filename:
            flash(f'Note "{title}" created successfully!', 'success')
            return redirect(url_for('view_note', folder_name=folder_name, filename=filename))
        else:
            flash('Error creating note. Please try again.', 'error')
    return render_template('create.html', folders=folders)

@app.route('/edit/<folder_name>/<filename>', methods=['GET', 'POST'])
def edit_note(folder_name, filename):
    if folder_name not in get_folders():
        abort(404)
    filepath = os.path.join(NOTES_DIR, folder_name, filename)
    if not os.path.exists(filepath):
        abort(404)
    if request.method == 'POST':
        new_content = request.form.get('content', '').strip()
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        flash('Note updated successfully!', 'success')
        return redirect(url_for('view_note', folder_name=folder_name, filename=filename))
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    return render_template('edit.html',
                         folder_name=folder_name,
                         filename=filename,
                         title=filename[:-4],
                         content=content,
                         folders=get_folders())

@app.route('/delete/<folder_name>/<filename>', methods=['POST'])
def delete_note_route(folder_name, filename):
    if delete_note(folder_name, filename):
        flash(f'Note "{filename[:-4]}" deleted successfully!', 'success')
    else:
        flash('Error deleting note.', 'error')
    return redirect(url_for('view_folder', folder_name=folder_name))

@app.route('/create-folder', methods=['GET', 'POST'])
def create_folder_route():
    if request.method == 'POST':
        folder_name = request.form.get('folder_name', '').strip()
        if folder_name:
            created_name = create_folder(folder_name)
            if created_name:
                flash(f'Folder "{created_name}" created successfully!', 'success')
                return redirect(url_for('index'))
            else:
                flash('Error creating folder.', 'error')
        else:
            flash('Please enter a folder name.', 'error')
    return render_template('create_folder.html', folders=get_folders())

@app.route('/download/<folder_name>/<filename>')
def download_note(folder_name, filename):
    filepath = os.path.join(NOTES_DIR, folder_name, filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True, download_name=filename)
    abort(404)

@app.route('/api/sync-note', methods=['POST'])
def sync_note():
    try:
        data = request.json
        folder_name = data.get('folder', 'offline')
        title = data.get('title', '')
        content = data.get('content', '')
        offline_path = os.path.join(NOTES_DIR, 'offline')
        os.makedirs(offline_path, exist_ok=True)
        filename = save_note(folder_name, title, content)
        return json.dumps({'status': 'success', 'filename': filename})
    except Exception as e:
        return json.dumps({'status': 'error', 'message': str(e)}), 500

@app.route('/manifest.json')
def manifest():
    return send_from_directory('static', 'manifest.json')

@app.route('/service-worker.js')
def service_worker():
    response = make_response(send_from_directory('static', 'service-worker.js'))
    response.headers['Cache-Control'] = 'no-cache'
    return response

@app.route('/offline')
def offline():
    return render_template('offline.html')

@app.route('/install')
def install_page():
    return render_template('install.html')

@app.route('/icons/<path:filename>')
def serve_icon(filename):
    return send_from_directory('static/icons', filename)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8081))
    app.run(debug=True, host='0.0.0.0', port=port)
