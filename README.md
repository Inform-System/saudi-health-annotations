# Saudi Health App Reviews Annotation Platform

Arabic annotation platform for Saudi health app reviews with sentiment, dialect, and topic classification.

## Features

- 🏥 Health app review annotation
- 🎯 Sentiment analysis (Positive/Neutral/Negative)
- 🗣️ Saudi dialect identification
- 📊 Topic modeling
- 📈 Real-time progress tracking
- 👥 Multi-annotator support

## Technologies

- **Backend**: Flask, Flask-Login
- **Database**: MongoDB Atlas
- **Frontend**: HTML, CSS, JavaScript

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/Inform-System/saudi-health-annotations.git
cd saudi-health-annotations
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```bash
MONGO_URI=mongodb+srv://your_username:your_password@cluster0.xxxxx.mongodb.net/
SECRET_KEY=your_secret_key_here
LOGIN_USERNAME=annotator
LOGIN_PASSWORD= your_password
```

### 5. Run Locally

```bash
python app.py
```

Visit `http://localhost:5000/login`

## Deployment on Render.com

### Step 1: Push to GitHub

```bash
git add .
git commit -m "Initial commit"
git push origin main
```

### Step 2: Deploy on Render

1. Go to [Render.com](https://render.com)
2. Click **New +** → **Web Service**
3. Connect your GitHub repository
4. Configure:
   - **Name**: saudi-health-annotations
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: Free

### Step 3: Add Environment Variables in Render

Go to **Environment** tab and add:

- `MONGO_URI` = your MongoDB Atlas connection string
- `SECRET_KEY` = random secret key
- `LOGIN_USERNAME` = annotator
- `LOGIN_PASSWORD` = your_password

### Step 4: Deploy

Click **Create Web Service** and wait for deployment to complete.

## Project Structure

```
.
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore file
├── templates/
│   ├── index.html        # Main annotation interface
│   └── login.html        # Login page
└── README.md             # This file
```

## Usage

1. Login with credentials
2. Enter your name/payment ID
3. Review displays automatically
4. Select:
   - Sentiment (إيجابي/محايد/سلبي)
   - Dialect (حجازية/نجدية/جنوبية/etc.)
   - Topic (رضا عالي/مشاكل تقنية/etc.)
4. Click "إرسال التسمية" to submit
5. Skip difficult reviews with "تخطي"


## Security Notes

- Never commit `.env` file
- Change default passwords before deployment
- Use strong SECRET_KEY in production
- Restrict MongoDB Atlas IP whitelist

## License

## Contact

For questions or issues, please open a GitHub issue.