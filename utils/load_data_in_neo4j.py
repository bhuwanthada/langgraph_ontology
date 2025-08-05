from neo4j import GraphDatabase
import os
import sqlite3
import pandas as pd
import numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()
NEO4J_URI = os.getenv("NEO4J_URI", None)
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", None)
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", None)
NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", None)
AURA_INSTANCEID = os.getenv("NEO4J_PASSWORD_inst02", None)
AURA_INSTANCENAME = os.getenv("AURA_INSTANCENAME", None)

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
driver.verify_connectivity()
print("Connection to Neo4j AuraDB established successfully!")

model = SentenceTransformer("all-MiniLM-L6-v2")


def upload_with_embedding(tx, idx, row, embedding):
    tx.run("""
        MERGE (rfp:ProjectRFP {
            p_id: $p_id,
            project: $project,
            RFPDetail: $RFPDetail,
            embedding: $embedding
        })
        MERGE (cat:Category {
            c_id: $c_id,
            name: $name,
            lor: $lor,
            l1_cat: $lvl1,
            l2_cat: $lvl2

        })
        MERGE (rbs: RBSCategoryDescription {
            desc_id: $desc_id,
            desc: $rbsdesc,
            risk_or_opportunity: $RiskOpportunity  
        })
        MERGE (e:Embedding {vector: $embedding})
        MERGE (rfp)-[:HAS_EMBEDDING]->(e)
        MERGE (rfp)-[:BELONGS_TO_CATEGORY]->(cat)
        MERGE (cat)-[:DESCRIBE_NATURE_OF_RISK_OR_OPPRTUNITY]->(rbs)
    """, id=f"R{idx}", p_id=row["p_id"], project=row["Project"], RFPDetail=row["RFPDetail"], embedding=embedding,
           c_id=row["c_id"], name=row["Category"], desc_id=row["desc_id"],
           RiskOpportunity=row["RiskOpportunity"], lor=row["LORCategory"], lvl1=row["Level 1 Category"],
           lvl2=row["Level 2 Category"], rbsdesc=row["RBSCategoryDescription"])


def load_and_upload_data_to_neo4j():
    # Step 1: Connect to SQLite and fetch merged data
    conn = sqlite3.connect("../infrastructure.db")

    query = """
        SELECT
            p.p_id,
            p.Project,
            p.RFPDetail,
            c.c_id,
            c.LORCategory,
            c.Category,
            c.l1_category AS "Level 1 Category",
            c.l2_category AS "Level 2 Category",
            r.desc_id,
            r.RBSCategoryDescription,
            r.RiskOpportunity
        FROM
            Project p
        JOIN
            Category c ON p.p_id = c.p_id
        JOIN
            RBSDescription r ON c.c_id = r.c_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    embeddings = model.encode(df["RFPDetail"].tolist(), normalize_embeddings=True)
    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")
        print("removed older data.")
        for idx, row in df.iterrows():
            session.write_transaction(upload_with_embedding, idx, row, embeddings[idx].tolist())
            print(f"Row: {idx} inserted successfully.")

    driver.close()
    print("Data uploaded to Neo4j Aura.")


load_and_upload_data_to_neo4j()