from neo4j import GraphDatabase
from dotenv import load_dotenv
import pandas as pd
import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


load_dotenv()
NEO4J_URI=os.getenv("NEO4J_URI", None)
NEO4J_USERNAME=os.getenv("NEO4J_USERNAME", None)
NEO4J_PASSWORD=os.getenv("NEO4J_PASSWORD", None)
NEO4J_DATABASE=os.getenv("NEO4J_DATABASE", None)
AURA_INSTANCEID=os.getenv("NEO4J_PASSWORD_inst02", None)
AURA_INSTANCENAME=os.getenv("AURA_INSTANCENAME", None)


driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
driver.verify_connectivity()
print("Connection to Neo4j AuraDB established successfully!")


model = SentenceTransformer("all-MiniLM-L6-v2")


def embed(texts):
    # result =  model.encode(texts)
    embed_qry_result = model.encode([texts], normalize_embeddings=True)[0].tolist()
    return embed_qry_result


def run_knn(embedding_vector, top_k):
    with driver.session() as db_session:
        results = db_session.run(f"""
        CALL db.index.vector.queryNodes('riskVectorIndex', {top_k}, {embedding_vector})
        YIELD node, score
        RETURN 
        node.p_id as p_id,
        node.project AS project_name,
        node.RFPDetail AS RFPDetail,
        score
        """)
        results = [dict(r) for r in results]
        project_ids = list(element['p_id'] for element in results)
        return results, project_ids


def find_top_k_matches(query, top_k):
    query_vec = embed(query)
    similarity_search_result, project_ids = run_knn(query_vec, top_k)
    print(f"project_ids: {project_ids}")
    return similarity_search_result, project_ids


def upload_with_embedding(tx, idx, row, embedding):
    tx.run("""
            MERGE (r:RiskOpportunity {
                id: $id,
                project: $project,
                RFPDetail: $RFPDetail,
                type: CASE WHEN $type = 0 THEN 'Risk' ELSE 'Opportunity' END,
                embedding: $embedding
            })
            MERGE (cat:Category {name: $cat})
            MERGE (lor:LORCategory {name: $lor})
            MERGE (lvl1:Level1Category {name: $lvl1})
            MERGE (lvl2:Level2Category {name: $lvl2})
            MERGE (e:Embedding {vector: $embedding})
            MERGE (rbsdesc:RBSCategoryDescription {name: $rbsdesc})
            MERGE (r)-[:HAS_EMBEDDING]->(e)
            MERGE (r)-[:BELONGS_TO_RISK_CATEGORY]->(cat)
            MERGE (r)-[:HAS_LOR]->(lor)
            MERGE (cat)-[:LEVEL1_RISK_CATEGORY]->(lvl1)
            MERGE (lvl1)-[:LEVEL2_RISK_CATEGORY]->(lvl2)
            MERGE (lvl2)-[:DESCRIBE_NANTURE_OF_RISK]->(rbsdesc)
        """, id=f"R{idx}", project=row["Project"], RFPDetail=row["RFPDetail"],
           type=row["RiskOpportunity"], embedding=embedding, cat=row["Category"],
           lor=row["LORCategory"], lvl1=row["Level 1 Category"], lvl2=row["Level 2 Category"],
           rbsdesc=row["RBSCategoryDescription"])


def store_data():
    df = pd.read_csv("infrastructure_projects_data.csv")
    # embeddings = model.encode(df["Description_AI"].tolist(), normalize_embeddings=True)
    embeddings = model.encode(df["RFPDetail"].tolist(), normalize_embeddings=True)
    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")
        print("removed older data.")
        for idx, row in df.iterrows():
            session.execute_write(upload_with_embedding, idx, row, embeddings[idx].tolist())

    print(f"Data processed successfully.")