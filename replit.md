# Recipe Catalog Application

## Overview

This is a web-based recipe catalog application built with Flask that allows users to register, login, and manage their own recipe collections. The application features a modern, responsive design with Indonesian language interface and dark elegant theme. Users can create accounts, add new recipes with ingredients and cooking steps, and browse through their recipe collection in an organized grid layout. All recipes are visible to all users, creating a community recipe sharing platform.

## Recent Changes

### September 22, 2025
- **Complete Application Implementation**: Built full-stack Flask recipe catalog application
- **Authentication System**: Implemented secure user registration and login with password hashing
- **Recipe Management**: Added dynamic form for adding recipes with ingredients and cooking steps
- **Security Enhancements**: Added CSRF protection and server-side validation
- **UI/UX**: Implemented dark elegant theme with responsive design and glassmorphism effects

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templates with a base template system for consistent layout
- **Styling**: Custom CSS with modern gradient backgrounds, glassmorphism effects, and responsive grid layouts
- **JavaScript**: Vanilla JavaScript for dynamic form interactions, including adding/removing ingredients and steps
- **UI Components**: Card-based design pattern for recipes, forms, and authentication pages

### Backend Architecture
- **Framework**: Flask with session-based authentication
- **Security**: CSRF protection using Flask-WTF, password hashing with Werkzeug
- **Session Management**: Flask sessions for user authentication state
- **Data Storage**: JSON file-based storage system with separate files for users and recipes
- **File Structure**: Modular organization with templates, static assets, and data directories

### Authentication System
- **User Registration**: Username/password registration with password confirmation
- **Login System**: Session-based authentication with secure password verification
- **Access Control**: Route protection requiring login for recipe management features
- **Session Security**: Configurable secret key for session encryption

### Data Management
- **Storage Pattern**: JSON files for persistent data storage (users.json, recipes.json)
- **Data Initialization**: Automatic creation of data files and directories on startup
- **Recipe Structure**: Recipes include name, image URL, ingredients list, cooking steps, author, and creation timestamp
- **User Structure**: Simple username/password hash storage system

### Form Handling
- **Dynamic Forms**: JavaScript-powered dynamic addition/removal of ingredient and step fields
- **Validation**: Client-side and server-side form validation
- **CSRF Protection**: All forms include CSRF tokens for security

## External Dependencies

### Python Packages
- **Flask**: Web framework for routing, templating, and session management
- **Werkzeug**: Password hashing and security utilities
- **Flask-WTF**: CSRF protection and form handling

### Frontend Dependencies
- **Custom CSS**: No external CSS frameworks, using custom styling with modern CSS features
- **Vanilla JavaScript**: No external JavaScript libraries, using native DOM manipulation

### Environment Configuration
- **Session Secret**: Configurable via SESSION_SECRET environment variable
- **File System**: Local file system for data persistence (data/ directory)

### Data Storage
- **JSON Files**: Local JSON file storage for users and recipes
- **File Structure**: Organized data directory with separate files for different data types