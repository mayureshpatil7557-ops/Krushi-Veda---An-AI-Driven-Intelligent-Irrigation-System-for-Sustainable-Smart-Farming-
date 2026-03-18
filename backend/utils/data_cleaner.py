"""
Data Cleaning and Processing Utilities
Functions for cleaning, validating, and preprocessing sensor data
"""

import csv
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# ==================== VALIDATION FUNCTIONS ====================

def is_valid_soil_moisture(value):
    """Check if soil moisture is within valid range (0-100%)"""
    try:
        val = float(value)
        return 0 <= val <= 100
    except (ValueError, TypeError):
        return False

def is_valid_temperature(value):
    """Check if temperature is within valid range (-10 to 60°C)"""
    try:
        val = float(value)
        return -10 <= val <= 60
    except (ValueError, TypeError):
        return False

def is_valid_humidity(value):
    """Check if humidity is within valid range (0-100%)"""
    try:
        val = float(value)
        return 0 <= val <= 100
    except (ValueError, TypeError):
        return False

def is_valid_light(value):
    """Check if light intensity is within valid range (0-100000 lux)"""
    try:
        val = float(value)
        return 0 <= val <= 100000
    except (ValueError, TypeError):
        return False

# ==================== DATA CLEANING ====================

def clean_sensor_value(value, default=0.0):
    """
    Clean and convert sensor value to float
    Args:
        value: Raw sensor value
        default: Default value if conversion fails
    Returns:
        Cleaned float value
    """
    try:
        # Handle None, empty strings
        if value is None or value == '':
            return default
        
        # Convert to float and round to 2 decimal places
        cleaned = round(float(value), 2)
        return cleaned
    except (ValueError, TypeError):
        logger.warning(f"Could not convert value '{value}' to float, using default: {default}")
        return default

def remove_outliers(data, column, method='iqr', threshold=1.5):
    """
    Remove outliers from data using IQR or Z-score method
    Args:
        data: pandas DataFrame
        column: Column name to check for outliers
        method: 'iqr' or 'zscore'
        threshold: IQR multiplier (1.5) or Z-score threshold (3)
    Returns:
        Cleaned DataFrame
    """
    try:
        if method == 'iqr':
            Q1 = data[column].quantile(0.25)
            Q3 = data[column].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - threshold * IQR
            upper_bound = Q3 + threshold * IQR
            
            mask = (data[column] >= lower_bound) & (data[column] <= upper_bound)
            cleaned = data[mask]
            
            removed = len(data) - len(cleaned)
            logger.info(f"Removed {removed} outliers from {column} using IQR method")
            
        elif method == 'zscore':
            z_scores = np.abs((data[column] - data[column].mean()) / data[column].std())
            mask = z_scores < threshold
            cleaned = data[mask]
            
            removed = len(data) - len(cleaned)
            logger.info(f"Removed {removed} outliers from {column} using Z-score method")
        
        else:
            logger.warning(f"Unknown method '{method}', returning original data")
            cleaned = data
        
        return cleaned
    
    except Exception as e:
        logger.error(f"Error removing outliers: {str(e)}")
        return data

def fill_missing_values(data, method='ffill'):
    """
    Fill missing values in dataset
    Args:
        data: pandas DataFrame
        method: 'ffill' (forward fill), 'bfill' (backward fill), 'mean', 'median'
    Returns:
        DataFrame with filled values
    """
    try:
        if method == 'ffill':
            filled = data.fillna(method='ffill')
        elif method == 'bfill':
            filled = data.fillna(method='bfill')
        elif method == 'mean':
            filled = data.fillna(data.mean())
        elif method == 'median':
            filled = data.fillna(data.median())
        else:
            logger.warning(f"Unknown method '{method}', using forward fill")
            filled = data.fillna(method='ffill')
        
        # Fill any remaining NaN with 0
        filled = filled.fillna(0)
        
        logger.info(f"Filled missing values using {method} method")
        return filled
    
    except Exception as e:
        logger.error(f"Error filling missing values: {str(e)}")
        return data

# ==================== DATA AGGREGATION ====================

def aggregate_by_time(data, interval='1H'):
    """
    Aggregate sensor data by time interval
    Args:
        data: pandas DataFrame with 'timestamp' column
        interval: Time interval ('1H', '30T', '1D', etc.)
    Returns:
        Aggregated DataFrame
    """
    try:
        # Convert timestamp to datetime if not already
        data['timestamp'] = pd.to_datetime(data['timestamp'])
        
        # Set timestamp as index
        data = data.set_index('timestamp')
        
        # Define aggregation functions
        agg_functions = {
            'soil_moisture': ['mean', 'min', 'max'],
            'temperature': ['mean', 'min', 'max'],
            'humidity': ['mean', 'min', 'max'],
            'light_intensity': ['mean', 'min', 'max'],
            'watered': 'sum',
            'pump_duration': 'sum'
        }
        
        # Resample and aggregate
        aggregated = data.resample(interval).agg(agg_functions)
        
        # Flatten column names
        aggregated.columns = ['_'.join(col).strip() for col in aggregated.columns.values]
        
        # Reset index
        aggregated = aggregated.reset_index()
        
        logger.info(f"Aggregated data by {interval} interval")
        return aggregated
    
    except Exception as e:
        logger.error(f"Error aggregating data: {str(e)}")
        return data

# ==================== CSV OPERATIONS ====================

def clean_csv_file(input_file, output_file):
    """
    Clean CSV file by removing invalid rows and outliers
    Args:
        input_file: Path to input CSV
        output_file: Path to output cleaned CSV
    Returns:
        Number of rows cleaned
    """
    try:
        # Read CSV
        data = pd.read_csv(input_file)
        original_count = len(data)
        
        logger.info(f"Read {original_count} rows from {input_file}")
        
        # Clean numeric columns
        numeric_columns = ['soil_moisture', 'temperature', 'humidity', 'light_intensity']
        for col in numeric_columns:
            if col in data.columns:
                data[col] = data[col].apply(lambda x: clean_sensor_value(x))
        
        # Remove rows with invalid values
        data = data[
            data['soil_moisture'].apply(is_valid_soil_moisture) &
            data['temperature'].apply(is_valid_temperature) &
            data['humidity'].apply(is_valid_humidity) &
            data['light_intensity'].apply(is_valid_light)
        ]
        
        # Remove outliers
        for col in numeric_columns:
            if col in data.columns:
                data = remove_outliers(data, col, method='iqr')
        
        # Fill missing values
        data = fill_missing_values(data, method='ffill')
        
        # Save cleaned data
        data.to_csv(output_file, index=False)
        
        cleaned_count = len(data)
        removed_count = original_count - cleaned_count
        
        logger.info(f"Cleaned CSV: {cleaned_count} valid rows, {removed_count} removed")
        logger.info(f"Saved to {output_file}")
        
        return removed_count
    
    except Exception as e:
        logger.error(f"Error cleaning CSV: {str(e)}")
        return 0

def merge_csv_files(file_list, output_file):
    """
    Merge multiple CSV files into one
    Args:
        file_list: List of CSV file paths
        output_file: Output merged CSV path
    Returns:
        Total number of rows merged
    """
    try:
        dataframes = []
        
        for file in file_list:
            try:
                df = pd.read_csv(file)
                dataframes.append(df)
                logger.info(f"Read {len(df)} rows from {file}")
            except Exception as e:
                logger.error(f"Error reading {file}: {str(e)}")
        
        if not dataframes:
            logger.error("No valid CSV files to merge")
            return 0
        
        # Concatenate all dataframes
        merged = pd.concat(dataframes, ignore_index=True)
        
        # Sort by timestamp
        if 'timestamp' in merged.columns:
            merged['timestamp'] = pd.to_datetime(merged['timestamp'])
            merged = merged.sort_values('timestamp')
        
        # Remove duplicates
        merged = merged.drop_duplicates()
        
        # Save merged data
        merged.to_csv(output_file, index=False)
        
        logger.info(f"Merged {len(merged)} rows into {output_file}")
        return len(merged)
    
    except Exception as e:
        logger.error(f"Error merging CSV files: {str(e)}")
        return 0

# ==================== STATISTICAL ANALYSIS ====================

def calculate_statistics(data, column):
    """
    Calculate statistics for a column
    Args:
        data: pandas DataFrame
        column: Column name
    Returns:
        Dictionary of statistics
    """
    try:
        stats = {
            'count': len(data[column]),
            'mean': round(data[column].mean(), 2),
            'median': round(data[column].median(), 2),
            'std': round(data[column].std(), 2),
            'min': round(data[column].min(), 2),
            'max': round(data[column].max(), 2),
            'q25': round(data[column].quantile(0.25), 2),
            'q75': round(data[column].quantile(0.75), 2)
        }
        return stats
    except Exception as e:
        logger.error(f"Error calculating statistics for {column}: {str(e)}")
        return {}

def detect_anomalies(data, column, threshold=3):
    """
    Detect anomalies using Z-score method
    Args:
        data: pandas DataFrame
        column: Column name
        threshold: Z-score threshold (default: 3)
    Returns:
        List of anomaly indices
    """
    try:
        mean = data[column].mean()
        std = data[column].std()
        
        z_scores = np.abs((data[column] - mean) / std)
        anomalies = data[z_scores > threshold].index.tolist()
        
        logger.info(f"Detected {len(anomalies)} anomalies in {column}")
        return anomalies
    
    except Exception as e:
        logger.error(f"Error detecting anomalies: {str(e)}")
        return []

# ==================== DATA EXPORT ====================

def export_summary_report(data, output_file):
    """
    Export summary report of sensor data
    Args:
        data: pandas DataFrame
        output_file: Output file path (.txt or .csv)
    """
    try:
        with open(output_file, 'w') as f:
            f.write("=" * 60 + "\n")
            f.write("SMART IRRIGATION - DATA SUMMARY REPORT\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total Records: {len(data)}\n\n")
            
            # Statistics for each sensor
            sensors = ['soil_moisture', 'temperature', 'humidity', 'light_intensity']
            
            for sensor in sensors:
                if sensor in data.columns:
                    f.write(f"\n{sensor.upper().replace('_', ' ')}:\n")
                    f.write("-" * 40 + "\n")
                    
                    stats = calculate_statistics(data, sensor)
                    for key, value in stats.items():
                        f.write(f"  {key.capitalize():12s}: {value}\n")
            
            # Watering statistics
            if 'watered' in data.columns:
                f.write(f"\nWATERING EVENTS:\n")
                f.write("-" * 40 + "\n")
                f.write(f"  Total Events: {data['watered'].sum()}\n")
                
                if 'pump_duration' in data.columns:
                    total_duration = data['pump_duration'].sum()
                    f.write(f"  Total Duration: {total_duration} seconds\n")
                    f.write(f"  Avg Duration: {round(total_duration / max(data['watered'].sum(), 1), 2)} seconds\n")
            
            f.write("\n" + "=" * 60 + "\n")
        
        logger.info(f"Summary report exported to {output_file}")
    
    except Exception as e:
        logger.error(f"Error exporting summary report: {str(e)}")

# ==================== MAIN FUNCTION ====================

if __name__ == "__main__":
    """
    Example usage of data cleaning utilities
    """
    logging.basicConfig(level=logging.INFO)
    
    # Example: Clean a CSV file
    # clean_csv_file('data_dirty.csv', 'data_clean.csv')
    
    # Example: Load and analyze data
    # data = pd.read_csv('data.csv')
    # stats = calculate_statistics(data, 'soil_moisture')
    # print(stats)
    
    print("Data cleaning utilities loaded successfully")
    print("Import this module to use cleaning functions")