from flask import Flask, render_template, request
from google import genai
from google.genai.errors import ServerError, ClientError
from PIL import Image
import pytesseract
import os
import json
import matplotlib.pyplot as plt
from matplotlib_venn import venn2
import uuid
import sqlite3
from dotenv import load_dotenv
load_dotenv()

# create instance of flask class
app = Flask(__name__, static_folder="static", template_folder="templates")   

#pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
#pytesseract.pytesseract.tesseract_cmd = r"/usr/bin/tesseract"

API_KEY = os.getenv("GEMINI_API_KEY")

def get_db():
    return sqlite3.connect("ingredient_cache.db", check_same_thread=False, timeout=10)

def init_db():
    db = get_db()
    db.execute("""
               CREATE TABLE IF NOT EXISTS ingredients (
                   name TEXT PRIMARY KEY,
                   data TEXT
               )
               """)
    db.commit()
    db.close()
init_db()

def get_cached_ingredient(name):
    db = get_db()
    cur = db.execute(
        "SELECT data FROM ingredients WHERE name=?",
        (name.lower(),)
    )
    row = cur.fetchone()
    db.close()
    return json.loads(row[0]) if row else None

def save_cached_ingredient(name, data):
    db = get_db()
    db.execute(
        "INSERT OR REPLACE INTO ingredients VALUES (?, ?)",
        (name.lower(), json.dumps(data))
    )
    db.commit()
    db.close()

    
# beauty product explainer and analyzer function
def explain(all_ingredients, skin_type, product):
    client = genai.Client(api_key=API_KEY)

    known_ingredients = {}
    new_ingredients = []
    cache_map = {}
    for i in all_ingredients:
        cached = get_cached_ingredient(i)
        if cached:
            cache_map[i] = cached
        else:
            new_ingredients.append(i)
    known_ingredients = cache_map

    if not new_ingredients:
        prompt = f"""
    You are a cosmetic chemist.
    Based on the following skincare ingredients:{known_ingredients}
    For skin type {skin_type} and product {product}
    Provide ONLY a short final conclusion evaluating the overall formulation's suitability.
    Output JSON in this exact format:
    {{
      "final_conclusion": ""
    }}
    """
    else:
        prompt = f"""
    You are a cosmetic chemist. From the given text, extract only skincare ingredients & analyze them for this skin type: {skin_type} & product {product}.
    Text: {new_ingredients}
    Return JSON in this format:
    {{
    "<INGREDIENT_NAME>": #name of the ingredient
      {{
        "classification": "",  # Good / Neutral / Harmful
        "function": "",        # Explain like i am 15 in 1 line
        "use_case": ""         # 3–5 keywords
      }},
    "final_conclusion": ""     # Brief summary of formula suitability
  }}
  """
    try:
        res = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        data = res.text.replace("```", "")
        data = data.replace("json", "")
        data = json.loads(data)

        for i, v in data.items():
            if i != "final_conclusion" and isinstance(v, dict):
                save_cached_ingredient(i, v)
        

        final = {**known_ingredients, **data}
        return final
    except ServerError:
        return "Server Error, Try again after some time"
    except ClientError:
        return "Client Error, Try again after some time"
    except Exception as e:
        return "Unexpected error, Try again after some time"

# compare 2 beauty products
def compare(list1, list2, product):
    client = genai.Client(api_key=API_KEY)
    prompt = f"""
    You are an experienced cosmetic chemist comparing two skincare formulations..
    For product:- {product}
    compare formulation of product1:-{list1} and product2:-{list2} based on active ingredients functions, overall formulation balance, target skin type suitability
    Provide ONLY a short final conclusion about which formulation is more suitable overall.
    Output JSON in this exact format:
    {{
      "conclusion": ""
    }}
    """

    try:
      res = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
      data = res.text.replace("```", "")
      data = data.replace("json", "")
      data = json.loads(data)
      return data
    except ServerError:
        return "Server Error, Try again after some time"
    except ClientError:
        return "Client Error, Try again after some time"
    except Exception as e:
        return "Unexpected error, Try again after some time"

def generate_venn(list1, list2):
    set1 = set([x.strip() for x in list1 if x.strip()])
    set2 = set([x.strip() for x in list2 if x.strip()])

    plt.figure(figsize=(8, 8))
    venn = venn2([set1, set2], set_labels=('Product 1', 'Product 2'))

    if venn.get_label_by_id('10'):
        venn.get_label_by_id('10').set_text('\n'.join(set1 - set2))
    if venn.get_label_by_id('01'):
        venn.get_label_by_id('01').set_text('\n'.join(set2 - set1))
    if venn.get_label_by_id('11'):
        venn.get_label_by_id('11').set_text('\n'.join(set1 & set2))

    plt.title("Ingredient Overlap Between Product 1 and Product 2")
    plt.tight_layout()

    filename = f"static/venn_{uuid.uuid4().hex}.png"
    plt.savefig(filename, dpi=120)
    plt.close()

    return filename


# Extract text from image
def extract_img(url):
    text = pytesseract.image_to_string(Image.open(url))
    return text

# Convert text into a clean list
def clean_text(raw):
  text = raw
  if "ingredients" in text.lower():
    text = text.split(":")[-1]
  text = text.replace("\n", "").replace("!", "").replace(";", "").replace("&", "").replace(":", "").replace("-","")
  ingredients = [i.strip() for i in text.split(",") if i.strip()]
  return ingredients


@app.route("/", methods=['GET', 'POST'])
def index():
    input_text = ""
    skin_type = ""
    product = ""
    conclusion = ""
    table_data = {}
    if request.method == 'POST':
        skin_type = request.form['skin_type']
        product = request.form['product_type']
        
        if request.files.get("image") and request.files["image"].filename:
            img = request.files["image"]
            img_path = os.path.join("static", img.filename)
            img.save(img_path)
            input_text = extract_img(img_path)
        else:
            input_text = request.form['ingredients']
        
        ingredients = clean_text(input_text)
        data = explain(ingredients, skin_type, product)
        
        if "error" in data:
            conclusion = data.get("error", "")
        else:
            conclusion = data.get("final_conclusion", "")
            data.pop("final_conclusion", None)
            table_data = data

    return render_template("index.html", plain=input_text, presult=conclusion, ingredients_table=table_data, skin_type=skin_type, product=product)

@app.route("/compare", methods=['GET', 'POST'])
def comp():
    input1 = ""
    input2 = ""
    product = ""
    conclusion = ""
    venn_image = None
    if request.method == "POST":
        product = request.form['product_type']
        
        if request.files.get("image1") and request.files["image1"].filename:
            img = request.files["image1"]
            img_path = os.path.join("static", img.filename)
            img.save(img_path)
            input1 = extract_img(img_path)
        else:
            input1 = request.form['ingredients1']
        
        if request.files.get("image2") and request.files["image2"].filename:
            img = request.files["image2"]
            img_path = os.path.join("static", img.filename)
            img.save(img_path)
            input2 = extract_img(img_path)
        else:
            input2 = request.form['ingredients2']
        
        list1 = clean_text(input1)
        list2 = clean_text(input2)
        print(list1)
        print(list2)
        data = compare(list1, list2, product)
        
        if "error" in data:
            conclusion = data["error"]
        else:
            conclusion = data.get("conclusion", "")
            venn_image = generate_venn(list1, list2)
        
    return render_template("compare.html", plain1=input1, plain2=input2, presult=conclusion, image = venn_image)

@app.route("/glossary", methods=['GET'])
def glossary():
    return render_template("glossary.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

