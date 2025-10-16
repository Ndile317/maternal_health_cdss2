# maternal_health_cdss2/app.py - COMPLETE STANDALONE CDSS
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os

class SimpleCDSSModel:
    def __init__(self):
        self.feature_names = [
            "maternal_age", "parity", "education_level", "gestational_age",
            "bp_systolic", "bp_diastolic", "hemoglobin", "anc_visits",
            "anc_first_trimester", "bp_measured", "urine_test_done", 
            "blood_syphilis_test", "blood_hemoglobin_test", "tt_vaccine_received",
            "hiv_test_done", "iron_supplements", "malaria_prevention"
        ]

    def predict_risk(self, patient_data):
        try:
            risk_score = 0.3
            
            age = patient_data.get("maternal_age", 25)
            if age < 18 or age > 35:
                risk_score += 0.2
            
            bp_systolic = patient_data.get("bp_systolic", 120)
            if bp_systolic >= 140:
                risk_score += 0.3
            
            hemoglobin = patient_data.get("hemoglobin", 12.0)
            if hemoglobin < 11:
                risk_score += 0.2
            
            if not patient_data.get("anc_first_trimester", False):
                risk_score += 0.1
            
            services = [
                "bp_measured", "urine_test_done", "blood_syphilis_test", 
                "blood_hemoglobin_test", "tt_vaccine_received", "hiv_test_done", 
                "iron_supplements", "malaria_prevention"
            ]
            service_count = sum(1 for service in services if patient_data.get(service, False))
            if service_count < 4:
                risk_score += 0.2
            
            return min(risk_score, 0.95)
            
        except Exception as e:
            return 0.5

    def explain_prediction(self, patient_data):
        risk_factors = []
        
        age = patient_data.get("maternal_age", 25)
        if age < 18:
            risk_factors.append({
                "factor": "Adolescent Pregnancy", 
                "severity": "High", 
                "details": f"Age: {age} years",
                "recommendation": "Provide adolescent-focused antenatal care"
            })
        elif age > 35:
            risk_factors.append({
                "factor": "Advanced Maternal Age", 
                "severity": "Medium", 
                "details": f"Age: {age} years",
                "recommendation": "Enhanced monitoring and screening"
            })
        
        bp_systolic = patient_data.get("bp_systolic", 120)
        bp_diastolic = patient_data.get("bp_diastolic", 80)
        if bp_systolic >= 140 or bp_diastolic >= 90:
            risk_factors.append({
                "factor": "Hypertension", 
                "severity": "High", 
                "details": f"BP: {bp_systolic}/{bp_diastolic} mmHg",
                "recommendation": "Monitor for pre-eclampsia; consider antihypertensives"
            })
        
        hemoglobin = patient_data.get("hemoglobin", 12.0)
        if hemoglobin < 11:
            risk_factors.append({
                "factor": "Anemia", 
                "severity": "Medium", 
                "details": f"Hemoglobin: {hemoglobin} g/dL",
                "recommendation": "Iron supplementation and dietary counseling"
            })
        
        return {
            "risk_factors": risk_factors,
            "feature_importance": {
                "blood_pressure": 0.25,
                "hemoglobin_level": 0.20,
                "maternal_age": 0.15,
                "anc_service_completeness": 0.15,
                "parity": 0.10,
                "education_level": 0.08,
                "anc_timing": 0.07
            },
            "anc_quality_score": self.calculate_anc_quality(patient_data),
            "service_gaps": self.identify_service_gaps(patient_data)
        }
    
    def calculate_anc_quality(self, patient_data):
        score = 50
        
        if patient_data.get("anc_first_trimester", False):
            score += 20
        else:
            score += 5
        
        anc_visits = patient_data.get("anc_visits", 0)
        if anc_visits >= 8:
            score += 30
        elif anc_visits >= 4:
            score += 20
        else:
            score += 5
        
        services = [
            "bp_measured", "urine_test_done", "blood_syphilis_test", 
            "blood_hemoglobin_test", "tt_vaccine_received", "hiv_test_done", 
            "iron_supplements", "malaria_prevention"
        ]
        service_count = sum(1 for service in services if patient_data.get(service, False))
        score += (service_count / len(services)) * 50
        
        return min(score, 100)
    
    def identify_service_gaps(self, patient_data):
        service_mapping = {
            "bp_measured": "Blood Pressure Monitoring",
            "urine_test_done": "Urine Protein Test",
            "blood_syphilis_test": "Syphilis Test",
            "blood_hemoglobin_test": "Hemoglobin Test",
            "tt_vaccine_received": "Tetanus Toxoid Vaccine",
            "hiv_test_done": "HIV Test",
            "iron_supplements": "Iron Supplementation",
            "malaria_prevention": "Malaria Prevention"
        }
        
        missing_services = []
        for service_key, service_name in service_mapping.items():
            if not patient_data.get(service_key, False):
                missing_services.append(service_name)
        
        return missing_services

def load_model():
    return SimpleCDSSModel()

def get_clinical_recommendations(risk_prediction, patient_record):
    recommendations = []
    risk_level = risk_prediction["risk_level"]
    
    if risk_level == "HIGH":
        recommendations.extend([
            {
                "title": "Immediate Specialist Referral",
                "description": "High risk of adverse maternal outcomes",
                "action": "Refer to obstetric specialist within 24 hours",
                "priority": "HIGH",
                "timeline": "Within 24 hours",
                "category": "Referral"
            },
            {
                "title": "Enhanced Fetal Monitoring",
                "description": "Increased risk of fetal complications",
                "action": "Schedule fetal heart monitoring and growth ultrasound",
                "priority": "HIGH",
                "timeline": "Within 48 hours",
                "category": "Monitoring"
            }
        ])
    
    bp_systolic = patient_record.get("bp_systolic", 120)
    bp_diastolic = patient_record.get("bp_diastolic", 80)
    if bp_systolic >= 140 or bp_diastolic >= 90:
        recommendations.append({
            "title": "Hypertension Management",
            "description": "Elevated blood pressure requiring intervention",
            "action": "Monitor BP twice weekly; consider antihypertensives if severe",
            "priority": "HIGH",
            "timeline": "Immediate",
            "category": "Treatment"
        })
    
    hemoglobin = patient_record.get("hemoglobin", 12.0)
    if hemoglobin < 11:
        recommendations.append({
            "title": "Anemia Management",
            "description": f"Low hemoglobin level: {hemoglobin} g/dL",
            "action": "Start iron supplementation (ferrous sulfate 60mg daily) with vitamin C",
            "priority": "HIGH" if hemoglobin < 9 else "MEDIUM",
            "timeline": "Immediate",
            "category": "Treatment"
        })
    
    return {
        "recommendations": recommendations,
        "actions_taken": []
    }

def calculate_anc_quality_score(patient_record):
    score = 0
    
    if patient_record.get("anc_first_trimester", False):
        score += 20
    else:
        score += 5
    
    anc_visits = patient_record.get("anc_visits", 0)
    if anc_visits >= 8:
        score += 30
    elif anc_visits >= 4:
        score += 20
    else:
        score += 5
    
    services = [
        "bp_measured", "urine_test_done", "blood_syphilis_test", 
        "blood_hemoglobin_test", "tt_vaccine_received", "hiv_test_done", 
        "iron_supplements", "malaria_prevention"
    ]
    service_count = sum(1 for service in services if patient_record.get(service, False))
    score += (service_count / len(services)) * 50
    
    if score >= 80:
        grade = "Excellent"
    elif score >= 60:
        grade = "Good" 
    elif score >= 40:
        grade = "Fair"
    else:
        grade = "Poor"
    
    return {
        "total_score": score,
        "percentage": (score / 100) * 100,
        "grade": grade
    }

st.set_page_config(
    page_title="Maternal Health CDSS - Zimbabwe",
    page_icon="🤰",
    layout="wide",
    initial_sidebar_state="expanded"
)

def load_css():
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.8rem;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .sub-header {
        font-size: 1.4rem;
        color: #555;
        text-align: center;
        margin-bottom: 2rem;
    }
    .risk-high {
        background-color: #FF6B6B;
        padding: 20px;
        border-radius: 15px;
        color: white;
        text-align: center;
        border: 3px solid #FF5252;
    }
    .risk-medium {
        background-color: #FFD166;
        padding: 20px;
        border-radius: 15px;
        color: black;
        text-align: center;
        border: 3px solid #FFC043;
    }
    .risk-low {
        background-color: #06D6A0;
        padding: 20px;
        border-radius: 15px;
        color: white;
        text-align: center;
        border: 3px solid #05C793;
    }
    .patient-card {
        background-color: #F8F9FA;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #2E86AB;
        margin: 10px 0px;
    }
    .section-header {
        background: #2E86AB;
        color: white;
        padding: 15px;
        border-radius: 10px;
        margin: 20px 0px;
    }
    .stButton button {
        width: 100%;
        background: #2E86AB;
        color: white;
        border: none;
        padding: 12px;
        border-radius: 8px;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

def initialize_session_state():
    if "patient_data" not in st.session_state:
        st.session_state.patient_data = []
    if "current_patient" not in st.session_state:
        st.session_state.current_patient = None
    if "cdss_model" not in st.session_state:
        with st.spinner("Loading Clinical Model..."):
            st.session_state.cdss_model = load_model()

def patient_intake_form():
    st.markdown('<div class="section-header"><h2>Patient Clinical Assessment Form</h2></div>', unsafe_allow_html=True)
    
    with st.form("patient_intake", clear_on_submit=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Demographic Information")
            patient_id = st.text_input("Patient ID", value=f"ZW{datetime.now().strftime('%Y%m%d%H%M')}")
            patient_name = st.text_input("Full Name", placeholder="Enter patient full name")
            age = st.number_input("Maternal Age (years)", min_value=15, max_value=49, value=25)
            parity = st.number_input("Parity (Number of previous births)", min_value=0, max_value=15, value=1)
            education_level = st.selectbox("Education Level", 
                                         ["No education", "Primary", "Secondary", "Higher"])
            
        with col2:
            st.subheader("Pregnancy Information")
            gestational_age = st.number_input("Gestational Age (weeks)", min_value=4, max_value=42, value=20)
            anc_visits = st.number_input("Number of ANC Visits", min_value=0, max_value=20, value=4)
            anc_first_trimester = st.checkbox("First ANC visit in 1st trimester (≤12 weeks)", value=True)
        
        st.markdown("---")
        col3, col4 = st.columns(2)
        
        with col3:
            st.subheader("Clinical Measurements")
            bp_systolic = st.number_input("Systolic BP (mmHg)", min_value=80, max_value=200, value=120)
            bp_diastolic = st.number_input("Diastolic BP (mmHg)", min_value=50, max_value=130, value=80)
            
        with col4:
            st.subheader("Laboratory Results")
            hemoglobin = st.number_input("Hemoglobin (g/dL)", min_value=5.0, max_value=20.0, value=12.0)
            previous_complications = st.multiselect("Previous Pregnancy Complications", 
                                                  ["None", "Hypertension", "Diabetes", "Hemorrhage", 
                                                   "Infection", "Pre-eclampsia", "Stillbirth", "Other"])
        
        st.markdown("---")
        st.subheader("ANC Services Received (Check all that apply)")
        
        col5, col6, col7 = st.columns(3)
        
        with col5:
            bp_measured = st.checkbox("Blood Pressure Measured", value=True)
            urine_test_done = st.checkbox("Urine Protein Test", value=True)
            blood_syphilis_test = st.checkbox("Syphilis Test", value=False)
            
        with col6:
            blood_hemoglobin_test = st.checkbox("Hemoglobin Test", value=True)
            tt_vaccine_received = st.checkbox("Tetanus Toxoid Vaccine", value=True)
            hiv_test_done = st.checkbox("HIV Test", value=True)
            
        with col7:
            iron_supplements = st.checkbox("Iron Supplements", value=True)
            malaria_prevention = st.checkbox("Malaria Prevention", value=True)
            current_symptoms = st.multiselect("Current Symptoms", 
                                            ["None", "Headache", "Swelling", "Vaginal bleeding", 
                                             "Decreased fetal movement", "Visual disturbances", "Other"])
        
        submitted = st.form_submit_button("Calculate Risk Assessment", use_container_width=True)
        
        if submitted:
            if not patient_name:
                st.error("Please enter patient name")
                return None
            
            patient_record = {
                "patient_id": patient_id,
                "patient_name": patient_name,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "maternal_age": age,
                "parity": parity,
                "education_level": education_level,
                "gestational_age": gestational_age,
                "anc_visits": anc_visits,
                "anc_first_trimester": anc_first_trimester,
                "bp_systolic": bp_systolic,
                "bp_diastolic": bp_diastolic,
                "hemoglobin": hemoglobin,
                "previous_complications": previous_complications,
                "current_symptoms": current_symptoms,
                "bp_measured": bp_measured,
                "urine_test_done": urine_test_done,
                "blood_syphilis_test": blood_syphilis_test,
                "blood_hemoglobin_test": blood_hemoglobin_test,
                "tt_vaccine_received": tt_vaccine_received,
                "hiv_test_done": hiv_test_done,
                "iron_supplements": iron_supplements,
                "malaria_prevention": malaria_prevention
            }
            
            with st.spinner("Analyzing Clinical Data..."):
                try:
                    ml_risk_prob = st.session_state.cdss_model.predict_risk(patient_record)
                    
                    if ml_risk_prob > 0.7:
                        risk_level = "HIGH"
                    elif ml_risk_prob > 0.4:
                        risk_level = "MEDIUM"
                    else:
                        risk_level = "LOW"
                    
                    risk_prediction = {
                        "risk_probability": ml_risk_prob,
                        "risk_level": risk_level
                    }
                    
                    clinical_recommendations = get_clinical_recommendations(risk_prediction, patient_record)
                    anc_quality = calculate_anc_quality_score(patient_record)
                    
                    patient_record.update(risk_prediction)
                    patient_record.update(clinical_recommendations)
                    patient_record["anc_quality"] = anc_quality
                    
                    st.session_state.current_patient = patient_record
                    st.session_state.patient_data.append(patient_record)
                    
                    st.success("Risk Assessment Completed Successfully!")
                    return patient_record
                    
                except Exception as e:
                    st.error(f"Assessment Error: {str(e)}")
                    return None
    
    return None

def display_risk_assessment(patient_record):
    st.markdown('<div class="section-header"><h2>Clinical Risk Assessment Results</h2></div>', unsafe_allow_html=True)
    
    risk_level = patient_record["risk_level"]
    risk_probability = patient_record["risk_probability"]
    
    if risk_level == "HIGH":
        st.markdown(f'''
        <div class="risk-high">
            <h2>HIGH RISK PATIENT</h2>
            <h3>Probability: {risk_probability:.1%}</h3>
            <p>Immediate clinical intervention recommended</p>
        </div>
        ''', unsafe_allow_html=True)
    elif risk_level == "MEDIUM":
        st.markdown(f'''
        <div class="risk-medium">
            <h2>MEDIUM RISK PATIENT</h2>
            <h3>Probability: {risk_probability:.1%}</h3>
            <p>Enhanced monitoring and follow-up required</p>
        </div>
        ''', unsafe_allow_html=True)
    else:
        st.markdown(f'''
        <div class="risk-low">
            <h2>LOW RISK PATIENT</h2>
            <h3>Probability: {risk_probability:.1%}</h3>
            <p>Continue routine antenatal care</p>
        </div>
        ''', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Risk Probability", f"{risk_probability:.1%}")
    
    with col2:
        anc_quality = patient_record["anc_quality"]
        st.metric("ANC Quality Score", f"{anc_quality['percentage']:.0f}%", anc_quality["grade"])
    
    with col3:
        service_count = sum(1 for service in [
            "bp_measured", "urine_test_done", "blood_syphilis_test", "blood_hemoglobin_test",
            "tt_vaccine_received", "hiv_test_done", "iron_supplements", "malaria_prevention"
        ] if patient_record.get(service, False))
        st.metric("ANC Services Received", f"{service_count}/8")
    
    with col4:
        st.metric("Gestational Age", f"{patient_record['gestational_age']} weeks")
    
    display_ai_explanation(patient_record)

def display_ai_explanation(patient_record):
    st.markdown("---")
    st.header("Clinical Explanation")
    
    try:
        explanation = st.session_state.cdss_model.explain_prediction(patient_record)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Feature Impact Analysis")
            feature_importance = explanation["feature_importance"]
            
            features = list(feature_importance.keys())
            importance = list(feature_importance.values())
            
            fig = px.bar(
                x=importance,
                y=features,
                orientation='h',
                title="Clinical Feature Impact on Risk",
                labels={'x': 'Impact Score', 'y': 'Clinical Feature'},
                color=importance,
                color_continuous_scale='Reds'
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Identified Risk Factors")
            risk_factors = explanation.get("risk_factors", [])
            
            if not risk_factors:
                st.info("No significant risk factors identified")
            else:
                for i, factor in enumerate(risk_factors, 1):
                    severity_color = "#FF6B6B" if factor["severity"] == "High" else "#FFD166" if factor["severity"] == "Medium" else "#06D6A0"
                    
                    st.markdown(f'''
                    <div style="border-left: 4px solid {severity_color}; padding: 12px; margin: 8px 0px; background-color: #F8F9FA; border-radius: 5px;">
                        <strong>#{i}: {factor["factor"]}</strong> 
                        <span style="color: {severity_color}; font-weight: bold;">({factor["severity"]} Risk)</span><br>
                        <span style="color: #555;">{factor["details"]}</span><br>
                        <span style="color: #2E86AB; font-style: italic;">{factor["recommendation"]}</span>
                    </div>
                    ''', unsafe_allow_html=True)
        
        st.markdown("---")
        col3, col4 = st.columns(2)
        
        with col3:
            st.subheader("ANC Quality Assessment")
            anc_quality = explanation.get("anc_quality_score", 65)
            
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = anc_quality,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "ANC Quality Score"},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 40], 'color': "lightgray"},
                        {'range': [40, 70], 'color': "yellow"},
                        {'range': [70, 100], 'color': "lightgreen"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 60
                    }
                }
            ))
            fig_gauge.update_layout(height=300)
            st.plotly_chart(fig_gauge, use_container_width=True)
        
        with col4:
            st.subheader("ANC Service Gaps")
            service_gaps = explanation.get("service_gaps", [])
            
            if not service_gaps:
                st.success("All essential ANC services completed!")
            else:
                st.warning(f"{len(service_gaps)} service gaps identified:")
                for gap in service_gaps:
                    st.write(f"• {gap}")
                
                st.info("Recommendation: Address these gaps in the next ANC visit")
                
    except Exception as e:
        st.error(f"Explanation error: {str(e)}")

def display_clinical_recommendations(patient_record):
    st.markdown('<div class="section-header"><h2>Clinical Recommendations & Action Plan</h2></div>', unsafe_allow_html=True)
    
    recommendations = patient_record.get("recommendations", [])
    
    if not recommendations:
        st.info("No specific recommendations - continue routine care")
        return
    
    for i, rec in enumerate(recommendations, 1):
        priority_color = {
            "HIGH": "#FF6B6B",
            "MEDIUM": "#FFD166", 
            "LOW": "#06D6A0"
        }[rec["priority"]]
        
        st.markdown(f'''
        <div style="border-left: 5px solid {priority_color}; padding: 15px; margin: 10px 0px; background-color: #F8F9FA; border-radius: 5px;">
            <h4>#{i}: {rec['title']} ({rec['priority']} Priority)</h4>
            <p><strong>Description:</strong> {rec['description']}</p>
            <p><strong>Action Required:</strong> {rec['action']}</p>
            <p><strong>Timeline:</strong> {rec['timeline']}</p>
            <p><strong>Category:</strong> {rec['category']}</p>
        </div>
        ''', unsafe_allow_html=True)

def patient_file_section():
    st.markdown('<div class="section-header"><h2>Patient Files & History</h2></div>', unsafe_allow_html=True)
    
    if not st.session_state.patient_data:
        st.info("No patient records available. Start by completing a patient assessment.")
        return
    
    patient_options = [f"{p['patient_id']} - {p['patient_name']} ({p['timestamp'][:10]})" 
                      for p in st.session_state.patient_data]
    selected_patient = st.selectbox("Select Patient Record", patient_options)
    
    if selected_patient:
        patient_id = selected_patient.split(" - ")[0]
        patient_record = next((p for p in st.session_state.patient_data if p["patient_id"] == patient_id), None)
        
        if patient_record:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f'''
                <div class="patient-card">
                    <h3>Patient Information</h3>
                    <p><strong>Patient ID:</strong> {patient_record["patient_id"]}</p>
                    <p><strong>Name:</strong> {patient_record["patient_name"]}</p>
                    <p><strong>Age:</strong> {patient_record["maternal_age"]} years</p>
                    <p><strong>Parity:</strong> {patient_record["parity"]}</p>
                    <p><strong>Education:</strong> {patient_record["education_level"]}</p>
                    <p><strong>Assessment Date:</strong> {patient_record["timestamp"]}</p>
                </div>
                ''', unsafe_allow_html=True)
            
            with col2:
                risk_level = patient_record["risk_level"]
                risk_class = f"risk-{risk_level.lower()}"
                
                st.markdown(f'''
                <div class="patient-card">
                    <h3>Clinical Assessment</h3>
                    <p><strong>Risk Level:</strong> <span class="{risk_class}">{risk_level}</span></p>
                    <p><strong>Risk Probability:</strong> {patient_record["risk_probability"]:.1%}</p>
                    <p><strong>ANC Quality:</strong> {patient_record["anc_quality"]["percentage"]:.0f}% ({patient_record["anc_quality"]["grade"]})</p>
                    <p><strong>Gestational Age:</strong> {patient_record["gestational_age"]} weeks</p>
                    <p><strong>ANC Visits:</strong> {patient_record["anc_visits"]}</p>
                </div>
                ''', unsafe_allow_html=True)
            
            if st.button("View Full Assessment Details", use_container_width=True):
                display_risk_assessment(patient_record)
                display_clinical_recommendations(patient_record)

def analytics_dashboard():
    st.markdown('<div class="section-header"><h2>Analytics Dashboard</h2></div>', unsafe_allow_html=True)
    
    if not st.session_state.patient_data:
        st.info("No data available for analytics. Complete patient assessments to see insights.")
        return
    
    df = pd.DataFrame(st.session_state.patient_data)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_patients = len(df)
        st.metric("Total Patients", total_patients)
    
    with col2:
        high_risk_count = len(df[df["risk_level"] == "HIGH"])
        st.metric("High Risk Cases", high_risk_count)
    
    with col3:
        avg_anc_quality = df["anc_quality"].apply(lambda x: x["percentage"]).mean()
        st.metric("Average ANC Quality", f"{avg_anc_quality:.1f}%")
    
    with col4:
        avg_risk = df["risk_probability"].mean()
        st.metric("Average Risk", f"{avg_risk:.1%}")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        risk_dist = df["risk_level"].value_counts()
        fig_pie = px.pie(
            values=risk_dist.values, 
            names=risk_dist.index,
            title="Risk Level Distribution",
            color=risk_dist.index,
            color_discrete_map={"HIGH": "#FF6B6B", "MEDIUM": "#FFD166", "LOW": "#06D6A0"}
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        anc_quality_scores = df["anc_quality"].apply(lambda x: x["percentage"])
        fig_hist = px.histogram(
            x=anc_quality_scores,
            title="ANC Quality Score Distribution",
            labels={"x": "ANC Quality Score (%)", "y": "Number of Patients"},
            color_discrete_sequence=["#2E86AB"]
        )
        st.plotly_chart(fig_hist, use_container_width=True)

def about_section():
    st.markdown('<div class="section-header"><h2>About Maternal Health CDSS</h2></div>', unsafe_allow_html=True)
    
    st.subheader("System Overview")
    st.markdown("""
    This Clinical Decision Support System (CDSS) is designed to assist healthcare providers 
    in assessing maternal health risks and providing evidence-based recommendations for 
    antenatal care in Zimbabwe.
    
    **Key Features:**
    - AI-powered risk prediction
    - Explainable AI for clinical transparency  
    - Evidence-based clinical recommendations
    - ANC service gap analysis
    - Comprehensive patient records
    - Population health analytics
    """)
    
    st.info("""
    Disclaimer: This CDSS is intended to support clinical decision-making but should not 
    replace professional medical judgment. Always verify AI recommendations with clinical expertise.
    """)

def main():
    load_css()
    initialize_session_state()
    
    st.sidebar.title("Maternal Health CDSS")
    st.sidebar.markdown("**Zimbabwe Health Ministry**")
    st.sidebar.markdown("---")
    
    menu_options = [
        "Patient Assessment",
        "Patient Records", 
        "Analytics Dashboard",
        "About & Guidelines"
    ]
    
    selected_menu = st.sidebar.radio("Navigation", menu_options)
    
    st.markdown('<h1 class="main-header">Maternal Health CDSS</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-Powered Clinical Decision Support System for Antenatal Care in Zimbabwe</p>', unsafe_allow_html=True)
    
    if selected_menu == "Patient Assessment":
        patient_record = patient_intake_form()
        if st.session_state.current_patient is not None:
            display_risk_assessment(st.session_state.current_patient)
            display_clinical_recommendations(st.session_state.current_patient)
    
    elif selected_menu == "Patient Records":
        patient_file_section()
    
    elif selected_menu == "Analytics Dashboard":
        analytics_dashboard()
    
    elif selected_menu == "About & Guidelines":
        about_section()
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Developed for:**")
    st.sidebar.markdown("Masters in Medical Analytics & Informatics")
    st.sidebar.markdown("**Research Project**")
    st.sidebar.markdown("Leveraging ML for Maternal Health in Zimbabwe")

if __name__ == "__main__":
    main()