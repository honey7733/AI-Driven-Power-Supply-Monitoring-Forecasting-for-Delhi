# Delhi Power AI System - Deployment Guide

## 🚀 Quick Deploy to Vercel

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/your-username/delhi-power-ai)

## 📋 Prerequisites

1. **Vercel Account**: Sign up at [vercel.com](https://vercel.com)
2. **Python 3.9+**: Ensure your environment supports Python 3.9
3. **Data Files**: Upload your CSV files to the project directory

## 🔧 Local Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd delhi-power-ai

# Install dependencies
pip install -r requirements.txt

# Run locally
python app.py
```

## 🌐 Vercel Deployment Steps

### Method 1: CLI Deployment (Recommended)

1. **Install Vercel CLI**:
```bash
npm i -g vercel
```

2. **Login to Vercel**:
```bash
vercel login
```

3. **Deploy**:
```bash
vercel --prod
```

### Method 2: GitHub Integration

1. **Push to GitHub**:
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin <your-github-repo>
git push -u origin main
```

2. **Connect to Vercel**:
   - Go to [vercel.com/dashboard](https://vercel.com/dashboard)
   - Click "New Project"
   - Import your GitHub repository
   - Deploy automatically

## ⚙️ Configuration

### Environment Variables (Optional)
Set these in Vercel dashboard under Settings > Environment Variables:

```
PYTHON_VERSION=3.9
DEBUG=false
```

### Build Settings
- **Build Command**: (leave empty)
- **Output Directory**: (leave empty)
- **Install Command**: `pip install -r requirements.txt`

## 📁 Project Structure

```
delhi-power-ai/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── vercel.json           # Vercel configuration
├── README.md             # This file
├── templates/            # HTML templates
│   ├── index.html        # Landing page
│   └── dashboard.html    # Main dashboard
└── static/               # Static files (if any)
```

## 🔍 Troubleshooting

### Common Issues:

1. **Build Timeout**: Reduce dependencies in requirements.txt
2. **Memory Limit**: Use lighter ML models for production
3. **Cold Start**: First request may be slow

### Performance Tips:

1. **Cache Data**: Use Vercel's caching features
2. **Optimize Images**: Compress static assets
3. **Minimal Dependencies**: Only include necessary packages

## 📊 Features

- **Real-time Dashboard**: Live power demand monitoring
- **AI Predictions**: Machine learning forecasts
- **Interactive Charts**: Plotly.js visualizations
- **Responsive Design**: Mobile-friendly interface
- **Multi-DISCOM Support**: All Delhi power distributors

## 🔗 Live Demo

After deployment, your app will be available at:
`https://your-project-name.vercel.app`

## 📞 Support

For issues:
1. Check Vercel deployment logs
2. Verify all files are uploaded
3. Ensure Python version compatibility

## 📄 License

MIT License - feel free to use and modify!

---

**Built with ❤️ for Delhi Power Grid Analysis**