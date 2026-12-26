# ZIPPTO NIGHT OWL
## M7 – AI Judgment Report

### 1. Where AI Helped

AI assisted me throughout the Zippto Night Owl data analytics project.

I used AI to:

- Understand the business requirements and convert them into analytical questions.
- Write and understand Python code using Pandas and NumPy.
- Identify duplicate order records and clean inconsistent city names.
- Understand timestamp conversion from UTC to IST.
- Calculate business metrics such as GMV, AOV, repeat rate and contribution margin.
- Analyse the free-delivery experiment.
- Create an interactive Streamlit dashboard.
- Interpret the results and prepare business recommendations.

### 2. How I Verified AI Results

I did not accept AI-generated results without checking them.

I verified the analysis by:

- Running the Python scripts and checking the actual output.
- Comparing raw and cleaned dataset row counts.
- Checking duplicate order IDs and unique order counts.
- Validating that all refund records had negative GMV.
- Checking night-order classification using the 00:00–04:00 IST definition.
- Rechecking contribution margin calculations using the provided cost sheet.
- Comparing experiment group results and checking statistical significance.
- Saving intermediate results as CSV files for further verification.

### 3. Where AI Was Initially Wrong

During timestamp analysis, an initial datetime-handling approach caused a timezone mismatch when comparing order timestamps with the launch date.

The script produced a timezone-related error.

I corrected the approach by consistently converting timestamps to the Asia/Kolkata timezone and using a timezone-aware launch date.

After correction, the script ran successfully, and I verified the night and day order counts.

This taught me that AI-generated code can contain mistakes and must be tested against the actual dataset.

### 4. What I Learned

- AI is useful for accelerating coding and data analysis.
- Understanding business definitions is as important as writing code.
- Data cleaning and validation are essential before calculating metrics.
- Statistical results should be interpreted carefully.
- Human verification and business judgment are necessary before making decisions.

### 5. Final Conclusion

AI acted as an assistant during this project, but I was responsible for understanding the requirements, running the code, validating the results and interpreting the business findings.

I learned that AI can support data analysts, but it should not replace critical thinking and data validation.

**Project:** Zippto Night Owl  
**Role:** Data Analyst – Project Work