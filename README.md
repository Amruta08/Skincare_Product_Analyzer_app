## Skincare Product Analyzer app
<p>Flask based Skincare product analyzer app which offers functionalities of AI-driven ingredient function and safety classification, skin-type suitability analysis, and visual comparison between products</p>
<p><b>Live Demo:</b> https://landuseclassifierapp-mmccnndg4395rmcrxosj63.streamlit.app/</p>
<hr/>

### Progam Ouput :-
<h4> Product Analyser Input :-</h4>
<img width="1254" height="745" alt="image" src="https://github.com/user-attachments/assets/070e6a01-f4fd-4b35-b7bc-f21aa912f648" />
<h4> Product Analyser Output :-</h4>
<img width="1191" height="664" alt="image" src="https://github.com/user-attachments/assets/718c8688-5488-45f3-b213-6ef6fce34608" />
<h4> Product Comparision Input :-</h4>
<img width="1247" height="760" alt="image" src="https://github.com/user-attachments/assets/4dabb1f5-542c-47ed-aabe-5230f54c9a14" />
<h4> Product Comparision Output :-</h4>
<img width="1218" height="661" alt="image" src="https://github.com/user-attachments/assets/6dd50ac6-ed53-4f3f-8a98-3e2340206cb6" />
<hr/>

### 🛠️ Tech Stack :-

- Python
- Flask
- Google Gemini API
- SQLite (ingredient caching)
- Tesseract OCR
- Matplotlib-Venn
- HTML/CSS

<hr/>

### Core Features :-

-  OCR-based ingredient extraction from product images
-  AI-powered ingredient classification and explanation
-  Skin-type specific formulation evaluation
-  Caching of analyzed ingredients to reduce repeated API calls
-  Visual product comparison using Venn diagrams

<hr/>

### Ingredient Analysis Logic :-

- Ingredients are first checked against a local SQLite cache
- Previously analyzed ingredients are reused to reduce latency and API usage
- New ingredients are analyzed using an LLM with structured JSON output
- Results are merged into a unified response for display

<hr>

### Product Comparision Logic :-

- Extracted ingredient lists from two products are compared
- Common and unique ingredients are identified
- A Venn diagram visually represents overlap
- AI generates a concise formulation-level comparison conclusion

<hr>


### Program/UI Flow :-
<img width="950" alt="Skincare App UI Flow" src="https://github.com/user-attachments/assets/d4b597c8-23d3-4d00-80b4-c7518f6f9b3a" />
