# EduShare - Online Notes Sharing Portal

A comprehensive web-based platform for sharing and accessing academic notes, built with Flask and modern web technologies.

## 🚀 Features

- **User Authentication**: Admin and Student login system
- **File Management**: Upload, browse, and download academic notes
- **Categorization**: Organize notes by subject and semester
- **Rating System**: Rate and review uploaded notes
- **Search & Filter**: Find notes by title, subject, or semester
- **User Profiles**: Track uploads, downloads, and ratings
- **Responsive Design**: Modern UI with Tailwind CSS
- **File Security**: Secure file storage with proper permissions

## 🛠️ Technical Stack

- **Frontend**: HTML5, CSS3, Tailwind CSS, JavaScript
- **Backend**: Flask (Python)
- **Database**: SQLite
- **Storage**: Linux file system (`/var/www/notes`)
- **Web Server**: Nginx
- **WSGI Server**: Gunicorn
- **OS**: Ubuntu

## 📋 Prerequisites

- Ubuntu 18.04+ or similar Linux distribution
- Python 3.7+
- Internet connection for package installation

## 🚀 Quick Deployment

1. **Clone or download the project files**
2. **Make the deployment script executable:**
   ```bash
   chmod +x deploy.sh
   ```

3. **Run the deployment script:**
   ```bash
   sudo ./deploy.sh
   ```

4. **Access the application:**
   - Open your browser and go to `http://localhost`
   - Default admin credentials:
     - Username: `admin`
     - Password: `admin123`

## 📁 Project Structure

```
edushare/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── deploy.sh             # Deployment script
├── README.md             # This file
└── templates/
    └── index.html        # Frontend template
```

## 🔧 Manual Installation

If you prefer manual installation:

### 1. Install Dependencies
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv nginx -y
```

### 2. Set Up Application Directory
```bash
sudo mkdir -p /var/www/edushare
sudo mkdir -p /var/www/notes
sudo chown -R www-data:www-data /var/www/edushare
sudo chown -R www-data:www-data /var/www/notes
```

### 3. Install Python Dependencies
```bash
cd /var/www/edushare
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Configure Services
- Copy the systemd service file from `deploy.sh`
- Copy the nginx configuration from `deploy.sh`
- Start and enable services

## 🎯 Usage

### For Students:
1. Register for a new account
2. Browse available notes by subject/semester
3. Download notes you need
4. Upload your own notes to share
5. Rate notes you've used

### For Admins:
1. Login with admin credentials
2. Manage all uploaded notes
3. Monitor user activity
4. Delete inappropriate content

## 🔒 Security Features

- Password hashing with Werkzeug
- File type validation
- Secure file upload handling
- Session-based authentication
- Proper file permissions
- Input validation and sanitization

## 📊 API Endpoints

- `POST /api/register` - User registration
- `POST /api/login` - User login
- `POST /api/logout` - User logout
- `GET /api/notes` - Get notes with filtering
- `POST /api/notes` - Upload new note
- `GET /api/notes/{id}/download` - Download note
- `POST /api/notes/{id}/rate` - Rate a note
- `GET /api/user/profile` - Get user profile
- `GET /api/user/notes` - Get user's uploads
- `GET /api/stats` - Get portal statistics

## 🗄️ Database Schema

### Users Table
- `id` - Primary key
- `username` - Unique username
- `email` - Unique email
- `password_hash` - Hashed password
- `role` - 'admin' or 'student'
- `full_name` - User's full name
- `created_at` - Registration timestamp

### Notes Table
- `id` - Primary key
- `title` - Note title
- `subject` - Subject category
- `semester` - Semester number
- `description` - Note description
- `filename` - Original filename
- `file_path` - Server file path
- `file_size` - File size in bytes
- `file_type` - File extension
- `upload_date` - Upload timestamp
- `download_count` - Download counter
- `rating` - Average rating
- `rating_count` - Number of ratings
- `author_id` - Foreign key to Users

### Ratings Table
- `id` - Primary key
- `note_id` - Foreign key to Notes
- `user_id` - Foreign key to Users
- `rating` - Rating value (1-5)
- `created_at` - Rating timestamp

## 🔧 Configuration

### Environment Variables
- `SECRET_KEY` - Flask secret key (change in production)
- `UPLOAD_FOLDER` - File upload directory
- `MAX_CONTENT_LENGTH` - Maximum file size

### File Permissions
- Application files: `www-data:www-data` with `755` permissions
- Upload directory: `www-data:www-data` with `755` permissions
- Database file: `www-data:www-data` with `644` permissions

## 📝 Logging

- Application logs: `journalctl -u edushare -f`
- Nginx logs: `/var/log/nginx/error.log`
- Access logs: `/var/log/nginx/access.log`

## 🔄 Backup & Maintenance

### Automated Backups
The deployment script sets up daily backups at 2 AM:
- Database backup to `/var/backups/edushare/`
- File backup to compressed archives
- Automatic cleanup of old backups (7 days retention)

### Manual Backup
```bash
sudo /usr/local/bin/backup-edushare.sh
```

### Service Management
```bash
# Restart application
sudo systemctl restart edushare

# Restart web server
sudo systemctl restart nginx

# View logs
sudo journalctl -u edushare -f
```

## 🐛 Troubleshooting

### Common Issues:

1. **Permission Denied Errors**
   ```bash
   sudo chown -R www-data:www-data /var/www/edushare
   sudo chown -R www-data:www-data /var/www/notes
   ```

2. **Database Not Found**
   ```bash
   cd /var/www/edushare
   sudo -u www-data ./venv/bin/python3 -c "from app import app, db; app.app_context().push(); db.create_all()"
   ```

3. **Service Won't Start**
   ```bash
   sudo systemctl status edushare
   sudo journalctl -u edushare -f
   ```

4. **Nginx Configuration Issues**
   ```bash
   sudo nginx -t
   sudo systemctl reload nginx
   ```

## 🔄 Updates

To update the application:
1. Stop the service: `sudo systemctl stop edushare`
2. Backup current version
3. Replace files with new version
4. Update dependencies if needed: `pip install -r requirements.txt`
5. Restart service: `sudo systemctl start edushare`

## 📞 Support

For issues or questions:
1. Check the logs for error messages
2. Verify file permissions
3. Ensure all services are running
4. Check nginx configuration

## 📄 License

This project is created for educational purposes. Please ensure compliance with your institution's policies regarding file sharing and academic integrity.

---

**🎓 Happy Learning with EduShare Portal!**

