import chromadb
from openai import OpenAI
import os
from dotenv import load_dotenv

from sqlmodel import Session, select
from database import Ingredient, VerifiedIngredient, engine

load_dotenv()
chroma_client = chromadb.Client()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY")) # connection to OpenAI, grabs API key

collection = chroma_client.get_or_create_collection(name="ingredients") # will be run many times, so its better to use get_or_create_collection instead of just create_collection as mentioned in the ChromaDB docs

# # Reading data from Supabase
# def embed_ingredients():
#     with Session(engine) as session:
#         statement = select(Ingredient)
#         ingredients = session.exec(statement).all()        
        
#         # Create short description of each ingredient
#         for ingredient in ingredients:
#             text = f"{ingredient.name}: function is {ingredient.function}, safety score {ingredient.safety_score}, good for {ingredient.skin_types} skin types, conflicts with {ingredient.conflicts}. Notes: {ingredient.notes}"            
#             print(text)
            
#             # Embed text 
#             embedding = client.embeddings.create(
#                 input=text,
#                 model="text-embedding-3-small"
#             )
#             vector = embedding.data[0].embedding
            
#             # Store in ChormaDB
#             collection.add(
#                 ids=[str(ingredient.id)],
#                 documents=[text],
#                 embeddings=[vector]
#             )

# Turn one piece of text into an embedding and store it in ChromaDB
def store(id, text):
    embedding = client.embeddings.create(
        input=text,
        model="text-embedding-3-small"
    )
    collection.add(
        ids=[id],
        documents=[text],
        embeddings=[embedding.data[0].embedding]
    )

# Reading data from Supabase
def embed_ingredients():
    with Session(engine) as session:
        # 1. Load the ingredients I checked myself
        verified = session.exec(select(VerifiedIngredient).where(VerifiedIngredient.verified == True)).all()
        for item in verified:
            store(f"verified-{item.id}", f"[VERIFIED] {item.name}: {item.function} Safety: {item.safety_finding} Avoid mixing with: {item.avoid_with} Caution: {item.caution} Sources: {item.source_urls}")

        # 2. Load the AI-generated ones, skipping any that have a verified version
        verified_names = {item.name.lower() for item in verified}
        for item in session.exec(select(Ingredient)).all():
            if item.name.lower() in verified_names:
                continue
            store(f"ai-{item.id}", f"[AI-GENERATED] {item.name}: function is {item.function}, safety score {item.safety_score} out of 10 (1 is safest), good for {item.skin_types} skin types, conflicts with {item.conflicts}. Notes: {item.notes}")

        print("Verified ingredients:", len(verified))


# Query
def search_ingredients(query):
    # Embed query 
    embedding = client.embeddings.create(
        input=query,
        model="text-embedding-3-small"
    )
    vector = embedding.data[0].embedding
            
    # Search in ChormaDB
    results = collection.query(
        query_embeddings=[vector],
        n_results=6
    )
    return results 
    
# Connecting search results to OpenAI
def analyze_with_rag(query):
    results = search_ingredients(query)
    context = results["documents"][0]
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": f"""You are a skincare expert. Answer using only this ingredient data: {context}
            If the data doesn't answer part of the question, say so instead of guessing.
            Always include every caution in the data, especially about pregnancy.
            Write (Verified) or (Not verified) right after every ingredient name, based on its label in the data.
            If an ingredient is VERIFIED, include its source links.
            If any ingredient is AI-GENERATED, end with: Some of this information is AI-generated and has not been verified.
            Never say an ingredient is safe just because no conflicts or cautions are listed."""},            
            {"role": "user", "content": query}
        ]
    )
    return response.choices[0].message.content
    
    
if __name__ == "__main__":
    embed_ingredients()