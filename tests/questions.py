import sys

sys.path.append("app")
sys.path.append("tests")

import keyword_search
from government_rag import load_documents, retrieve_documents, build_context, generate_answer

documents=load_documents()#each question has a word that we expect in the result
questions=[("When and where is the Landmarks Preservation Commission public hearing?", "253 Broadway"),("Where will the Brooklyn Borough President hold the ULURP hearing?", "209 Joralemon"),
    ("Where is the Queens Borough President land use hearing?", "120-55 Queens"),("Where is the FCRC January public meeting?", "255 Greenwich"),
    ("Where is the Board of Standards and Appeals hearing?", "22 Reade"),("Where does the City Planning Commission meet?", "120 Broadway"),
    ("Which transit project was announced?", "Metro 18"),("Is there a plan to cut greenhouse gas pollution?", "CO2"),
    ("Are any new machines arriving for staff?", "computers"),("Who won the football world cup?", "")]

def found(results, word):
    if word=="":return len(results)==0
    return any(word in str(document) for document, date in results)

keyword_score=0
embedding_score=0
answer_score=0
for question, word in questions:
    keyword_results=keyword_search.retrieve_documents(question,documents,Hours=None)[:5]
    embedding_results=retrieve_documents(question,documents,Hours=None)
    answer="No relevant information was found."#ask the model only if we found documents
    if embedding_results:
        answer=generate_answer(question,build_context(embedding_results))
    expected=word or "No relevant"
    keyword_score+=found(keyword_results,word)
    embedding_score+=found(embedding_results,word)
    answer_score+=expected.lower() in answer.lower()

    print("\nQuestion:",question)
    print("Keyword search found it:",found(keyword_results,word))
    print("Embedding search found it:",found(embedding_results,word))
    print("Answer:",answer)

print("\nKeyword search:",keyword_score,"/",len(questions))
print("Embedding search:",embedding_score,"/",len(questions))
print("Correct answers:",answer_score,"/",len(questions))
