import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import seaborn as sns
from PIL import Image, ImageTk, ExifTags
import exifread
import piexif
import pandas as pd
from datetime import datetime
import os
import json

class ImageForensicsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Forensics - Heatmap Detection & Metadata Analysis")
        self.root.geometry("1400x900")
        
        self.current_image = None
        self.original_image = None
        self.results_data = []
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel for controls
        left_panel = ttk.Frame(main_frame, width=300)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Right panel for visualization
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.setup_controls(left_panel)
        self.setup_visualization(right_panel)
        
    def setup_controls(self, parent):
        # File selection
        file_frame = ttk.LabelFrame(parent, text="Image Selection", padding=10)
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(file_frame, text="Select Image", command=self.select_image).pack(fill=tk.X)
        
        self.file_label = ttk.Label(file_frame, text="No file selected", wraplength=250)
        self.file_label.pack(fill=tk.X, pady=(5, 0))
        
        # Analysis options
        analysis_frame = ttk.LabelFrame(parent, text="Analysis Options", padding=10)
        analysis_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(analysis_frame, text="Extract Metadata", command=self.extract_metadata).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(analysis_frame, text="ELA Analysis", command=self.ela_analysis).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(analysis_frame, text="Noise Analysis", command=self.noise_analysis).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(analysis_frame, text="Copy-Move Detection", command=self.copy_move_detection).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(analysis_frame, text="Full Analysis", command=self.full_analysis).pack(fill=tk.X, pady=(0, 5))
        
        # Results table
        results_frame = ttk.LabelFrame(parent, text="Detection Results", padding=10)
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create Treeview for results
        columns = ("Feature", "Value", "Edited Likelihood")
        self.results_tree = ttk.Treeview(results_frame, columns=columns, show="headings", height=12)
        
        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=80)
        
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar.set)
        
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Export button
        ttk.Button(results_frame, text="Export Results", command=self.export_results).pack(fill=tk.X, pady=(10, 0))
        
    def setup_visualization(self, parent):
        # Notebook for different views
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Original image tab
        self.original_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.original_tab, text="Original Image")
        
        # Heatmap tab
        self.heatmap_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.heatmap_tab, text="Detection Heatmap")
        
        # Setup matplotlib figure for heatmap
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, self.heatmap_tab)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def select_image(self):
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.tif"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.current_image = cv2.imread(file_path)
                self.original_image = self.current_image.copy()
                self.file_path = file_path
                
                # Display filename
                filename = os.path.basename(file_path)
                self.file_label.config(text=f"Selected: {filename}")
                
                # Display original image
                self.display_original_image()
                
                # Clear previous results
                self.clear_results()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {str(e)}")
    
    def display_original_image(self):
        if self.current_image is not None:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2RGB)
            
            # Resize for display
            height, width = rgb_image.shape[:2]
            max_size = 600
            if max(height, width) > max_size:
                scale = max_size / max(height, width)
                new_width = int(width * scale)
                new_height = int(height * scale)
                rgb_image = cv2.resize(rgb_image, (new_width, new_height))
            
            # Convert to PIL and then to PhotoImage
            pil_image = Image.fromarray(rgb_image)
            photo = ImageTk.PhotoImage(pil_image)
            
            # Clear previous image
            for widget in self.original_tab.winfo_children():
                widget.destroy()
                
            # Display new image
            label = ttk.Label(self.original_tab, image=photo)
            label.image = photo  # Keep a reference
            label.pack(expand=True)
    
    def extract_metadata(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please select an image first.")
            return
        
        try:
            metadata = {}
            editing_indicators = []
            
            # Extract EXIF data
            with open(self.file_path, 'rb') as f:
                tags = exifread.process_file(f)
                
            # Check for editing software signatures
            software_indicators = [
                'Image Software', 'EXIF Software', 'Image ProcessingSoftware',
                'Image ColorSpace', 'EXIF WhiteBalance', 'Image Orientation'
            ]
            
            editing_software = []
            for tag_name, tag_value in tags.items():
                str_value = str(tag_value)
                metadata[tag_name] = str_value
                
                # Check for editing software
                if any(indicator in tag_name for indicator in software_indicators):
                    if any(editor in str_value.lower() for editor in 
                          ['photoshop', 'gimp', 'paint', 'lightroom', 'pixelmator', 
                           'affinity', 'canva', 'figma', 'sketch', 'adobe']):
                        editing_software.append(str_value)
                        editing_indicators.append(f"Editing software detected: {str_value}")
            
            # Check file modification patterns
            file_stats = os.stat(self.file_path)
            creation_time = datetime.fromtimestamp(file_stats.st_ctime)
            modification_time = datetime.fromtimestamp(file_stats.st_mtime)
            
            if abs((modification_time - creation_time).total_seconds()) > 60:
                editing_indicators.append("File modification time differs from creation time")
            
            # Add results to table
            self.add_result("Metadata Analysis", "Completed", "Medium" if editing_software else "Low")
            
            for software in editing_software:
                self.add_result("Editing Software", software, "High")
            
            if not editing_software:
                self.add_result("Editing Software", "None detected", "Low")
            
            # File analysis
            file_size = os.path.getsize(self.file_path)
            self.add_result("File Size", f"{file_size:,} bytes", "Low")
            self.add_result("Creation Time", creation_time.strftime("%Y-%m-%d %H:%M:%S"), "Low")
            self.add_result("Modification Time", modification_time.strftime("%Y-%m-%d %H:%M:%S"), 
                          "Medium" if abs((modification_time - creation_time).total_seconds()) > 60 else "Low")
            
            messagebox.showinfo("Metadata Analysis", 
                              f"Analysis complete. {len(editing_software)} editing software signatures found.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Metadata extraction failed: {str(e)}")
    
    def ela_analysis(self):
        """Error Level Analysis to detect image tampering"""
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please select an image first.")
            return
        
        try:
            # Convert to PIL Image
            rgb_image = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(rgb_image)
            
            # Save with JPEG compression
            temp_path = "temp_ela.jpg"
            pil_image.save(temp_path, "JPEG", quality=90)
            
            # Load compressed image
            compressed = cv2.imread(temp_path)
            
            # Calculate difference
            diff = cv2.absdiff(self.current_image, compressed)
            
            # Convert to grayscale and enhance
            gray_diff = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
            
            # Enhance the differences
            enhanced = cv2.multiply(gray_diff, 15)
            
            # Create heatmap
            self.create_heatmap(enhanced, "ELA Analysis")
            
            # Analyze results
            mean_diff = np.mean(enhanced)
            max_diff = np.max(enhanced)
            std_diff = np.std(enhanced)
            
            # Determine likelihood of editing
            likelihood = "Low"
            if mean_diff > 30 or max_diff > 200:
                likelihood = "High"
            elif mean_diff > 15 or max_diff > 100:
                likelihood = "Medium"
            
            self.add_result("ELA Mean Difference", f"{mean_diff:.2f}", likelihood)
            self.add_result("ELA Max Difference", f"{max_diff:.2f}", likelihood)
            self.add_result("ELA Std Deviation", f"{std_diff:.2f}", "Low" if std_diff < 20 else "Medium")
            
            # Clean up
            os.remove(temp_path)
            
        except Exception as e:
            messagebox.showerror("Error", f"ELA analysis failed: {str(e)}")
    
    def noise_analysis(self):
        """Analyze image noise patterns to detect editing"""
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please select an image first.")
            return
        
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2GRAY)
            
            # Apply Gaussian blur and calculate difference (noise)
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            noise = cv2.absdiff(gray, blurred)
            
            # Analyze noise statistics
            noise_mean = np.mean(noise)
            noise_std = np.std(noise)
            noise_variance = np.var(noise)
            
            # Local variance analysis
            kernel = np.ones((5, 5), np.float32) / 25
            local_mean = cv2.filter2D(gray.astype(np.float32), -1, kernel)
            local_variance = cv2.filter2D((gray.astype(np.float32) - local_mean)**2, -1, kernel)
            
            # Create heatmap of local variance
            self.create_heatmap(local_variance, "Noise Analysis - Local Variance")
            
            # Determine editing likelihood based on noise patterns
            likelihood = "Low"
            if noise_std > 15 or np.max(local_variance) > 1000:
                likelihood = "High"
            elif noise_std > 8 or np.max(local_variance) > 500:
                likelihood = "Medium"
            
            self.add_result("Noise Mean", f"{noise_mean:.2f}", "Low")
            self.add_result("Noise Std Dev", f"{noise_std:.2f}", likelihood)
            self.add_result("Noise Variance", f"{noise_variance:.2f}", likelihood)
            self.add_result("Max Local Variance", f"{np.max(local_variance):.2f}", likelihood)
            
        except Exception as e:
            messagebox.showerror("Error", f"Noise analysis failed: {str(e)}")
    
    def copy_move_detection(self):
        """Detect copy-move forgeries using block matching"""
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please select an image first.")
            return
        
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2GRAY)
            
            # Resize for performance
            height, width = gray.shape
            if max(height, width) > 800:
                scale = 800 / max(height, width)
                new_width = int(width * scale)
                new_height = int(height * scale)
                gray = cv2.resize(gray, (new_width, new_height))
            
            # Block size for analysis
            block_size = 16
            threshold = 0.95
            
            height, width = gray.shape
            similarity_map = np.zeros((height, width), dtype=np.float32)
            
            # Slide through image with blocks
            for y in range(0, height - block_size, block_size // 2):
                for x in range(0, width - block_size, block_size // 2):
                    block = gray[y:y+block_size, x:x+block_size]
                    
                    # Find similar blocks
                    result = cv2.matchTemplate(gray, block, cv2.TM_CCOEFF_NORMED)
                    
                    # Find peaks above threshold
                    locations = np.where(result > threshold)
                    
                    # Mark high similarity areas
                    for py, px in zip(locations[0], locations[1]):
                        if abs(py - y) > block_size or abs(px - x) > block_size:
                            similarity_map[py:py+block_size, px:px+block_size] = result[py, px]
            
            # Create heatmap
            self.create_heatmap(similarity_map, "Copy-Move Detection")
            
            # Analyze results
            max_similarity = np.max(similarity_map)
            mean_similarity = np.mean(similarity_map[similarity_map > 0])
            suspicious_pixels = np.sum(similarity_map > threshold)
            
            likelihood = "Low"
            if max_similarity > 0.98 and suspicious_pixels > 100:
                likelihood = "High"
            elif max_similarity > 0.95 and suspicious_pixels > 50:
                likelihood = "Medium"
            
            self.add_result("Max Block Similarity", f"{max_similarity:.3f}", likelihood)
            self.add_result("Mean Similarity", f"{mean_similarity:.3f}" if not np.isnan(mean_similarity) else "0.000", "Low")
            self.add_result("Suspicious Pixels", f"{suspicious_pixels}", likelihood)
            
        except Exception as e:
            messagebox.showerror("Error", f"Copy-move detection failed: {str(e)}")
    
    def full_analysis(self):
        """Run all analysis methods"""
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please select an image first.")
            return
        
        self.clear_results()
        self.extract_metadata()
        self.ela_analysis()
        self.noise_analysis()
        self.copy_move_detection()
        
        # Calculate overall editing likelihood
        high_count = len([item for item in self.results_tree.get_children() 
                         if self.results_tree.item(item)['values'][2] == "High"])
        medium_count = len([item for item in self.results_tree.get_children() 
                          if self.results_tree.item(item)['values'][2] == "Medium"])
        
        overall_likelihood = "Low"
        if high_count >= 2:
            overall_likelihood = "High"
        elif high_count >= 1 or medium_count >= 3:
            overall_likelihood = "Medium"
        
        self.add_result("OVERALL ASSESSMENT", "Analysis Complete", overall_likelihood)
        
        messagebox.showinfo("Analysis Complete", 
                          f"Full analysis complete.\nOverall editing likelihood: {overall_likelihood}")
    
    def create_heatmap(self, data, title):
        """Create and display heatmap"""
        self.ax.clear()
        
        # Create heatmap
        im = self.ax.imshow(data, cmap='hot', interpolation='nearest')
        self.ax.set_title(title)
        self.ax.axis('off')
        
        # Add colorbar
        self.fig.colorbar(im, ax=self.ax, fraction=0.046, pad=0.04)
        
        self.canvas.draw()
        
        # Switch to heatmap tab
        self.notebook.select(self.heatmap_tab)
    
    def add_result(self, feature, value, likelihood):
        """Add result to the results table"""
        self.results_tree.insert("", "end", values=(feature, value, likelihood))
        
        # Color code based on likelihood
        item = self.results_tree.get_children()[-1]
        if likelihood == "High":
            self.results_tree.item(item, tags=("high",))
        elif likelihood == "Medium":
            self.results_tree.item(item, tags=("medium",))
        else:
            self.results_tree.item(item, tags=("low",))
        
        # Configure tag colors
        self.results_tree.tag_configure("high", background="#ffcccc")
        self.results_tree.tag_configure("medium", background="#ffffcc")
        self.results_tree.tag_configure("low", background="#ccffcc")
    
    def clear_results(self):
        """Clear all results from the table"""
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
    
    def export_results(self):
        """Export results to CSV"""
        if not self.results_tree.get_children():
            messagebox.showwarning("Warning", "No results to export.")
            return
        
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if file_path:
                # Collect data
                data = []
                for item in self.results_tree.get_children():
                    values = self.results_tree.item(item)['values']
                    data.append({
                        'Feature': values[0],
                        'Value': values[1],
                        'Edited_Likelihood': values[2]
                    })
                
                # Create DataFrame and save
                df = pd.DataFrame(data)
                df.to_csv(file_path, index=False)
                
                messagebox.showinfo("Export Complete", f"Results exported to {file_path}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {str(e)}")

def main():
    root = tk.Tk()
    app = ImageForensicsApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()