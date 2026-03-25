import React, { useState, useRef } from 'react';
import styled from 'styled-components';

const UploaderContainer = styled.div`
  width: 100%;
`;

const DropZone = styled.div`
  border: 3px dashed ${props => props.hover ? '#667eea' : '#ccc'};
  border-radius: 10px;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: ${props => props.hover ? '#f0f4ff' : '#fafafa'};
  
  &:hover {
    border-color: #667eea;
    background: #f0f4ff;
  }
`;

const ImagePreview = styled.div`
  margin: 20px 0;
  text-align: center;
  
  img {
    max-width: 100%;
    max-height: 300px;
    border-radius: 10px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  }
`;

const ButtonGroup = styled.div`
  display: flex;
  gap: 10px;
  margin-top: 20px;
  justify-content: center;
`;

const Button = styled.button`
  padding: 12px 25px;
  border: none;
  border-radius: 8px;
  font-size: 1em;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  }
  
  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`;

const UploadButton = styled(Button)`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  width: 100%;
`;

const ResetButton = styled(Button)`
  background: #f0f0f0;
  color: #333;
`;

const FileInput = styled.input`
  display: none;
`;

const FileInfo = styled.p`
  color: #666;
  font-size: 0.9em;
  margin-top: 10px;
`;

function ImageUploader({ onUpload, loading, onReset }) {
  const [hover, setHover] = useState(false);
  const [preview, setPreview] = useState(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setHover(true);
  };

  const handleDragLeave = () => {
    setHover(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setHover(false);
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileSelect(files[0]);
    }
  };

  const handleFileInputChange = (e) => {
    if (e.target.files.length > 0) {
      handleFileSelect(e.target.files[0]);
    }
  };

  const handleFileSelect = (file) => {
    if (file && file.type.startsWith('image/')) {
      setSelectedFile(file);
      
      // Create preview
      const reader = new FileReader();
      reader.onload = (e) => {
        setPreview(e.target.result);
      };
      reader.readAsDataURL(file);
    } else {
      alert('Please select a valid image file');
    }
  };

  const handleUpload = () => {
    if (selectedFile) {
      onUpload(selectedFile);
    }
  };

  const handleReset = () => {
    setSelectedFile(null);
    setPreview(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
    onReset();
  };

  return (
    <UploaderContainer>
      {!preview ? (
        <DropZone
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          hover={hover}
        >
          <div style={{ fontSize: '3em', marginBottom: '10px' }}>📷</div>
          <p><strong>Drag and drop your retinal image here</strong></p>
          <p style={{ color: '#999', fontSize: '0.9em' }}>
            or click to browse
          </p>
          <FileInfo>
            Supported formats: JPG, PNG, BMP, TIFF (Max 16MB)
          </FileInfo>
        </DropZone>
      ) : (
        <ImagePreview>
          <img src={preview} alt="Preview" />
          <FileInfo>
            Selected: {selectedFile.name}
          </FileInfo>
        </ImagePreview>
      )}
      
      <FileInput
        ref={fileInputRef}
        type="file"
        accept="image/*"
        onChange={handleFileInputChange}
      />

      {preview && (
        <ButtonGroup>
          <UploadButton 
            onClick={handleUpload}
            disabled={loading}
          >
            {loading ? 'Analyzing...' : 'Analyze Image'}
          </UploadButton>
          <ResetButton 
            onClick={handleReset}
            disabled={loading}
          >
            Reset
          </ResetButton>
        </ButtonGroup>
      )}
    </UploaderContainer>
  );
}

export default ImageUploader;
