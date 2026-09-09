

# import os


# os.environ["HF_HOME"] = "./models"
# os.environ["SENTENCE_TRANSFORMERS_HOME"] = "./models"
# from utils.portfolio_rag import PortfolioRAG
# rag = PortfolioRAG()
# rag.init_rag_system(force_rebuild=True)
# query = input("Enter your portfolio query: ")
# answer = rag.query_portfolio(query)
# print("Answer:", answer)
from setup import create_app
app = create_app()
