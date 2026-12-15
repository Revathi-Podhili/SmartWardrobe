# Smart Wardrobe – AI-Powered Outfit Recommendation System

## Project Overview

Smart Wardrobe is a web-based application that helps users digitally organize their clothing collections and generate AI-powered outfit suggestions for different occasions.

Users can upload pictures of their clothes, automatically identify clothing categories and colours using AI, manage their digital wardrobe, and receive outfit recommendations based on their selected occasion.

## Features

- **User Authentication:** Secure registration, login and logout.
- **Clothing Upload:** Upload and store clothing images.
- **AI Clothing Detection:** Automatically identify clothing categories and colours.
- **Digital Wardrobe:** View, edit and delete uploaded clothing items.
- **Search and Filters:** Search clothes by category or colour.
- **Sorting:** Sort clothing items by newest, oldest or category.
- **Dashboard:** View wardrobe statistics and category-wise charts.
- **AI Outfit Recommendations:** Generate outfit combinations for Casual, Office, Interview, Party and Wedding occasions.
- **Outfit History:** Save and view previously generated outfit suggestions through Django Admin.

## Technologies Used

| Category | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Django |
| Database | SQLite |
| AI Integration | Groq API |
| Image Processing | Pillow |
| Data Visualization | Chart.js |
| Version Control | Git, GitHub |

## Project Structure

```text
smartwardrobe/
│
├── manage.py
├── README.md
├── .env
│
├── smartwardrobe/
│   ├── settings.py
│   └── urls.py
│
└── wardrobe/
    ├── migrations/
    ├── templates/
    ├── static/
    ├── models.py
    ├── views.py
    ├── forms.py
    ├── admin.py
    └── ai_utils.py
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd smartwardrobe
```

### 2. Create a virtual environment

```bash
python -m venv test
```

### 3. Activate the virtual environment

Windows:

```bash
test\Scripts\activate
```

### 4. Install dependencies

```bash
pip install django pillow groq python-dotenv
```

### 5. Configure environment variables

Create a `.env` file in the project root directory.

```env
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your own Groq API key.

Never upload your actual API key to GitHub.

### 6. Apply database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Create an administrator account

```bash
python manage.py createsuperuser
```

### 8. Run the development server

```bash
python manage.py runserver
```

Open the application:

```text
http://127.0.0.1:8000/
```

Django Admin:

```text
http://127.0.0.1:8000/admin/
```

## AI Integration

The application integrates with the Groq API to:

- Detect clothing categories and colours from uploaded images.
- Generate outfit combinations based on available wardrobe items.
- Provide styling reasons and tips for different occasions.

## Future Enhancements

- Improve clothing recognition accuracy.
- Add more advanced outfit matching based on colour coordination.
- Introduce weather-based outfit recommendations.
- Deploy the application to a cloud platform.

## Author

**Revathi Podhili**

GitHub: [Revathi-Podhili](https://github.com/Revathi-Podhili)