from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from dotenv import load_dotenv
import json
import asyncio
import os
from datetime import datetime
from pydantic import TypeAdapter
from schemas.retrieval_weight_schema import RetrievalWeights
from schemas.education_schema import Education
from schemas.skill_schema import Skill
from schemas.experience_schema import Experience
from schemas.project_schema import Project
from schemas.recommendation_schema import Recommendation
from schemas.retrieval_weight_schema import RetrievalWeights
from utils.prompts import retrieval_weight_assignment_prompt_gen, system_prompt_for_user_query
from core.settings import Settings
from pathlib import Path
import shutil

load_dotenv()


class PortfolioRAG:
    BASE_DIR = Path(__file__).resolve().parent

    def __init__(self):
        self.documents = [
            {"collection_name": "education", "model": Education, "file_path": self.BASE_DIR / "../data/education.json"},
            {"collection_name": "experience", "model": Experience, "file_path": self.BASE_DIR / "../data/experience.json"},
            {"collection_name": "skills", "model": Skill, "file_path": self.BASE_DIR / "../data/skills.json"},
            {"collection_name": "projects", "model": Project, "file_path": self.BASE_DIR / "../data/projects.json"},
            {"collection_name": "recommendations", "model": Recommendation, "file_path": self.BASE_DIR / "../data/recommendations.json"},
        ]
        
        self.json_documents = {}
        self.validated_data_list = {}
        self.vector_stores = {}
      
        settings = Settings()
        api_key = settings.OPENAI_API_KEY or os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            api_key = "placeholder-openai-api-key"

        self.embedding_model = OpenAIEmbeddings(
            model="text-embedding-3-small",
            api_key=api_key
        )
        
        self.chat_model = ChatOpenAI(
            model_name="gpt-4o-mini",
            temperature=0.1,
            max_tokens=512,
            api_key=api_key
        )
    
    def fetch_documents(self):
        for doc in self.documents:
            collection_name = doc["collection_name"]
            path = doc["file_path"]
            
            print(f"Fetching document from: {path}")
            with open(path, 'r', encoding='utf-8') as file:
                self.json_documents[collection_name] = {
                    "model": doc["model"],
                    "json_content": json.load(file)
                }
    
    def validate_data(self):
        for collection_name, data in self.json_documents.items():
            model = data["model"]
            content = data["json_content"]
            
            type_adapter = TypeAdapter(list[model])
            self.validated_data_list[collection_name] = type_adapter.validate_python(content)
            
    def build_vector_store(self, auto_retry: bool = True):
        for collection_name, validated_list in self.validated_data_list.items():
            vector_store = Chroma(
                embedding_function=self.embedding_model,
                persist_directory=str(self.BASE_DIR / "../vector_stores"),
                collection_name=collection_name
            )
            
            texts = [item.to_text() for item in validated_list]
            metadatas = [item.get_metadata() for item in validated_list]
            
            if texts:
                try:
                    vector_store.add_texts(texts=texts, metadatas=metadatas)
                except Exception as e:
                    err_msg = str(e)
                    if "dimension" in err_msg and auto_retry:
                        print(f"Dimension mismatch detected in '{collection_name}' ({err_msg}). Rebuilding vector stores...")
                        self.init_rag_system(force_rebuild=True)
                        return
                    else:
                        print(f"Warning: Could not populate embeddings for '{collection_name}': {e}")
                
            self.vector_stores[collection_name] = vector_store

    def init_rag_system(self, force_rebuild: bool = False):
        if not self.vector_stores or force_rebuild:
            
            if force_rebuild:
                print("Force rebuild requested. Clearing old vector stores...")
                
                # 1. CRITICAL: Clear existing active client references to release file locks
                self.vector_stores = {}
                
                # 2. Target path
                vs_dir = PortfolioRAG.BASE_DIR / "../vector_stores"
                
                # 3. Safely delete the directory tree and recreate it empty
                if vs_dir.exists():
                    try:
                        shutil.rmtree(vs_dir)
                        vs_dir.mkdir(parents=True, exist_ok=True)
                        print("Vector store directory wiped successfully.")
                    except Exception as e:
                        print(f"Warning: Could not fully delete vector_stores directory: {e}")

            # 4. Restart the pipeline
            self.fetch_documents()
            self.validate_data()
            self.build_vector_store(auto_retry=not force_rebuild)

    
    def retrieve_documents(self, data):
        query = data["query"]
        plan: RetrievalWeights = data["weights"]

        docs = []

        weight_map = {
            "education": plan.education,
            "experience": plan.experience,
            "skills": plan.skills,
            "projects": plan.projects,
            "recommendations": plan.recommendations
        }
        print(f"Retrieval weights: {weight_map}")
        print(f"Planner reasoning: {getattr(plan, 'overall_reasoning', '')}")
        print(f"Section intents: {getattr(plan, 'section_intents', {})}")

        for collection_name, weight in weight_map.items():

            if weight < 0.15:
                continue

            retrieval_k = max(1, int(weight * 10))

            store = self.vector_stores.get(collection_name)

            if not store:
                print(f"Missing vector store for: {collection_name}")
                continue

            results = store.similarity_search(
                query,
                k=retrieval_k
            )

            docs.extend(results)

        seen = set()
        unique_docs = []

        for doc in docs:
            if doc.page_content not in seen:
                seen.add(doc.page_content)
                unique_docs.append(doc)

        context = "\n\n".join([
            doc.page_content
            for doc in unique_docs
        ])

        intents_list = []
        section_intents_dict = getattr(plan, "section_intents", {})
        if isinstance(section_intents_dict, dict):
            for sec, intent in section_intents_dict.items():
                w = weight_map.get(sec, 0)
                if w >= 0.15:
                    intents_list.append(f"- {sec.upper()} (Weight {w}): {intent}")
        intents_str = "\n".join(intents_list) if intents_list else "Extract relevant details matching the query."

        return {
            "query": query,
            "context": context,
            "reasoning": getattr(plan, "overall_reasoning", "Analyze query intent and extract relevant technical context."),
            "section_intents": intents_str
        }

    def query_portfolio(self, query: str, k: int = 15):

        parser = PydanticOutputParser(
            pydantic_object=RetrievalWeights
        )
        retrieval_weight_assignment_prompt = retrieval_weight_assignment_prompt_gen(format_instructions=parser.get_format_instructions())
        planner_chain = retrieval_weight_assignment_prompt | self.chat_model | parser

        planner_stage = RunnableParallel(
            query=RunnablePassthrough(),
            weights=planner_chain
        )
        
        portfolio_query_chain = (
            planner_stage 
            | RunnableLambda(lambda x: self.retrieve_documents(x)) 
            | RunnableLambda(lambda x: {
                "context": x["context"],
                "query": x["query"],
                "reasoning": x.get("reasoning", ""),
                "section_intents": x.get("section_intents", ""),
                "current_date": datetime.now().strftime("%B %Y")
            })
            | system_prompt_for_user_query 
            | self.chat_model
        )
        response = portfolio_query_chain.invoke(query)
        return response.content

    async def aquery_portfolio(self, query: str, k: int = 15) -> str:
        """Asynchronously queries the portfolio RAG system without blocking the event loop."""
        return await asyncio.to_thread(self.query_portfolio, query, k)

    async def astream_query_portfolio(self, query: str):
        """Asynchronously streams generated RAG response tokens."""
        parser = PydanticOutputParser(
            pydantic_object=RetrievalWeights
        )
        retrieval_weight_assignment_prompt = retrieval_weight_assignment_prompt_gen(
            format_instructions=parser.get_format_instructions()
        )
        planner_chain = retrieval_weight_assignment_prompt | self.chat_model | parser

        planner_stage = RunnableParallel(
            query=RunnablePassthrough(),
            weights=planner_chain
        )

        planned_data = await asyncio.to_thread(planner_stage.invoke, query)
        retrieved_data = await asyncio.to_thread(self.retrieve_documents, planned_data)

        formatted_prompt = system_prompt_for_user_query.format(
            context=retrieved_data["context"],
            query=retrieved_data["query"],
            reasoning=retrieved_data.get("reasoning", ""),
            section_intents=retrieved_data.get("section_intents", ""),
            current_date=datetime.now().strftime("%B %Y")
        )

        async for chunk in self.chat_model.astream(formatted_prompt):
            content = chunk.content if hasattr(chunk, "content") else str(chunk)
            if content:
                yield content

    
if __name__ == "__main__":
    rag = PortfolioRAG()
    rag.init_rag_system(force_rebuild=True)
    query = input("Enter your portfolio query: ")
    answer = rag.query_portfolio(query)
    print("Answer:", answer)