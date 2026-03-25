import React from 'react';
import styled from 'styled-components';

const ResultsContainer = styled.div`
  width: 100%;
`;

const ResultBox = styled.div`
  background: linear-gradient(135deg, ${props => props.color}cc 0%, ${props => props.color}99 100%);
  color: white;
  padding: 25px;
  border-radius: 10px;
  margin-bottom: 20px;
  box-shadow: 0 4px 15px ${props => props.color}44;
`;

const PredictionTitle = styled.h3`
  margin: 0 0 10px 0;
  font-size: 1.3em;
`;

const PredictionValue = styled.div`
  font-size: 2.5em;
  font-weight: bold;
  margin: 10px 0;
`;

const ConfidenceBar = styled.div`
  width: 100%;
  height: 8px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 4px;
  overflow: hidden;
  margin: 10px 0;
  
  div {
    height: 100%;
    background: white;
    border-radius: 4px;
    transition: width 0.5s ease;
  }
`;

const SeverityDescription = styled.p`
  margin: 15px 0 0 0;
  font-size: 0.95em;
  line-height: 1.5;
  opacity: 0.95;
`;

const ProbabilitiesSection = styled.div`
  background: #f8f9fa;
  padding: 20px;
  border-radius: 10px;
  margin-bottom: 20px;
`;

const SectionTitle = styled.h4`
  margin: 0 0 15px 0;
  color: #333;
  font-size: 1em;
`;

const ProbabilityItem = styled.div`
  margin-bottom: 12px;
  
  .label {
    display: flex;
    justify-content: space-between;
    margin-bottom: 5px;
    font-size: 0.9em;
    color: #555;
    font-weight: 500;
  }
  
  .bar {
    width: 100%;
    height: 6px;
    background: #e0e0e0;
    border-radius: 3px;
    overflow: hidden;
    
    div {
      height: 100%;
      background: linear-gradient(90deg, #667eea, #764ba2);
      border-radius: 3px;
      transition: width 0.5s ease;
    }
  }
`;

const ModelComparison = styled.div`
  background: white;
  border: 2px solid #e0e0e0;
  border-radius: 10px;
  padding: 15px;
  margin-top: 20px;
`;

const ModelRow = styled.div`
  margin-bottom: 15px;
  
  .model-name {
    font-weight: 600;
    color: #333;
    margin-bottom: 10px;
    font-size: 0.95em;
  }
`;

const getColorByClass = (className) => {
  const colors = {
    'No DR': '#4CAF50',
    'Mild': '#FFC107',
    'Moderate': '#FF9800',
    'Severe': '#F44336',
    'Proliferative': '#8B0000'
  };
  return colors[className] || '#667eea';
};

function PredictionResults({ prediction }) {
  const color = getColorByClass(prediction.class_name);
  const confidencePercent = (prediction.confidence * 100).toFixed(2);

  return (
    <ResultsContainer>
      <ResultBox color={color}>
        <PredictionTitle>Prediction Result</PredictionTitle>
        <PredictionValue>{prediction.class_name}</PredictionValue>
        <ConfidenceBar>
          <div style={{ width: `${confidencePercent}%` }} />
        </ConfidenceBar>
        <p style={{ margin: '5px 0 0 0', fontSize: '0.95em' }}>
          Confidence: {confidencePercent}%
        </p>
        <SeverityDescription>
          {prediction.severity_level}
        </SeverityDescription>
      </ResultBox>

      <ProbabilitiesSection>
        <SectionTitle>Class Probabilities (Ensemble Average)</SectionTitle>
        {Object.entries(prediction.probabilities).map(([className, prob]) => (
          <ProbabilityItem key={className}>
            <div className="label">
              <span>{className}</span>
              <span>{(prob * 100).toFixed(1)}%</span>
            </div>
            <div className="bar">
              <div style={{ width: `${prob * 100}%` }} />
            </div>
          </ProbabilityItem>
        ))}
      </ProbabilitiesSection>

      <ModelComparison>
        <SectionTitle>Model-wise Predictions</SectionTitle>
        
        <ModelRow>
          <div className="model-name">🧠 EfficientNetB0</div>
          {Object.entries(prediction.ensemble_scores.efficientnet).map(([className, prob]) => (
            <div key={className} style={{
              display: 'flex',
              justifyContent: 'space-between',
              fontSize: '0.85em',
              opacity: 0.8,
              marginBottom: '4px'
            }}>
              <span>{className}</span>
              <span>{(prob * 100).toFixed(1)}%</span>
            </div>
          ))}
        </ModelRow>

        <ModelRow>
          <div className="model-name">🧠 ResNet50</div>
          {Object.entries(prediction.ensemble_scores.resnet50).map(([className, prob]) => (
            <div key={className} style={{
              display: 'flex',
              justifyContent: 'space-between',
              fontSize: '0.85em',
              opacity: 0.8,
              marginBottom: '4px'
            }}>
              <span>{className}</span>
              <span>{(prob * 100).toFixed(1)}%</span>
            </div>
          ))}
        </ModelRow>
      </ModelComparison>

      <div style={{
        marginTop: '15px',
        padding: '10px',
        background: '#e3f2fd',
        borderLeft: '4px solid #2196F3',
        borderRadius: '4px',
        fontSize: '0.9em',
        color: '#0d47a1'
      }}>
        <strong>Note:</strong> This is an AI-based prediction and should be reviewed by a healthcare professional for clinical decision-making.
      </div>
    </ResultsContainer>
  );
}

export default PredictionResults;
