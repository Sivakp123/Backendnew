# Diabetes Risk Prediction API

A Hybrid Machine Learning Pipeline API that predicts diabetes risk with time horizon analysis.

## Features

- **Hybrid ML Pipeline**: Combines Logistic Regression with custom business logic
- **Risk Horizon**: Not just *if* but *when* someone might be at risk
- **RESTful API**: FastAPI-based with automatic documentation
- **Batch Predictions**: Support for multiple patient predictions
- **CORS Enabled**: Ready for frontend integration

## Project Structure

```
dibates/
├── app.py              # FastAPI application
├── diabetes_model.pkl  # Trained ML model
├── scaler.pkl          # Feature scaler
├── test_api.py         # API test suite
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Installation

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Start the API Server

```bash
python app.py
```

The server will start at `http://localhost:8000`

### Step 3: Access API Documentation

Open your browser to:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/

## API Endpoints

### 1. Health Check

```http
GET /
```

**Response:**
```json
{
  "status": "online",
  "api": "Diabetes Risk Prediction",
  "version": "1.0.0"
}
```

### 2. Single Prediction

```http
POST /predict
Content-Type: application/json
```

**Request Body:**
```json
{
  "Age": 45,
  "BMI": 28.5,
  "Smoke": 1,
  "Alcohol": 1,
  "FastFood": 2,
  "Stress": 2,
  "ElectronicDevices": 3,
  "Exercise": 1,
  "Sleep": 2,
  "Water": 1,
  "FamilyHistory": 1,
  "NormalBP": 0
}
```

**Response:**
```json
{
  "prediction": "Diabetes",
  "probability": 72.45,
  "confidence": "Moderate",
  "risk_analysis": {
    "level": "High",
    "horizon": "1-5 years",
    "description": "Multiple risk factors, medical consultation advised"
  },
  "input_summary": {
    "age_risk_score": 2,
    "bmi_risk_score": 2,
    "lifestyle_risk_score": 9,
    "healthy_score": 4
  }
}
```

### 3. Batch Prediction

```http
POST /predict/batch
Content-Type: application/json
```

**Request Body:**
```json
[
  {
    "Age": 30,
    "BMI": 24.0,
    "Smoke": 0,
    "Alcohol": 0,
    "FastFood": 1,
    "Stress": 1,
    "ElectronicDevices": 2,
    "Exercise": 2,
    "Sleep": 2,
    "Water": 2,
    "FamilyHistory": 0,
    "NormalBP": 1
  },
  {
    "Age": 55,
    "BMI": 32.0,
    "Smoke": 1,
    "Alcohol": 1,
    "FastFood": 2,
    "Stress": 2,
    "ElectronicDevices": 2,
    "Exercise": 1,
    "Sleep": 1,
    "Water": 1,
    "FamilyHistory": 1,
    "NormalBP": 0
  }
]
```

## Input Field Descriptions

| Field | Type | Description | Values |
|-------|------|-------------|--------|
| Age | int | Patient age in years | 18-100 |
| BMI | float | Body Mass Index | 15-50 |
| Smoke | int | Smoking habit | 0=No, 1=Yes |
| Alcohol | int | Alcohol consumption | 0=No, 1=Yes |
| FastFood | int | Fast food frequency | 0-3 (Low to High) |
| Stress | int | Stress level | 0-3 (Low to High) |
| ElectronicDevices | int | Daily screen time | 0-3 (Low to High) |
| Exercise | int | Exercise frequency | 0-3 (Low to High) |
| Sleep | int | Sleep quality/duration | 0-3 (Poor to Good) |
| Water | int | Daily water intake | 0-3 (Low to High) |
| FamilyHistory | int | Diabetes in family | 0=No, 1=Yes |
| NormalBP | int | Normal blood pressure | 0=No, 1=Yes |

## Risk Horizon Levels

| Probability | Risk Level | Time Horizon | Action |
|-------------|------------|--------------|--------|
| < 30% | Low | 10-15 years | Maintain healthy lifestyle |
| 30-60% | Moderate | 5-10 years | Lifestyle changes recommended |
| > 60% | High | 1-5 years | Medical consultation advised |

## Testing

Run the test suite:

```bash
# Make sure the server is running first
python app.py

# In a new terminal, run tests
python test_api.py
```

## Example Usage with cURL

### Single Prediction

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "Age": 45,
    "BMI": 28.5,
    "Smoke": 1,
    "Alcohol": 1,
    "FastFood": 2,
    "Stress": 2,
    "ElectronicDevices": 3,
    "Exercise": 1,
    "Sleep": 2,
    "Water": 1,
    "FamilyHistory": 1,
    "NormalBP": 0
  }'
```

### Using Python Requests

```python
import requests

patient = {
    "Age": 45,
    "BMI": 28.5,
    "Smoke": 1,
    "Alcohol": 1,
    "FastFood": 2,
    "Stress": 2,
    "ElectronicDevices": 3,
    "Exercise": 1,
    "Sleep": 2,
    "Water": 1,
    "FamilyHistory": 1,
    "NormalBP": 0
}

response = requests.post("http://localhost:8000/predict", json=patient)
print(response.json())
```

### Using JavaScript Fetch

```javascript
const patient = {
  Age: 45,
  BMI: 28.5,
  Smoke: 1,
  Alcohol: 1,
  FastFood: 2,
  Stress: 2,
  ElectronicDevices: 3,
  Exercise: 1,
  Sleep: 2,
  Water: 1,
  FamilyHistory: 1,
  NormalBP: 0
};

fetch('http://localhost:8000/predict', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(patient)
})
.then(res => res.json())
.then(data => console.log(data));
```

## Deployment

### Production with Uvicorn

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
docker build -t diabetes-api .
docker run -p 8000:8000 diabetes-api
```

## Architecture

```
┌─────────────────┐
│   Client        │
│   (Web/Mobile)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   FastAPI       │
│   Server        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Feature       │
│   Engineering   │
│   - Age Risk    │
│   - BMI Risk    │
│   - Lifestyle   │
│   - Healthy     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Scaler        │
│   (Normalization)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   ML Model      │
│   (Logistic     │
│    Regression)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Risk Horizon  │
│   Interpreter   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   JSON Response │
└─────────────────┘
```

## License

MIT License

## Support

For issues or questions, please open an issue on the repository.
