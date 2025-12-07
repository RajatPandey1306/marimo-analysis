# Marimo Interactive Data Analysis Notebook
# Email: 21f3001699@ds.study.iitm.ac.in
# This notebook demonstrates reactive cell dependencies and interactive widgets
# Data flow: Dataset Loading → Interactive Parameter Selection → Dynamic Analysis

import marimo as mo
import numpy as np
import pandas as pd
import plotly.express as px
from typing import Tuple

app = mo.App()

@app.cell
def __():
    # Cell 1: Data Generation and Loading
    # This cell initializes the dataset and establishes the foundation
    # All downstream cells depend on this data generation
    
    np.random.seed(42)
    
    # Generate synthetic dataset
    n_samples = 200
    x = np.linspace(0, 10, n_samples)
    noise = np.random.normal(0, 2, n_samples)
    y = 5 * x + 10 + noise
    
    # Create DataFrame
    df = pd.DataFrame({
        'x_variable': x,
        'y_variable': y,
        'noise_level': np.abs(noise)
    })
    
    return df, np.random.seed, np.linspace

@app.cell
def __(df):
    # Cell 2: Interactive Widget Configuration
    # DEPENDS ON: Cell 1 (df dataset)
    # This cell creates interactive elements that influence downstream analysis
    
    # Create interactive slider widget (1-10 range for filtering/analysis)
    sensitivity_slider = mo.ui.slider(
        start=1,
        stop=10,
        step=0.5,
        value=5,
        label="Analysis Sensitivity Level"
    )
    
    # Create threshold selector
    threshold_slider = mo.ui.slider(
        start=0,
        stop=df['noise_level'].max(),
        step=0.5,
        value=df['noise_level'].median(),
        label="Noise Threshold Filter"
    )
    
    # Display widgets in styled container
    mo.md(
        f"""
        ## Interactive Parameters
        
        **Adjust these parameters to see dynamic analysis updates:**
        
        {sensitivity_slider}
        
        {threshold_slider}
        """
    )
    
    return sensitivity_slider, threshold_slider

@app.cell
def __(df, sensitivity_slider, threshold_slider):
    # Cell 3: Dynamic Data Analysis and Filtering
    # DEPENDS ON: Cell 1 (df) and Cell 2 (sensitivity_slider, threshold_slider)
    # This cell reacts to widget changes and performs filtered analysis
    
    # Apply threshold filter based on slider value
    filtered_df = df[df['noise_level'] <= threshold_slider.value].copy()
    
    # Calculate statistics adjusted by sensitivity
    mean_y = filtered_df['y_variable'].mean()
    std_y = filtered_df['y_variable'].std()
    correlation = filtered_df[['x_variable', 'y_variable']].corr().iloc[0, 1]
    
    # Adjust metrics by sensitivity
    adjusted_correlation = correlation * (sensitivity_slider.value / 5)
    
    analysis_stats = {
        'samples_analyzed': len(filtered_df),
        'mean_output': mean_y,
        'std_output': std_y,
        'correlation': correlation,
        'adjusted_correlation': min(adjusted_correlation, 1.0)
    }
    
    return filtered_df, analysis_stats

@app.cell
def __(filtered_df, sensitivity_slider, threshold_slider, analysis_stats):
    # Cell 4: Dynamic Markdown Visualization
    # DEPENDS ON: Cell 3 (filtered_df, analysis_stats) and Cell 2 (widgets)
    # This cell generates reactive markdown based on widget state
    
    # Create dynamic status indicator
    sensitivity_level = "🔴 Low" if sensitivity_slider.value < 3 else "🟡 Medium" if sensitivity_slider.value < 7 else "🟢 High"
    
    data_coverage = (analysis_stats['samples_analyzed'] / 200) * 100
    
    # Generate dynamic markdown with widget values
    mo.md(
        f"""
        ## Data Analysis Results
        
        ### Current Configuration
        - **Sensitivity Level**: {sensitivity_slider.value:.1f}/10 {sensitivity_level}
        - **Noise Threshold**: {threshold_slider.value:.2f}
        - **Samples Analyzed**: {analysis_stats['samples_analyzed']}/200 ({data_coverage:.1f}%)
        
        ### Statistical Metrics
        - **Mean Output Value**: {analysis_stats['mean_output']:.2f}
        - **Standard Deviation**: {analysis_stats['std_output']:.2f}
        - **Correlation Coefficient**: {analysis_stats['correlation']:.4f}
        - **Adjusted Correlation**: {analysis_stats['adjusted_correlation']:.4f}
        
        ### Data Quality Indicators
        - Noise Ratio: {(threshold_slider.value / filtered_df['noise_level'].max() * 100):.1f}%
        - Data Retention: {'✅ Good' if data_coverage > 70 else '⚠️ Moderate' if data_coverage > 40 else '❌ Low'}
        
        The analysis updates reactively as you adjust the sliders above!
        """
    )
    
    return

@app.cell
def __(filtered_df, analysis_stats):
    # Cell 5: Interactive Visualization
    # DEPENDS ON: Cell 3 (filtered_df, analysis_stats)
    # This cell creates dynamic plots that update with data changes
    
    fig = px.scatter(
        filtered_df,
        x='x_variable',
        y='y_variable',
        title='Interactive Data Analysis Plot',
        labels={
            'x_variable': 'Input Variable (X)',
            'y_variable': 'Output Variable (Y)'
        },
        trendline='ols',
        hover_data=['noise_level']
    )
    
    fig.update_layout(
        height=500,
        width=800,
        hovermode='closest'
    )
    
    mo.ui.plotly(fig)
    
    return fig

if __name__ == "__main__":
    app.run()
