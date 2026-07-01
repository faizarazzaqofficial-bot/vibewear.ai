# VibeWear AI - Intelligent Fashion Recommendation System

![VibeWear AI](https://img.shields.io/badge/VibeWear-AI-purple)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

VibeWear AI is a full-stack web application that provides intelligent outfit recommendations based on your wardrobe, weather conditions, and occasion. Built with Flask, SQLAlchemy, and modern web technologies.

## ✨ Features

- 🤖 **AI-Powered Recommendations** - Smart outfit suggestions based on color theory and style principles
- 🌤️ **Weather Integration** - Real-time weather-aware styling recommendations
- 👕 **Virtual Wardrobe** - Upload and organize your clothing collection
- 🛍️ **Smart Shopping** - Get suggestions for missing wardrobe pieces
- 📊 **Wardrobe Analytics** - Insights into your clothing patterns and usage
- 🎨 **Beautiful 3D UI** - Modern glassmorphism design with smooth animations
- 📱 **Responsive Design** - Works seamlessly on desktop, tablet, and mobile

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd vibewear-ai
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://127.0.0.1:5000`

## 📁 Project Structure

```
vibewear-ai/
├── app.py                  # Main Flask application entry point
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── models/                # Database models
│   ├── __init__.py        # SQLAlchemy models (User, ClothingItem, Outfit, etc.)
├── routes/                # Flask blueprints
│   ├── __init__.py        # Route exports
│   ├── auth.py            # Authentication routes
│   ├── main.py            # Main page routes
│   ├── wardrobe.py        # Wardrobe management routes
│   ├── outfit.py          # Outfit generator routes
│   └── shop.py            # Shop/e-commerce routes
├── services/              # Business logic
│   ├── __init__.py
│   ├── ai_recommendation.py   # AI recommendation engine
│   └── weather_service.py     # Weather API integration
├── utils/                 # Utility functions
│   └── __init__.py        # Helper functions
├── static/                # Static assets
│   ├── css/               # Stylesheets
│   │   ├── main.css       # Main styles
│   │   ├── 3d-effects.css # 3D animations
│   │   └── animations.css # Animation keyframes
│   ├── js/                # JavaScript files
│   │   ├── main.js        # Main JavaScript
│   │   ├── 3d-effects.js  # 3D interactions
│   │   └── animations.js  # Animation utilities
│   └── images/            # Image uploads
└── templates/             # HTML templates
    ├── base.html          # Base template
    ├── index.html         # Landing page
    ├── dashboard.html     # User dashboard
    ├── features.html      # Features page
    ├── about.html         # About page
    ├── auth/              # Authentication templates
    ├── wardrobe/          # Wardrobe templates
    ├── outfit/            # Outfit generator templates
    ├── shop/              # Shop templates
    └── errors/            # Error pages
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
SECRET_KEY=your-secret-key-here
OPENWEATHER_API_KEY=your-openweather-api-key
```

### Weather API

To enable real-time weather data:

1. Sign up for a free API key at [OpenWeatherMap](https://openweathermap.org/api)
2. Add your API key to the `.env` file
3. Restart the application

Without an API key, the app will use mock weather data for demonstration.

## 🗄️ Database

The application uses SQLite with SQLAlchemy ORM. The database is automatically created on first run.

### Database Schema

- **User** - User accounts and preferences
- **ClothingItem** - Individual clothing items
- **Outfit** - Saved outfit combinations
- **OutfitItems** - Many-to-many relationship table
- **PurchaseLink** - E-commerce links for missing items
- **WeatherCache** - Cached weather data

## 🎨 UI/UX Features

- **Glassmorphism Design** - Modern frosted glass effects
- **3D Card Effects** - Interactive tilt and depth animations
- **Smooth Transitions** - Page transitions and hover effects
- **Particle Background** - Animated background particles
- **Loading Animations** - Elegant loading states
- **Responsive Layout** - Mobile-first design approach

## 🔒 Security

- Password hashing with Werkzeug
- CSRF protection on forms
- Session management
- Input validation and sanitization
- Secure file upload handling

## 🛠️ Development

### Running in Debug Mode

```bash
python app.py
```

### Running in Production

Use Gunicorn for production deployment:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Adding New Features

1. Create routes in the appropriate `routes/` file
2. Add templates in `templates/` directory
3. Update models in `models/__init__.py` if needed
4. Add static assets to `static/` directory

## 🧪 Testing

Run tests with pytest:

```bash
pytest
```

## 📝 API Endpoints

### Authentication
- `GET/POST /auth/login` - User login
- `GET/POST /auth/register` - User registration
- `GET /auth/logout` - User logout
- `GET/POST /auth/profile` - User profile

### Wardrobe
- `GET /wardrobe/` - View all items
- `GET/POST /wardrobe/add` - Add new item
- `GET /wardrobe/item/<id>` - View item details
- `GET/POST /wardrobe/item/<id>/edit` - Edit item
- `POST /wardrobe/item/<id>/delete` - Delete item

### Outfit Generator
- `GET /outfit/generator` - Outfit generator page
- `POST /outfit/generate` - Generate outfits (AJAX)
- `GET /outfit/my-outfits` - View saved outfits

### Shop
- `GET /shop/` - Shop homepage
- `GET /shop/category/<category>` - Category page
- `GET /shop/search` - Search items

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Flask](https://flask.palletsprojects.com/) - Web framework
- [SQLAlchemy](https://www.sqlalchemy.org/) - Database ORM
- [OpenWeatherMap](https://openweathermap.org/) - Weather API
- [Font Awesome](https://fontawesome.com/) - Icons
- [Google Fonts](https://fonts.google.com/) - Typography

## 📞 Support

For support, email hello@vibewear.ai or open an issue on GitHub.

---

Made with ❤️ by the VibeWear AI Team