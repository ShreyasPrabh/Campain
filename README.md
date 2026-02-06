# Image Forensics - Heatmap Detection & Metadata Analysis

A comprehensive image forensics tool that uses advanced detection algorithms and metadata extraction to identify if images have been edited using any software. The application provides visual heatmaps and detailed analysis results in an easy-to-use GUI.

## Features

### 🔍 Detection Methods
- **Error Level Analysis (ELA)**: Detects image compression inconsistencies that indicate tampering
- **Noise Analysis**: Analyzes noise patterns and local variance to identify edited regions
- **Copy-Move Detection**: Identifies duplicated regions within an image using block matching
- **Metadata Extraction**: Extracts and analyzes EXIF data to detect editing software signatures

### 📊 Visualization
- **Interactive Heatmaps**: Visual representation of suspicious areas using color-coded intensity maps
- **Original Image Display**: Side-by-side comparison with detected anomalies
- **Tabbed Interface**: Easy navigation between original image and detection results

### 📋 Results Analysis
- **Color-Coded Table**: Results displayed with risk levels (High/Medium/Low)
- **Comprehensive Metrics**: Detailed statistics for each detection method
- **Overall Assessment**: Combined likelihood score based on all analyses
- **Export Functionality**: Save results to CSV for further analysis

### 🎯 Editing Software Detection
Detects signatures from popular editing software including:
- Adobe Photoshop
- GIMP
- Adobe Lightroom
- Pixelmator
- Affinity Photo
- Canva
- And many more...

## Installation

1. **Clone or download the repository**
2. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python image_forensics.py
   ```

## Usage

1. **Launch the Application**: Run `python image_forensics.py`
2. **Select an Image**: Click "Select Image" and choose your image file
3. **Choose Analysis Type**:
   - **Extract Metadata**: Analyze EXIF data and file properties
   - **ELA Analysis**: Detect compression inconsistencies
   - **Noise Analysis**: Analyze noise patterns
   - **Copy-Move Detection**: Find duplicated regions
   - **Full Analysis**: Run all detection methods

4. **View Results**:
   - Switch between "Original Image" and "Detection Heatmap" tabs
   - Review detailed results in the color-coded table
   - Export results to CSV if needed

## How It Works

### Error Level Analysis (ELA)
- Compresses the image at a specific quality level
- Calculates pixel-level differences between original and compressed versions
- Edited areas typically show higher error levels due to double compression

### Noise Analysis
- Analyzes statistical properties of image noise
- Calculates local variance across image regions
- Inconsistent noise patterns indicate potential tampering

### Copy-Move Detection
- Divides image into overlapping blocks
- Uses template matching to find similar regions
- Highlights areas with suspicious similarity patterns

### Metadata Extraction
- Extracts EXIF data including software signatures
- Analyzes file timestamps and modification patterns
- Identifies traces of editing software usage

## Interpretation Guide

### Risk Levels
- **🔴 High**: Strong indicators of image manipulation
- **🟡 Medium**: Moderate signs of potential editing
- **🟢 Low**: Minimal evidence of tampering

### Key Metrics
- **ELA Mean/Max Difference**: Higher values suggest more tampering
- **Noise Variance**: Inconsistent values across regions indicate editing
- **Block Similarity**: High similarity in distant regions suggests copy-move
- **Software Signatures**: Direct evidence of editing tool usage

## Technical Requirements

- Python 3.7+
- OpenCV 4.8+
- NumPy 1.24+
- Matplotlib 3.7+
- Pillow 10.1+
- Tkinter (usually included with Python)

## Supported Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- TIFF (.tiff, .tif)
- BMP (.bmp)

## Limitations

- Detection accuracy varies based on image quality and editing techniques
- Some advanced editing methods may not be detected
- Results should be interpreted by experienced analysts
- False positives may occur with heavily compressed or low-quality images

## Contributing

Feel free to contribute improvements, additional detection algorithms, or bug fixes. The codebase is designed to be modular and extensible.

## License

This project is open source. Use responsibly for legitimate forensic analysis purposes.