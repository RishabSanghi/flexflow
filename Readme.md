# FlexFlow AI 🚀

Welcome to FlexFlow AI - Your All-in-One AI Playground! 🎮

## What's This All About? 🤔

Imagine having a Swiss Army knife of AI tools at your fingertips - that's FlexFlow AI! We've brought together the coolest AI models from OpenAI, Anthropic, DeepSeek, Gemini, and Replicate all under one roof.

### ✨ What Can You Do Here?

- 🤖 **Chat with Multiple AI Brains**: Pick your favorite AI model and start chatting!
- 🎨 **Process Images**: Let AI work its magic on your images
- 💳 **Pay-As-You-Go**: Use our credit system - only pay for what you need
- 📱 **Use Anywhere**: Works smoothly on both desktop and mobile
- 🔒 **Secure & Simple**: Easy login, secure payments via Razorpay

### 🎯 Perfect For:
- Developers testing different AI models
- Businesses looking for flexible AI solutions
- Anyone curious about AI capabilities!

Ready to dive in? Let's get you set up! 👇

# Frontend

## Setup Instructions

### Create React app
```bash
npx create-react-app frontend
cd frontend
```

### Install dependencies
```bash
npm install @tailwindcss/forms lucide-react recharts
npm install -D tailwindcss postcss autoprefixer
```

### Initialize Tailwind CSS
```bash
npx tailwindcss init -p
```

### Start the frontend development server
```bash
npm start
```

# Backend

## Setup Instructions

### Navigate to backend directory
```bash
cd backend
```

### Create a virtual environment
```bash
python -m venv testvenv
```

### Activate the virtual environment

For Windows:
```cmd
testvenv\Scripts\activate
```

For macOS/Linux:
```bash
source testvenv/bin/activate
```

### Install dependencies
```bash
pip install -r requirements.txt
```

### Start the backend server
```bash
uvicorn app.main:app --reload
```

## Environment Setup

Create a `.env` file in the backend folder with the following credentials:

```env
# Email Configuration
MAIL_USERNAME="your_email_id"
MAIL_PASSWORD="your_email_app_pwd"
MAIL_SERVER="your_smtp_server"
MAIL_PORT="your_email_port"
MAIL_FROM="your_email_id"

# Database Configuration
MONGO_URI="your_mangodb_uri"
DATABASE_NAME="your_database_name"

# Authentication and Payment
JWT_SECRET_KEY="your_jwt_secret"
RAZORPAY_KEY_ID="your_razorpay_key"
RAZORPAY_SECRET_KEY="your_razorpay_secret"

# AI Service API Keys
OPENAI_API_KEY="your_open_api_key"
ANTHROPIC_API_KEY="your_anthropic_api_key"
DEEPSEEK_API_KEY="your_deepseek_api_key"
GEMINI_API_KEY="your_gemini_api_key"
REPLICATE_API_KEY="your_replicate_api_key"
```