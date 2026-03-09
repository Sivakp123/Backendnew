"""
Diabetes Risk Prediction API
Hybrid ML Pipeline with Risk Horizon Interpretation
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import joblib
import pandas as pd
from pydantic import BaseModel
from typing import Optional

app = FastAPI(
    title="Diabetes Risk Prediction API",
    description="Predicts diabetes risk with time horizon analysis",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the trained model and scaler
try:
    model = joblib.load('diabetes_model.pkl')
    scaler = joblib.load('scaler.pkl')
except FileNotFoundError as e:
    raise RuntimeError(
        "Model files not found. Ensure 'diabetes_model.pkl' and 'scaler.pkl' are in the same directory."
    ) from e


class PatientData(BaseModel):
    """Input schema for patient data"""
    Age: int
    BMI: float
    Smoke: int  # 1 for Yes, 0 for No
    Alcohol: int
    FastFood: int
    Stress: int
    ElectronicDevices: int
    Exercise: int
    Sleep: int
    Water: int
    FamilyHistory: int
    NormalBP: int


class HealthRecommendation:
    """Generate personalized health recommendations based on risk level and lifestyle"""
    
    @staticmethod
    def get_risk_level_recommendations(prob: float) -> list[str]:
        """Get recommendations based on risk probability"""
        recs = []
        
        # HIGH RISK (>= 60%)
        if prob >= 0.60:
            recs.extend([
                "HIGH RISK of developing Diabetes based on lifestyle factors.",
                "Immediate lifestyle modification is strongly required.",
                "Please consult a healthcare professional for proper medical evaluation.",
                "Switch to a low-sugar, high-fiber balanced diet immediately.",
                "Engage in at least 45-60 minutes of physical activity daily.",
                "Focus on structured weight management.",
                "Practice daily stress reduction techniques.",
                "Completely avoid sugary beverages and processed foods."
            ])
        # MODERATE RISK (30% - 60%)
        elif prob >= 0.30:
            recs.extend([
                "MODERATE RISK detected based on lifestyle habits.",
                "Lifestyle improvements are recommended to prevent progression.",
                "Perform at least 30-40 minutes of daily physical activity.",
                "Reduce sugar and refined carbohydrate intake.",
                "Maintain consistent 7-9 hours of sleep.",
                "Improve stress management practices.",
                "Consider periodic health check-ups."
            ])
        # LOW RISK (< 30%)
        else:
            recs.extend([
                "LOW RISK based on current lifestyle.",
                "Continue maintaining healthy dietary habits.",
                "Maintain regular physical activity.",
                "Maintain proper sleep cycle.",
                "Stay well hydrated.",
                "Routine annual health check-up is advised."
            ])
        
        return recs
    
    @staticmethod
    def get_lifestyle_corrections(data: PatientData) -> list[str]:
        """Get personalized lifestyle corrections based on habits"""
        corrections = []
        
        # Smoking
        if data.Smoke == 1:
            corrections.append("Stop smoking or tobacco use to improve insulin sensitivity.")
        
        # Alcohol
        if data.Alcohol == 1:
            corrections.append("Limit alcohol consumption significantly.")
        
        # Fast Food
        if data.FastFood >= 2:
            corrections.append("Reduce fast food intake and prefer home-cooked meals.")
        
        # Stress
        if data.Stress >= 2:
            corrections.append("Engage in yoga, meditation, or relaxation exercises daily.")
        
        # Screen Time
        if data.ElectronicDevices >= 2:
            corrections.append("Reduce screen time and increase outdoor activities.")
        
        # Physical inactivity
        if data.Exercise <= 1:
            corrections.append("Start daily exercise routine (walking, jogging, cycling).")
        
        # Poor sleep
        if data.Sleep <= 1:
            corrections.append("Improve sleep hygiene and maintain fixed sleep schedule.")
        
        # Low water intake
        if data.Water <= 1:
            corrections.append("Increase water intake to 2-3 liters daily.")
        
        # High BMI Risk
        if data.BMI >= 30:
            corrections.append("Work towards gradual weight reduction through balanced diet and exercise.")
        
        # Calculate lifestyle risk score
        lifestyle_risk = data.Smoke + data.Alcohol + data.FastFood + data.Stress + data.ElectronicDevices
        if lifestyle_risk >= 3:
            corrections.append("Multiple unhealthy habits detected. Prioritize systematic habit correction.")
        
        return corrections
    
    @staticmethod
    def generate_full_recommendations(data: PatientData, prob: float) -> dict:
        """Generate complete recommendation package"""
        risk_recs = HealthRecommendation.get_risk_level_recommendations(prob)
        lifestyle_recs = HealthRecommendation.get_lifestyle_corrections(data)
        
        # Priority classification
        if prob >= 0.60:
            priority = "URGENT"
        elif prob >= 0.30:
            priority = "MODERATE"
        else:
            priority = "LOW"
        
        return {
            "priority": priority,
            "risk_level_recommendations": risk_recs,
            "lifestyle_corrections": lifestyle_recs,
            "all_recommendations": risk_recs + lifestyle_recs
        }


def calculate_age_risk(age: int) -> int:
    """Convert age to risk score (0-3)"""
    if age < 30:
        return 0
    elif age < 45:
        return 1
    elif age < 60:
        return 2
    else:
        return 3


def calculate_bmi_risk(bmi: float) -> int:
    """Convert BMI to risk score (0-3)"""
    if bmi < 25:
        return 0
    elif bmi < 30:
        return 1
    elif bmi < 35:
        return 2
    else:
        return 3


def calculate_risk_horizon(probability: float) -> dict:
    """Map probability to risk level and time horizon"""
    if probability < 0.30:
        return {"level": "Low", "horizon": "10-15 years", "description": "Minimal risk factors detected"}
    elif probability < 0.60:
        return {"level": "Moderate", "horizon": "5-10 years", "description": "Some risk factors present, lifestyle changes recommended"}
    else:
        return {"level": "High", "horizon": "1-5 years", "description": "Multiple risk factors, medical consultation advised"}


@app.get("/")
def home():
    """Health check endpoint"""
    return {
        "status": "online",
        "api": "Diabetes Risk Prediction",
        "version": "1.0.0",
        "endpoints": {
            "predict": "POST /predict",
            "docs": "GET /docs"
        }
    }


@app.post("/predict")
def predict_diabetes(data: PatientData):
    """
    Predict diabetes risk based on patient data.
    
    Returns probability score and risk horizon analysis.
    """
    try:
        # 1. Feature Engineering (replicate training logic)
        age_risk = calculate_age_risk(data.Age)
        bmi_risk = calculate_bmi_risk(data.BMI)
        
        # Lifestyle Risk Sum (bad habits)
        lifestyle_risk = (
            data.Smoke + 
            data.Alcohol + 
            data.FastFood + 
            data.Stress + 
            data.ElectronicDevices
        )
        
        # Healthy Score Sum (good habits)
        healthy_score = (
            data.Exercise + 
            data.Sleep + 
            data.Water
        )
        
        # 2. Create feature array in the same order as training
        features = [[
            age_risk,
            bmi_risk,
            lifestyle_risk,
            healthy_score,
            data.FamilyHistory,
            data.NormalBP
        ]]
        
        # 3. Scale features
        scaled_features = scaler.transform(features)
        
        # 4. Get probability prediction
        prob = model.predict_proba(scaled_features)[0, 1]
        prediction = int(model.predict(scaled_features)[0])
        
        # 5. Map to Risk Horizon
        risk_analysis = calculate_risk_horizon(prob)
        
        # 6. Generate Health Recommendations
        recommendations = HealthRecommendation.generate_full_recommendations(data, prob)
        
        # 7. Build response
        result = {
            "prediction": "Diabetes" if prediction == 1 else "No Diabetes",
            "probability": round(prob * 100, 2),
            "confidence": "High" if prob > 0.8 or prob < 0.2 else ("Moderate" if prob > 0.6 or prob < 0.4 else "Low"),
            "risk_analysis": risk_analysis,
            "recommendations": recommendations,
            "input_summary": {
                "age_risk_score": age_risk,
                "bmi_risk_score": bmi_risk,
                "lifestyle_risk_score": lifestyle_risk,
                "healthy_score": healthy_score
            }
        }
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}") from e


@app.post("/predict/batch")
def predict_batch(patients: list[PatientData]):
    """
    Batch prediction for multiple patients.
    """
    results = []
    for i, data in enumerate(patients):
        try:
            # Feature Engineering
            age_risk = calculate_age_risk(data.Age)
            bmi_risk = calculate_bmi_risk(data.BMI)
            lifestyle_risk = data.Smoke + data.Alcohol + data.FastFood + data.Stress + data.ElectronicDevices
            healthy_score = data.Exercise + data.Sleep + data.Water
            
            features = [[age_risk, bmi_risk, lifestyle_risk, healthy_score, data.FamilyHistory, data.NormalBP]]
            scaled_features = scaler.transform(features)
            
            prob = model.predict_proba(scaled_features)[0, 1]
            prediction = int(model.predict(scaled_features)[0])
            risk_analysis = calculate_risk_horizon(prob)
            recommendations = HealthRecommendation.generate_full_recommendations(data, prob)
            
            results.append({
                "patient_id": i + 1,
                "prediction": "Diabetes" if prediction == 1 else "No Diabetes",
                "probability": round(prob * 100, 2),
                "risk_analysis": risk_analysis,
                "recommendations": recommendations
            })
        except Exception as e:
            results.append({
                "patient_id": i + 1,
                "error": str(e)
            })
    
    return {"batch_results": results, "total": len(results)}


@app.post("/recommendations")
def get_recommendations(data: PatientData):
    """
    Get personalized health recommendations without running prediction.
    Useful for getting lifestyle advice based on current habits.
    """
    # Calculate approximate risk based on inputs
    age_risk = calculate_age_risk(data.Age)
    bmi_risk = calculate_bmi_risk(data.BMI)
    lifestyle_risk = data.Smoke + data.Alcohol + data.FastFood + data.Stress + data.ElectronicDevices
    healthy_score = data.Exercise + data.Sleep + data.Water
    
    # Simple heuristic for recommendation priority
    if lifestyle_risk >= 4 or bmi_risk >= 3 or age_risk >= 3:
        priority = "HIGH"
    elif lifestyle_risk >= 2 or bmi_risk >= 2:
        priority = "MODERATE"
    else:
        priority = "LOW"
    
    lifestyle_corrections = HealthRecommendation.get_lifestyle_corrections(data)
    
    return {
        "priority": priority,
        "lifestyle_corrections": lifestyle_corrections,
        "health_tips": {
            "diet": "Focus on whole grains, vegetables, lean proteins, and healthy fats.",
            "exercise": "Aim for 150 minutes of moderate aerobic activity per week.",
            "sleep": "Maintain 7-9 hours of quality sleep nightly.",
            "hydration": "Drink 2-3 liters of water daily.",
            "stress": "Practice mindfulness, yoga, or deep breathing exercises."
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
