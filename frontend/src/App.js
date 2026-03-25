import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import ImageUploader from './components/ImageUploader';
import PredictionResults from './components/PredictionResults';
import InfoPanel from './components/InfoPanel';
import './App.css';

const AppContainer = styled.div`
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
`;

const Header = styled.div`
  text-align: center;
  color: white;
  margin-bottom: 40px;
  
  h1 {
    font-size: 3em;
    margin: 0;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
  }
  
  p {
    font-size: 1.2em;
    margin-top: 10px;
    opacity: 0.9;
  }
`;

const Content = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 30px;
  
  @media (max-width: 968px) {
    grid-template-columns: 1fr;
  }
`;

const Section = styled.div`
  background: white;
  border-radius: 15px;
  padding: 30px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(4px);
`;

const SectionTitle = styled.h2`
  color: #333;
  margin-top: 0;
  border-bottom: 3px solid #667eea;
  padding-bottom: 15px;
`;

function App() {
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [serverStatus, setServerStatus] = useState(false);

  useEffect(() => {
    checkServerStatus();
  }, []);

  const checkServerStatus = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/health');
      setServerStatus(response.ok);
    } catch (err) {
      setServerStatus(false);
      console.log('Server not yet available');
    }
  };

  const handleImageUpload = async (file) => {
    setLoading(true);
    setError(null);
    setPrediction(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch('http://localhost:5000/api/predict', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Prediction failed');
      }

      const result = await response.json();
      setPrediction(result);
    } catch (err) {
      setError(err.message);
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setPrediction(null);
    setError(null);
  };

  return (
    <AppContainer>
      <Header>
        <h1>🏥 DR Detection System</h1>
        <p>Diabetic Retinopathy Detection using Advanced AI</p>
        <p style={{ fontSize: '0.9em', marginTop: '5px' }}>
          Status: {serverStatus ? '✅ Online' : '❌ Offline'}
        </p>
      </Header>

      <Content>
        <Section>
          <SectionTitle>Upload Retinal Image</SectionTitle>
          <ImageUploader 
            onUpload={handleImageUpload} 
            loading={loading}
            onReset={handleReset}
          />
        </Section>

        <Section>
          <SectionTitle>Analysis Results</SectionTitle>
          {error && (
            <div style={{
              background: '#fee',
              color: '#c33',
              padding: '15px',
              borderRadius: '8px',
              marginBottom: '20px'
            }}>
              <strong>Error:</strong> {error}
            </div>
          )}
          {loading ? (
            <div style={{ textAlign: 'center', padding: '40px' }}>
              <div style={{
                fontSize: '2em',
                animation: 'spin 1s linear infinite'
              }}>⏳</div>
              <p>Analyzing image...</p>
            </div>
          ) : prediction ? (
            <PredictionResults prediction={prediction} />
          ) : (
            <InfoPanel />
          )}
        </Section>
      </Content>

      <style>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
      `}</style>
    </AppContainer>
  );
}

export default App;
