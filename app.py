import os
from concurrent.futures import ThreadPoolExecutor

import json
from PyPDF2 import PdfReader
import re
import pandas as pd
import cohere


COHERE_API_KEY = "lwGllL31vHMufvfWGtcZMTRBBUwHc7gktwCMLu3O"


#use the below key if the  "lwGllL31vHMufvfWGtcZMTRBBUwHc7gktwCMLu3O" key is not working
# COHERE_API_KEY="5yhfwA8RnJhtc0MNNNhZDKYFUVsD9qcwgYdlqDoP" 
co = cohere.Client(COHERE_API_KEY)




def resumes_details(resume):
    prompt=f"""
    
    You are an intelligent resume parsing assistant powered by Generative AI.
    Parse resumes to extract and structure the following fields:
    * Full Name
    * Contact Number
    *Email Address
    *Year of Study this includes the start and end year of the recent education only colon seperated only.
    *Course
    *Discipline
    * CGPA/Percentage
    * College Name (this includes list of the full names of the institutes attended separated by colon ';' , do not incldue any the comma in this field)
    *Higest Degree( can be bachelor, masters, phd , diploma )
    * Key Skills (List of skills colon separated like [skill 1 : sikill 2 : skill 3 : etc..])
    * Gen AI Experience Score ( score can be 1, 2, 3)
    * AI/ML Experience Score (score can be 1 , 2, 3)
    * Internships (if any in list only separated by colon ';' with company name , duration and role like [ Company name (role) (duration)] )
    * Projects (if any in list only separated by colon ';' with project name only not details)
    * Certifications (if any in list only separated by colon ';' with certification name not deatils)
    *Shortlist Futher (Yes if Gen AI Experience Score or  AI/ML Experience Score is 3 and have relevant projects or internships else No)
    *Role Match (Based on proejcts and internships and work experience and skills match the role to Data Scientist, Machine Learning Engineer, Business Analyst, Data Analyst, Data Engineer)
    
    
    Note if any informartion is not found in the resume please put [not mentioned] in the respective field.
    Output the extracted data in structured JSON format only no other chatty response please. Ensure accuracy, completeness, and adaptability to varied resume formats.

   Criteria for Gen AI Experience Score:
   1 means Exposed : Basic understanding and theoretical knowledge and knows how to use tools like ChatGPT or DALL-E; completed AI/ML introductions.
   2 means Hands-on :Practical experience with Generative AI tools or APIs and built apps like chatbots; fine-tuned pre-trained models; used APIs for tasks.
   3 means Advanced : Expertise in developing innovative solutions or research and worked on RAG, advanced model evaluations, or trained/deployed custom models.

   Criteria for AI/ML Experience Score:
   1 means Exposed :Basic understanding and theoretical knowledge AI/ML concepts and completed an ML course; knows algorithms like regression or clustering.
   2 means Hands-on :Practical experience with implementing ML models and built models for real-world datasets; used libraries like TensorFlow or PyTorch.
   3 means Advanced : Expertise in advanced AI/ML techniques or systems and designed deep learning systems; deployed production-grade AI solutions    

   Criteria for Fit for roles:

   Experienced : Gen AI Experience Score and AI/ML Experience Score is 3 and have relevant projects or work experience not just inernship experience.
   Fresher : Gen AI Experience Score or AI/ML Experience Score is 2 and have relevant projects or internships.
   Intern : Gen AI Experience Score or AI/ML Experience Score is 1 and have relevant projects or internships.

  

   Example Input 1:
    KRANTHI KUMAR DANDE
    phone+91-8978706271 | pekranthikeyadande@gmail.com /linkedinLinkedIn /githubGitHub /
    Education
    Chaitanya Bharathi Institute of Technology Nov. 2022 – Jun. 2025
    Bachelor of Engineering in Information Technology GPA: 8.0/10.0
    VMR Polytechnic College 2019 – 2022
    Diploma in Computer Science Engineering Percentage: 9.4/10.0
    Jawahar Navodaya Vidyalaya - Siddipet 2018 – 2019
    Central Board of Secondary Education (CBSE) Percentage: 85.0

    Example Output 1:
    {{
        "Full Name": "Kranthi Kumar Dande",
        "Contact Number": "+91-8978706271",
        "Email Address": "kranthikeyadande@gmail.com",
         "Shortlist Further": "(Yes if Gen AI Experience Score or  AI/ML Experience Score is 3 and have relevant projects or internships else No)",
        "Role Match": "(Based on proejcts and internships and work experience and skills match the role to Data Scientist, Machine Learning Engineer, Business Analyst, Data Analyst, Data Engineer)",
        "Year of Study": "2022-2025",
        "Course": "[Bachelor of Engineering]",
        "Discipline": "Information Technology",
        "CGPA/Percentage": "8.0/10.0",
        "College Name": "[Chaitanya Bharathi Institute of Technology: VMR Polytechnic College : Jawahar Navodaya Vidyalaya - Siddipet]",
        "Highest Degree": "Bachelor",
        "Key Skills": "[React.js: MERN stack: Django full stack: Python: core Java: Shell Scripting]",
        "Gen AI Experience Score": 1,
        "AI/ML Experience Score": 2,
        "Internships": "[Valam (frontend-develope)r (Aug 2024 – Sep 2024): AgVenture (full-stack developer) (Jan 2024 – Mar 2024)]",
        "Projects": "[Food-Del: AgVenture: Laptop Price Prediction]",
        "Certifications": "[Machine Learning (Codegnan Internship): Artificial Intelligence Foundation Certification (Infosys Springboard): Machine Learning Foundation Certification (Infosys Springboard): MERN Stack Development Certification (EDSPREAD)]"
    }}

    Example Input 2:
    Amit Mishra ♂phone+91-9140459357
    Data Scientist & Machine Learning Engineer /envel⌢peamitmishra4447@gmail.com
    National Institute of Technology, Raipur /githubGitHub
    Roll No.: 22117014 /linkedinLinkedIn
    Summary
    Data Scientist and ML Engineer skilled in deploying machine learning solutions and advanced analytics.

    Example Output 2:
    {{
        "Full Name": "Amit Mishra",
        "Contact Number": "+91-9140459357",
        "Email Address": "amitmishra4447@gmail.com",
        "Shortlist Further": "(Yes if Gen AI Experience Score or  AI/ML Experience Score is 3 and have relevant projects or internships else No)",
        "Role Match": "(Based on proejcts and internships and work experience and skills match the role to Data Scientist, Machine Learning Engineer, Business Analyst, Data Analyst, Data Engineer)",
        "Year of Study": "2022-2026",
        "Course": "B.Tech",
        "Discipline": "Electrical Engineering",
        "CGPA/Percentage": "7.72",
        "College Name": "[National Institute of Technology Raipur]",
        "Highest Degree": "Bachelor",
        "Key Skills": "[Python: SQL: R: C++: JavaScript: TensorFlow: PyTorch: Apache Spark: Tableau]",
        "Gen AI Experience Score": 3,
        "AI/ML Experience Score": 3,
        "Internships": "[FCC-Reserve Bank of India (Machine Learning Engineer)( Jan 2024 - Present): SWOC-2024 (Open Source Contributor)( Jan 2024 - Mar 2024)",
        "Projects": "[Electricity Consumption Forecasting: Vakmitra - Offline Speech Translator:Faculty Career Advancement Platform]",
        "Certifications": "[Smart India Hackathon 2024 Finalist: Kaggle Competitions Top 5% (2 projects)]"
    }}

    Resume Text:
    {resume}
    Give only the asked information and no other information or chatty reponses .
    """
   
    response = co.generate(
            # model='command-xlarge-nightly', #takes 50-103 seconnds 
            model='command-r-plus-04-2024', #takes 50 seconds 
            prompt=prompt,
            max_tokens=2000,
            temperature=0.7
        )
    return response.generations[0].text
   






def getting_pdf_text(filename):

    resume_pdf_path = os.path.join(folderPath, filename)
    reader=PdfReader(resume_pdf_path)    
    
    text = ""
    

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text
        

    cleaned_extracted_text = text.strip()
    # print(f"Extracted text from {filename}:{cleaned_extracted_text}")

    if not cleaned_extracted_text:
        print(f"No text extracted from {filename}")
        return None

    response =resumes_details(cleaned_extracted_text)

    if not response:
        print(f"Empty cohere response for {filename}")
        return None

    match = re.search(r"\{.*\}", response, re.DOTALL)
    if not match:
       
        print(f"No json in coheres response for {filename}")
        return None
    
    response_clean = match.group(0)
    json_resume_data = json.loads(response_clean)
    print(f"Prcocessing resume :{filename}")

    result={

        "Full Name": json_resume_data.get("Full Name", "Not Found"),
        "Email Address": json_resume_data.get("Email Address", "Not Found"),
        "Shortlist Further": json_resume_data.get("Shortlist Further", "No"),
        "Role Match": json_resume_data.get("Role Match", "Can not  Determine"),
        "Year of Study": json_resume_data.get("Year of Study", "Not Found"),
        "Course": json_resume_data.get("Course", "Not Found"),
        "Discipline": json_resume_data.get("Discipline", "Not Found"),
         "Contact Number": json_resume_data.get("Contact Number", "Not Found"),
        "CGPA/Percentage": json_resume_data.get("CGPA/Percentage", "Not Found"),
        "College Name": json_resume_data.get("College Name", "Not Found"),
        "Highest Degree": json_resume_data.get("Highest Degree", "Not Found"),
        "Key Skills": json_resume_data.get("Key Skills", "Not Found"),
        "Gen AI Experience Score": json_resume_data.get("Gen AI Experience Score", "Not Found"),
        "AI/ML Experience Score": json_resume_data.get("AI/ML Experience Score", "Not Found"),
        "Internships": json_resume_data.get("Internships", "Not Found"),
        "Projects": json_resume_data.get("Projects", "Not Found"),
        "Certifications": json_resume_data.get("Certifications", "Not Found")
        



        }
    return result
    






folderPath=os.path.join(os.getcwd(),"Resume_test_pdfs")


list_of_files_to_process=[]
for resume_pdf_file in os.listdir(folderPath):
    if resume_pdf_file.endswith(".pdf"):
        list_of_files_to_process.append(resume_pdf_file)



results=[]
with ThreadPoolExecutor(max_workers=100) as executor:
    for result in executor.map(getting_pdf_text, list_of_files_to_process):
        if result:
            results.append(result)


if results:
    df = pd.DataFrame(results)
    output_csvPath = os.path.join(os.getcwd(), "resumes_summary.csv")
    df.to_csv(output_csvPath, index=False)
    output_excelPath = os.path.join(os.getcwd(), "resumes_summary.xlsx")
    df.to_excel(output_excelPath, index=False, engine='openpyxl')
    print(f"CSV file created: {output_csvPath}")
    print(f"Excel file created: {output_excelPath}")
    
else:
    print("No data extracted ...please ensure valid PDFs are present in the folder.")




