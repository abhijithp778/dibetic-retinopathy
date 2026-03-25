import React from 'react';
import styled from 'styled-components';

const InfoContainer = styled.div`
  width: 100%;
`;

const InfoCard = styled.div`
  background: #f8f9fa;
  border-left: 4px solid #667eea;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 20px;
  
  h4 {
    margin: 0 0 10px 0;
    color: #333;
    font-size: 0.95em;
  }
  
  p {
    margin: 0;
    color: #666;
    font-size: 0.85em;
    line-height: 1.5;
  }
  
  ul {
    margin: 10px 0 0 0;
    padding-left: 20px;
    
    li {
      color: #666;
      font-size: 0.85em;
      margin: 5px 0;
    }
  }
`;

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
  margin-bottom: 20px;
`;

const StatBox = styled.div`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px;
  border-radius: 10px;
  text-align: center;
  
  .stat-value {
    font-size: 2em;
    font-weight: bold;
    margin: 10px 0;
  }
  
  .stat-label {
    font-size: 0.9em;
    opacity: 0.9;
  }
`;

function InfoPanel() {
  return (
    <InfoContainer>
      <StatsGrid>
        <StatBox>
          <div className="stat-label">Ensemble Models</div>
          <div className="stat-value">2</div>
        </StatBox>
        <StatBox>
          <div className="stat-label">DR Classes</div>
          <div className="stat-value">5</div>
        </StatBox>
      </StatsGrid>

      <InfoCard>
        <h4>📤 How to Use</h4>
        <p>
          1. Upload a retinal fundus image<br/>
          2. The system will analyze it using two CNN models<br/>
          3. View the prediction and confidence score<br/>
          4. Check detailed probability distribution
        </p>
      </InfoCard>

      <InfoCard>
        <h4>🎯 Diabetic Retinopathy Stages</h4>
        <ul>
          <li><strong>No DR:</strong> No signs of diabetic retinopathy</li>
          <li><strong>Mild:</strong> Microaneurysms only</li>
          <li><strong>Moderate:</strong> Microaneurysms with hard exudates and retinal hemorrhages</li>
          <li><strong>Severe:</strong> Extensive hemorrhages, microaneurysms, and venous beading</li>
          <li><strong>Proliferative:</strong> Neovascularization or vitreous hemorrhage</li>
        </ul>
      </InfoCard>

      <InfoCard>
        <h4>🤖 AI Models Used</h4>
        <p>
          <strong>EfficientNetB0:</strong> Lightweight architecture optimized for efficiency<br/>
          <strong>ResNet50:</strong> Deep residual network for robust feature extraction<br/>
          <strong>Ensemble Method:</strong> Weighted average of both models (50-50)
        </p>
      </InfoCard>

      <InfoCard>
        <h4>📋 Supported Image Formats</h4>
        <ul>
          <li>JPEG (.jpg, .jpeg)</li>
          <li>PNG (.png)</li>
          <li>BMP (.bmp)</li>
          <li>TIFF (.tiff, .tif)</li>
          <li>Maximum file size: 16 MB</li>
        </ul>
      </InfoCard>

      <InfoCard>
        <h4>⚠️ Important Notice</h4>
        <p>
          This system is designed as a screening tool and should NOT be used as a replacement for professional medical diagnosis. 
          Always consult with an ophthalmologist or eye care specialist for clinical decision-making.
        </p>
      </InfoCard>
    </InfoContainer>
  );
}

export default InfoPanel;
